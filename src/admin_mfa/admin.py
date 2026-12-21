from django.urls import path
from django.contrib import admin
from django.urls import reverse
from django.contrib.auth import REDIRECT_FIELD_NAME
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseRedirect
from django.template.response import TemplateResponse

from .conf import settings
from .adapters import get_adapter
from .forms import MfaVerificationForm


class MfaAdminSite(admin.AdminSite):

    admin_verify_template = "admin/mfa/admin_verify.html"
    mfa_activation_template = "admin/mfa/activation.html"
    verification_form = MfaVerificationForm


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
        my_urls = [
            path("mfa/", self.admin_view(self.mfa_activation_template), name="mfa_activation")
        ]
        return super().urls + my_urls

    @login_required
    def mfa_activation_view(self, request, **kwargs):
        extra_context = get_adapter().build_activation_context(request)
        request.current_app = self.name
        return TemplateResponse(
            request,
            self.mfa_activation_template,
            extra_context
        )

    @login_required
    def mfa_verification_view(self, request, **kwargs):
        # kwargs.setdefault("form", self.verification_form(request.POST))
        form_class = kwargs.get("form_class", self.verification_form)
        form = form_class(request.POST or None)
        if form.is_valid():
            pass
        return TemplateResponse(
            request, 
            self.mfa_verification_template
        )
    
    # def _mfa_check_view(self, request):
    #     if get_adapter().is_enable(request):
    #         return HttpResponseRedirect(
    #             reverse("admin:index", current_app=self.name)
    #         )