"""Форма подкаста с загрузкой пользовательской обложки."""

from django import forms

from authors_web.models import User

from .models import Podcast


class PodcastForm(forms.ModelForm):
    class Meta:
        model = Podcast
        fields = ["title", "description", "author", "cover"]
        labels = {
            "title": "Название",
            "description": "Описание",
            "author": "Автор",
            "cover": "Обложка",
        }
        widgets = {
            "title": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Название"}
            ),
            "description": forms.Textarea(
                attrs={"class": "form-control", "rows": 5}
            ),
            "author": forms.Select(attrs={"class": "form-select"}),
            "cover": forms.ClearableFileInput(
                attrs={"class": "form-control", "accept": "image/*"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["author"].queryset = User.objects.filter(
            role=User.Role.AUTHOR
        ).order_by("name")
