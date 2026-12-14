"""Корневая маршрутизация проекта."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path

from homepage import views as homepage_views

urlpatterns = [
    path("__debug__/", include("debug_toolbar.urls")),
    path("admin/", admin.site.urls),
    path("", include("homepage.urls")),
    path("podcasts/", include("podcasts_web.urls")),
    path("episodes/", include("episodes_web.urls")),
    path("topics/", include("topics_web.urls")),
    path("authors/", include("authors_web.urls")),
]

if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )

urlpatterns += [
    re_path(
        r"^(?P<path>.*)$",
        homepage_views.NotFoundView.as_view(),
        name="catch_all_404",
    ),
]

handler404 = "homepage.views.page_not_found"
