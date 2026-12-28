from django.urls import path

from .views import (
    AdminMfaActivateView,
    AdminMfaAuthenticateView,
    AdminMfaDeactivateView,
    AdminMfaIndexView,
    AdminMfaRecoveryCodesView,
)

admin_mfa_urls = (
    path("recovery_codes/", AdminMfaRecoveryCodesView.as_view(), name="recovery_codes"),
    path("activate/", AdminMfaActivateView.as_view(), name="activate"),
    path("deactivate/", AdminMfaDeactivateView.as_view(), name="deactivate"),
    path("index/", AdminMfaIndexView.as_view(), name="index"),
    path("authenticate/", AdminMfaAuthenticateView.as_view(), name="authenticate"),
)


urlpatterns = [path("", (admin_mfa_urls, "admin_mfa"))]
