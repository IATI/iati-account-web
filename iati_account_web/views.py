import logging

import libsuitecrm
from django.conf import settings
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import redirect, render
from django.template import loader
from iati_account_web.helpers import preflight_checks
from iati_account_web.metrics import (
    PROM_OIDC_LOGOUT_COUNTER,
    PROM_OIDC_POSTLOGIN_COUNTER,
    PROM_USER_PROVISIONING_COUNTER,
    PROM_USER_PROVISIONING_GAUGE,
)
from libsuitecrm import Filter, SuiteCRM
from mozilla_django_oidc.views import OIDCAuthenticationCallbackView

app_logger = logging.getLogger("iati_account")
audit_logger = logging.getLogger("audit")


class PostLoginOIDCAuthenticationCallbackView(OIDCAuthenticationCallbackView):  # type: ignore[misc]
    """OIDC login callback that logs/counts the login and runs preflight checks before
    redirecting the user to whatever page they originally wanted (or Home if none)."""

    @property
    def success_url(self) -> str:
        audit_logger.info(f"User {self.request.user.log_label} logged in")
        PROM_OIDC_POSTLOGIN_COUNTER.inc()

        # At this point the user is logged in but might not be onboarded or provisioned.  Let's
        # redirect as appropriate.
        preflight = preflight_checks(self.request)
        if not preflight.okay_to_continue:
            return preflight.redirect.url

        next_url = self.request.session.get("oidc_login_next", None)
        return next_url or redirect("welcome:home").url


def unavailable(request: HttpRequest) -> HttpResponse:
    """Temporary: show the unavailable message in place of the sign-in pages."""
    return render(request, "welcome/index.html", status=503)


def logout(request: HttpRequest) -> HttpResponseRedirect:
    """View called by Asgardeo on logout so that we can check session is clear.

    Parameters
    ----------
    request : HttpRequest

    Returns
    -------
    HttpResponseRedirect
    """
    PROM_OIDC_LOGOUT_COUNTER.inc()
    if "oidc_id_token" in request.session:
        del request.session["oidc_id_token"]
    if "oidc_access_token" in request.session:
        del request.session["oidc_access_token"]
    return redirect("/")


def provision_account(request: HttpRequest) -> HttpResponse:  # noqa: C901
    """Provision an account for a new user by making sure the user has a matching person record.

    To reduce the cyclomatic complexity of this function, with all its error checking,
    there are a number of helper functions defined after this one.

    Parameters
    ----------
    request : HttpRequest

    Returns
    -------
    HttpResponse
    """

    if not request.user.is_authenticated:
        return redirect("oidc_authentication_init")

    oidc_access_token_needs_refreshing = False

    if request.user.has_been_provisioned:
        # There should be no reason why we should reach here, as we should only be
        # called if another view things we have not been provisioned.  Redirect to the
        # provisioning error page.  If we try to redirect to the home page we might end
        # with circular redirects.
        PROM_USER_PROVISIONING_COUNTER.labels(state="requested_but_not_needed").inc()
        app_logger.error("Attempted to provision user, but it has already been carried out")
        audit_logger.error(f"Attempted to provision user {request.user.log_label} but it has already been carried out")
        template = loader.get_template("provisioning_error.html")
        return HttpResponse(template.render({}, request))

    audit_logger.info(f"Provisioning user {request.user.log_label}")
    PROM_USER_PROVISIONING_COUNTER.labels(state="started").inc()
    PROM_USER_PROVISIONING_GAUGE.inc()

    # Add iati_register_your_data role in identity server.
    if not __provision_add_roles(request):
        PROM_USER_PROVISIONING_COUNTER.labels(state="failed").inc()
        __provision_try_to_lock_user_after_error(request)
        template = loader.get_template("provisioning_error.html")
        return HttpResponse(template.render({}, request))

    # If the logged-in user doesn't have a completed registry_id field then
    # we need to create a matching Person record in the CRM.
    if not request.user.registry_id:
        if not __provision_create_or_link_person_in_crm(request):
            PROM_USER_PROVISIONING_COUNTER.labels(state="failed").inc()
            __provision_try_to_lock_user_after_error(request)
            template = loader.get_template("provisioning_error.html")
            return HttpResponse(template.render({}, request))

        oidc_access_token_needs_refreshing = True

    # Completed, we just need to update the user record.
    request.user.has_been_provisioned = True
    if not __provision_patch_user_in_identity_service(request):
        PROM_USER_PROVISIONING_COUNTER.labels(state="failed").inc()
        __provision_try_to_lock_user_after_error(request)
        template = loader.get_template("provisioning_error.html")
        return HttpResponse(template.render({}, request))

    # All okay and complete.
    audit_logger.info(f"Provisioning for user {request.user.log_label} has been completed")
    request.user.save()
    PROM_USER_PROVISIONING_COUNTER.labels(state="completed").inc()
    PROM_USER_PROVISIONING_GAUGE.dec()
    if oidc_access_token_needs_refreshing:
        return redirect("oidc_authentication_init")

    return redirect("account:onboarding")


def __provision_add_roles(request: HttpRequest) -> bool:
    """Add roles to the user in the IdP as part of provisioning an account

    Parameters
    ----------
    request : HttpRequest

    Returns
    -------
    bool
        True if this succeeded, false if failed.
    """

    audit_logger.debug(f"Provisioning: Adding iati_register_your_data role to user {request.user.log_label}")
    try:
        request.user.add_role_to_user_in_identity_service(settings.IDENTITY_SERVICE_ROLE_ID_IATI_REGISTER_YOUR_DATA)

    except Exception as exc:
        audit_logger.error(f"Provisioning: Failed to add role for user {request.user.log_label} with exception {exc}")
        app_logger.error(f"Provisioning: Failed to add role for user with exception {exc}.")

        audit_logger.info(f"Provisioning: Trying to lock account {request.user.log_label}")
        return False

    return True


def __provision_create_or_link_person_in_crm(request: HttpRequest) -> bool:
    """Create or link person in the CRM as part of provisioning a user account

    Parameters
    ----------
    request : HttpRequest

    Returns
    -------
    bool
        True if this succeeded, false if failed.
    """
    audit_logger.debug(f"Provisioning: trying to create or link person in the CRM for user {request.user.log_label}")
    try:
        app_logger.debug("Provisioning: connecting to SuiteCRM")
        crm = SuiteCRM(
            settings.CRM_BASE_URL, client_id=settings.CRM_CLIENT_ID, client_secret=settings.CRM_CLIENT_SECRET
        )
        crm.fetch_access_token()

        record_id = __provision_find_person_to_link(crm, request)

        if record_id:
            app_logger.debug("Provisioning: linking existing Person record")
            crm.update_record("Contacts", record_id, {"iati_identityservice_id": request.user.oidc_sub})
            audit_logger.info(f"Provisioning: Linked existing CRM record {record_id} to user {request.user.log_label}")
        else:
            app_logger.debug("Provisioning: creating Person record")
            record = crm.create_record(
                "Contacts",
                {
                    "last_name": request.user.unformatted_name,
                    "email1": request.user.email,
                    "iati_country": request.user.country,
                    "iati_inperson_name": request.user.inperson_name,
                    "iati_online_name": request.user.online_name,
                    "iati_mailing_list_subscriber": request.user.mailinglist_subscriber,
                    "iati_timezone": request.user.timezone,
                    "iati_preferred_languages": request.user.languages,
                    "iati_identityservice_id": request.user.oidc_sub,
                },
            )
            if "id" not in record:
                raise ValueError("CRM Record ID not in response from libsuitecrm")
            record_id = record["id"]

        crm.logout()

        audit_logger.debug(f"Provisioning: Created or linked CRM record {record_id} for user {request.user.log_label}")
        app_logger.debug("Provisioning: created or linked record, updating user in IdP")

        request.user.registry_id = record_id

    except (
        libsuitecrm.RequestFailed,
        libsuitecrm.CannotUnderstandResponse,
        libsuitecrm.AuthorisationFailed,
        libsuitecrm.CreateRecordFailed,
        libsuitecrm.UpdateRecordFailed,
    ) as exc:
        audit_logger.error(
            f"Provisioning: Failed to create record in CRM for user {request.user.log_label} "
            f"in IdP with exception {exc}"
        )
        app_logger.error("Provisioning: Failed to create or link record in CRM.")
        return False

    except Exception as exc:
        audit_logger.error(
            f"Provisioning: Failed creating or linking CRM Person and adding to user account {request.user.log_label} "
            f"in IdP with an unexpected error {exc}"
        )
        app_logger.error("Provisioning: Failed to create or link CRM Person and add to user account in IdP.")
        return False

    return True


def __provision_patch_user_in_identity_service(request: HttpRequest) -> bool:
    """Patch user account as part of provisioning

    Parameters
    ----------
    request : HttpRequest

    Returns
    -------
    bool
        True if this succeeded, false if failed.
    """
    audit_logger.debug(f"Provisioning: updating user {request.user.log_label} in IdP")
    try:
        request.user.patch_user_in_identity_service(update_registry_id=True, update_provisioned=True)
    except Exception as exc:
        audit_logger.error(f"Provisioning: Failed update user {request.user.log_label} in IdP with exception {exc}")
        app_logger.error(f"Provisioning: Failed to update user in IdP with exception {exc}.")
        return False

    return True


def __provision_try_to_lock_user_after_error(request: HttpRequest) -> None:
    """Try to lock the user account if there is a provisioning error

    Parameters
    ----------
    request : HttpRequest
    """
    try:
        request.user.lock_account()
    except Exception as exc:
        audit_logger.error(f"Provisioning: Failed to lock account {request.user.log_label} with exception {exc}")
        app_logger.error(f"Provisioning: Failed to lock account with exception {exc}.")


def __provision_find_person_to_link(crm: SuiteCRM, request: HttpRequest) -> str | None:
    """Return the ID of an existing CRM Person to link to the user, or None to create a new one."""

    response = crm.get_records(
        "Contacts",
        fields=["id", "email1", "iati_identityservice_id"],
        filters=Filter().equal("email1", request.user.email),
    )
    email = request.user.email.strip().lower()
    data = response.get("data", [])
    matches = [person for person in data if (person["attributes"].get("email1", "").strip().lower() == email)]

    if not matches:
        return None

    for match in matches:
        if match["attributes"].get("iati_identityservice_id") == request.user.oidc_sub:
            return match["id"]

    if len(matches) == 1 and not matches[0]["attributes"].get("iati_identityservice_id"):
        return matches[0]["id"]

    matched_ids = ", ".join(person["id"] for person in matches)
    audit_logger.warning(
        f"Provisioning: Could not safely link user {request.user.log_label} to existing CRM records "
        f"{matched_ids}, so a new record will be created"
    )
    app_logger.warning(
        f"Provisioning: Could not safely link to {len(matches)} existing CRM records, so a new record will be created"
    )

    return None
