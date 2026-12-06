# ПР11 — что выполнить в PyCharm после замены файлов

В терминале из корня проекта:

```bash
source .venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations --check
python manage.py migrate
python manage.py showmigrations
python manage.py check
pytest -v
flake8 .
python manage.py runserver
```

Если `makemigrations --check` сообщает о новых изменениях модели, сначала:

```bash
python manage.py makemigrations
python manage.py migrate
```

Проверить в браузере:

1. `/episodes/` — GET-форма фильтрации, сортировка и пагинация.
2. `/episodes/create/` — создание выпуска.
3. Редактирование существующего выпуска.
4. Прошедшая дата отклоняется.
5. Второй неотменённый выпуск того же подкаста на ту же дату отклоняется.
6. Отмена выполняется POST и меняет статус на `cancelled`.
7. После отмены этот слот можно использовать повторно.
8. `/podcasts/` → карточка → редактирование — загрузка обложки.
9. `/admin/` — обложку подкаста можно загрузить/заменить через Django Admin.
10. Несуществующий ID выпуска возвращает 404.

Перед Git:

```bash
git status
git add .
git status
git commit -m "PR11: add Django forms and validation"
git push origin master
```

Проверь, что `db.sqlite3`, `.venv/`, `media/`, кэши и `.idea/` не попали в коммит.
