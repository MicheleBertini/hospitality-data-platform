import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


# ==========================================
# 1. CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ENV_PATH = PROJECT_ROOT / ".env"

load_dotenv(ENV_PATH)

REQUIRED_ENV_VARS = [
    "DB_HOST",
    "DB_PORT",
    "DB_NAME",
    "DB_USER",
    "DB_PASSWORD"
]


# ==========================================
# 2. ENVIRONMENT VALIDATION
# ==========================================

def validate_environment() -> None:
    """Check that all database settings are available."""

    missing_variables = [
        variable
        for variable in REQUIRED_ENV_VARS
        if not os.getenv(variable)
    ]

    if missing_variables:

        raise ValueError(
            f"Missing environment variables: "
            f"{missing_variables}"
        )


# ==========================================
# 3. DATABASE CONNECTION
# ==========================================

def get_connection() -> psycopg.Connection:
    """Create and return a PostgreSQL connection."""

    validate_environment()

    connection = psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        connect_timeout=10
    )

    return connection


# ==========================================
# 4. CONNECTION TEST
# ==========================================

def test_connection() -> None:
    """Verify PostgreSQL connectivity."""

    print("\n--- POSTGRESQL CONNECTION TEST ---")

    with get_connection() as connection:

        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    current_database(),
                    current_user,
                    version();
            """)

            result = cursor.fetchone()

            print(f"Database: {result[0]}")
            print(f"User: {result[1]}")
            print(f"Version: {result[2]}")

    print("\nConnection successful.")

    print("Connection closed.")


# ==========================================
# 5. MAIN
# ==========================================

if __name__ == "__main__":
    test_connection()