-- PostgreSQL 16. Run after pg_restore into the manufacturing database.
CREATE OR REPLACE FUNCTION public.duration_minutes(
    finished_at timestamptz, started_at timestamptz
) RETURNS double precision
LANGUAGE SQL IMMUTABLE STRICT
AS $$
    SELECT EXTRACT(EPOCH FROM (finished_at - started_at)) / 60.0
$$;

-- Portable SELECT. The local Python runner also executes this VIEW in SQLite.
CREATE VIEW production_overrun AS
WITH durations AS (
    SELECT
        op.production_operation_id AS operation_id,
        op.production_order_id AS order_id,
        op.planned_start_at,
        ot.operation_code,
        op.planned_quantity,
        duration_minutes(op.planned_end_at, op.planned_start_at) AS planned_minutes,
        duration_minutes(op.actual_end_at, op.actual_start_at) AS actual_minutes
    FROM production_operations AS op
    LEFT JOIN operation_types AS ot
        ON ot.operation_type_id = op.operation_type_id
    WHERE op.status = 'COMPLETED'
)
SELECT
    operation_id,
    order_id,
    planned_start_at,
    operation_code,
    planned_quantity,
    planned_minutes,
    actual_minutes,
    actual_minutes - planned_minutes AS overrun_minutes
FROM durations;
