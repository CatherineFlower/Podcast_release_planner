"""ПР13: главная на TemplateView и статистика на Django ORM."""

from django.db.models import Count, Q
from django.shortcuts import render
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.views.generic import TemplateView

from authors_web.models import User
from episodes_web.models import Episode
from podcast_planner.utils import DataMixin
from podcasts_web.models import Podcast
from topics_web.models import Topic


def _episode_scope(user):
    queryset = Episode.objects.all()
    if not user.can_edit:
        queryset = queryset.filter(author=user)
    return queryset


def _podcast_scope(user):
    queryset = Podcast.objects.all()
    if not user.can_edit:
        queryset = queryset.filter(author=user)
    return queryset


class HomePageView(LoginRequiredMixin, DataMixin, TemplateView):
    """Главная страница проекта, реализованная через TemplateView."""

    template_name = "homepage/index.html"
    title_page = "Главная"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        episodes = _episode_scope(user)
        podcasts = _podcast_scope(user)

        totals = episodes.aggregate(
            episode_count=Count("id"),
            published_count=Count(
                "id",
                filter=Q(status=Episode.Status.PUBLISHED),
            ),
        )
        dashboard = {
            "podcast_count": podcasts.count(),
            "episode_count": totals["episode_count"],
            "published_count": totals["published_count"],
            "in_progress_count": episodes.in_progress().count(),
            "topic_count": Topic.objects.count(),
            "author_count": User.objects.filter(
                role=User.Role.AUTHOR
            ).count(),
        }
        upcoming = (
            episodes.in_progress()
            .select_related("podcast", "author")
            .order_by("release_date", "pk")[:5]
        )
        return self.get_mixin_context(
            context,
            dashboard=dashboard,
            upcoming_episodes=upcoming,
        )


class StatisticsView(LoginRequiredMixin, TemplateView):
    template_name = "homepage/statistics.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        episodes = _episode_scope(user)
        podcasts = _podcast_scope(user)

        totals = episodes.aggregate(
            episode_count=Count("id"),
            published_count=Count(
                "id",
                filter=Q(status=Episode.Status.PUBLISHED),
            ),
        )
        dashboard = {
            "podcast_count": podcasts.count(),
            **totals,
        }

        grouped = {
            row["status"]: row["count"]
            for row in (
                episodes.values("status")
                .annotate(count=Count("id"))
                .order_by("status")
            )
        }
        status_rows = []
        total = totals["episode_count"] or 0
        for value, title in Episode.Status.choices:
            count = grouped.get(value, 0)
            status_rows.append(
                {
                    "title": title,
                    "count": count,
                    "percent": f"{(count / total * 100) if total else 0:.1f}",
                }
            )

        podcast_rows = (
            podcasts.annotate(
                episodes_count=Count("episodes"),
                published_count=Count(
                    "episodes",
                    filter=Q(episodes__status=Episode.Status.PUBLISHED),
                ),
            )
            .values("id", "title", "episodes_count", "published_count")
            .order_by("-episodes_count", "title")
        )

        context.update(
            dashboard=dashboard,
            status_rows=status_rows,
            podcast_rows=podcast_rows,
            personal=user.role == User.Role.AUTHOR,
        )
        return context


class NotFoundView(View):
    """Обработка 404 для любого HTTP-метода и обработчика Django."""

    def dispatch(self, request, *args, **kwargs):
        return render(
            request,
            "errors/404.html",
            {"requested_path": request.get_full_path()},
            status=404,
        )


class CsrfFailureView(View):
    """Ответ 403 при отсутствии или ошибке CSRF-токена."""

    def dispatch(self, request, *args, **kwargs):
        return render(request, "errors/403.html", status=403)


# Django ожидает callable по строковому пути в настройках обработчиков.
page_not_found = NotFoundView.as_view()
csrf_failure = CsrfFailureView.as_view()
