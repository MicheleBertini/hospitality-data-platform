import os
from pathlib import Path

import pandas as pd
import psycopg

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")


def get_chatbot_connection():

    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("CHATBOT_DB_USER"),
        password=os.getenv("CHATBOT_DB_PASSWORD"),
        connect_timeout=10
    )


def execute_query(query):

    with get_chatbot_connection() as conn:

        conn.read_only = True

        with conn.cursor() as cursor:

            cursor.execute(query, prepare=True)

            if cursor.description is None:
                raise ValueError(
                    "The query did not return any data."
                )

            columns = [
                column.name
                for column in cursor.description
            ]

            rows = cursor.fetchmany(1000)

    return pd.DataFrame(
        rows,
        columns=columns
    )


def main():

    print("Testing chatbot database connection...")

    connection_query = """
        SELECT
            current_database() AS database,
            current_user AS username,
            current_setting('transaction_read_only')
                AS read_only;
    """

    connection_result = execute_query(
        connection_query
    )

    print("\n--- CONNECTION DETAILS ---")

    print(connection_result.to_string(index=False))

    revenue_query = """
        SELECT
            ROUND(SUM(daily_gross_revenue), 2)
                AS gross_revenue,

            ROUND(AVG(is_occupied) * 100, 2)
                AS occupancy_rate

        FROM analytics.fact_room_nights;
    """

    results = execute_query(revenue_query)

    print("\n--- QUERY RESULTS ---")

    print(results.to_string(index=False))

    print("\nDatabase connection successful.")


if __name__ == "__main__":
    main()