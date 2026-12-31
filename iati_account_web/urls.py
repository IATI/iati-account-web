"""
URL configuration for IATI Account Web App project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.urls import include, path

from .views import logout, provision_account, unavailable

urlpatterns = [
    # Temporary: blocks sign-in while IATI Account is unavailable. Revert the whole commit to restore it.
    path("identity/oidc/authenticate/", unavailable),
    path("identity/oidc/callback/", unavailable),
    path("identity/oidc/", include("mozilla_django_oidc.urls")),
    path("identity/logout", logout, name="logout"),
    path("identity/provisioning", provision_account, name="provisioning"),
]
if settings.SERVE_PROM_APP_METRICS:
    urlpatterns.append(path("", include("django_prometheus.urls")))

urlpatterns += i18n_patterns(
    path("i18n/", include("django.conf.urls.i18n"), name="set_language"),
    path("", include("iati_account_web.welcome.urls")),
    path("account/", include("iati_account_web.account.urls")),
    path("data/", include("iati_account_web.data.urls")),
    path("superadmin/", include("iati_account_web.superadmin.urls")),
)
