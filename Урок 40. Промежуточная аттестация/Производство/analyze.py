"""Расчёт по готовой выгрузке или повторная выгрузка из manufacturing.tar."""
import argparse
import csv
from datetime import datetime
from pathlib import Path
import re
import sqlite3
import tarfile

import pandas as pd


FOLDER = Path(__file__).resolve().parent
FEATURES = ["planned_minutes", "planned_quantity", "operation_code"]
TARGET = "overrun_minutes"


def minutes(finished, started):
    if finished is None or started is None:
        return None
    return (datetime.fromisoformat(finished) - datetime.fromisoformat(started)).total_seconds() / 60


def source_rows(archive, member):
    with archive.extractfile(member) as data:
        for line in data:
            record = line.decode("utf-8").rstrip("\r\n")
            if record == r"\.":
                break
            yield [None if field == r"\N" else field for field in record.split("\t")]


def export_view(archive_path):
    with tarfile.open(archive_path) as archive, sqlite3.connect(":memory:") as db:
        schema = archive.extractfile("restore.sql").read().decode("utf-8")
        for table in ("production_operations", "operation_types"):
            pattern = rf"COPY public\.{table} \(([^\n]+)\) FROM '\$\$PATH\$\$/([0-9]+\.dat)';"
            columns, member = re.search(pattern, schema).groups()
            fields = columns.split(", ")
            numeric = {"production_operation_id", "production_order_id", "operation_type_id"}
            definitions = ", ".join(
                f"{field} {'INTEGER' if field in numeric else 'REAL' if field == 'planned_quantity' else 'TEXT'}"
                for field in fields
            )
            db.execute(f"CREATE TABLE {table} ({definitions})")
            placeholders = ", ".join("?" for _ in fields)
            db.executemany(f"INSERT INTO {table} VALUES ({placeholders})", source_rows(archive, member))
        print("Source rows:", db.execute("SELECT COUNT(*) FROM production_operations").fetchone()[0])
        print("Status counts:", db.execute("SELECT status, COUNT(*) FROM production_operations GROUP BY status").fetchall())
        db.create_function("duration_minutes", 2, minutes, deterministic=True)
        sql = (FOLDER / "view.sql").read_text(encoding="utf-8")
        db.executescript(sql[sql.index("CREATE VIEW production_overrun"):])
        return pd.read_sql_query("SELECT * FROM production_overrun ORDER BY operation_id", db)


def clean(raw):
    missing = raw.isna().any(axis=1)
    complete = raw.loc[~missing]
    impossible = complete[["planned_minutes", "actual_minutes", "planned_quantity"]].le(0).any(axis=1)
    valid = complete.loc[~impossible].copy()
    duplicates = valid.duplicated()
    cleaned = valid.loc[~duplicates].copy()
    if not cleaned["operation_id"].is_unique:
        raise ValueError("Conflicting operation_id values")
    print("Nulls by column:", raw.isna().sum().to_dict())
    print("Rows removed for nulls, invalid values, duplicates:", missing.sum(), impossible.sum(), duplicates.sum())
    q1, q3 = cleaned[TARGET].quantile([.25, .75])
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    flagged = ~cleaned[TARGET].between(lo, hi)
    print("Target IQR bounds and flagged count:", lo, hi, flagged.sum())
    print("Mean target with and without flagged rows:", cleaned[TARGET].mean(), cleaned.loc[~flagged, TARGET].mean())
    return cleaned


def summarize(data):
    print(data[["planned_minutes", "planned_quantity", "actual_minutes", TARGET]].describe().round(3))
    print("Positive/zero/negative target:",
          data[TARGET].gt(0).sum(), data[TARGET].eq(0).sum(), data[TARGET].lt(0).sum())
    print("Order count:", data.order_id.nunique())
    print("Plan period:", data.planned_start_at.min(), data.planned_start_at.max())
    print(data[["planned_minutes", "planned_quantity", TARGET]].corr(method="spearman").round(3))
    for column in FEATURES[:2]:
        groups = pd.qcut(data[column], 4)
        print(data.groupby(groups, observed=True)[TARGET].agg(["size", "mean", "median"]).round(2))
    print(data.groupby("operation_code")[TARGET].agg(["size", "mean", "median"]).round(2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", nargs="?", type=Path)
    args = parser.parse_args()
    table = FOLDER / "production_overrun_view.csv"
    if args.archive:
        raw = export_view(args.archive)
        raw.to_csv(table, index=False, encoding="utf-8-sig", quoting=csv.QUOTE_MINIMAL)
    else:
        raw = pd.read_csv(table)
    data = clean(raw)
    data[["operation_id", "order_id", "planned_start_at", *FEATURES, TARGET]].to_csv(
        FOLDER / "production_overrun_clean.csv", index=False, encoding="utf-8-sig"
    )
    summarize(data)
