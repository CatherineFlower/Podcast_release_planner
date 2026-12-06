"""ПР13: классовые представления для работы с выпусками."""

from django.db.models import Case, CharField, F, Value, When
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import (
    CreateView,
    DetailView,
    ListView,
    UpdateView,
)

from authors_web.models import User
from homepage.auth import (
    DomainLoginRequiredMixin,
    forbidden_response,
    login_required,
)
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


def _episode_scope(user):
    queryset = Episode.objects.select_related("podcast", "topic", "author")
    if user.role == User.Role.AUTHOR:
        queryset = queryset.filter(author=user)
    return queryset


def _can_edit_episode(user, episode):
    return (
        user.role == User.Role.ADMIN
        or (
            user.role == User.Role.AUTHOR
            and episode.author_id == user.pk
        )
    )


def _slot_is_busy(episode, *, exclude_pk=None):
    if episode.status == Episode.Status.CANCELLED:
        return False
    queryset = Episode.objects.active().filter(
        podcast=episode.podcast,
        release_date=episode.release_date,
    )
    if exclude_pk is not None:
        queryset = queryset.exclude(pk=exclude_pk)
    return queryset.exists()


class EpisodeListView(DataMixin, DomainLoginRequiredMixin, ListView):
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
        self.filter_form = EpisodeFilterForm(self.request.GET or None)
        self.filter_valid = (
            self.filter_form.is_bound and self.filter_form.is_valid()
        )
        self.filter_error = None
        self.selected_sort = "date"

        queryset = _episode_scope(self.request.current_user)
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


class EpisodeDetailView(DataMixin, DomainLoginRequiredMixin, DetailView):
    """Карточка выпуска через DetailView."""

    model = Episode
    template_name = "episodes_web/episode_detail.html"
    context_object_name = "episode"
    pk_url_kwarg = "episode_id"

    def get_queryset(self):
        return _episode_scope(self.request.current_user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context,
            title=f"Выпуск № {self.object.pk}",
            statuses=Episode.Status,
            can_edit_episode=_can_edit_episode(
                self.request.current_user,
                self.object,
            ),
        )

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        if request.current_user.role != User.Role.ADMIN:
            return forbidden_response(request)

        action = request.POST.get("action", "")
        if action == "status":
            status = request.POST.get("status", "")
            if status in Episode.Status.values:
                self.object.change_status(status)
        elif action == "delete":
            self.object.delete()
            return redirect("episodes_web:episodes")
        return redirect("episodes_web:detail", episode_id=self.object.pk)


class EpisodeCreateView(DataMixin, DomainLoginRequiredMixin, CreateView):
    """Создание выпуска через CreateView и форму из ПР11."""

    model = Episode
    form_class = EpisodeForm
    template_name = "episodes_web/episode_form.html"
    success_url = reverse_lazy("episodes_web:episodes")
    title_page = "Создание выпуска"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["current_user"] = self.request.current_user
        return kwargs

    def form_valid(self, form):
        episode = form.save(commit=False)
        user = self.request.current_user
        if user.role == User.Role.AUTHOR:
            episode.author = user

        if _slot_is_busy(episode):
            form.add_error(
                None,
                "У этого подкаста уже есть неотменённый выпуск "
                "на выбранную дату.",
            )
            return self.form_invalid(form)
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return self.get_mixin_context(
            context,
            submit_label="Создать выпуск",
        )


class EpisodeUpdateView(DataMixin, DomainLoginRequiredMixin, UpdateView):
    """Редактирование выпуска через UpdateView."""

    model = Episode
    form_class = EpisodeForm
    template_name = "episodes_web/episode_form.html"
    pk_url_kwarg = "episode_id"
    success_url = reverse_lazy("episodes_web:episodes")
    title_page = "Редактирование выпуска"

    def get_queryset(self):
        return _episode_scope(self.request.current_user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["current_user"] = self.request.current_user
        return kwargs

    def form_valid(self, form):
        episode = form.save(commit=False)
        user = self.request.current_user
        if not _can_edit_episode(user, episode):
            return forbidden_response(self.request)
        if user.role == User.Role.AUTHOR:
            episode.author = user

        is_booked = (
            Episode.objects.active()
            .filter(
                podcast=episode.podcast,
                release_date=episode.release_date,
            )
            .exclude(pk=self.object.pk)
            .exists()
        )
        if is_booked and episode.status != Episode.Status.CANCELLED:
            form.add_error(
                None,
                "У этого подкаста уже есть другой неотменённый "
                "выпуск на выбранную дату.",
            )
            return self.form_invalid(form)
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
    user = request.current_user
    episode = get_object_or_404(_episode_scope(user), pk=episode_id)
    if not _can_edit_episode(user, episode):
        return forbidden_response(request)

    episode.cancel()
    return redirect("episodes_web:detail", episode_id=episode.pk)
