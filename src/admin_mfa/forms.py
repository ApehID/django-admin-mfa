from django import forms
from django.utils.translation import gettext_lazy as _


class TOTPActivationForm(forms.Form):
    code = forms.CharField(
        label=_("Verification Code"),
        max_length=6,
        min_length=6,
        widget=forms.TextInput(
            attrs={
                "autocomplete": "one-time-code",
                "inputmode": "numeric",
                "placeholder": "000000",
            }
        ),
    )


class TOTPDeactivateForm(forms.Form):
    code = forms.CharField(label=_("Verification Code"), min_length=6, max_length=6)


class MfaAuthenticateForm(forms.Form):
    code = forms.CharField(
        label=_("Authetication Code"),
        widget=forms.TextInput(
            attrs={"autocomplete": "one-time-code", "placeholder": "Code"}
        ),
    )


class ReauthenticateForm(forms.Form):
    password = forms.CharField(
        label=_("Password"),
        widget=forms.PasswordInput(
            attrs={"autocomplete": "password", "placeholder": "Re-Enter Password"}
        ),
    )


class RecoveryCodesForm(forms.Form):
    code = forms.CharField(
        label=_("Verification Code"),
        max_length=6,
        min_length=6,
        widget=forms.TextInput(
            attrs={
                "autocomplete": "one-time-code",
                "inputmode": "numeric",
                "placeholder": "000000",
            }
        ),
    )
