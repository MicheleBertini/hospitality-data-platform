-- Create a restricted user for the AI chatbot

CREATE ROLE chatbot_reader WITH LOGIN;

-- Allow database connection

GRANT CONNECT ON DATABASE hospitality_db
TO chatbot_reader;

-- Allow access to the analytics schema

GRANT USAGE ON SCHEMA analytics
TO chatbot_reader;

-- Allow reading analytical tables and views

GRANT SELECT ON ALL TABLES IN SCHEMA analytics
TO chatbot_reader;

-- Default to read-only transactions

ALTER ROLE chatbot_reader
SET default_transaction_read_only = on;

-- Limit query execution time

ALTER ROLE chatbot_reader
SET statement_timeout = '10s';