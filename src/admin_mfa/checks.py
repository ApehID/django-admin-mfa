from django.core.checks import Error, register

from .conf import settings


@register
def _check_defualt_adapter(app_configs, **kwargs):

    if not settings.ADAPTER:
        return [Error(
            '"admin_mfa" requires a defualt adapter.'
            'e.g admin_mfa.adapter.allauth.AllauthAdapter'
        )]
    return []