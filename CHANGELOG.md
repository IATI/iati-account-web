# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Unreleased

## 0.4.30 - 2026-12-31

### Changed

- Replaced the sign in box and Login buttons with a message saying IATI Account
  is temporarily unavailable. Direct sign in links show the same message. 
  This will be reverted in a later release.

## 0.4.29 - 2026-12-16

### Fixed

- New accounts are now linked to an existing CRM person with the same email
  address instead of creating a duplicate person record.

## 0.4.28 - 2026-11-24

### Changed

- Clarified the introductory text about joining or creating a reporting
  organisation on the home and My Data pages.

## 0.4.27 - 2026-11-02

### Changed

- Updated requirements file to include latest version of certifi.

### Fixed

- Added temporary workaround to allow GitHub Actions to run on Ubuntu 24.04.

## 0.4.26 - 2026-10-19

### Fixed

- Fixed a crash on the organisation user-management form when an organisation
  has a member with a superadmin role.

## 0.4.25 - 2026-10-19

### Changed

- Removed the duplicative in-person name question from the My Account page and
  reworded the preferred name question to "What do you prefer to be called?".

## 0.4.24 - 2026-10-05

### Added

- Fixes sign-in always redirecting to the Home page instead of the page a user originally tried to reach. Visiting a protected page while signed out, then signing in via Asgardeo, dropped users on Home with no way back to where they started.

## 0.4.23 - 2026-09-21

### Added

- Help text for fields on the create and view/edit reporting organisation
  forms, and introductory copy explaining that the organisation's profile
  may be made public.

### Changed

- Renamed the "Contact Information" and "How you publish" sections on the
  view/edit reporting organisation page to "Public Contact Information" and
  "Data publishing", to match the create reporting organisation page.
- Defaulted the "Reporting Source Type" field to "Primary Source" on the
  create reporting organisation form.

### Fixed

- Help text for a form field is now shown before the field itself, in line
  with WCAG 2.2 Technique G13.

## 0.4.22 - 2026-09-03

### Changed

- Altered the licence handling code so that the display names can be altered;
  this allowed removing the common OKD prefix from all the licences that are
  actually used.

## 0.4.21 - 2026-07-29

### Changed

- Reduced the number of data licences available in the dropdown on both the
  create/edit reporting organisation and the create/edit dataset pages.
- Made the Organisation Type field mandatory  

### Fixed

- Made the create/edit reporting org and dataset pages redirect to the
  list/overview page after a successful create/update.

## 0.4.20 - 2026-07-20

### Added

- Interface for authorising and revoking third party tools.

## 0.4.19 - 2026-06-29

### Fixed

- Bug where an organisation's provider admin users were being shown to superadmins, which was then causing the form to fail validation because the full details for provider admins weren't being populated in the form.

## 0.4.18 - 2026-05-19

### Changes

- Refactor settings to use the best practice of importing settings from django.conf.
- Refactor settings to move constant data (e.g., codelists, timezone lists) from settings.
- Change database connection to configure from a single connection string URL, simplifying the configuration of the application.
- Removed environment variables for the paths to codelist and licence JSON files, simplifying the configuration of the application.

### Fixed

- Small bug where "Superadmin" is listed as a possible user role in the list of users for an organisation.

### Added

- Unit test of some of the OIDC code.

## 0.4.17 - 2026-05-12

### Changes

- Changed external forum URL.

## 0.4.16 - 2026-05-12

### Changes

- Changed external forum URL.

## 0.4.15 - 2026-05-06

### Fixed

- Updated editor permissions to allow changing dataset visibility.
- Updated contributor permissions to allow editing dataset fields (except visibility).

## 0.4.14 - 2026-05-05

### Added

#### User experience

- Additional use cases for a user to select when registering.
- Visibility of the logged in user at the top of each page.
- List of IATI tools to the landing page.
- Unit test of the user model.
- Plausible analytics.

### Changes

- Hidden mailing list options (for now).
- Text in the onboarding survey.
- Removed logout buttom from the bottom of the landing page to reduce confusion/duplication.
- Improved user feedback for incomplete profiles.
- Improved layout of form items in account onboarding/self-service pages.
- Refactored the claim mapper in the user model.
- Simplified the onboarding/self-service forms code and templates.
- Updated to latest version of the IATI design system.

## 0.4.13 - 2026-04-20

### Added

- Permissions for provider admin users.
- User role lozenges for provider admin.

## 0.4.12 - 2026-03-16

### Fixed

- Fixed broken country filtering when users try to join a reporting organisation.

### Added

- Added timezones to logs.
- Basic superadmin view, allowing users to search for a reporting organisation and navigate to that organisation.
- Improved testing framework for verifying authenticated and controlled access to the superadmin view.
- Tests now run in CI.

### Changes

- Lengthened timeout duration for login sessions.
- Improved handling of permission denied exceptions.

## 0.4.11 - 2026-02-23

### Fixed

- Fixed bug preventing updates to dataset visibility status
- A few other small fixes to the dataset edit form

## 0.4.10 - 2026-02-18

### Fixed

- Made Delete Organisation button visible for super admins

## 0.4.9 - 2025-12-19

### Added

- Detects superadmins on login and shows a navigation menu item for future superadmin pages.

### Changes

- Adds super_admin role to the UserAndRole model and updates user role text at the top of pages.

## 0.4.8 - 2025-12-19

### Added

- Link to help site.
- Basic CLI audit log viewer to support debugging.

### Changes

- Remove Django admin pages.
- Fixed error where users could not select the dataset page size.
- Removed mailing list subscriptions from account completion.
- Fixed bug where join organisation page could cause a crash from an empty form submission.

## 0.4.7 - 2025-12-16

### Added

- Environment variable to control whether or not prometheus metrics are served.

### Changes

- Allow passing "None" as an audit log public key filename to suppress encrypted logging.

## 0.4.6 - 2025-12-16

### Added

- Complete registration page that users will be redirected to after self-registering via third party applications.
- Add user registry id to audit log entries to aid debugging.

### Changes

- Default dataset visibility is now public.
- Reword "Publisher Data Portal" to "Data Portal" and add some basic validation.
- Hide user role dropdowns when users do not have permissions to change user roles.
- Fix empty links to create reporting organisation page.
- Fix "view datasets" button on reporting organisation page.

## 0.4.5 - 2025-12-15

### Added

- Form styling to indicate required fields.
- Some additional form field validation.
- User home page.
- Load all discoverable reporting organisations.
- Page breadcrumbs to aid navigation.

### Changes

- Fixes issues on organisation page with missing fax number and RYD payload.
- Clean up page footer.
- Force user account provisioning check after every login.
- Layout changes in reporting organisation page.

## 0.4.4 - 2025-12-11

### Added

- Encrypted audit logging.
- Enhanced application logging to named files.

### Changes

- Bug fixes to provisioning code.

## 0.4.3 - 2025-12-09

### Added

- Dataset list, dataset editing, dataset deletion, and dataset creation.
- Dataset model, RYD handling code and pagination parser so that pagination options can be presented to the user.

### Changes

- Added code to write the stack trace into logs from the custom exception middleware.
- Customised log formatting to provide more detail and aid debugging.

## 0.4.2 - 2025-12-08

### Added

- Custom exception handler to simplify error detection/handling throughout the application and drive users to the correct error pages.
- Register Your Data support code that simplifies calls made to the RYD API which again simplifies the view function code and makes the application more testable and robust.
- Organisation deletetion functionality.
- Organisation user management.

### Changes

- Refactors organisation editing, creation, joining and listing.
- Fixes a bug where the name of one of the message notification CSS classes was incorrect.


## 0.4.1 - 2025-12-03

### Added

- Preflight checks: `okay_to_continue` alongside `not_okay_to_continue` to allow us to start migrating away from the latter before the codebase becomes more extensive.
- User account: added `use_cases_using_data` field and changed forms/interfaces to reflect this change.
- Additional view at `/identity/post-login` to log successful logins.

### Changed

- Use django message framework to pass messages (success, errors, etc.) between views.
- Updated copy on the public landing, onboarding, and self-service pages in response to feedback.
- Large factoring of identity code, error handling and logging:
    - Moves most code that writes changes to the identity service into the User model where the actual fields are located so that changes in the User model and claims in the user model can be more easily kept in sync.  The remaining code is changed to an `oidc.py` module with the exception of the two view functions, that are moved into `views.py` in the root of the Django project.
    - Exception handling and logging is more thoroughly incorporated in all the identity service code.  A basic (non-encrypted) audit log is added to start capturing data before we go live.
    - Account provisioninng code is refactored to improve error handling, error reporting, and logging.
- Small fix to remove the preflight check from the welcome view, otherwise the use would never see the public landing page.
- Small UI change to the main navigation to hide it from view when not logged in.
