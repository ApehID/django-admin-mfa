import abc

from django.db.models import Model
from django.http import HttpResponse
from django.core.exceptions import ImproperlyConfigured


class Adapter(abc.ABC):

    model = None
    name = None

    def __init__(self, request=None):
        self.request = request

    @abc.abstractmethod
    def is_enabled(self, user):
        return False

    def get_model(self) -> type[Model]:
        assert self.model is not None, \
        f"model attribute is required to use {type(self).__qualname__:!r}.get_model()"
        return self.model

    @abc.abstractmethod
    def process_verification(self, request, **kwargs) -> HttpResponse:

        raise ImproperlyConfigured(
            f"{self.get_name()}.process_verification() is not implemented."
        )

    @abc.abstractmethod
    def build_activation_context(self, request, **kwargs) -> dict:
        ...

    def get_name(self) -> str:
        if self.name:
            return self.name
        return type(self).__qualname__