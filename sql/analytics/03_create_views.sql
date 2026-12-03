-- ==========================================
-- HOSPITALITY DATA & AI PLATFORM
-- Analytical Views
-- ==========================================

BEGIN;


-- ==========================================
-- 1. CALENDAR VIEW
-- ==========================================

CREATE OR REPLACE VIEW analytics.v_calendar AS

SELECT
    day::DATE AS date,

    EXTRACT(YEAR FROM day)::INTEGER AS year,

    EXTRACT(QUARTER FROM day)::INTEGER AS quarter,

    EXTRACT(MONTH FROM day)::INTEGER AS month,

    EXTRACT(DAY FROM day)::INTEGER AS day,

    EXTRACT(ISODOW FROM day)::INTEGER AS day_of_week,

    DATE_TRUNC('month', day)::DATE AS month_start,

    CASE
        WHEN EXTRACT(ISODOW FROM day) IN (6, 7)
        THEN 1
        ELSE 0
    END AS is_weekend

FROM GENERATE_SERIES(
    TIMESTAMP '2020-01-01',
    TIMESTAMP '2025-12-31',
    INTERVAL '1 day'
) AS calendar(day);


-- ==========================================
-- 2. OCCUPIED ROOM NIGHTS VIEW
-- ==========================================

CREATE OR REPLACE VIEW analytics.v_occupied_room_nights AS

SELECT
    br.booking_id,
    br.room_id,
    b.property_id,

    stay.day::DATE AS date,

    b.booking_channel,

    br.number_of_guests,

    br.gross_amount
        / b.number_of_nights AS daily_gross_revenue

FROM core.booking_rooms AS br

INNER JOIN core.bookings AS b
    ON br.booking_id = b.booking_id

CROSS JOIN LATERAL GENERATE_SERIES(
    b.check_in::TIMESTAMP,
    (b.check_out - 1)::TIMESTAMP,
    INTERVAL '1 day'
) AS stay(day);


-- ==========================================
-- 3. DAILY ROOM OCCUPANCY VIEW
-- ==========================================

CREATE OR REPLACE VIEW analytics.v_daily_room_occupancy AS

SELECT
    r.property_id,
    p.property_name,
    p.city,

    r.room_id,
    r.room_name,
    r.max_guests,

    c.date,
    c.year,
    c.month,
    c.month_start,
    c.is_weekend,

    o.booking_id,
    o.booking_channel,

    CASE
        WHEN o.booking_id IS NOT NULL
        THEN 1
        ELSE 0
    END AS is_occupied,

    COALESCE(o.number_of_guests, 0)
        AS number_of_guests,

    COALESCE(o.daily_gross_revenue, 0)
        AS daily_gross_revenue

FROM core.rooms AS r

INNER JOIN core.properties AS p
    ON r.property_id = p.property_id

CROSS JOIN analytics.v_calendar AS c

LEFT JOIN analytics.v_occupied_room_nights AS o
    ON r.room_id = o.room_id
    AND c.date = o.date;


-- ==========================================
-- 4. PROPERTY KPIs VIEW
-- ==========================================

CREATE OR REPLACE VIEW analytics.v_property_kpis AS

SELECT
    property_id,
    property_name,
    city,

    COUNT(*) AS available_room_nights,

    SUM(is_occupied) AS occupied_room_nights,

    COUNT(*) - SUM(is_occupied)
        AS vacant_room_nights,

    ROUND(
        100.0 * SUM(is_occupied)
        / NULLIF(COUNT(*), 0),
        2
    ) AS occupancy_rate_pct,

    ROUND(SUM(daily_gross_revenue), 2)
        AS gross_revenue,

    ROUND(
        SUM(daily_gross_revenue)
        / NULLIF(SUM(is_occupied), 0),
        2
    ) AS adr,

    ROUND(
        SUM(daily_gross_revenue)
        / NULLIF(COUNT(*), 0),
        2
    ) AS revpar

FROM analytics.v_daily_room_occupancy

GROUP BY
    property_id,
    property_name,
    city;


-- ==========================================
-- 5. MONTHLY KPIs VIEW
-- ==========================================

CREATE OR REPLACE VIEW analytics.v_monthly_kpis AS

SELECT
    property_id,
    property_name,
    city,

    year,
    month,
    month_start,

    COUNT(*) AS available_room_nights,

    SUM(is_occupied) AS occupied_room_nights,

    COUNT(*) - SUM(is_occupied)
        AS vacant_room_nights,

    ROUND(
        100.0 * SUM(is_occupied)
        / NULLIF(COUNT(*), 0),
        2
    ) AS occupancy_rate_pct,

    ROUND(SUM(daily_gross_revenue), 2)
        AS gross_revenue,

    ROUND(
        SUM(daily_gross_revenue)
        / NULLIF(SUM(is_occupied), 0),
        2
    ) AS adr,

    ROUND(
        SUM(daily_gross_revenue)
        / NULLIF(COUNT(*), 0),
        2
    ) AS revpar

FROM analytics.v_daily_room_occupancy

GROUP BY
    property_id,
    property_name,
    city,
    year,
    month,
    month_start;


COMMIT;