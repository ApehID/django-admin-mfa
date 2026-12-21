from django import forms
from django.contrib.admin.widgets import AdminTextInputWidget


class MfaVerificationForm(forms.Form):

    code = forms.CharField(
        widget=AdminTextInputWidget
    )
