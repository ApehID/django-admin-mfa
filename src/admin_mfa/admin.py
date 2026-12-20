from django.contrib import admin


class MfaAdminSite(admin.AdminSite):

    def login(self, request, extra_context=None):
        return super().login(request, extra_context)

    @property
    def urls(self):
        my_urls = []
        return super().urls + my_urls
