# ПР14 — защита по таблице оценивания (16 пунктов)

Проект №360 «Система планирования выпуска подкастов». Roomly: User → User, Room → Podcast, Booking → Episode. Перед демонстрацией выполни CHECK_AFTER_ADDING_PR14.md. Все результаты ниже — ожидаемые; их нужно проверить на локальном сервере. Используй тестовые записи, не меняй реальные данные. Для проверки двух обычных авторов подойдут anna и ivan; менеджер — alex после отдельного назначения группы. Для новых пользователей укажи уникальный email и надежный пароль.

| № | Что открыть и найти через Cmd+F | Что показать в браузере / терминале | Что объяснить |
|---|---|---|---|
| 1 | `authors_web/models.py` → `class User(AbstractUser)`; `podcast_planner/settings.py` → `AUTH_USER_MODEL`; `episodes_web/models.py` → `settings.AUTH_USER_MODEL`; `authors_web/migrations/0002_django_auth.py` → `RenameField`, `RunPython` | `python manage.py showmigrations`; в Database PyCharm таблица `authors_web_user`, поле `username`, `password`, `role`, связи `author_id` в выпусках и подкастах | AbstractUser сохраняет стандартную аутентификацию и добавляет name/role. AUTH_USER_MODEL задаёт единую модель. Миграция переносит поля, старый пароль не восстанавливается в открытом виде. |
| 2 | `authors_web/admin.py` → `class CustomUserAdmin(UserAdmin)`, `EpisodeInline`, `fieldsets`, `add_fieldsets`, `inlines` | `/admin/` → Пользователи → открыть автора, изменить имя, увидеть связанные выпуски; показать Groups и Permissions; создать учебную группу или показать «Менеджеры выпусков» | UserAdmin — готовый интерфейс управления учётными записями; staff допускается к админке при наличии прав, superuser обладает всеми разрешениями; группа объединяет разрешения. |
| 3 | `authors_web/forms.py` → `class CustomUserCreationForm`, `class Meta`, `def clean_email` | `/authors/register/`: ввести занятый логин, затем разные пароли, затем повторяющийся email — форма должна показать ошибки | UserCreationForm проверяет логин, пароль и его подтверждение, сохраняет хеш; Meta задаёт модель и доступные поля; clean_email — своя проверка. |
| 4 | `authors_web/views.py` → `class RegisterView(CreateView)`; `class RegisterDoneView`; `authors_web/urls.py` → `register-done/` | Зарегистрировать нового автора, увидеть страницу подтверждения, найти пользователя в `/admin/` | GET показывает пустую форму, POST валидирует и сохраняет пользователя, success_url направляет на подтверждение. |
| 5 | `homepage/urls.py` → `auth_views.LoginView`, `auth_views.LogoutView`; `authors_web/forms.py` → `class LoginForm(AuthenticationForm)`; `templates/includes/navigation.html` → `user.is_authenticated`, `csrf_token` | `/login/`: неправильный пароль, правильный пароль, затем кнопка «Выйти». Сравнить меню | Аутентификация устанавливает личность, сессия сохраняет состояние входа. Logout — POST с CSRF, регистрация создаёт учётную запись. |
| 6 | `homepage/urls.py` → `PasswordChangeView`, `PasswordChangeDoneView`, `PasswordResetView`, `PasswordResetDoneView`, `PasswordResetConfirmView`, `PasswordResetCompleteView` | В профиле сменить пароль, выйти, войти с новым; открыть `/password_reset/` | Смена требует старый пароль и вход; восстановление подтверждает право доступа ссылкой из почты. |
| 7 | `podcast_planner/settings.py` → `EMAIL_BACKEND`, `EMAIL_FILE_PATH`, `DEFAULT_FROM_EMAIL`; `templates/registration/password_reset_email.html` → `uidb64=uid token=token` | Указать email в профиле, выйти, запросить восстановление, открыть созданный файл `sent_emails/` | Файловый backend эмулирует отправку без SMTP; письмо содержит ссылку, сформированную Django. |
| 8 | `homepage/urls.py` → `PasswordResetConfirmView`; шаблон письма → `uid`, `token`; в IDE исходники Django `PasswordResetTokenGenerator` | Перейти по ссылке из письма, установить новый пароль, снова открыть прежнюю ссылку; запросить восстановление для неизвестного email | uidb64 — кодированный ID; токен содержит время и проверяемую криптографическую подпись, связанную с состоянием пользователя. Смена пароля делает ссылку недействительной; неизвестный email не раскрывается. |
| 9 | `authors_web/forms.py` → `class ProfileForm`, `fields = ("name", "email")`; `authors_web/views.py` → `class ProfileUpdateView`, `def get_object` | `/authors/profile/` → редактировать имя/email, сохранить, проверить логин и данные другого автора | ModelForm работает с существующей записью, объект берётся из request.user, а не из URL или POST. Логин и роль недоступны для редактирования. |
| 10 | `podcast_planner/settings.py` → `LOGIN_URL`, `LOGIN_REDIRECT_URL`, `LOGOUT_REDIRECT_URL`; `episodes_web/views.py` → `class EpisodeListView(LoginRequiredMixin`, `@login_required` | Выйти, открыть `/episodes/`, увидеть `/login/?next=/episodes/`; войти, вернуться к списку | Примесь защищает CBV, декоратор — FBV; LoginRequiredMixin стоит до класса представления, чтобы проверить доступ первым. |
| 11 | `podcast_planner/settings.py` → `django.contrib.auth.context_processors.auth`; `homepage/context_processors.py` → `current_user_context`; `templates/includes/navigation.html` → `user.is_authenticated`, `is_manager`; `episodes_web/templates/episodes_web/episode_detail.html` → `can_edit_episode`, `can_cancel_episode` | Сравнить меню автора, менеджера, администратора и гостя; в карточке менеджера доступны только разрешённые действия | Контекстные процессоры передают общие переменные всем шаблонам. Скрытие кнопок не является серверной защитой. В списке чужие записи обычного автора вообще не выводятся. |
| 12 | `episodes_web/views.py` → `def _episode_scope`, `class EpisodeDetailView`, `class EpisodeUpdateView`, `def episode_cancel` | Под anna и ivan сравнить списки; сохранить ID выпуска Ивана и под Анной открыть `/episodes/ID/` и `/episodes/ID/edit/` — 404 | Авторизация — проверка прав; фильтрация QuerySet по владельцу не позволяет получить чужой объект по ID. |
| 13 | `episodes_web/views.py` → `class EpisodeCreateView`, `form.instance.author = self.request.user`; `episodes_web/forms.py` → `self.fields["author"].disabled = True` | Автор с назначенным подкастом создаёт выпуск на свободную будущую дату; в админке проверить автора. | Владелец назначается сервером; подменённый POST не может присвоить чужого автора. Доменный администратор сохраняет прежнюю возможность планировать за других авторов. |
| 14 | `episodes_web/forms.py` → `class EpisodeFilterForm`; `episodes_web/views.py` → `get_queryset`, `SORT_FIELDS`, `get_context_data`; `podcast_planner/utils.py` → `paginate_by` | `/episodes/`: отфильтровать по подкасту, статусу, периоду, отсортировать; перейти на вторую страницу, если записей больше пяти; попробовать чужой podcast ID в GET | Первичной является ограниченная выборка, фильтры только сужают её. Фильтр по автору обычному пользователю не нужен; сортировка берётся из allowlist. |
| 15 | `episodes_web/views.py` → `get_object_or_404`, `@require_POST`, `_can_cancel_episode`; `episodes_web/models.py` → `def cancel` | Под обычным автором открыть чужой/несуществующий ID; проверку чужого POST отмены провести тестом ПР15 `test_foreign_detail_update_cancel_are_forbidden`; собственный будущий выпуск редактировать и отменить; GET на cancel → 405 | 302 — требуется вход, 404 — объект отсутствует или скрыт, 403 — запрет/CSRF, 405 — метод недопустим. Отмена изменяет статус, не удаляет запись. |
| 16 | `authors_web/management/commands/setup_episode_managers.py` → `Group.objects.get_or_create`, `group.permissions.set`; `episodes_web/models.py` → `permissions`; `homepage/context_processors.py` → `is_manager` | `python manage.py setup_episode_managers --username alex`; `/admin/` → Groups → «Менеджеры выпусков», три права; выполнить shell ниже | ContentType связывает разрешение с моделью; полное имя состоит из app_label и codename. Группа даёт набор прав, индивидуальные права назначаются точечно. |

## Пункт 16: демонстрация индивидуального разрешения в shell

Открыть `python manage.py shell` и выполнить (для обычного тестового автора без группы менеджеров):

```python
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
User = get_user_model()
u = User.objects.get(username="anna")
p = Permission.objects.get(content_type__app_label="episodes_web", codename="view_episode")
print(u.has_perm("episodes_web.view_episode"))
u.user_permissions.add(p)
u = User.objects.get(pk=u.pk)
print(u.has_perm("episodes_web.view_episode"))
u.user_permissions.remove(p)
u = User.objects.get(pk=u.pk)
print(u.has_perm("episodes_web.view_episode"))
```

Ожидается False, True, False, если права не были получены из группы. Объект заново загружается из БД из-за кеша permissions. Не забудь убрать временные права.

## Скриншоты для отчёта

После локальной проверки: модель и Admin, регистрация и её ошибки, вход/выход, профиль до и после, восстановление и локальное письмо (не публикуй действующий токен), список двух пользователей и 404 чужого объекта, группа и разрешения, `check`, `makemigrations --check --dry-run`, `pytest -v`, `git status`, `git log -1 --oneline`.
