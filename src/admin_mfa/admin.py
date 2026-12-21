from django.contrib import admin
from django.urls import reverse
from django.contrib.auth import REDIRECT_FIELD_NAME
from django.http import HttpResponseRedirect

from .conf import settings
from .adapters import get_adapter


class MfaAdminSite(admin.AdminSite):

    admin_verify_template = "admin/mfa/admin_verify.html"

    def has_permission(self, request):
        base = super().has_permission(request)
        return (
            base and (get_adapter().is_enable(request.user) or \
            settings.REQUIRED)
        )
    
    def login(self, request, extra_context=None):
        defualt = {}
        if request.method == "POST":
            defualt.update(
                {REDIRECT_FIELD_NAME: reverse("admin:mfa_verify", current_app=self.name)}
            )
        defualt.update(extra_context or {})
        return super().login(request, defualt)

    @property
    def urls(self):
        my_urls = []
        return super().urls + my_urls


    def _mfa_check_view(self, request):
        if get_adapter().is_enable(request):
            return HttpResponseRedirect(
                reverse("admin:index", current_app=self.name)
            )