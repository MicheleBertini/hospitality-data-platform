-- ==========================================
-- HOSPITALITY DATA & AI PLATFORM
-- Staging Data Quality Checks
-- ==========================================


-- ==========================================
-- 1. RECORD COUNTS
-- ==========================================

SELECT 'properties' AS dataset, COUNT(*) AS records
FROM staging.stg_properties

UNION ALL

SELECT 'rooms', COUNT(*)
FROM staging.stg_rooms

UNION ALL

SELECT 'bookings', COUNT(*)
FROM staging.stg_bookings

UNION ALL

SELECT 'booking_rooms', COUNT(*)
FROM staging.stg_booking_rooms

UNION ALL

SELECT 'weather', COUNT(*)
FROM staging.stg_weather;


-- ==========================================
-- 2. COMPLETENESS CHECKS
-- ==========================================

SELECT 'properties' AS dataset, COUNT(*) AS invalid_records
FROM staging.stg_properties
WHERE property_id IS NULL
    OR property_name IS NULL
    OR city IS NULL
    OR latitude IS NULL
    OR longitude IS NULL

UNION ALL

SELECT 'rooms', COUNT(*)
FROM staging.stg_rooms
WHERE room_id IS NULL
    OR property_id IS NULL
    OR room_name IS NULL
    OR max_guests IS NULL
    OR base_price IS NULL

UNION ALL

SELECT 'bookings', COUNT(*)
FROM staging.stg_bookings
WHERE booking_id IS NULL
    OR property_id IS NULL
    OR guest_surname IS NULL
    OR booking_channel IS NULL
    OR number_of_guests IS NULL
    OR check_in IS NULL
    OR check_out IS NULL
    OR number_of_nights IS NULL
    OR gross_amount IS NULL
    OR tax_amount IS NULL
    OR net_amount IS NULL

UNION ALL

SELECT 'booking_rooms', COUNT(*)
FROM staging.stg_booking_rooms
WHERE booking_id IS NULL
    OR room_id IS NULL
    OR number_of_guests IS NULL
    OR gross_amount IS NULL

UNION ALL

SELECT 'weather', COUNT(*)
FROM staging.stg_weather
WHERE location IS NULL
    OR date IS NULL
    OR temperature_max IS NULL
    OR temperature_min IS NULL
    OR precipitation_mm IS NULL;


-- ==========================================
-- 3. PRIMARY KEY DUPLICATES
-- ==========================================

SELECT 'properties' AS dataset, COUNT(*) AS duplicate_keys
FROM (
    SELECT property_id
    FROM staging.stg_properties
    GROUP BY property_id
    HAVING COUNT(*) > 1
) AS duplicates

UNION ALL

SELECT 'rooms', COUNT(*)
FROM (
    SELECT room_id
    FROM staging.stg_rooms
    GROUP BY room_id
    HAVING COUNT(*) > 1
) AS duplicates

UNION ALL

SELECT 'bookings', COUNT(*)
FROM (
    SELECT booking_id
    FROM staging.stg_bookings
    GROUP BY booking_id
    HAVING COUNT(*) > 1
) AS duplicates

UNION ALL

SELECT 'booking_rooms', COUNT(*)
FROM (
    SELECT booking_id, room_id
    FROM staging.stg_booking_rooms
    GROUP BY booking_id, room_id
    HAVING COUNT(*) > 1
) AS duplicates

UNION ALL

SELECT 'weather', COUNT(*)
FROM (
    SELECT location, date
    FROM staging.stg_weather
    GROUP BY location, date
    HAVING COUNT(*) > 1
) AS duplicates;


-- ==========================================
-- 4. REFERENTIAL INTEGRITY
-- ==========================================

SELECT
    'rooms -> properties' AS relationship,
    COUNT(*) AS orphan_records
FROM staging.stg_rooms AS r
LEFT JOIN staging.stg_properties AS p
    ON r.property_id = p.property_id
WHERE p.property_id IS NULL

UNION ALL

SELECT
    'bookings -> properties',
    COUNT(*)
FROM staging.stg_bookings AS b
LEFT JOIN staging.stg_properties AS p
    ON b.property_id = p.property_id
WHERE p.property_id IS NULL

UNION ALL

SELECT
    'booking_rooms -> bookings',
    COUNT(*)
FROM staging.stg_booking_rooms AS br
LEFT JOIN staging.stg_bookings AS b
    ON br.booking_id = b.booking_id
WHERE b.booking_id IS NULL

UNION ALL

SELECT
    'booking_rooms -> rooms',
    COUNT(*)
FROM staging.stg_booking_rooms AS br
LEFT JOIN staging.stg_rooms AS r
    ON br.room_id = r.room_id
WHERE r.room_id IS NULL;


-- ==========================================
-- 5. BUSINESS RULES
-- ==========================================

SELECT 'Invalid property coordinates' AS quality_check,
       COUNT(*) AS invalid_records
FROM staging.stg_properties
WHERE latitude NOT BETWEEN -90 AND 90
    OR longitude NOT BETWEEN -180 AND 180

UNION ALL

SELECT 'Invalid room capacity', COUNT(*)
FROM staging.stg_rooms
WHERE max_guests <= 0

UNION ALL

SELECT 'Invalid base price', COUNT(*)
FROM staging.stg_rooms
WHERE base_price < 0

UNION ALL

SELECT 'Invalid booking channel', COUNT(*)
FROM staging.stg_bookings
WHERE booking_channel NOT IN (
    'Airbnb', 'Booking', 'Google'
)

UNION ALL

SELECT 'Invalid booking guests', COUNT(*)
FROM staging.stg_bookings
WHERE number_of_guests <= 0

UNION ALL

SELECT 'Invalid stay dates', COUNT(*)
FROM staging.stg_bookings
WHERE check_out <= check_in

UNION ALL

SELECT 'Invalid number of nights', COUNT(*)
FROM staging.stg_bookings
WHERE number_of_nights <> check_out - check_in

UNION ALL

SELECT 'Invalid B flag', COUNT(*)
FROM staging.stg_bookings
WHERE b_flag IS NOT NULL
    AND b_flag <> 'X'

UNION ALL

SELECT 'Invalid financial amounts', COUNT(*)
FROM staging.stg_bookings
WHERE gross_amount < 0
    OR tax_amount < 0
    OR tax_amount > gross_amount
    OR net_amount <> gross_amount - tax_amount

UNION ALL

SELECT 'Invalid B flag tax', COUNT(*)
FROM staging.stg_bookings
WHERE b_flag = 'X'
    AND tax_amount <> 0

UNION ALL

SELECT 'Invalid booking room amounts', COUNT(*)
FROM staging.stg_booking_rooms
WHERE number_of_guests <= 0
    OR gross_amount < 0

UNION ALL

SELECT 'Invalid weather temperature', COUNT(*)
FROM staging.stg_weather
WHERE temperature_max < temperature_min

UNION ALL

SELECT 'Invalid precipitation', COUNT(*)
FROM staging.stg_weather
WHERE precipitation_mm < 0;


-- ==========================================
-- 6. CROSS-TABLE CONSISTENCY
-- ==========================================

SELECT
    'Room capacity exceeded' AS quality_check,
    COUNT(*) AS invalid_records
FROM staging.stg_booking_rooms AS br
INNER JOIN staging.stg_rooms AS r
    ON br.room_id = r.room_id
WHERE br.number_of_guests > r.max_guests

UNION ALL

SELECT
    'Room property mismatch',
    COUNT(*)
FROM staging.stg_booking_rooms AS br
INNER JOIN staging.stg_rooms AS r
    ON br.room_id = r.room_id
INNER JOIN staging.stg_bookings AS b
    ON br.booking_id = b.booking_id
WHERE r.property_id <> b.property_id

UNION ALL

SELECT
    'Bookings without rooms',
    COUNT(*)
FROM staging.stg_bookings AS b
LEFT JOIN staging.stg_booking_rooms AS br
    ON b.booking_id = br.booking_id
WHERE br.booking_id IS NULL;


-- ==========================================
-- 7. BOOKING RECONCILIATION
-- ==========================================

WITH room_totals AS (

    SELECT
        booking_id,
        SUM(number_of_guests) AS total_guests,
        SUM(gross_amount) AS total_gross_amount
    FROM staging.stg_booking_rooms
    GROUP BY booking_id

)

SELECT
    'Guest count mismatch' AS quality_check,
    COUNT(*) AS invalid_records
FROM staging.stg_bookings AS b
LEFT JOIN room_totals AS rt
    ON b.booking_id = rt.booking_id
WHERE b.number_of_guests
    IS DISTINCT FROM rt.total_guests

UNION ALL

SELECT
    'Gross amount mismatch',
    COUNT(*)
FROM staging.stg_bookings AS b
LEFT JOIN room_totals AS rt
    ON b.booking_id = rt.booking_id
WHERE b.gross_amount
    IS DISTINCT FROM rt.total_gross_amount;


-- ==========================================
-- 8. OVERLAPPING BOOKINGS
-- ==========================================

WITH room_stays AS (

    SELECT
        br.room_id,
        br.booking_id,
        b.check_in,
        b.check_out

    FROM staging.stg_booking_rooms AS br

    INNER JOIN staging.stg_bookings AS b
        ON br.booking_id = b.booking_id

),

overlap_check AS (

    SELECT
        *,
        MAX(check_out) OVER (
            PARTITION BY room_id
            ORDER BY check_in, check_out, booking_id
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND 1 PRECEDING
        ) AS previous_max_checkout

    FROM room_stays

)

SELECT
    'Overlapping room bookings' AS quality_check,
    COUNT(*) AS invalid_records
FROM overlap_check
WHERE check_in < previous_max_checkout;


-- ==========================================
-- 9. FINANCIAL SUMMARY
-- ==========================================

SELECT
    COUNT(*) AS total_bookings,
    SUM(number_of_guests) AS total_guests,
    SUM(number_of_nights) AS total_booking_nights,
    SUM(gross_amount) AS total_gross_amount,
    SUM(tax_amount) AS total_tax_amount,
    SUM(net_amount) AS total_net_amount
FROM staging.stg_bookings;