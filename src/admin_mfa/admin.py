from django.urls import path
from django.contrib import admin
from django.urls import reverse
from django.contrib.auth import REDIRECT_FIELD_NAME
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.template.response import TemplateResponse

from .conf import settings
from .adapters import get_adapter
from .forms import MfaVerificationForm #noqa


class MfaAdminSite(admin.AdminSite):

    # admin_verify_template = "admin/mfa/admin_verify.html"
    mfa_activation_template = "admin/mfa/activation.html"
    mfa_authentication_template = "admin/mfa/authentication.html"
    verification_form = MfaVerificationForm

    def each_context(self, request):
        ret = super().each_context(request)
        ret.update({
            "is_configured": get_adapter().is_configured(request)
        })
        return ret

    def has_permission(self, request):
        if not super().has_permission(request):
            return False
        if request.path == \
            reverse("admin:mfa_activation", current_app=self.name):
            return True
        if settings.REQUIRED:
            # TODO: add a is_verified method to check if the user has mfa activated.
            return get_adapter().is_enabled(request.user)
        return True
    
    def login(self, request, extra_context=None):
        # TODO: NOT SURE
        if request.method == "GET" and self.has_permission(request):
            return HttpResponseRedirect(reverse("admin:mfa_activation", current_app=self.name))
        return super().login(request, extra_context)            

    @property
    def urls(self):
        my_urls = [
            path("mfa/", self.admin_view(self.mfa_activation_view), name="mfa_activation"),
            path("mfa/authenticate/", self.admin_view(self.mfa_authentication_view), name="mfa_authenticate")
        ]
        return super().urls + my_urls

    @login_required
    def mfa_activation_view(self, request, **kwargs):
        extra_context = get_adapter().extra_context(request)
        defualt = {
            **self.each_context(request),
            **extra_context,
            "template_name": self.mfa_activation_template
        }
        request.current_app = self.name
        return get_adapter().activation_view(request, defualt, **kwargs)

    @login_required
    def mfa_authentication_view(self, request, **kwargs):
        extra_context = get_adapter().extra_context(request)
        defualt = {
            **self.each_context(request),
            **extra_context,
            "template_name": self.mfa_authentication_template
        }
        request.current_app = self.name
        return get_adapter().authentication_view(request, defualt, kwargs)

