"""Выгрузка витрины и проверок из восстановленной базы PostgreSQL."""
import getpass
import json
from pathlib import Path

import psycopg

root = Path(__file__).resolve().parent
data_dir = root.parent / 'local'
data_dir.mkdir(exist_ok=True)
password = getpass.getpass("Пароль PostgreSQL: ")

with psycopg.connect("", password=password) as connection:
    with connection.cursor() as cursor:
        cursor.execute((root / "Аттестация1_VIEW.sql").read_text(encoding="utf8"))
        cursor.execute("SELECT version()")
        engine = cursor.fetchone()[0]
        checks = []
        # В checks.sql два отдельных проверочных запроса.
        for statement in (root / "checks.sql").read_text(encoding="utf8").split(";"):
            if statement.strip():
                cursor.execute(statement)
                columns = [column.name for column in cursor.description]
                checks.append(dict(zip(columns, cursor.fetchone())))
        query = """
            COPY (
                SELECT *
                FROM public.notification_open_features
                ORDER BY sent_at_msk, notification_id
            ) TO STDOUT WITH (FORMAT CSV, HEADER, ENCODING 'UTF8')
        """
        with (data_dir / "notification_features.csv").open("wb") as output:
            with cursor.copy(query) as copy:
                for block in copy:
                    output.write(block)
(data_dir / "source_checks.json").write_text(
    json.dumps({"engine": engine, "checks": checks}, ensure_ascii=False, indent=2, default=str),
    encoding="utf8",
)
print("CSV и проверки сохранены в", data_dir)
