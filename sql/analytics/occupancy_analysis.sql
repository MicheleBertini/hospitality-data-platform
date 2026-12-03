-- ==========================================
-- HOSPITALITY DATA & AI PLATFORM
-- Occupancy Analytics
-- ==========================================


-- ==========================================
-- 1. CALENDAR GENERATION
-- ==========================================

SELECT
    day::DATE AS date

FROM GENERATE_SERIES(
    TIMESTAMP '2020-01-01',
    TIMESTAMP '2025-12-31',
    INTERVAL '1 day'
) AS calendar(day)

ORDER BY date;


-- ==========================================
-- 2. AVAILABLE ROOM NIGHTS
-- ==========================================

WITH calendar AS (

    SELECT day::DATE AS date

    FROM GENERATE_SERIES(
        TIMESTAMP '2020-01-01',
        TIMESTAMP '2025-12-31',
        INTERVAL '1 day'
    ) AS dates(day)

)

SELECT
    r.room_id,
    r.property_id,
    c.date

FROM core.rooms AS r

CROSS JOIN calendar AS c

ORDER BY
    r.room_id,
    c.date;


-- ==========================================
-- 3. OCCUPIED ROOM NIGHTS
-- ==========================================

SELECT
    br.booking_id,
    br.room_id,
    b.property_id,

    stay.day::DATE AS date,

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
) AS stay(day)

ORDER BY
    br.room_id,
    date;


-- ==========================================
-- 4. DAILY ROOM OCCUPANCY
-- ==========================================

WITH calendar AS (

    SELECT day::DATE AS date

    FROM GENERATE_SERIES(
        TIMESTAMP '2020-01-01',
        TIMESTAMP '2025-12-31',
        INTERVAL '1 day'
    ) AS dates(day)

),

available_room_nights AS (

    SELECT
        r.room_id,
        r.property_id,
        c.date

    FROM core.rooms AS r

    CROSS JOIN calendar AS c

),

occupied_room_nights AS (

    SELECT
        br.booking_id,
        br.room_id,

        stay.day::DATE AS date,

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
    ) AS stay(day)

)

SELECT
    a.property_id,
    a.room_id,
    a.date,

    o.booking_id,

    CASE
        WHEN o.booking_id IS NOT NULL
        THEN 1
        ELSE 0
    END AS is_occupied,

    COALESCE(o.number_of_guests, 0)
        AS number_of_guests,

    COALESCE(o.daily_gross_revenue, 0)
        AS daily_gross_revenue

FROM available_room_nights AS a

LEFT JOIN occupied_room_nights AS o
    ON a.room_id = o.room_id
    AND a.date = o.date

ORDER BY
    a.room_id,
    a.date;


-- ==========================================
-- 5. OVERALL OCCUPANCY KPIs
-- ==========================================

WITH available_room_nights AS (

    SELECT
        COUNT(*) * (
            DATE '2025-12-31'
            - DATE '2020-01-01'
            + 1
        ) AS total_available

    FROM core.rooms

),

occupied_room_nights AS (

    SELECT
        SUM(b.number_of_nights)
            AS total_occupied,

        SUM(br.gross_amount)
            AS gross_revenue

    FROM core.booking_rooms AS br

    INNER JOIN core.bookings AS b
        ON br.booking_id = b.booking_id

)

SELECT
    a.total_available AS available_room_nights,

    o.total_occupied AS occupied_room_nights,

    a.total_available - o.total_occupied
        AS vacant_room_nights,

    ROUND(
        100.0 * o.total_occupied
        / NULLIF(a.total_available, 0),
        2
    ) AS occupancy_rate_pct,

    o.gross_revenue,

    ROUND(
        o.gross_revenue
        / NULLIF(o.total_occupied, 0),
        2
    ) AS adr,

    ROUND(
        o.gross_revenue
        / NULLIF(a.total_available, 0),
        2
    ) AS revpar

FROM available_room_nights AS a

CROSS JOIN occupied_room_nights AS o;