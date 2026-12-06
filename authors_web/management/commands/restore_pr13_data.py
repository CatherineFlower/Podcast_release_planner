"""Перенос прикладных данных из резервной копии ПР13 в новую БД."""

import sqlite3
from datetime import date
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from authors_web.hashers import wrap_legacy_hash
from episodes_web.models import Episode
from podcasts_web.models import Podcast
from topics_web.models import Topic


class Command(BaseCommand):
    help = "Восстановить авторов, темы, подкасты и выпуски из базы ПР13."

    def add_arguments(self, parser):
        parser.add_argument("source")

    def handle(self, *args, **options):
        source = Path(options["source"]).resolve()
        target = Path(settings.DATABASES["default"]["NAME"]).resolve()
        if not source.is_file() or source == target:
            raise CommandError("Укажите отдельную резервную копию ПР13.")
        User = get_user_model()
        models = [User, Topic, Podcast, Episode]
        if any(model.objects.exists() for model in models):
            raise CommandError("Восстановление возможно только в пустую БД.")
        try:
            with sqlite3.connect(source.as_uri() + "?mode=ro", uri=True) as db:
                db.row_factory = sqlite3.Row
                users = db.execute("SELECT * FROM authors_web_user").fetchall()
                topics = db.execute(
                    "SELECT * FROM topics_web_topic"
                ).fetchall()
                podcasts = db.execute(
                    "SELECT * FROM podcasts_web_podcast"
                ).fetchall()
                episodes = db.execute(
                    "SELECT * FROM episodes_web_episode"
                ).fetchall()
        except sqlite3.Error as exc:
            raise CommandError(str(exc)) from exc

        with transaction.atomic():
            for row in users:
                admin = row["role"] == "admin"
                User.objects.create(
                    pk=row["id"], username=row["login"], name=row["name"],
                    role=row["role"], is_staff=admin, is_superuser=admin,
                    password=wrap_legacy_hash(row["password_hash"]),
                )
            for row in topics:
                Topic.objects.create(pk=row["id"], name=row["name"])
            for row in podcasts:
                Podcast.objects.create(
                    pk=row["id"], title=row["title"], slug=row["slug"],
                    description=row["description"], author_id=row["author_id"],
                    cover=row["cover"],
                )
            for row in episodes:
                Episode.objects.create(
                    pk=row["id"], title=row["title"],
                    podcast_id=row["podcast_id"], topic_id=row["topic_id"],
                    author_id=row["author_id"], status=row["status"],
                    release_date=date.fromisoformat(row["release_date"]),
                )
            counts = [model.objects.count() for model in models]
            expected = list(map(len, [users, topics, podcasts, episodes]))
            if counts != expected:
                raise CommandError(
                    "Количество восстановленных записей не совпало."
                )
        self.stdout.write(self.style.SUCCESS(
            f"Восстановлено (пользователи, темы, подкасты, выпуски): {counts}"
        ))
