from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy

from authors_web.forms import LoginForm

from . import views

app_name = "homepage"

urlpatterns = [
    path("", views.HomePageView.as_view(), name="index"),
    path("login/", auth_views.LoginView.as_view(
        template_name="registration/login.html", form_class=LoginForm,
    ), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("statistics/", views.StatisticsView.as_view(), name="statistics"),
    path("password_change/", auth_views.PasswordChangeView.as_view(
        success_url=reverse_lazy("homepage:password_change_done"),
    ), name="password_change"),
    path("password_change/done/", auth_views.PasswordChangeDoneView.as_view(),
         name="password_change_done"),
    path("password_reset/", auth_views.PasswordResetView.as_view(
        email_template_name="registration/password_reset_email.html",
        subject_template_name="registration/password_reset_subject.txt",
        success_url=reverse_lazy("homepage:password_reset_done"),
    ), name="password_reset"),
    path("password_reset/done/", auth_views.PasswordResetDoneView.as_view(),
         name="password_reset_done"),
    path(
        "reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            success_url=reverse_lazy("homepage:password_reset_complete"),
        ), name="password_reset_confirm",
    ),
    path("reset/done/", auth_views.PasswordResetCompleteView.as_view(),
         name="password_reset_complete"),
]
