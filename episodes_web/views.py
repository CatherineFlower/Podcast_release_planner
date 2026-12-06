"""ПР11: формы Django для списка, создания и редактирования выпусков."""

from django.core.paginator import Paginator
from django.db.models import Case, CharField, F, Value, When
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from authors_web.models import User
from homepage.auth import forbidden_response, login_required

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


@login_required
def episodes(request):
    """Список выпусков с GET-формой фильтрации и пагинацией."""
    user = request.current_user
    form = EpisodeFilterForm(request.GET or None)
    queryset = _episode_scope(user)
    filter_error = None
    selected_sort = "date"

    if form.is_bound:
        if form.is_valid():
            data = form.cleaned_data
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

            selected_sort = data.get("sort") or "date"
        else:
            filter_error = "Проверьте корректность параметров фильтрации."

    order_field = SORT_FIELDS.get(selected_sort, "release_date")
    queryset = queryset.order_by(order_field, "pk")

    rows = (
        queryset.annotate(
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

    paginator = Paginator(rows, 10)
    page_obj = paginator.get_page(request.GET.get("page", 1))
    params = request.GET.copy()
    params.pop("page", None)

    return render(
        request,
        "episodes_web/episode_list.html",
        {
            "episodes": page_obj.object_list,
            "page_obj": page_obj,
            "query_params": params.urlencode(),
            "form": form,
            "filter_error": filter_error,
        },
    )


@login_required
def episode_create(request):
    """Создание выпуска через ModelForm."""
    user = request.current_user
    if user.role not in (User.Role.ADMIN, User.Role.AUTHOR):
        return forbidden_response(request)

    if request.method == "POST":
        form = EpisodeForm(request.POST, current_user=user)
        if form.is_valid():
            episode = form.save(commit=False)
            if user.role == User.Role.AUTHOR:
                episode.author = user

            if _slot_is_busy(episode):
                form.add_error(
                    None,
                    "У этого подкаста уже есть неотменённый выпуск "
                    "на выбранную дату.",
                )
            else:
                episode.save()
                return redirect("episodes_web:detail", episode_id=episode.pk)
    else:
        form = EpisodeForm(current_user=user)

    return render(
        request,
        "episodes_web/episode_form.html",
        {
            "form": form,
            "page_title": "Создание выпуска",
            "submit_label": "Создать выпуск",
        },
    )


@login_required
def episode_update(request, episode_id):
    """Редактирование существующего выпуска через instance=episode."""
    user = request.current_user
    episode = get_object_or_404(_episode_scope(user), pk=episode_id)
    if not _can_edit_episode(user, episode):
        return forbidden_response(request)

    if request.method == "POST":
        form = EpisodeForm(
            request.POST,
            instance=episode,
            current_user=user,
        )
        if form.is_valid():
            changed_episode = form.save(commit=False)
            if user.role == User.Role.AUTHOR:
                changed_episode.author = user

            if _slot_is_busy(changed_episode, exclude_pk=episode.pk):
                form.add_error(
                    None,
                    "У этого подкаста уже есть другой неотменённый "
                    "выпуск на выбранную дату.",
                )
            else:
                changed_episode.save()
                return redirect(
                    "episodes_web:detail",
                    episode_id=changed_episode.pk,
                )
    else:
        form = EpisodeForm(instance=episode, current_user=user)

    return render(
        request,
        "episodes_web/episode_form.html",
        {
            "form": form,
            "episode": episode,
            "page_title": "Редактирование выпуска",
            "submit_label": "Сохранить изменения",
        },
    )


@login_required
@require_POST
def episode_cancel(request, episode_id):
    """Отмена выпуска через POST без физического удаления записи."""
    user = request.current_user
    episode = get_object_or_404(_episode_scope(user), pk=episode_id)
    if not _can_edit_episode(user, episode):
        return forbidden_response(request)

    episode.cancel()
    return redirect("episodes_web:detail", episode_id=episode.pk)


@login_required
def episode_detail(request, episode_id):
    user = request.current_user
    episode = get_object_or_404(_episode_scope(user), pk=episode_id)

    if request.method == "POST":
        if user.role != User.Role.ADMIN:
            return forbidden_response(request)
        action = request.POST.get("action", "")
        if action == "status":
            status = request.POST.get("status", "")
            if status in Episode.Status.values:
                episode.change_status(status)
        elif action == "delete":
            episode.delete()
            return redirect("episodes_web:episodes")
        return redirect("episodes_web:detail", episode_id=episode.pk)

    return render(
        request,
        "episodes_web/episode_detail.html",
        {
            "episode": episode,
            "statuses": Episode.Status,
            "can_edit_episode": _can_edit_episode(user, episode),
        },
    )
