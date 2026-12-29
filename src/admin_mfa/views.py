from django.contrib import messages, admin
from django.contrib.auth.mixins import AccessMixin
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import TemplateView, FormView, View
from django.views.decorators.debug import sensitive_post_parameters
from django.contrib.auth import REDIRECT_FIELD_NAME
from django.utils.decorators import method_decorator
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext_lazy as _
from django.http import HttpResponse, Http404
from django.core.exceptions import ValidationError

from .forms import (
    TOTPActivationForm,
    TOTPDeactivateForm,
    RecoveryCodesForm,
    MfaAuthenticateForm,
    ReauthenticateForm,
)
from .backends import get_backend
from .conf import settings


class BaseAdminMfaMixin(AccessMixin):
    """Base mixin for admin mfa"""

    template_name: str
    site = None  # Admin site
    view_name = None
    backend = get_backend()

    def mfa_context(self, request, **kwargs):
        extra_context = self.backend.extra_context(request)
        context = {
            **self.site.each_context(request),
            **extra_context,
            # **self.get_context_data(),
            "MFA_SUPPORTED_TYPES": settings.METHODS,
            "is_mfa_enabled": self.get_backend().is_enabled(request.user),
            "mfa_backend": self.get_backend(),
            **kwargs,
        }
        return context

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.mfa_context(self.request))
        return context

    def get_backend(self):
        return self._backend

    def __init__(self, **kwargs):
        self._backend = None
        super().__init__(**kwargs)
        self._backend = get_backend()

    def dispatch(self, request, *args, **kwargs):
        if self.site is None:
            self.site = settings.ADMIN_SITE or admin.site
        assert self.site is not None
        if not self.site.has_permission(request):
            return self.handle_no_permission()
        return super().dispatch(request, *args, **kwargs)


class AdminMfaLoginView(LoginView):
    redirect_url = None

    def form_valid(self, form):
        assert self.request is not None
        user = form.get_user()
        backend = get_backend()
        if hasattr(backend, "perform_login"):
            return backend.perform_login(self.request, user, self.redirect_url)
        return super().form_valid(form)


class AdminMfaIndexView(BaseAdminMfaMixin, TemplateView):
    """Admin MFA index view"""

    template_name = settings.TEMPLATES.get("index") or "admin_mfa/index.html"


@method_decorator(sensitive_post_parameters("code"), name="dispatch")
class AdminMfaActivateView(BaseAdminMfaMixin, FormView):
    template_name = settings.TEMPLATES.get("activate") or "admin_mfa/activate.html"
    form_class = TOTPActivationForm

    def dispatch(self, request, *args, **kwargs):
        if self.get_backend().is_enabled(request.user):
            messages.warning(request, _("MFA is already enabled."))
            return redirect("admin_mfa:index")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.method == "GET":
            context.update(self.get_backend().build_totp_activation(self.request))
        return context

    def form_valid(self, form):
        backend = self.get_backend()
        request = self.request
        data = request.POST.dict()
        data.update(form.cleaned_data)
        try:
            recovery_codes = backend.totp_activate(request.user, request, data)
        except ValidationError as e:
            form.add_error(None, str(e.messages[0]))
            return self.form_invalid(form)
        request.session["admin_mfa_recovery_codes"] = recovery_codes
        messages.success(request, _("MFA has been successfully activated."))
        return redirect("admin_mfa:recovery_codes")


@method_decorator(sensitive_post_parameters("code"), name="dispatch")
class AdminMfaDeactivateView(BaseAdminMfaMixin, FormView):
    success_url = reverse_lazy("admin_mfa:index")
    template_name = settings.TEMPLATES.get("deactivate") or "admin_mfa/deactivate.html"
    form_class = TOTPDeactivateForm

    def dispatch(self, request, *args, **kwargs):
        if not self.get_backend().is_enabled(request.user):
            messages.warning(request, _("MFA is not enabled."))
            return redirect("admin_mfa:index")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        backend, request = self.get_backend(), self.request
        try:
            backend.totp_deactivate(request.user, request, form.cleaned_data)
        except ValidationError as e:
            form.add_error(None, str(e))
            return self.form_invalid(form)
        messages.success(request, _("MFA has been deactivated."))
        return redirect(self.success_url)


@method_decorator(sensitive_post_parameters("code"), name="dispatch")
class AdminMfaAuthenticateView(BaseAdminMfaMixin, FormView):
    template_name = (
        settings.TEMPLATES.get("authenticate") or "admin_mfa/authenticate.html"
    )
    form_class = MfaAuthenticateForm

    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)


class AdminMfaReauthenticateView(FormView):
    template_name = (
        settings.TEMPLATES.get("reauthenticate") or "admin_mfa/reauthenticate.html"
    )
    form_class = ReauthenticateForm

    def dispatch(self, request, *args, **kwargs):
        next_url = self.next_url = request.GET.get(REDIRECT_FIELD_NAME)
        if not next_url:
            self.next_url = reverse("admin:index")
        if not url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            raise Http404  # TODO
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        data = form.cleaned_data
        request = self.request
        user = request.user
        if not user.check_password(data["password"]):
            form.add_error("password", _("Password not match."))
            return self.form_valid(form)
        messages.success(request, "Re-Authenticated Successfully.")
        return redirect(self.next_url)


class AdminMfaRecoveryCodesView(BaseAdminMfaMixin, TemplateView):
    template_name = (
        settings.TEMPLATES.get("recovery_codes") or "admin_mfa/recovery_codes.html"
    )

    def dispatch(self, request, *args, **kwargs):
        if not self.get_backend().is_enabled(request.user):
            messages.warning(request, _("MFA is not enabled."))
            return redirect("admin_mfa:index")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        request = self.request
        kwargs["unused_codes"] = self.request.session.pop(
            "admin_mfa_recovery_codes", []
        ) or self.get_backend().get_recovery_codes(request.user, request)
        return super().get_context_data(**kwargs)


@method_decorator(sensitive_post_parameters("code"), name="dispatch")
class AdminMfaRecoveryCodesGenView(BaseAdminMfaMixin, FormView):
    template_name = (
        settings.TEMPLATES.get("recovery_code_gen")
        or "admin_mfa/recovery_code_gen.html"
    )
    form_class = RecoveryCodesForm

    def form_valid(self, form):
        backend, request = self.get_backend(), self.request
        try:
            codes = backend.regenerate_recovery_codes(
                request.user, data=form.cleaned_data, request=request
            )
        except ValidationError as err:
            form.add_error("code", err.messages[0])
            return self.form_invalid(form)
        request.session["admin_mfa_recovery_codes"] = codes
        return redirect("admin_mfa:recovery_codes")


class AdminMfaDownloadRecoveryView(BaseAdminMfaMixin, View):
    """Download Admin user recovery codes"""

    def get(self, request):
        backend = self.get_backend()
        if not backend.is_enabled(request.user):
            raise Http404
        codes = backend.get_recovery_codes(request.user, request)
        content = "\n".join(codes)
        response = HttpResponse(content)
        response["Content-Disposition"] = 'attachment; filename="recovery-codes.txt"'
        return response
