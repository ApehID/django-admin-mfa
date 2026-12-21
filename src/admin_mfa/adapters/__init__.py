from django.utils.module_loading import import_string
from django.core.exceptions import ImproperlyConfigured

from admin_mfa.conf import settings
from .base import Adapter


__all__ = [
    "Adapter",
    "get_adapter"
]


def get_adapter(request=None) -> Adapter:
    try:
        adapter = import_string(settings.ADAPTER)
    except ImportError as err:
        raise ImproperlyConfigured(
            f"{settings.name}.ADAPTER is not set. {err}"
        )
    return adapter(request)

