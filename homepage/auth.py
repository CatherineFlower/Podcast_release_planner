"""Общие правила доступа после перехода на Django Auth."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render


def get_current_user(request):
    if request is not None and request.user.is_authenticated:
        return request.user
    return None


def forbidden_response(request):
    return render(request, "errors/403.html", status=403)


class AdminRequiredMixin(LoginRequiredMixin):
    """Вход обязателен; прикладной администратор имеет доступ."""

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and not request.user.can_edit:
            return forbidden_response(request)
        return super().dispatch(request, *args, **kwargs)
