"""Django ORM-модель выпуска подкаста и QuerySet для ПР11."""

from django.conf import settings
from django.db import models
from django.db.models import Q

from podcasts_web.models import Podcast
from topics_web.models import Topic


class EpisodeQuerySet(models.QuerySet):
    """Повторно используемые условия выборки выпусков."""

    def active(self):
        """Выпуски, которые ещё не опубликованы и не отменены."""
        return self.exclude(
            status__in=(Episode.Status.CANCELLED, Episode.Status.PUBLISHED)
        )

    def cancelled(self):
        return self.filter(status=Episode.Status.CANCELLED)

    def completed(self):
        return self.published()

    def published(self):
        return self.filter(status=Episode.Status.PUBLISHED)

    def in_progress(self):
        return self.exclude(
            status__in=(Episode.Status.PUBLISHED, Episode.Status.CANCELLED)
        )

    def ready(self):
        return self.filter(status=Episode.Status.READY)

    def for_date(self, value):
        return self.filter(release_date=value)

    def by_author(self, user):
        return self.filter(author=user)

    def search(self, query):
        if not query:
            return self
        return self.filter(
            Q(title__icontains=query)
            | Q(podcast__title__icontains=query)
            | Q(topic__name__icontains=query)
            | Q(author__name__icontains=query)
        )


class Episode(models.Model):
    class Status(models.TextChoices):
        IDEA = "idea", "Идея"
        PLANNED = "planned", "Запланирован"
        RECORDING = "recording", "Идет запись"
        READY = "ready", "Готов к публикации"
        PUBLISHED = "published", "Опубликован"
        CANCELLED = "cancelled", "Отменён"

    podcast = models.ForeignKey(
        Podcast,
        on_delete=models.PROTECT,
        related_name="episodes",
        verbose_name="Подкаст",
    )
    title = models.CharField(max_length=250, verbose_name="Название выпуска")
    topic = models.ForeignKey(
        Topic,
        on_delete=models.PROTECT,
        related_name="episodes",
        verbose_name="Тема",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="episodes",
        limit_choices_to={"role": "author"},
        verbose_name="Автор",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.IDEA,
        verbose_name="Статус",
    )
    release_date = models.DateField(verbose_name="Дата выпуска")

    objects = EpisodeQuerySet.as_manager()

    @property
    def status_title(self) -> str:
        return self.get_status_display()

    def change_status(self, status: str) -> None:
        if status not in self.Status.values:
            raise ValueError("Недопустимый статус")
        self.status = status
        self.save(update_fields=["status"])

    def cancel(self) -> None:
        """Отменить выпуск, сохранив запись в базе данных."""
        if self.status not in (self.Status.CANCELLED, self.Status.PUBLISHED):
            self.change_status(self.Status.CANCELLED)

    def __str__(self) -> str:
        return self.title

    class Meta:
        permissions = [("cancel_episode", "Может отменять любые выпуски")]
        ordering = ["release_date", "pk"]
        verbose_name = "Выпуск"
        verbose_name_plural = "Выпуски"
