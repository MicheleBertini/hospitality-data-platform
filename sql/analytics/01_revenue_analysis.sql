-- ==========================================
-- HOSPITALITY DATA & AI PLATFORM
-- Revenue Analytics
-- ==========================================


-- ==========================================
-- 1. OVERALL REVENUE SUMMARY
-- ==========================================

SELECT
    COUNT(*) AS total_bookings,
    SUM(number_of_guests) AS total_guests,
    SUM(number_of_nights) AS total_booking_nights,
    SUM(gross_amount) AS gross_revenue,
    SUM(tax_amount) AS total_taxes,
    SUM(net_amount) AS net_revenue,
    ROUND(AVG(gross_amount), 2) AS avg_booking_value,
    ROUND(AVG(number_of_nights), 2) AS avg_length_of_stay

FROM core.bookings;


-- ==========================================
-- 2. REVENUE BY PROPERTY
-- ==========================================

SELECT
    p.property_id,
    p.property_name,
    p.city,
    COUNT(b.booking_id) AS total_bookings,
    SUM(b.number_of_guests) AS total_guests,
    SUM(b.gross_amount) AS gross_revenue,
    SUM(b.net_amount) AS net_revenue,
    ROUND(AVG(b.gross_amount), 2) AS avg_booking_value

FROM core.bookings AS b

INNER JOIN core.properties AS p
    ON b.property_id = p.property_id

GROUP BY
    p.property_id,
    p.property_name,
    p.city

ORDER BY gross_revenue DESC;


-- ==========================================
-- 3. ANNUAL REVENUE
-- ==========================================

SELECT
    EXTRACT(YEAR FROM check_in)::INTEGER AS year,
    COUNT(*) AS total_bookings,
    SUM(number_of_guests) AS total_guests,
    SUM(gross_amount) AS gross_revenue,
    SUM(tax_amount) AS total_taxes,
    SUM(net_amount) AS net_revenue

FROM core.bookings

GROUP BY year

ORDER BY year;


-- ==========================================
-- 4. MONTHLY REVENUE
-- ==========================================

SELECT
    DATE_TRUNC('month', check_in)::DATE AS month,
    COUNT(*) AS total_bookings,
    SUM(number_of_guests) AS total_guests,
    SUM(gross_amount) AS gross_revenue,
    SUM(net_amount) AS net_revenue

FROM core.bookings

GROUP BY month

ORDER BY month;


-- ==========================================
-- 5. REVENUE BY BOOKING CHANNEL
-- ==========================================

SELECT
    booking_channel,
    COUNT(*) AS total_bookings,
    SUM(number_of_guests) AS total_guests,
    SUM(gross_amount) AS gross_revenue,
    SUM(net_amount) AS net_revenue,
    ROUND(AVG(gross_amount), 2) AS avg_booking_value

FROM core.bookings

GROUP BY booking_channel

ORDER BY gross_revenue DESC;


-- ==========================================
-- 6. PROPERTY REVENUE CONTRIBUTION
-- ==========================================

WITH property_revenue AS (

    SELECT
        p.property_id,
        p.property_name,
        SUM(b.gross_amount) AS gross_revenue

    FROM core.bookings AS b

    INNER JOIN core.properties AS p
        ON b.property_id = p.property_id

    GROUP BY
        p.property_id,
        p.property_name

)

SELECT
    property_id,
    property_name,
    gross_revenue,

    SUM(gross_revenue) OVER () AS total_revenue,

    ROUND(
        100.0 * gross_revenue
        / NULLIF(SUM(gross_revenue) OVER (), 0),
        2
    ) AS revenue_share_pct

FROM property_revenue

ORDER BY gross_revenue DESC;


-- ==========================================
-- 7. YEAR-OVER-YEAR REVENUE GROWTH
-- ==========================================

WITH annual_revenue AS (

    SELECT
        EXTRACT(YEAR FROM check_in)::INTEGER AS year,
        SUM(gross_amount) AS gross_revenue

    FROM core.bookings

    GROUP BY year

),

revenue_comparison AS (

    SELECT
        year,
        gross_revenue,

        LAG(gross_revenue) OVER (
            ORDER BY year
        ) AS previous_year_revenue

    FROM annual_revenue

)

SELECT
    year,
    gross_revenue,
    previous_year_revenue,

    gross_revenue - previous_year_revenue
        AS revenue_difference,

    ROUND(
        100.0 *
        (gross_revenue - previous_year_revenue)
        / NULLIF(previous_year_revenue, 0),
        2
    ) AS yoy_growth_pct

FROM revenue_comparison

ORDER BY year;


-- ==========================================
-- 8. MONTHLY CUMULATIVE REVENUE
-- ==========================================

WITH monthly_revenue AS (

    SELECT
        EXTRACT(YEAR FROM check_in)::INTEGER AS year,

        DATE_TRUNC('month', check_in)::DATE AS month,

        SUM(gross_amount) AS gross_revenue

    FROM core.bookings

    GROUP BY year, month

)

SELECT
    year,
    month,
    gross_revenue,

    SUM(gross_revenue) OVER (
        PARTITION BY year
        ORDER BY month
        ROWS BETWEEN UNBOUNDED PRECEDING
        AND CURRENT ROW
    ) AS cumulative_annual_revenue

FROM monthly_revenue

ORDER BY year, month;


-- ==========================================
-- 9. PROPERTY ANNUAL RANKING
-- ==========================================

WITH property_annual_revenue AS (

    SELECT
        EXTRACT(YEAR FROM b.check_in)::INTEGER AS year,
        p.property_id,
        p.property_name,
        SUM(b.gross_amount) AS gross_revenue

    FROM core.bookings AS b

    INNER JOIN core.properties AS p
        ON b.property_id = p.property_id

    GROUP BY
        year,
        p.property_id,
        p.property_name

)

SELECT
    year,
    property_id,
    property_name,
    gross_revenue,

    RANK() OVER (
        PARTITION BY year
        ORDER BY gross_revenue DESC
    ) AS revenue_rank

FROM property_annual_revenue

ORDER BY
    year,
    revenue_rank,
    property_id;