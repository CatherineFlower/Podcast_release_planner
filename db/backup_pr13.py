"""Выполнять при остановленном сервере, до migrate ПР14."""

import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
source = ROOT / "db.sqlite3"
backup = ROOT / "db_pr13_backup.sqlite3"
original = ROOT / "db_pr13_original.sqlite3"

if not source.is_file():
    raise SystemExit(
        "Нет db.sqlite3. Для чистого запуска используйте migrate."
    )
if backup.exists() or original.exists():
    raise SystemExit("Резервная копия уже существует. Ничего не изменено.")
if any(Path(str(source) + suffix).exists() for suffix in ("-wal", "-shm")):
    raise SystemExit("Остановите сервер и закройте подключения к базе SQLite.")
with closing(sqlite3.connect(source)) as src:
    columns = {row[1] for row in src.execute(
        "PRAGMA table_info(authors_web_user)"
    )}
    if not {"login", "password_hash"} <= columns:
        raise SystemExit("Это не исходная БД ПР13. Ничего не изменено.")
    with closing(sqlite3.connect(backup)) as dst:
        src.backup(dst)
        if dst.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise SystemExit("Ошибка проверки резервной копии.")
source.rename(original)
print("Созданы db_pr13_backup.sqlite3 и db_pr13_original.sqlite3.")
print("Теперь можно создать новую БД: python manage.py migrate")
