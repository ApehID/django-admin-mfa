from django.contrib.auth.mixins import AccessMixin
from django.contrib.auth.views import LoginView
from django.views.generic import TemplateView

from .backends import get_backend


class BaseAdminMfaMixin(AccessMixin):
    """Base mixin for admin mfa"""

    template_name: str
    site = None  # Admin site
    view_name = None
    backend = get_backend()

    def mfa_context(self, request, **kwargs):
        extra_context = self.backend.extra_context(request)
        context = {
            "extra_context": {
                **self.each_context(request),
                **extra_context,
            },
            "template_name": self.template_name,
            **kwargs,
        }
        return context

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(self.mfa_context(self.request))
        return context

    def dispatch(self, request, *args, **kwargs):
        assert self.site is not None
        if self.site.has_permission(request):
            return self.handle_no_permission()
        if not self.view_name:
            return super().dispatch(request, *args, **kwargs)
        view = getattr(self.backend, self.view_name)
        return view(request, self.get_context_data(**kwargs))


class AdminMfaLoginView(LoginView):
    redirect_url = None

    def form_valid(self, form):
        assert self.request is not None
        user = form.get_user()
        backend = get_backend()
        if hasattr(backend, "perform_login"):
            return backend.perform_login(self.request, user, self.redirect_url)
        return super().form_valid(form)


class AdminMfaIndexView(BaseAdminMfaMixin, TemplateView):
    pass
