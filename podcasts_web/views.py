"""Классовые представления подкастов: список, карточка и редактор."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import DetailView, ListView, UpdateView

from authors_web.models import User
from homepage.auth import AdminRequiredMixin, forbidden_response

from .forms import PodcastForm
from .models import Podcast


def _podcast_queryset():
    return Podcast.objects.select_related("author").annotate(
        episode_count=Count("episodes")
    )


def _can_view_podcast(user, podcast):
    return not (
        not user.can_edit and podcast.author_id != user.pk
        and not user.has_perm("episodes_web.view_episode")
    )


class PodcastListView(LoginRequiredMixin, ListView):
    model = Podcast
    template_name = "podcasts_web/podcast_list.html"
    context_object_name = "podcasts"

    def get_queryset(self):
        queryset = _podcast_queryset().order_by("title", "pk")
        if not self.request.user.can_edit:
            queryset = queryset.filter(author=self.request.user)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["authors"] = User.objects.filter(
            role=User.Role.AUTHOR
        ).order_by("name")
        return context

    def post(self, request, *args, **kwargs):
        if not request.user.can_edit:
            return forbidden_response(request)
        title = request.POST.get("title", "").strip()
        description = request.POST.get("description", "").strip()
        try:
            author_id = int(request.POST.get("author_id", "0"))
        except ValueError:
            author_id = 0
        author = User.objects.filter(
            pk=author_id, role=User.Role.AUTHOR,
        ).first()
        if title and description and author is not None:
            Podcast.objects.create(
                title=title, description=description, author=author,
            )
        return redirect("podcasts_web:podcasts")


class PodcastDetailView(LoginRequiredMixin, DetailView):
    model = Podcast
    template_name = "podcasts_web/podcast_detail.html"
    context_object_name = "podcast"
    pk_url_kwarg = "podcast_id"

    def get_queryset(self):
        return _podcast_queryset()

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        if not _can_view_podcast(request.user, self.object):
            return forbidden_response(request)
        return self.render_to_response(
            self.get_context_data(object=self.object),
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        episodes = self.object.episodes.select_related(
            "topic", "author"
        ).order_by("release_date", "pk")
        if not self.request.user.can_edit:
            episodes = episodes.filter(author=self.request.user)
        context["podcast_episodes"] = episodes
        return context


class PodcastSlugDetailView(PodcastDetailView):
    """Тот же экран, но поиск объекта выполняется по slug."""

    slug_url_kwarg = "slug"


class PodcastUpdateView(AdminRequiredMixin, UpdateView):
    model = Podcast
    form_class = PodcastForm
    template_name = "podcasts_web/podcast_form.html"
    context_object_name = "podcast"
    pk_url_kwarg = "podcast_id"

    def get_success_url(self):
        return reverse(
            "podcasts_web:detail", kwargs={"podcast_id": self.object.pk},
        )
