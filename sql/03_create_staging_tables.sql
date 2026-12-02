-- ==========================================
-- HOSPITALITY DATA & AI PLATFORM
-- Staging Tables
-- ==========================================

BEGIN;


-- ==========================================
-- 1. STAGING PROPERTIES
-- ==========================================

CREATE TABLE IF NOT EXISTS staging.stg_properties (

    property_id VARCHAR(20),

    property_name VARCHAR(150),

    city VARCHAR(100),

    latitude DOUBLE PRECISION,

    longitude DOUBLE PRECISION

);


-- ==========================================
-- 2. STAGING ROOMS
-- ==========================================

CREATE TABLE IF NOT EXISTS staging.stg_rooms (

    room_id VARCHAR(30),

    property_id VARCHAR(20),

    room_name VARCHAR(50),

    max_guests INTEGER,

    base_price NUMERIC(12, 2)

);


-- ==========================================
-- 3. STAGING BOOKINGS
-- ==========================================

CREATE TABLE IF NOT EXISTS staging.stg_bookings (

    booking_id VARCHAR(30),

    property_id VARCHAR(20),

    guest_surname VARCHAR(100),

    booking_channel VARCHAR(30),

    number_of_guests INTEGER,

    check_in DATE,

    check_out DATE,

    number_of_nights INTEGER,

    notes TEXT,

    b_flag CHAR(1),

    gross_amount NUMERIC(12, 2),

    tax_amount NUMERIC(12, 2),

    net_amount NUMERIC(12, 2)

);


-- ==========================================
-- 4. STAGING BOOKING ROOMS
-- ==========================================

CREATE TABLE IF NOT EXISTS staging.stg_booking_rooms (

    booking_id VARCHAR(30),

    room_id VARCHAR(30),

    number_of_guests INTEGER,

    gross_amount NUMERIC(12, 2)

);


-- ==========================================
-- 5. STAGING WEATHER
-- ==========================================

CREATE TABLE IF NOT EXISTS staging.stg_weather (

    location VARCHAR(100),

    date DATE,

    temperature_max DOUBLE PRECISION,

    temperature_min DOUBLE PRECISION,

    precipitation_mm DOUBLE PRECISION

);


COMMIT;