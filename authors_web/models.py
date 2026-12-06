"""ПР14: единая пользовательская модель Django и предметной области."""

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "admin", "Администратор"
        AUTHOR = "author", "Автор"

    name = models.CharField(max_length=200, verbose_name="Имя")
    role = models.CharField(
        max_length=20, choices=Role.choices, default=Role.AUTHOR,
        verbose_name="Роль",
    )

    @property
    def can_edit(self):
        return self.is_superuser or self.role == self.Role.ADMIN

    def __str__(self):
        return self.name or self.username

    class Meta:
        ordering = ["name", "pk"]
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
