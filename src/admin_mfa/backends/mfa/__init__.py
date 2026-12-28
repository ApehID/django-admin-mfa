from django_mfa.registry import registry

from admin_mfa.backends.base import BaseBackend


class MfaBackend(BaseBackend):
    name = "mfa"

    def is_enabled(self, user, opt=None):
        return registry.enabled_for(user)
