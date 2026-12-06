"""ПР13: классовые представления для работы с выпусками."""

from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Case, CharField, F, Value, When
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import (
    CreateView,
    DetailView,
    ListView,
    UpdateView,
)

from homepage.auth import forbidden_response
from podcast_planner.utils import DataMixin

from .forms import EpisodeFilterForm, EpisodeForm
from .models import Episode

SORT_FIELDS = {
    "date": "release_date",
    "date_desc": "-release_date",
    "title": "title",
    "podcast": "podcast__title",
}


def _status_title_expression():
    return Case(
        When(status=Episode.Status.IDEA, then=Value("Идея")),
        When(status=Episode.Status.PLANNED, then=Value("Запланирован")),
        When(status=Episode.Status.RECORDING, then=Value("Идет запись")),
        When(status=Episode.Status.READY, then=Value("Готов к публикации")),
        When(status=Episode.Status.PUBLISHED, then=Value("Опубликован")),
        When(status=Episode.Status.CANCELLED, then=Value("Отменён")),
        default=Value("Неизвестный статус"),
        output_field=CharField(),
    )


def _episode_scope(user, permission="view_episode"):
    """Обычный автор видит свои записи; полномочия менеджера явные."""
    queryset = Episode.objects.select_related("podcast", "topic", "author")
    if not (user.can_edit or user.has_perm(f"episodes_web.{permission}")):
        queryset = queryset.filter(author=user)
    return queryset


def _can_edit_episode(user, episode):
    return (
        user.can_edit or episode.author_id == user.pk
        or user.has_perm("episodes_web.change_episode")
    )


def _can_cancel_episode(user, episode):
    return (
        user.can_edit or episode.author_id == user.pk
        or user.has_perm("episodes_web.cancel_episode")
    )


class EpisodeListView(LoginRequiredMixin, DataMixin, ListView):
    """Список выпусков с фильтрацией, сортировкой и пагинацией."""

    model = Episode
    template_name = "episodes_web/episode_list.html"
    context_object_name = "episodes"
    title_page = "Выпуски"
    allow_empty = True
    ordering = ("release_date", "pk")
    extra_context = {
        "page_description": (
            "Фильтрация и сортировка выпусков через ListView."
        ),
    }

    def get_queryset(self):
        self.filter_form = EpisodeFilterForm(
            self.request.GET or None, current_user=self.request.user,
        )
        self.filter_valid = (
            self.filter_form.is_bound and self.filter_form.is_valid()
        )
        self.filter_error = None
        self.selected_sort = "date"

        queryset = _episode_scope(self.request.user)
        if self.filter_form.is_bound:
            if self.filter_valid:
                data = self.filter_form.cleaned_data
                queryset = queryset.search(data.get("q"))
                if data.get("status"):
                    queryset = queryset.filter(status=data["status"])
                if data.get("date_from"):
                    queryset = queryset.filter(
                        release_date__gte=data["date_from"]
                    )
                if data.get("date_to"):
                    queryset = queryset.filter(
                        release_date__lte=data["date_to"]
                    )
                if data.get("podcast"):
                    queryset = queryset.filter(podcast=data["podcast"])
                self.selected_sort = data.get("sort") or "date"
            else:
                self.filter_error = (
                    "Проверьте корректность параметров фильтрации."
                )

        order_field = SORT_FIELDS.get(
            self.selected_sort,
            self.ordering[0],
        )
        return (
            queryset.order_by(order_field, "pk")
            .annotate(
                podcast_title=F("podcast__title"),
                topic_name=F("topic__name"),
                author_name=F("author__name"),
                status_title=_status_title_expression(),
            )
            .values(
                "id",
                "title",
                "podcast_id",
                "podcast_title",
                "topic_name",
                "author_name",
                "status",
                "status_title",
                "release_date",
            )
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        total_episodes = self.object_list.count()
        return self.get_mixin_context(
            context,
            form=self.filter_form,
            filter_error=self.filter_error,
            total_episodes=total_episodes,
        )


class EpisodeDetailView(LoginRequiredMixin, DataMixin, DetailView):
    """Карточка выпуска через DetailView."""

    model = Episode
    template_name = "episodes_web/episode_detail.html"
    context_object_name = "episode"
    pk_url_kwarg = "episode_id"

    def get_queryset(self):
        return _episode_scope(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context,
            title=f"Выпуск № {self.object.pk}",
            statuses=Episode.Status,
            can_edit_episode=_can_edit_episode(
                self.request.user,
                self.object,
            ),
            can_cancel_episode=_can_cancel_episode(
                self.request.user, self.object,
            ),
        )

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if not request.user.can_edit:
            return forbidden_response(request)

        action = request.POST.get("action", "")
        if action == "status":
            status = request.POST.get("status", "")
            if status in Episode.Status.values:
                if status in (Episode.Status.CANCELLED,):
                    self.object.cancel()
                elif status != self.object.status:
                    active_status = status != Episode.Status.PUBLISHED
                    busy = Episode.objects.active().filter(
                        podcast=self.object.podcast,
                        release_date=self.object.release_date,
                    ).exclude(pk=self.object.pk).exists()
                    if active_status and busy:
                        return render(request, "errors/403.html", status=403)
                    self.object.change_status(status)
        elif action == "delete":
            self.object.delete()
            return redirect("episodes_web:episodes")
        return redirect("episodes_web:detail", episode_id=self.object.pk)


class EpisodeCreateView(LoginRequiredMixin, DataMixin, CreateView):
    """Создание выпуска через CreateView и форму из ПР11."""

    model = Episode
    form_class = EpisodeForm
    template_name = "episodes_web/episode_form.html"
    success_url = reverse_lazy("episodes_web:episodes")
    title_page = "Создание выпуска"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["current_user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        if not self.request.user.can_edit:
            form.instance.author = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context,
            submit_label="Создать выпуск",
        )


class EpisodeUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    """Редактирование выпуска через UpdateView."""

    model = Episode
    form_class = EpisodeForm
    template_name = "episodes_web/episode_form.html"
    pk_url_kwarg = "episode_id"
    success_url = reverse_lazy("episodes_web:episodes")
    title_page = "Редактирование выпуска"

    def get_queryset(self):
        return _episode_scope(self.request.user, "change_episode")

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["current_user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        # Владелец существующей записи не изменяется обычным автором.
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context,
            submit_label="Сохранить изменения",
        )


@login_required
@require_POST
def episode_cancel(request, episode_id):
    """Отмена выпуска остаётся отдельной защищённой POST-операцией."""
    user = request.user
    episode = get_object_or_404(
        _episode_scope(user, "cancel_episode"), pk=episode_id
    )
    if not _can_cancel_episode(user, episode):
        return forbidden_response(request)

    episode.cancel()
    return redirect("episodes_web:detail", episode_id=episode.pk)
