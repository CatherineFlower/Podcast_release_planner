from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from episodes_web.models import Episode

from .models import User


class EpisodeInline(admin.TabularInline):
    model = Episode
    extra = 0
    fields = ("title", "podcast", "topic", "release_date", "status")
    show_change_link = True


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("username", "name", "email", "role", "is_staff")
    search_fields = ("username", "name", "email")
    list_filter = ("role", "is_staff", "is_superuser", "groups")
    ordering = ("name", "username")
    fieldsets = UserAdmin.fieldsets + (
        ("Podcast Planner", {"fields": ("name", "role")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Podcast Planner", {"fields": ("name", "email", "role")}),
    )
    inlines = [EpisodeInline]
