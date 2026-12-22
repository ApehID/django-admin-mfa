from django.core.exceptions import ImproperlyConfigured
from django.utils.module_loading import import_string

from admin_mfa.conf import settings

from .base import Backend

__all__ = [
    "Backend",
    "get_backend"
]


def get_backend(request=None) -> Backend:
    try:
        backend = import_string(settings.ADAPTER)
    except ImportError as err:
        raise ImproperlyConfigured(
            f"{settings.name}.ADAPTER is not set. {err}"
        )
    return backend(request)

