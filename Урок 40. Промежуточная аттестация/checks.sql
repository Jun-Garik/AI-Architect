-- 9. Проверяем исходные записи и результат выгрузки.
SELECT
    COUNT(*) AS sent,
    COUNT(*) - COUNT(DISTINCT n.notification_id) AS duplicate_ids,
    COUNT(*) FILTER (WHERE n.sent_at IS NULL) AS missing_sent_at,
    COUNT(*) FILTER (WHERE u.user_id IS NULL OR t.notification_type_id IS NULL) AS missing_reference,
    COUNT(*) FILTER (WHERE n.sent_at < u.registration_date) AS sent_before_registration,
    COUNT(*) FILTER (WHERE n.opened_at < n.sent_at) AS opened_before_send,
    COUNT(*) FILTER (WHERE n.opened_at IS NULL) AS missing_opened_at,
    MIN(n.opened_at - n.sent_at) AS min_time_to_open,
    MAX(n.opened_at - n.sent_at) AS max_time_to_open
FROM public.notifications AS n
LEFT JOIN public.users AS u ON u.user_id = n.user_id
LEFT JOIN public.notification_types AS t ON t.notification_type_id = n.notification_type_id;

SELECT
    COUNT(*) AS rows,
    COUNT(DISTINCT user_id) AS users,
    SUM(opened) AS opened,
    ROUND(100 * AVG(opened), 2) AS open_rate_pct,
    COUNT(*) FILTER (
        WHERE notification_id IS NULL OR user_id IS NULL OR sent_at_msk IS NULL
           OR notification_type IS NULL OR send_hour_msk IS NULL OR tenure_days IS NULL
           OR sessions_30d IS NULL OR sent_7d IS NULL OR opened IS NULL
    ) AS rows_with_null,
    COUNT(*) FILTER (
        WHERE send_hour_msk NOT BETWEEN 0 AND 23 OR opened NOT IN (0, 1)
           OR LEAST(tenure_days, sessions_30d, sent_7d) < 0
    ) AS invalid_values
FROM public.notification_open_features;
