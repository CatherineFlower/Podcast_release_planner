# Podcast Planner — ПР10

ПР10 продолжает ПР9. Данные приложения остаются на Django ORM; добавлены и проверены административная панель Django, повторно используемые QuerySet, slug-маршруты, контекстный процессор и Django Debug Toolbar.

## Основное

- `/admin/` — Django Admin;
- `User`, `Topic`, `Podcast`, `Episode` зарегистрированы через `ModelAdmin`;
- настроены `list_display`, `list_display_links`, `search_fields`, `list_filter`, `ordering`, `list_per_page`;
- для `Podcast` настроен inline выпусков;
- для `Episode` настроены поиск по связанным моделям, фильтры, `autocomplete_fields`, `list_select_related` и admin actions;
- `EpisodeQuerySet`: `published()`, `in_progress()`, `ready()`, `for_date()`, `by_author()`, `search()`;
- `Podcast.slug` + `get_absolute_url()`;
- `Podcast.title_length` — `GeneratedField`, вычисляемый базой из `title`;
- сохранены фильтрация, сортировка и пагинация ПР9;
- Django Debug Toolbar подключён по `/__debug__/` при `DEBUG=True`;
- общий контекст содержит название сайта и общие счётчики;
- добавлены автоматизированные тесты ПР10.

## Первый запуск после ПР9

```bash
pip install -r requirements.txt
python manage.py makemigrations --check
python manage.py migrate
python manage.py create_demo_superuser
python manage.py check
pytest -v
flake8 . --extend-exclude=venv,.venv
python manage.py runserver
```

Если целевая `db.sqlite3` создаётся с нуля, после миграций перенесите данные ПР7:

```bash
python db/import_sqlite_to_orm.py
```

## Доступ

Пользовательский интерфейс:

```text
admin / admin123
```

Django Admin `/admin/`:

```text
admin / admin123
```

Это разные учётные записи в разных моделях: пользователь Podcast Planner и Django superuser.

## Проверка Debug Toolbar

Откройте `/episodes/` или `/episodes/1/`. При `DEBUG=True` справа отображается панель Django Debug Toolbar. Во вкладке SQL можно увидеть ORM-запросы, включая запросы со связями.

## Git

```bash
git add .
git commit -m "PR10: configure Django Admin and inspect ORM queries"
git push origin master
```

## GeneratedField

В `Podcast` добавлено вычисляемое поле:

```python
title_length = models.GeneratedField(
    expression=Length("title"),
    output_field=models.IntegerField(),
    db_persist=True,
)
```

Значение хранится и пересчитывается базой данных. После изменения `title`,
`save()` и `refresh_from_db()` поле `title_length` получает новую длину.

## ПР11 — Forms в Django

ПР11 продолжает ПР10 и сохраняет ORM/Admin-функциональность. Добавлено:

- `EpisodeFilterForm(forms.Form)` для GET-фильтрации выпусков;
- `EpisodeForm(forms.ModelForm)` для создания и редактирования;
- серверная валидация даты, названия и взаимосвязанных значений;
- проверка конфликтующего слота: один неотменённый выпуск подкаста на дату;
- редактирование через `instance=episode` и `exclude(pk=episode.pk)`;
- отмена выпуска методом `cancel()` с сохранением записи в БД;
- POST + CSRF для операций изменения данных;
- `Podcast.cover = ImageField(...)`, `MEDIA_ROOT`, `MEDIA_URL`;
- загрузка обложки подкаста через `PodcastForm` и `request.FILES`;
- тесты ключевых пользовательских сценариев.

После обновления зависимостей и миграций:

```bash
pip install -r requirements.txt
python manage.py makemigrations --check
python manage.py migrate
python manage.py check
pytest -v
flake8 .
python manage.py runserver
```

Пользовательские медиафайлы сохраняются локально в `media/` и не включаются
в Git.

## ПР13 — Class-Based Views

Поверх форм ПР11 представления ключевых пользовательских сценариев переведены
на CBV без удаления прежней функциональности:

- главная страница — `HomePageView` на базе `TemplateView`;
- список выпусков — `EpisodeListView` на базе `ListView`;
- карточка выпуска — `EpisodeDetailView` на базе `DetailView`;
- создание — `EpisodeCreateView` на базе `CreateView`;
- редактирование — `EpisodeUpdateView` на базе `UpdateView`;
- фильтрация и сортировка реализованы в `get_queryset()`;
- динамический контекст — в `get_context_data()`;
- проверка слота и назначение автора — в `form_valid()`;
- пагинация задаётся через `DataMixin.paginate_by = 5`;
- GET-параметры сохраняются при пагинации тегом `{% querystring %}`;
- `DataMixin` унифицирует заголовки, дополнительный контекст и пагинацию;
- отмена выпуска остаётся POST-операцией с CSRF и меняет статус, не удаляя
  запись.

Проверка после установки зависимостей:

```bash
python manage.py migrate
python manage.py check
python manage.py makemigrations --check
pytest -v
flake8 .
python manage.py runserver
```

## ПР14 — пользовательская подсистема Django

ПР14 заменяет ручную авторизацию на `authors_web.User(AbstractUser)`,
`AUTH_USER_MODEL`, стандартные сессии Django, регистрационные и парольные
представления. Старые связи и прикладные роли сохранены. `ProfileForm`
редактирует имя и email, но не логин и не роль. Письма сброса пароля локально
сохраняются в `sent_emails/`. Обычные авторы видят собственные выпуски,
подкасты и статистику; сервер проверяет объектные права, менеджеры получают
явные разрешения `view_episode`, `change_episode`, `cancel_episode`.
Администратор сохраняет расширенные возможности прежних работ. В форме
выпуска автор определяется сервером, а при редактировании чужих записей
менеджером сохраняется исходный владелец. Проверка конфликтов перенесена в
`EpisodeForm.clean()` для единой валидации. Опубликованный выпуск считается
завершённым и не блокирует новый слот, как и отменённый. Отмена опубликованного
или уже отменённого выпуска не меняет статус.

**При переходе с ПР13 используйте инструкцию `CHECK_AFTER_ADDING_PR14.md`:**
она предусматривает резервное копирование, пересоздание служебной схемы
SQLite и восстановление прикладных данных. Не выполняйте миграцию старой базы
напрямую. Для чистого запуска: `python manage.py migrate`, затем
`python db/import_sqlite_to_orm.py`. Команда `setup_episode_managers` создаёт
группу, `--username` назначает её существующему пользователю. Нового автора
можно зарегистрировать, а подкаст ему назначает администратор. Для рабочей
среды задайте `DJANGO_SECRET_KEY` через окружение и настройте SMTP/HTTPS.

## ПР15 — автоматизированное тестирование

Настроены pytest и pytest-django (`pytest.ini`), общие фикстуры в корневом `conftest.py`, тематические тесты в `authors_web/tests/`, `episodes_web/tests/`, `podcasts_web/tests/`. Сохранены тесты предыдущих работ в `tests/`. Проверяются маршруты, контекст, модели и QuerySet, валидация, сохранение объектов, регистрация, хеширование, восстановление пароля, CSRF, права на собственные и чужие выпуски. Запуск: `python -m pytest -v`. Выборочный запуск: `python -m pytest -m access -v`, `python -m pytest -k cancel -v`. База тестов изолирована от рабочей БД. См. `CHECK_AFTER_ADDING_PR15.md` и `DEMO_PR15_TABLE.md`.
