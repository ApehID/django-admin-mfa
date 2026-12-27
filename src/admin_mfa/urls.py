from django.contrib import admin
from django.urls import include, path

from .backends import get_backend
from .conf import settings
from .views import (
    AdminMfaActivateView,
    AdminMfaAuthenticateView,
    AdminMfaDeactivateView,
    AdminMfaIndexView,
    AdminMfaRecoveryCodesView,
)

admin_mfa_views = (
    ("recovery_codes/", AdminMfaRecoveryCodesView, "recovery_codes"),
    ("activate/", AdminMfaActivateView, "activate"),
    ("deactivate/", AdminMfaDeactivateView, "deactivate"),
    ("index/", AdminMfaIndexView, "index"),
    ("authenticate/", AdminMfaAuthenticateView, "authenticate"),
)

admin_mfa_urls = []
_backend = get_backend()
for url_path, view, name in admin_mfa_views:
    admin_mfa_urls.append(
        path(
            url_path,
            view.as_view(backend=_backend, site=settings.ADMIN_SITE or admin.site),
            name=name,
        )
    )
admin_mfa_urls.extend(_backend.extra_urls(admin.site))

urlpatterns = [path("", include((admin_mfa_urls, "admin_mfa")))]
