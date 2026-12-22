from django.core.checks import Error, register

from .conf import settings


@register
def _check_defualt_backend(app_configs, **kwargs):

    if not settings.ADAPTER:
        return [Error(
            '"admin_mfa" requires a defualt backend.'
            'e.g admin_mfa.backend.allauth.AllauthBackend'
        )]
    return []