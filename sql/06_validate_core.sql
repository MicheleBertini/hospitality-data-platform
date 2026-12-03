-- ==========================================
-- HOSPITALITY DATA & AI PLATFORM
-- Core Data Reconciliation
-- ==========================================


-- ==========================================
-- 1. RECORD COUNT RECONCILIATION
-- ==========================================

WITH record_counts AS (

    SELECT
        'properties' AS dataset,
        (SELECT COUNT(*) FROM staging.stg_properties)
            AS staging_records,
        (SELECT COUNT(*) FROM core.properties)
            AS core_records

    UNION ALL

    SELECT
        'rooms',
        (SELECT COUNT(*) FROM staging.stg_rooms),
        (SELECT COUNT(*) FROM core.rooms)

    UNION ALL

    SELECT
        'bookings',
        (SELECT COUNT(*) FROM staging.stg_bookings),
        (SELECT COUNT(*) FROM core.bookings)

    UNION ALL

    SELECT
        'booking_rooms',
        (SELECT COUNT(*) FROM staging.stg_booking_rooms),
        (SELECT COUNT(*) FROM core.booking_rooms)

    UNION ALL

    SELECT
        'weather',
        (SELECT COUNT(*) FROM staging.stg_weather),
        (SELECT COUNT(*) FROM core.weather)

)

SELECT
    *,
    staging_records - core_records AS difference,

    CASE
        WHEN staging_records = core_records
        THEN 'PASS'
        ELSE 'FAIL'
    END AS status

FROM record_counts;


-- ==========================================
-- 2. MISSING OR DIFFERENT RECORDS IN CORE
-- ==========================================

SELECT 'properties' AS dataset,
       COUNT(*) AS different_records
FROM (
    SELECT * FROM staging.stg_properties

    EXCEPT ALL

    SELECT * FROM core.properties
) AS differences

UNION ALL

SELECT 'rooms', COUNT(*)
FROM (
    SELECT * FROM staging.stg_rooms

    EXCEPT ALL

    SELECT * FROM core.rooms
) AS differences

UNION ALL

SELECT 'bookings', COUNT(*)
FROM (
    SELECT * FROM staging.stg_bookings

    EXCEPT ALL

    SELECT * FROM core.bookings
) AS differences

UNION ALL

SELECT 'booking_rooms', COUNT(*)
FROM (
    SELECT * FROM staging.stg_booking_rooms

    EXCEPT ALL

    SELECT * FROM core.booking_rooms
) AS differences

UNION ALL

SELECT 'weather', COUNT(*)
FROM (
    SELECT * FROM staging.stg_weather

    EXCEPT ALL

    SELECT * FROM core.weather
) AS differences;


-- ==========================================
-- 3. EXTRA OR DIFFERENT RECORDS IN CORE
-- ==========================================

SELECT 'properties' AS dataset,
       COUNT(*) AS different_records
FROM (
    SELECT * FROM core.properties

    EXCEPT ALL

    SELECT * FROM staging.stg_properties
) AS differences

UNION ALL

SELECT 'rooms', COUNT(*)
FROM (
    SELECT * FROM core.rooms

    EXCEPT ALL

    SELECT * FROM staging.stg_rooms
) AS differences

UNION ALL

SELECT 'bookings', COUNT(*)
FROM (
    SELECT * FROM core.bookings

    EXCEPT ALL

    SELECT * FROM staging.stg_bookings
) AS differences

UNION ALL

SELECT 'booking_rooms', COUNT(*)
FROM (
    SELECT * FROM core.booking_rooms

    EXCEPT ALL

    SELECT * FROM staging.stg_booking_rooms
) AS differences

UNION ALL

SELECT 'weather', COUNT(*)
FROM (
    SELECT * FROM core.weather

    EXCEPT ALL

    SELECT * FROM staging.stg_weather
) AS differences;


-- ==========================================
-- 4. FINANCIAL RECONCILIATION
-- ==========================================

WITH staging_totals AS (

    SELECT
        COUNT(*) AS bookings,
        SUM(number_of_guests) AS guests,
        SUM(number_of_nights) AS nights,
        SUM(gross_amount) AS gross,
        SUM(tax_amount) AS taxes,
        SUM(net_amount) AS net

    FROM staging.stg_bookings

),

core_totals AS (

    SELECT
        COUNT(*) AS bookings,
        SUM(number_of_guests) AS guests,
        SUM(number_of_nights) AS nights,
        SUM(gross_amount) AS gross,
        SUM(tax_amount) AS taxes,
        SUM(net_amount) AS net

    FROM core.bookings

)

SELECT
    s.bookings - c.bookings AS bookings_difference,
    s.guests - c.guests AS guests_difference,
    s.nights - c.nights AS nights_difference,
    s.gross - c.gross AS gross_difference,
    s.taxes - c.taxes AS taxes_difference,
    s.net - c.net AS net_difference

FROM staging_totals AS s

CROSS JOIN core_totals AS c;