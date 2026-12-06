"""Подкасты: ORM, slug и загрузка пользовательской обложки в ПР11."""

from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from authors_web.models import User
from django.contrib.auth.decorators import login_required

from homepage.auth import admin_required, forbidden_response

from .forms import PodcastForm
from .models import Podcast


@login_required
def podcasts(request):
    user = request.user

    if request.method == "POST":
        if not user.can_edit:
            return forbidden_response(request)
        title = request.POST.get("title", "").strip()
        description = request.POST.get("description", "").strip()
        try:
            author_id = int(request.POST.get("author_id", "0"))
        except ValueError:
            author_id = 0
        author = User.objects.filter(
            pk=author_id,
            role=User.Role.AUTHOR,
        ).first()
        if title and description and author is not None:
            Podcast.objects.create(
                title=title,
                description=description,
                author=author,
            )
        return redirect("podcasts_web:podcasts")

    queryset = (
        Podcast.objects.select_related("author")
        .annotate(episode_count=Count("episodes"))
        .order_by("title", "pk")
    )
    if not user.can_edit:
        queryset = queryset.filter(author=user)

    return render(
        request,
        "podcasts_web/podcast_list.html",
        {
            "podcasts": queryset,
            "authors": User.objects.filter(
                role=User.Role.AUTHOR
            ).order_by("name"),
        },
    )


def _podcast_queryset():
    return Podcast.objects.select_related("author").annotate(
        episode_count=Count("episodes")
    )


def _can_view_podcast(user, podcast):
    return not (
        not user.can_edit and podcast.author_id != user.pk
        and not user.has_perm("episodes_web.view_episode")
    )


@login_required
def podcast_detail(request, podcast_id):
    user = request.user
    podcast = get_object_or_404(_podcast_queryset(), pk=podcast_id)

    if not _can_view_podcast(user, podcast):
        return forbidden_response(request)

    podcast_episodes = podcast.episodes.select_related(
        "topic", "author"
    ).order_by("release_date", "pk")
    if not user.can_edit:
        podcast_episodes = podcast_episodes.filter(author=user)
    return render(
        request,
        "podcasts_web/podcast_detail.html",
        {
            "podcast": podcast,
            "podcast_episodes": podcast_episodes,
        },
    )


@login_required
def podcast_detail_by_slug(request, slug):
    """Подробная страница по slug; используется get_absolute_url()."""
    user = request.user
    podcast = get_object_or_404(_podcast_queryset(), slug=slug)
    if not _can_view_podcast(user, podcast):
        return forbidden_response(request)
    podcast_episodes = podcast.episodes.select_related(
        "topic", "author"
    ).order_by("release_date", "pk")
    if not user.can_edit:
        podcast_episodes = podcast_episodes.filter(author=user)
    return render(
        request,
        "podcasts_web/podcast_detail.html",
        {"podcast": podcast, "podcast_episodes": podcast_episodes},
    )


@admin_required
def podcast_update(request, podcast_id):
    """Редактирование подкаста и загрузка обложки через ModelForm."""
    podcast = get_object_or_404(Podcast, pk=podcast_id)

    if request.method == "POST":
        form = PodcastForm(
            request.POST,
            request.FILES,
            instance=podcast,
        )
        if form.is_valid():
            form.save()
            return redirect("podcasts_web:detail", podcast_id=podcast.pk)
    else:
        form = PodcastForm(instance=podcast)

    return render(
        request,
        "podcasts_web/podcast_form.html",
        {"form": form, "podcast": podcast},
    )
