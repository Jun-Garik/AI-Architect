# Промежуточная аттестация 1 · Manufacturing

Откройте **report.pdf**. В нём постановка задачи, описание витрины, очистка, графики и разбор гипотез.

- **view.sql** - определение представления для PostgreSQL 16.
- **production_overrun_view.csv** - полная выгрузка представления, включая фактическую длительность для проверки расчёта.
- **production_overrun_clean.csv** - таблица для анализа. Признаки - `planned_minutes`, `planned_quantity`, `operation_code`. Цель - `overrun_minutes`. Идентификаторы и время планового старта можно использовать для проверок и разбиения.
- **analyze.py** - очистка и расчёт статистики.

## Воспроизведение с Python

Из этой папки выполните `python analyze.py`. Нужен pandas. Скрипт читает готовую выгрузку и обновляет очищенную таблицу.

Если хотите пересоздать обе таблицы из своей копии базы, укажите путь к архиву.

```powershell
python -m pip install pandas
python analyze.py "C:\путь\к\manufacturing.tar"
```

Скрипт извлекает из архива две нужные таблицы и создаёт в памяти SQLite представление с тем же SQL-запросом. Функция разности временных отметок для SQLite реализована на Python. Выгрузки в комплекте получены этим способом.

## Воспроизведение в PostgreSQL

Команды рассчитаны на установленный PostgreSQL 16 и пустую базу. При необходимости укажите своего пользователя и параметры подключения. Команды с относительными путями запускайте из папки комплекта. Замените путь к архиву на свой.

```powershell
createdb -U postgres manufacturing
pg_restore -U postgres --no-owner --no-privileges --exit-on-error -d manufacturing "C:\путь\к\manufacturing.tar"
psql -X -U postgres -d manufacturing -v ON_ERROR_STOP=1 -f view.sql
psql -X -U postgres -d manufacturing -v ON_ERROR_STOP=1 -c "\copy (SELECT * FROM production_overrun ORDER BY operation_id) TO 'production_overrun_pg.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')"
```

Экспорт PostgreSQL может иначе отобразить часовой пояс поля `planned_start_at` в зависимости от настроек сессии. Расчёт длительности от этого не меняется.
