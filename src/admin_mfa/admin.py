from django.contrib import admin
from django.contrib.auth import REDIRECT_FIELD_NAME
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from .backends import get_backend
from .conf import settings
from .views import AdminMfaLoginView


class MfaAdminSite(admin.AdminSite):
    def has_permission(self, request):
        if not super().has_permission(request):
            return False
        if settings.REQUIRED:
            return get_backend().is_enabled(request.user)
        return True

    def login(self, request, extra_context=None):
        from django.contrib.admin.forms import AdminAuthenticationForm

        redirect_url = AdminMfaLoginView().get_redirect_url(request) or reverse(
            "admin:index", current_app=self.name
        )
        if request.method == "GET" and self.has_permission(request):
            return HttpResponseRedirect(redirect_url)

        context = {
            "extra_context": {
                **(extra_context or {}),
                **self.each_context(request),
                "title": _("Log in"),
                "subtitle": None,
                "app_path": request.get_full_path(),
                "username": request.user.get_username(),
                REDIRECT_FIELD_NAME: redirect_url,
            },
            "authentication_form": self.login_form or AdminAuthenticationForm,
            "template_name": self.login_template or "admin/login.html",
        }
        request.current_app = self.name
        return AdminMfaLoginView.as_view(**context)(request)
