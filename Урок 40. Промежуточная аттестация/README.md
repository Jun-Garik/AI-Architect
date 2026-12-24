# Промежуточная аттестация 1
## Повышение эффективности уведомлений

Начните с [блокнота с выполненными ячейками](Аттестация1_Анализ.ipynb). Он содержит ответы на все пункты задания, SQL, расчёты, графики, очистку и гипотезы. Результаты сохранены внутри файла.

В CSV заменил идентификаторы пользователей и отправок порядковыми номерами. Порядок отправок и группы пользователей сохранил. Для повторения расчётов достаточно выгрузок из папки data.

## Файлы

- Аттестация1_VIEW.sql - создание представления PostgreSQL.
- checks.sql - проверки исходных данных и результата.
- data/notification_features.csv - выгрузка из VIEW.
- data/notification_features_clean.csv - результат проверки и очистки в блокноте.
- data/source_checks.json - результаты проверок PostgreSQL и версия движка.
- export_postgresql.py - повторная выгрузка через Psycopg.

## Повторение анализа

Откройте терминал в этой папке.

    python -m pip install -r requirements.txt
    python -m notebook

Откройте блокнот и выполните Restart Kernel and Run All Cells. CSV должен остаться в папке data. Для анализа готовой выгрузки соединение с базой не требуется.

## Повторение работы с PostgreSQL

Нужен исходный mobile_app.tar из материалов курса. Восстановите его в отдельную пустую базу, затем создайте VIEW и выгрузите CSV.

    createdb -U postgres mobile_app
    pg_restore -U postgres --exit-on-error --no-owner --no-privileges -d mobile_app "путь/к/mobile_app.tar"
    psql -U postgres -v ON_ERROR_STOP=1 -d mobile_app -f Аттестация1_VIEW.sql
    psql -U postgres -v ON_ERROR_STOP=1 -d mobile_app -f checks.sql

Скрипт export_postgresql.py выполняет создание VIEW, проверки и COPY TO STDOUT. Использует стандартные параметры подключения PostgreSQL из окружения. Пример для PowerShell:

    $env:PGHOST = "localhost"
    $env:PGPORT = "5432"
    $env:PGDATABASE = "mobile_app"
    $env:PGUSER = "postgres"
    python export_postgresql.py

Пароль вводится в терминале. Скрипт сохраняет исходные ID в local/notification_features.csv в корне репозитория. Папка local исключена из Git. В блокноте использую таблицу из data с условными номерами.

Сверка исходных выгрузок до замены ID описана в [verification.txt](data/verification.txt).

## Использованные примеры

Структура исследования адаптирована по [работе одногруппника по banking](https://github.com/Zer0Kod/AI-Architect/tree/main/Урок%2040.%20Промежуточная%20аттестация). Для уведомлений заново определены признаки и цель, выполнены SQL и анализ. Основная связь дополнительно проверена бутстрэпом по пользователям, поскольку одному пользователю соответствует несколько отправок.

Приёмы Pandas и Matplotlib сверены с локальными лекциями и [материалами преподавателя](https://github.com/tea4erman/Innopolis-2026/tree/main/Python).
