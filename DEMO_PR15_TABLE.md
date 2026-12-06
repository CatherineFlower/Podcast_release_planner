# ПР15 — защита по таблице оценивания (20 пунктов)

Проект Podcast Planner. Roomly: Booking → Episode, Room → Podcast, users → authors_web. Опубликованный выпуск соответствует завершённому, отменённый — cancelled. Запускай команды из корня проекта в активном `.venv`. Все указанные результаты ожидаемые, пока не выполнен полный локальный pytest. Общие фикстуры создают временную тестовую БД, не используют рабочую SQLite.

| № | Файл и строка для поиска Cmd+F | Команда запуска после `python -m pytest` | Что показать и объяснить |
|---|---|---|---|
| 1 | `pytest.ini` → `DJANGO_SETTINGS_MODULE`, `testpaths`, `addopts`; `episodes_web/tests/test_views.py` → `test_list_shows_only_own_episodes` | `episodes_web/tests/test_views.py::test_list_shows_only_own_episodes -v` | Обнаружение теста, клиент авторизован через фикстуру, 200 и записи в контексте. |
| 2 | `episodes_web/tests/test_episode_statistics.py` → `test_personal_statistics` | `episodes_web/tests/test_episode_statistics.py -v`, затем `episodes_web/tests -v` | Отдельный модуль статистики и запуск всех тестов приложения; 200, три собственных выпуска, один опубликован. |
| 3 | `conftest.py` → `def other_author`, `def other_episode`; `episodes_web/tests/test_views.py` → `test_second_user_list` | `episodes_web/tests/test_views.py::test_second_user_list -v` | Фикстуры зависят друг от друга, передаются через параметры функции. Второй пользователь видит только собственную запись. |
| 4 | `podcasts_web/tests/test_models.py` → `test_podcast_and_episode_relations` | `podcasts_web/tests/test_models.py -v` | Сохранение модели, FK к автору, подкасту, теме; `str()`, обратная связь episodes, GeneratedField. |
| 5 | `episodes_web/tests/test_managers.py` → `test_manager_methods`; `episodes_web/models.py` → `class EpisodeQuerySet` | `episodes_web/tests/test_managers.py::test_manager_methods -v` | Проверяем `active()`, `cancelled()`, `completed()`, `published()`, `for_date()` на точных объектах. |
| 6 | `episodes_web/tests/test_urls.py` → `test_episode_urls`; `episodes_web/urls.py` → `urlpatterns` | `episodes_web/tests/test_urls.py -v` | `reverse()` преобразует имя в адрес, `resolve()` — адрес в представление; несколько маршрутов проверяются параметризацией. |
| 7 | `episodes_web/tests/test_views.py` → `test_list_shows_only_own_episodes` | `episodes_web/tests/test_views.py::test_list_shows_only_own_episodes -v` | Два своих объекта и один чужой; проверка ID, размера выборки и 200. |
| 8 | `episodes_web/tests/test_views.py` → `test_detail_context_and_missing` | `episodes_web/tests/test_views.py::test_detail_context_and_missing -v` | Собственный объект в response.context, название подкаста в HTML; отсутствующий ID даёт 404. |
| 9 | `episodes_web/tests/test_forms.py` → `test_past_date_rejected`, `test_conflicting_episode_rejected` | `episodes_web/tests/test_forms.py -k 'past_date or conflicting' -v` | `is_valid()` возвращает False, ошибки поля даты и общая ошибка конфликта слота. |
| 10 | `episodes_web/tests/test_forms.py` → `test_inactive_slot_can_be_reused`, `test_update_excludes_itself` | `episodes_web/tests/test_forms.py -k 'inactive_slot or excludes_itself' -v` | Отменённый/опубликованный выпуск не блокирует новый, а `instance` исключает текущий объект. |
| 11 | `authors_web/tests/test_models.py` → `test_password_hash_and_user_model`; `authors_web/tests/test_forms.py` → `test_registration_valid`, `test_registration_invalid` | `authors_web/tests/test_models.py authors_web/tests/test_forms.py -v` | Проверка хеша, `check_password`, корректной регистрации, занятого логина/email и несовпадающих паролей. |
| 12 | `authors_web/tests/test_views.py` → `test_login_and_logout`, `test_profile_updates_only_self` | `authors_web/tests/test_views.py -k 'login_and_logout or profile_updates' -v` | Вход проверяется с реальным паролем, сессия появляется и исчезает; профиль обновляется, логин и роль неизменны. |
| 13 | `episodes_web/tests/test_views.py` → `test_anonymous_redirects_to_login` | `episodes_web/tests/test_views.py::test_anonymous_redirects_to_login -v` | Гость получает 302 с next для списка, создания, просмотра и редактирования. |
| 14 | `episodes_web/tests/test_views.py` → `test_foreign_detail_update_cancel_are_forbidden` | `episodes_web/tests/test_views.py::test_foreign_detail_update_cancel_are_forbidden -v` | Собственная карточка → 200; чужая → 404. Это объектная авторизация. |
| 15 | Тот же тест → `original_title`, `original_status`, `refresh_from_db()` | `episodes_web/tests/test_views.py::test_foreign_detail_update_cancel_are_forbidden -v` | Чужие редактирование и отмена запрещены; реальные данные и статус не меняются. |
| 16 | `episodes_web/tests/test_views.py` → `test_detail_context_and_missing` | `episodes_web/tests/test_views.py::test_detail_context_and_missing -x -v`; затем `--lf -v`; затем `-v` | Временно заменить первое ожидаемое 200 на 201. Показать FAILED и `assert 200 == 201`, вернуть 200 и запустить `--lf`, затем полный набор. Не коммитить ошибку. |
| 17 | `episodes_web/tests/test_managers.py` → `@pytest.mark.parametrize`, `test_queryset_by_status` | `episodes_web/tests/test_managers.py::test_queryset_by_status -v` | Один тест, три независимых набора active/cancelled/completed с читаемыми ID. |
| 18 | `episodes_web/tests/test_views.py` → `test_cancel_post_only`, `test_cancel_requires_csrf` | `episodes_web/tests/test_views.py -k 'cancel_post_only or cancel_requires_csrf' -v` | GET → 405 без изменения статуса; POST → отмена; POST без CSRF → 403. |
| 19 | `episodes_web/tests/test_views.py` → `test_cancel_inactive_does_not_change_status` | `episodes_web/tests/test_views.py::test_cancel_inactive_does_not_change_status -v` | Уже отменённый и опубликованный выпуск не изменяют статус при повторном POST. |
| 20 | `episodes_web/tests/test_views.py` → `test_update_preserves_pk_and_owner` | `episodes_web/tests/test_views.py::test_update_preserves_pk_and_owner -v` | После POST `refresh_from_db()` возвращает новую дату/название, прежнего автора; число строк не увеличивается. |

## Дополнительные сценарии

`authors_web/tests/test_views.py` — `test_password_reset_mail_and_token` (mailoutbox, токен, смена пароля), `test_unknown_email_does_not_send_message`, `test_password_change_keeps_session`, `test_manager_permissions` (группы и индивидуальные права). `authors_web/tests/test_models.py` — `test_legacy_password_upgrades_to_django_hash`. `episodes_web/tests/test_forms.py` — подмена автора, чужой подкаст. `episodes_web/tests/test_views.py` — `test_create_owner_server_side`, `test_filter_cannot_leak_foreign_episodes`.

## Основные понятия для ответа

- pytest — библиотека запуска и обнаружения тестов; pytest-django подключает Django и изолированную тестовую БД.
- `@pytest.fixture` — подготовка повторно используемых данных; conftest.py доступен тестам автоматически. Scope по умолчанию function, поэтому данные создаются заново.
- AAA: Arrange (подготовка), Act (действие), Assert (сравнение результата). `assert` проверяет условие, `pytest.raises` — ожидаемое исключение.
- `@pytest.mark.django_db` разрешает ORM в тесте; `client.force_login()` создаёт авторизованную сессию; `client.login()` проверяет настоящие учётные данные. `mailoutbox` позволяет проверять письма без отправки.
- `refresh_from_db()` перечитывает актуальную запись. `response.context` проверяет переданные шаблону данные. HTTP 200/302/403/404/405 означают успех/перенаправление/запрет/отсутствие/неразрешённый метод.
- `-v` подробный вывод; `-k` фильтр по имени; `-m` по маркеру; `-x` остановка на первой ошибке; `--lf` повтор упавших; `-s` вывод print; `--pdb` отладчик; `--collect-only` список найденных тестов.
- PASSED — успешный тест, FAILED — не выполнено утверждение, ERROR — ошибка подготовки/выполнения, SKIPPED — пропущен. Тесты должны быть независимыми, воспроизводимыми и проверять позитивные и негативные сценарии.

## Скриншоты для отчёта

Снять после запуска: pytest.ini; дерево tests; conftest.py; примеры тестов моделей/QuerySet/маршрутов/форм/auth/прав; запуск одного модуля; выборочный запуск; временная ошибка и исправление; `manage.py check`; `makemigrations --check --dry-run`; полный `pytest -v`; Git.
