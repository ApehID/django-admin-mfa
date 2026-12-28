from allauth.account.internal.decorators import login_stage_required
from allauth.account.internal.flows.login import record_authentication
from allauth.account.utils import perform_login as allauth_perform_login
from allauth.mfa.base import views
from allauth.mfa.models import Authenticator
from allauth.mfa.totp.internal import flows
from allauth.mfa.recovery_codes import views as recovery_views
from allauth.mfa.stages import AuthenticateStage
from allauth.mfa.totp import views as totp_views
from allauth.mfa.utils import is_mfa_enabled
from django.http import HttpResponseRedirect
from django.urls import path, reverse
from django.utils.decorators import method_decorator

from .base import BaseBackend


class AdminMfaActivateTOTPView(totp_views.ActivateTOTPView):
    def get_success_url(self):
        if self.did_generate_recovery_codes:
            return reverse("admin_mfa:recovery_codes")
        return reverse("admin:index")


@method_decorator(
    login_stage_required(stage=AuthenticateStage.key, redirect_urlname="admin:login"),
    name="dispatch",
)
class AdminMfaAuthenticateView(views.AuthenticateView):
    def dispatch(self, request, *args, **kwargs):
        self.stage = request._login_stage  # type:ignore[attr-defined]
        if not is_mfa_enabled(
            self.stage.login.user,
            [Authenticator.Type.TOTP, Authenticator.Type.WEBAUTHN],
        ):
            return HttpResponseRedirect(reverse("admin:login"))
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        super().form_valid(form)
        return HttpResponseRedirect(reverse("admin:index"))


class AllauthBackend(BaseBackend):
    name = "allauth"
    model = Authenticator
    index_template = "admin_mfa/allauth/index.html"
    authentication_template = "admin_mfa/allauth/authentication.html"
    activate_form_template = "admin_mfa/allauth/activate_form.html"
    recovery_code_template = "admin_mfa/allauth/recovery_codes.html"
    mfa_generate_recovery_template = "admin_mfa/recovery_code_gen.html"

    def is_enabled(self, user, opt=None):
        return is_mfa_enabled(user, opt)

    def totp_activate(self, user, request=None, data=None):
        totp_auth, rc_auth = flows.activate_totp(request, data)
        return totp_auth, rc_auth

    def totp_deactivate(self, user, request=None, data=None):
        assert request is not None
        flows.deactivate_totp(request, self.model)

    def get_recovery_codes(self, user, request=None, data=None):
        raise NotImplementedError

    def regenerate_recovery_codes(self, user, request=None, data=None):
        raise NotImplementedError

    def index_view(self, request, default=None, **kwargs):
        return self._set_view(views.IndexView, request, default, **kwargs)

    def authenticate_view(self, request, default=None, **kwargs):
        return self._set_view(AdminMfaAuthenticateView, request, default, **kwargs)

    def reauthenticate_view(self, request, default=None, **kwargs):
        return self._set_view(views.ReauthenticateView, request, default, **kwargs)

    def totp_activate_view(self, request, default=None, **kwargs):
        return self._set_view(AdminMfaActivateTOTPView, request, default, **kwargs)

    def totp_deactivate_view(self, request, default=None, **kwargs):
        return self._set_view(totp_views.DeactivateTOTPView, request, default, **kwargs)

    def recovery_codes_view(self, request, default=None, **kwargs):
        return self._set_view(
            recovery_views.ViewRecoveryCodesView, request, default, **kwargs
        )

    def download_recovery_view(self, request, default=None, **kwargs):
        return self._set_view(
            recovery_views.DownloadRecoveryCodesView, request, default, **kwargs
        )

    def generate_recovery_code_view(self, request, default=None, **kwargs):
        default = default or {}
        default.update({"template_name": self.mfa_generate_recovery_template})
        return self._set_view(
            recovery_views.GenerateRecoveryCodesView, request, default, **kwargs
        )

    def extra_urls(self, site):
        urls = [
            path(
                "mfa/recovery_codes/download/",
                site.admin_view(self.download_recovery_view),
                name="download_recovery",
            ),
            path(
                "mfa/recovery_codes/generate/",
                site.admin_view(self.generate_recovery_code_view),
                name="recovery_generate",
            ),
        ]
        return urls

    def perform_login(self, request, user, redirect_url=None):
        record_authentication(request, user, method="password")
        allauth_perform_login(request, user, redirect_url)
        redirect_url = redirect_url or reverse("admin:index")
        if self.is_enabled(user):
            redirect_url = reverse("admin_mfa:authenticate")
        return HttpResponseRedirect(redirect_url)
