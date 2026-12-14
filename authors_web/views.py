"""Авторы компании через Django ORM."""

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import IntegrityError
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView

from homepage.auth import AdminRequiredMixin

from .forms import CustomUserCreationForm, ProfileForm
from .models import User


class AuthorListView(AdminRequiredMixin, TemplateView):
    template_name = "authors_web/author_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["authors"] = User.objects.filter(
            role=User.Role.AUTHOR
        ).order_by("name")
        context.setdefault("error", None)
        return context

    def post(self, request, *args, **kwargs):
        error = None
        name = request.POST.get("name", "").strip()
        login = request.POST.get("login", "").strip()
        password = request.POST.get("password", "")
        if not name or not login or not password:
            error = "Заполните все поля."
        elif User.objects.filter(username=login).exists():
            error = "Такой логин уже используется."
        else:
            try:
                author = User(
                    name=name, username=login, role=User.Role.AUTHOR,
                )
                author.full_clean(exclude=["password"])
                validate_password(password, author)
                author.set_password(password)
                author.save()
            except ValidationError as exc:
                error = " ".join(exc.messages)
            except IntegrityError:
                error = "Не удалось создать автора."
            else:
                return redirect("authors_web:authors")

        return self.render_to_response(self.get_context_data(error=error))


class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = "registration/register.html"
    success_url = reverse_lazy("authors_web:register_done")


class RegisterDoneView(TemplateView):
    template_name = "registration/register_done.html"


class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = "registration/profile.html"


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = ProfileForm
    template_name = "registration/profile_edit.html"
    success_url = reverse_lazy("authors_web:profile")

    def get_object(self, queryset=None):
        return self.request.user
