-- ==========================================
-- HOSPITALITY DATA & AI PLATFORM
-- Analytical Data Warehouse
-- ==========================================

BEGIN;

-- 1. Date dimension

CREATE TABLE IF NOT EXISTS analytics.dim_date AS

SELECT *
FROM analytics.v_calendar;

-- 2. Property dimension

CREATE TABLE IF NOT EXISTS analytics.dim_property AS

SELECT *
FROM core.properties;

-- 3. Room dimension

CREATE TABLE IF NOT EXISTS analytics.dim_room AS

SELECT *
FROM core.rooms;

-- 4. Room nights fact table

CREATE TABLE IF NOT EXISTS analytics.fact_room_nights AS

SELECT
    o.date,
    o.property_id,
    o.room_id,
    o.booking_id,
    o.booking_channel,
    o.is_occupied,
    o.number_of_guests,
    o.daily_gross_revenue,

    w.temperature_max,
    w.temperature_min,
    w.precipitation_mm

FROM analytics.v_daily_room_occupancy AS o

INNER JOIN core.properties AS p
    ON o.property_id = p.property_id

LEFT JOIN core.weather AS w
    ON w.location = CONCAT(
        p.latitude, '_', p.longitude
    )
    AND o.date = w.date;

COMMIT;