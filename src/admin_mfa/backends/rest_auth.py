import io
import base64

from dj_rest_auth.mfa.totp import TOTP
from dj_rest_auth.mfa.recovery_codes import RecoveryCodes
from dj_rest_auth.mfa.utils import is_mfa_enabled
from dj_rest_auth.mfa.totp import build_totp_uri, generate_totp_secret
from dj_rest_auth.mfa.utils import create_totp_activation_token
from dj_rest_auth.mfa.models import Authenticator
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

from .base import BaseBackend


class RestAuthBackend(BaseBackend):
    """
    Django Rest Auth Backend
    """

    name = "rest_auth"
    model = Authenticator

    def is_enabled(self, user, opt=None):
        if user.is_anonymous:
            return True
        return is_mfa_enabled(user)

    def extra_context(self, request):
        auth = self.get_model()
        context = super().extra_context(request)
        context.update(
            {
                "recovery_codes_enabled": auth.objects.filter(
                    type=self.model.Type.RECOVERY_CODES
                ).exists()
            }
        )
        return context

    def get_recovery_authenticators(self, user):
        return RecoveryCodes.get_unused_codes(user)

    def build_totp_activation(self, request):
        secret = generate_totp_secret()
        totp_url = build_totp_uri(request.user, secret)
        qr_data_uri = self._generate_qr_data_uri(totp_url)
        activation_token = create_totp_activation_token(request.user, secret)
        return {
            "secret": secret,
            "totp_url": totp_url,
            "qr_code_data_url": qr_data_uri,
            "activation_token": activation_token,
        }

    @staticmethod
    def _generate_qr_data_uri(data):
        import qrcode
        import qrcode.image.svg

        img = qrcode.make(data, image_factory=qrcode.image.svg.SvgImage)
        buf = io.BytesIO()
        img.save(buf)
        svg_b64 = base64.b64encode(buf.getvalue()).decode()
        return f"data:image/svg+xml;base64,{svg_b64}"

    def totp_activate(self, user, request=None, data=None):
        TOTP.activate(request.user, data["secret"], code=data["code"])
        return RecoveryCodes.activate(user)

    def totp_deactivate(self, user, request=None, data=None) -> None:
        TOTP.deactivate(user)
        RecoveryCodes.deactivate(user)

    def regenerate_recovery_codes(self, user, request=None, data=None):
        assert data is not None
        code = data["code"]
        if not TOTP.validate_code(user, code):
            raise ValidationError(_("Invalid TOTP code."))
        return RecoveryCodes.activate(user)

    def get_recovery_codes(self, user, request=None, data=None):
        return RecoveryCodes.get_unused_codes(user)
