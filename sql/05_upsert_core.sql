-- ==========================================
-- HOSPITALITY DATA & AI PLATFORM
-- Staging to Core Upsert
-- ==========================================

-- ==========================================
-- 1. PROPERTIES
-- ==========================================

INSERT INTO core.properties (
    property_id,
    property_name,
    city,
    latitude,
    longitude
)

SELECT
    property_id,
    property_name,
    city,
    latitude,
    longitude
FROM staging.stg_properties

ON CONFLICT (property_id)

DO UPDATE SET
    property_name = EXCLUDED.property_name,
    city = EXCLUDED.city,
    latitude = EXCLUDED.latitude,
    longitude = EXCLUDED.longitude;


-- ==========================================
-- 2. ROOMS
-- ==========================================

INSERT INTO core.rooms (
    room_id,
    property_id,
    room_name,
    max_guests,
    base_price
)

SELECT
    room_id,
    property_id,
    room_name,
    max_guests,
    base_price
FROM staging.stg_rooms

ON CONFLICT (room_id)

DO UPDATE SET
    property_id = EXCLUDED.property_id,
    room_name = EXCLUDED.room_name,
    max_guests = EXCLUDED.max_guests,
    base_price = EXCLUDED.base_price;


-- ==========================================
-- 3. BOOKINGS
-- ==========================================

INSERT INTO core.bookings (
    booking_id,
    property_id,
    guest_surname,
    booking_channel,
    number_of_guests,
    check_in,
    check_out,
    number_of_nights,
    notes,
    b_flag,
    gross_amount,
    tax_amount,
    net_amount
)

SELECT
    booking_id,
    property_id,
    guest_surname,
    booking_channel,
    number_of_guests,
    check_in,
    check_out,
    number_of_nights,
    notes,
    b_flag,
    gross_amount,
    tax_amount,
    net_amount
FROM staging.stg_bookings

ON CONFLICT (booking_id)

DO UPDATE SET
    property_id = EXCLUDED.property_id,
    guest_surname = EXCLUDED.guest_surname,
    booking_channel = EXCLUDED.booking_channel,
    number_of_guests = EXCLUDED.number_of_guests,
    check_in = EXCLUDED.check_in,
    check_out = EXCLUDED.check_out,
    number_of_nights = EXCLUDED.number_of_nights,
    notes = EXCLUDED.notes,
    b_flag = EXCLUDED.b_flag,
    gross_amount = EXCLUDED.gross_amount,
    tax_amount = EXCLUDED.tax_amount,
    net_amount = EXCLUDED.net_amount;


-- ==========================================
-- 4. BOOKING ROOMS
-- ==========================================

INSERT INTO core.booking_rooms (
    booking_id,
    room_id,
    number_of_guests,
    gross_amount
)

SELECT
    booking_id,
    room_id,
    number_of_guests,
    gross_amount
FROM staging.stg_booking_rooms

ON CONFLICT (booking_id, room_id)

DO UPDATE SET
    number_of_guests = EXCLUDED.number_of_guests,
    gross_amount = EXCLUDED.gross_amount;


-- ==========================================
-- 5. WEATHER
-- ==========================================

INSERT INTO core.weather (
    location,
    date,
    temperature_max,
    temperature_min,
    precipitation_mm
)

SELECT
    location,
    date,
    temperature_max,
    temperature_min,
    precipitation_mm
FROM staging.stg_weather

ON CONFLICT (location, date)

DO UPDATE SET
    temperature_max = EXCLUDED.temperature_max,
    temperature_min = EXCLUDED.temperature_min,
    precipitation_mm = EXCLUDED.precipitation_mm;