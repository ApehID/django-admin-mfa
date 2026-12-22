from django.apps import AppConfig


class AdminMfaApp(AppConfig):

    name = "admin_mfa"
    default = True

    def ready(self):
        from django.contrib.admin import site

        from .admin import MfaAdminSite
        site = MfaAdminSite()


class SimpleApp(AppConfig):

    name = "admin_mfa"
