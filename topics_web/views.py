"""Темы выпусков через классовое представление Django."""

from django.shortcuts import redirect
from django.views.generic import TemplateView

from homepage.auth import AdminRequiredMixin

from .models import Topic


class TopicListView(AdminRequiredMixin, TemplateView):
    template_name = "topics_web/topic_list.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["topics"] = Topic.objects.all()
        context.setdefault("error", None)
        return context

    def post(self, request, *args, **kwargs):
        name = request.POST.get("name", "").strip()
        if not name:
            error = "Название темы не должно быть пустым."
        elif Topic.objects.filter(name__iexact=name).exists():
            error = "Такая тема уже существует."
        else:
            Topic.objects.create(name=name)
            return redirect("topics_web:topics")
        return self.render_to_response(self.get_context_data(error=error))
