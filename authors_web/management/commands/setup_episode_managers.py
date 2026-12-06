from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Настроить группу менеджеров выпусков и назначить её пользователю."

    def add_arguments(self, parser):
        parser.add_argument("--username")

    def handle(self, *args, **options):
        User = get_user_model()
        username = options.get("username")
        user = None
        if username:
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist as exc:
                raise CommandError("Пользователь не найден.") from exc
        group, _ = Group.objects.get_or_create(name="Менеджеры выпусков")
        permissions = Permission.objects.filter(
            content_type__app_label="episodes_web",
            content_type__model="episode",
            codename__in=("view_episode", "change_episode", "cancel_episode"),
        )
        if permissions.count() != 3:
            raise CommandError("Сначала выполните migrate.")
        group.permissions.set(permissions)
        if user:
            user.groups.add(group)
        self.stdout.write(self.style.SUCCESS("Группа настроена."))
