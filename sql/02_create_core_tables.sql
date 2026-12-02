-- ==========================================
-- HOSPITALITY DATA & AI PLATFORM
-- Core Relational Tables
-- ==========================================

BEGIN;


-- ==========================================
-- 1. PROPERTIES
-- ==========================================

CREATE TABLE IF NOT EXISTS core.properties (

    property_id VARCHAR(20) PRIMARY KEY,

    property_name VARCHAR(150) NOT NULL,

    city VARCHAR(100) NOT NULL,

    latitude DOUBLE PRECISION NOT NULL,

    longitude DOUBLE PRECISION NOT NULL,

    CONSTRAINT chk_latitude
        CHECK (latitude BETWEEN -90 AND 90),

    CONSTRAINT chk_longitude
        CHECK (longitude BETWEEN -180 AND 180)

);


-- ==========================================
-- 2. ROOMS
-- ==========================================

CREATE TABLE IF NOT EXISTS core.rooms (

    room_id VARCHAR(30) PRIMARY KEY,

    property_id VARCHAR(20) NOT NULL,

    room_name VARCHAR(50) NOT NULL,

    max_guests INTEGER NOT NULL,

    base_price NUMERIC(12, 2) NOT NULL,

    CONSTRAINT fk_room_property
        FOREIGN KEY (property_id)
        REFERENCES core.properties(property_id),

    CONSTRAINT chk_room_capacity
        CHECK (max_guests > 0),

    CONSTRAINT chk_base_price
        CHECK (base_price >= 0),

    CONSTRAINT uq_property_room
        UNIQUE (property_id, room_name)

);


-- ==========================================
-- 3. BOOKINGS
-- ==========================================

CREATE TABLE IF NOT EXISTS core.bookings (

    booking_id VARCHAR(30) PRIMARY KEY,

    property_id VARCHAR(20) NOT NULL,

    guest_surname VARCHAR(100) NOT NULL,

    booking_channel VARCHAR(30) NOT NULL,

    number_of_guests INTEGER NOT NULL,

    check_in DATE NOT NULL,

    check_out DATE NOT NULL,

    number_of_nights INTEGER NOT NULL,

    notes TEXT,

    b_flag CHAR(1),

    gross_amount NUMERIC(12, 2) NOT NULL,

    tax_amount NUMERIC(12, 2) NOT NULL,

    net_amount NUMERIC(12, 2) NOT NULL,

    CONSTRAINT fk_booking_property
        FOREIGN KEY (property_id)
        REFERENCES core.properties(property_id),

    CONSTRAINT chk_booking_channel
        CHECK (
            booking_channel IN (
                'Airbnb',
                'Booking',
                'Google'
            )
        ),

    CONSTRAINT chk_booking_guests
        CHECK (number_of_guests > 0),

    CONSTRAINT chk_stay_dates
        CHECK (check_out > check_in),

    CONSTRAINT chk_number_of_nights
        CHECK (
            number_of_nights = check_out - check_in
        ),

    CONSTRAINT chk_b_flag
        CHECK (
            b_flag IS NULL OR b_flag = 'X'
        ),

    CONSTRAINT chk_gross_amount
        CHECK (gross_amount >= 0),

    CONSTRAINT chk_tax_amount
        CHECK (
            tax_amount >= 0
            AND tax_amount <= gross_amount
        ),

    CONSTRAINT chk_net_amount
        CHECK (
            net_amount = gross_amount - tax_amount
        ),

    CONSTRAINT chk_b_flag_tax
        CHECK (
            b_flag IS NULL OR tax_amount = 0
        )

);


-- ==========================================
-- 4. BOOKING ROOMS
-- ==========================================

CREATE TABLE IF NOT EXISTS core.booking_rooms (

    booking_id VARCHAR(30) NOT NULL,

    room_id VARCHAR(30) NOT NULL,

    number_of_guests INTEGER NOT NULL,

    gross_amount NUMERIC(12, 2) NOT NULL,

    CONSTRAINT pk_booking_rooms
        PRIMARY KEY (booking_id, room_id),

    CONSTRAINT fk_booking_room_booking
        FOREIGN KEY (booking_id)
        REFERENCES core.bookings(booking_id),

    CONSTRAINT fk_booking_room_room
        FOREIGN KEY (room_id)
        REFERENCES core.rooms(room_id),

    CONSTRAINT chk_room_guests
        CHECK (number_of_guests > 0),

    CONSTRAINT chk_room_gross_amount
        CHECK (gross_amount >= 0)

);


-- ==========================================
-- 5. WEATHER
-- ==========================================

CREATE TABLE IF NOT EXISTS core.weather (

    location VARCHAR(100) NOT NULL,

    date DATE NOT NULL,

    temperature_max DOUBLE PRECISION NOT NULL,

    temperature_min DOUBLE PRECISION NOT NULL,

    precipitation_mm DOUBLE PRECISION NOT NULL,

    CONSTRAINT pk_weather
        PRIMARY KEY (location, date),

    CONSTRAINT chk_temperature_consistency
        CHECK (
            temperature_max >= temperature_min
        ),

    CONSTRAINT chk_precipitation
        CHECK (precipitation_mm >= 0)

);


COMMIT;