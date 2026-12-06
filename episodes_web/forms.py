"""Формы фильтрации и редактирования выпусков для ПР11."""

from django import forms
from django.utils import timezone

from authors_web.models import User
from podcasts_web.models import Podcast

from .models import Episode


def validate_episode_title(value):
    """Не позволять сохранять очевидное служебное название."""
    if value.strip().lower() in {"test", "тест", "demo", "демо"}:
        raise forms.ValidationError(
            "Укажите содержательное название выпуска вместо тестового."
        )


class EpisodeFilterForm(forms.Form):
    q = forms.CharField(
        required=False,
        label="Поиск",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Название, подкаст, тема или автор",
            }
        ),
    )
    status = forms.ChoiceField(
        required=False,
        label="Статус",
        choices=[("", "Все статусы"), *Episode.Status.choices],
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    date_from = forms.DateField(
        required=False,
        label="Дата от",
        widget=forms.DateInput(
            attrs={"type": "date", "class": "form-control"}
        ),
    )
    date_to = forms.DateField(
        required=False,
        label="Дата до",
        widget=forms.DateInput(
            attrs={"type": "date", "class": "form-control"}
        ),
    )
    podcast = forms.ModelChoiceField(
        required=False,
        label="Подкаст",
        queryset=Podcast.objects.order_by("title"),
        empty_label="Все подкасты",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    sort = forms.ChoiceField(
        required=False,
        label="Сортировка",
        choices=(
            ("date", "Дата ↑"),
            ("date_desc", "Дата ↓"),
            ("title", "Название"),
            ("podcast", "Подкаст"),
        ),
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    def clean(self):
        cleaned_data = super().clean()
        date_from = cleaned_data.get("date_from")
        date_to = cleaned_data.get("date_to")
        if date_from and date_to and date_to < date_from:
            raise forms.ValidationError(
                "Дата окончания периода не может быть раньше даты начала."
            )
        return cleaned_data


class EpisodeForm(forms.ModelForm):
    title = forms.CharField(
        max_length=250,
        validators=[validate_episode_title],
        label="Название выпуска",
        help_text="Минимум 3 символа; тестовые названия отклоняются.",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Например, Архитектура современных API",
            }
        ),
    )

    class Meta:
        model = Episode
        fields = [
            "podcast",
            "title",
            "topic",
            "author",
            "status",
            "release_date",
        ]
        labels = {
            "podcast": "Подкаст",
            "topic": "Тема",
            "author": "Автор",
            "status": "Статус",
            "release_date": "Дата выпуска",
        }
        help_texts = {
            "release_date": "Дата не может находиться в прошлом.",
            "status": "Для отмены используйте отдельное действие «Отменить».",
        }
        widgets = {
            "podcast": forms.Select(attrs={"class": "form-select"}),
            "topic": forms.Select(attrs={"class": "form-select"}),
            "author": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "release_date": forms.DateInput(
                attrs={"type": "date", "class": "form-control"}
            ),
        }

    def __init__(self, *args, current_user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.current_user = current_user
        self.fields["author"].queryset = User.objects.filter(
            role=User.Role.AUTHOR
        ).order_by("name")
        if current_user and current_user.role == User.Role.AUTHOR:
            self.fields["author"].queryset = User.objects.filter(
                pk=current_user.pk
            )
            self.fields["author"].initial = current_user
            self.fields["author"].disabled = True

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if len(title) < 3:
            raise forms.ValidationError(
                "Название выпуска должно содержать минимум 3 символа."
            )
        return title

    def clean_release_date(self):
        release_date = self.cleaned_data["release_date"]
        unchanged = (
            self.instance.pk
            and self.instance.release_date == release_date
        )
        if release_date < timezone.localdate() and not unchanged:
            raise forms.ValidationError(
                "Нельзя запланировать выпуск на прошедшую дату."
            )
        return release_date

    def clean(self):
        cleaned_data = super().clean()
        release_date = cleaned_data.get("release_date")
        status = cleaned_data.get("status")
        if (
            release_date
            and status == Episode.Status.PUBLISHED
            and release_date > timezone.localdate()
        ):
            raise forms.ValidationError(
                "Опубликованный выпуск не может иметь будущую дату."
            )
        return cleaned_data
