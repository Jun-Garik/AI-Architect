-- Промежуточная аттестация 1. База mobile_app, PostgreSQL.
-- Бизнес-задача: повысить долю открытий отправленных уведомлений.
-- Одна строка представления соответствует одной отправке.
-- Исторические признаки считаются строго до момента отправки.

CREATE INDEX IF NOT EXISTS ix_notifications_user_sent
    ON public.notifications (user_id, sent_at);
CREATE INDEX IF NOT EXISTS ix_sessions_user_started
    ON public.sessions (user_id, started_at);

CREATE OR REPLACE VIEW public.notification_open_features AS
SELECT
    n.notification_id,
    n.user_id,
    n.sent_at AT TIME ZONE 'Europe/Moscow' AS sent_at_msk,
    t.notification_type_name AS notification_type,
    EXTRACT(HOUR FROM n.sent_at AT TIME ZONE 'Europe/Moscow')::INTEGER AS send_hour_msk,
    FLOOR(EXTRACT(EPOCH FROM (n.sent_at - u.registration_date)) / 86400)::INTEGER AS tenure_days,

    -- Сессии за предыдущие 30 суток.
    (
        SELECT COUNT(*)
        FROM public.sessions AS s
        WHERE s.user_id = n.user_id
            AND s.started_at >= n.sent_at - INTERVAL '720 hours'
            AND s.started_at < n.sent_at
    ) AS sessions_30d,

    -- Уведомления за предыдущие 7 суток.
    (
        SELECT COUNT(*)
        FROM public.notifications AS p
        WHERE p.user_id = n.user_id
            AND p.sent_at >= n.sent_at - INTERVAL '168 hours'
            AND p.sent_at < n.sent_at
    ) AS sent_7d,

    -- Ответ текущего уведомления используется только как цель.
    CASE WHEN n.opened_at IS NOT NULL THEN 1 ELSE 0 END AS opened
FROM public.notifications AS n
LEFT JOIN public.users AS u
    ON u.user_id = n.user_id
LEFT JOIN public.notification_types AS t
    ON t.notification_type_id = n.notification_type_id;

-- LEFT JOIN сохраняет отправки для проверки качества.
-- Проверки времени и связей выполняются в checks.sql до анализа.
