# ПР13 — что выполнить в PyCharm после замены файлов

ПР13 накладывается **после ПР11**.

```bash
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py check
python manage.py makemigrations --check
pytest -v
flake8 .
python manage.py runserver
```

Проверить в браузере:

1. Главная открывается через `HomePageView` (`TemplateView`).
2. `/episodes/` работает через `EpisodeListView`.
3. При 6+ записях появляется пагинация по 5 записей.
4. Фильтры/сортировка сохраняются при переходе по страницам.
5. Карточка выпуска работает через `EpisodeDetailView`.
6. Создание работает через `EpisodeCreateView`.
7. Редактирование работает через `EpisodeUpdateView`.
8. Прошедшая дата и конфликт слота отображают ошибки формы.
9. Отмена остаётся POST-операцией; GET на cancel возвращает 405.
10. Заголовки главной, списка, карточки и форм формируются через `DataMixin`.
11. ПР11-функции (формы, CSRF, обложка подкаста) продолжают работать.

После успешной проверки:

```bash
git status
git add .
git status
git commit -m "PR13: migrate views to CBV and add DataMixin"
git push origin master
```

Проверь, что `db.sqlite3`, `.venv/`, `media/`, кэши и `.idea/` не попали в коммит.
