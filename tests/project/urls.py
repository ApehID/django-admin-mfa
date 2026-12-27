from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/mfa/", include("admin_mfa.urls")),
    path("admin/", admin.site.urls),
    path("accounts/", include("allauth.account.urls")),
    path("accounts/mfa/", include("allauth.mfa.urls")),
]
