# ПР15 — установка поверх проверенной ПР14

1. Сначала полностью выполнить ПР14 и зафиксировать отдельный коммит. Не сбрасывать её БД и не повторять восстановление из ПР13. Остановить runserver. Скопировать файлы архива поверх проекта, сохранив `.git/`, `.venv/`, `db.sqlite3`, резервные копии, `media/` и `data/`.
2. В терминале PyCharm с активным `.venv`:

```bash
python -m pip install -r requirements.txt
python manage.py check
python manage.py makemigrations --check --dry-run
python -m pytest --collect-only -q
python -m pytest -v
python -m flake8 .
```

ПР15 не меняет структуру базы: добавлены конфигурация и тесты. pytest-django автоматически создаёт отдельную тестовую БД. Не следует удалять рабочую БД при ошибках тестов.

3. Выборочный запуск и демонстрация отладки:

```bash
python -m pytest episodes_web/tests -v
python -m pytest authors_web/tests -v
python -m pytest podcasts_web/tests -v
python -m pytest -m access -v
python -m pytest -k cancel -v
python -m pytest episodes_web/tests/test_views.py::test_detail_context_and_missing -x -v
```

Для демонстрации FAILED временно поменять в последнем тесте ожидаемый код 200 на 201, запустить, вернуть 200, затем `python -m pytest --lf -v` и `python -m pytest -v`. Ожидается успешное прохождение после возврата исходного кода. Не сохранять ошибочное утверждение в Git.

4. Скриншоты — по DEMO_PR15_TABLE.md. Перед фиксацией убедиться, что весь набор тестов проходит и не создаются неожиданные миграции.

```bash
git status
git add .
git commit -m "PR15: add automated Django tests and fixtures"
git push origin master
git log -1 --oneline
```

Проверка при подготовке архива: полный запуск Django-тестов не подтверждён из-за отсутствия Django и недоступности установки зависимостей в среде подготовки; требуется локальная проверка. Результаты Яндекс Практикума, скриншоты и Git нужно подтвердить отдельно.
