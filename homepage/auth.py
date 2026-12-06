"""Общие правила доступа после перехода на Django Auth."""

from functools import wraps

from django.contrib.auth.decorators import login_required
from django.shortcuts import render


def get_current_user(request):
    if request is not None and request.user.is_authenticated:
        return request.user
    return None


def forbidden_response(request):
    return render(request, "errors/403.html", status=403)


def admin_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.can_edit:
            return forbidden_response(request)
        return view_func(request, *args, **kwargs)
    return wrapper
