from django.contrib.auth.mixins import AccessMixin
from django.contrib.auth.views import LoginView
from django.urls import reverse
from django.views.generic import TemplateView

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
            "extra_context": {
                **self.site.each_context(request),
                **extra_context,
                **self.get_context_data(),
            },
            "template_name": self.template_name,
            **kwargs,
        }
        return context

    def dispatch(self, request, *args, **kwargs):
        assert self.site is not None
        if not self.site.has_permission(request):
            return self.handle_no_permission()
        if not self.view_name:
            return super().dispatch(request, *args, **kwargs)
        view = getattr(self.backend, self.view_name)
        return view(request, self.mfa_context(request), **kwargs)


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
    template_name = settings.TEMPLATES.get("index") or "admin_mfa/index.html"
    view_name = "index_view"


class AdminMfaActivateView(BaseAdminMfaMixin, TemplateView):
    template_name = settings.TEMPLATES.get("activate") or "admin_mfa/activate.html"
    view_name = "totp_activate_view"


class AdminMfaDeactivateView(BaseAdminMfaMixin, TemplateView):
    template_name = settings.TEMPLATES.get("deactivate") or "admin_mfa/deactivate.html"
    view_name = "totp_deactivate_view"

    def mfa_context(self, request, **kwargs):
        kwargs.setdefault("success_url", reverse("admin_mfa:index"))
        return super().mfa_context(request, **kwargs)


class AdminMfaAuthenticateView(BaseAdminMfaMixin, TemplateView):
    template_name = (
        settings.TEMPLATES.get("authenticate") or "admin_mfa/authenticate.html"
    )

    def dispatch(self, request, *args, **kwargs):
        return self.backend.authenticate_view(
            request, self.get_context_data(), **kwargs
        )


class AdminMfaRecoveryCodesView(BaseAdminMfaMixin, TemplateView):
    template_name = (
        settings.TEMPLATES.get("recovery_codes") or "admin_mfa/recovery_codes.html"
    )
    view_name = "recovery_codes_view"
