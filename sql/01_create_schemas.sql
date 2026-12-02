-- ==========================================
-- HOSPITALITY DATA & AI PLATFORM
-- Database Schema Creation
-- ==========================================


-- 1. Staging Layer

CREATE SCHEMA IF NOT EXISTS staging;


-- 2. Core Relational Layer

CREATE SCHEMA IF NOT EXISTS core;


-- 3. Analytical Layer

CREATE SCHEMA IF NOT EXISTS analytics;


-- ==========================================
-- SCHEMA DOCUMENTATION
-- ==========================================

COMMENT ON SCHEMA staging IS
    'Temporary staging area for incoming datasets';

COMMENT ON SCHEMA core IS
    'Validated relational business data';

COMMENT ON SCHEMA analytics IS
    'Dimensional models and analytical datasets';