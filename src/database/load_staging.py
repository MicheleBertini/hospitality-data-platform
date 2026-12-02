from pathlib import Path
from time import perf_counter
from decimal import Decimal

import pandas as pd
from psycopg import sql

from src.database.connection import get_connection


# ==========================================
# 1. CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DIR = (
    PROJECT_ROOT / "data" / "processed"
)

BOOKINGS_DIR = PROCESSED_DIR / "bookings"

WEATHER_DIR = PROCESSED_DIR / "weather"

DATASET_PATHS = {
    "properties": BOOKINGS_DIR / "properties.parquet",
    "rooms": BOOKINGS_DIR / "rooms.parquet",
    "bookings": BOOKINGS_DIR / "bookings.parquet",
    "booking_rooms": BOOKINGS_DIR / "booking_rooms.parquet",
    "weather": WEATHER_DIR
}

TABLE_COLUMNS = {
    "properties": [
        "property_id",
        "property_name",
        "city",
        "latitude",
        "longitude"
    ],
    "rooms": [
        "room_id",
        "property_id",
        "room_name",
        "max_guests",
        "base_price"
    ],
    "bookings": [
        "booking_id",
        "property_id",
        "guest_surname",
        "booking_channel",
        "number_of_guests",
        "check_in",
        "check_out",
        "number_of_nights",
        "notes",
        "b_flag",
        "gross_amount",
        "tax_amount",
        "net_amount"
    ],
    "booking_rooms": [
        "booking_id",
        "room_id",
        "number_of_guests",
        "gross_amount"
    ],
    "weather": [
        "location",
        "date",
        "temperature_max",
        "temperature_min",
        "precipitation_mm"
    ]
}

FINANCIAL_COLUMNS = {
    "base_price",
    "gross_amount",
    "tax_amount",
    "net_amount"
}


# ==========================================
# 2. DATA EXTRACTION
# ==========================================

def load_datasets() -> dict[str, pd.DataFrame]:
    """Read processed Parquet datasets."""

    datasets = {}

    for name, path in DATASET_PATHS.items():

        if not path.exists():

            raise FileNotFoundError(
                f"Dataset not found: {path}"
            )

        df = pd.read_parquet(
            path,
            columns=TABLE_COLUMNS[name]
        )

        if df.empty:

            raise ValueError(
                f"{name}: Dataset is empty."
            )

        datasets[name] = df

        print(
            f"Loaded {name}: {len(df)} records"
        )

    return datasets


# ==========================================
# 3. VALUE CONVERSION
# ==========================================

def convert_value(value, column: str):
    """Convert Pandas values into PostgreSQL-compatible values."""

    # Convert missing values to SQL NULL
    if pd.isna(value):

        return None

    # Convert timestamps to Python dates
    if isinstance(value, pd.Timestamp):

        return value.date()

    # Convert financial values to Decimal
    if column in FINANCIAL_COLUMNS:

        return Decimal(str(value)).quantize(
            Decimal("0.01")
        )

    # Convert NumPy scalars into Python values
    if hasattr(value, "item"):

        return value.item()

    return value


# ==========================================
# 4. STAGING TABLE CLEANUP
# ==========================================

def truncate_staging_tables(cursor) -> None:
    """Remove records from staging tables."""

    for dataset_name in DATASET_PATHS:

        table_name = f"stg_{dataset_name}"

        query = sql.SQL(
            "TRUNCATE TABLE {}"
        ).format(
            sql.Identifier("staging", table_name)
        )

        cursor.execute(query)

        print(
            f"Table cleared: staging.{table_name}"
        )


# ==========================================
# 5. BULK LOADING
# ==========================================

def copy_dataset(
    cursor,
    df: pd.DataFrame,
    dataset_name: str
) -> None:
    """Bulk load a DataFrame into PostgreSQL."""

    table_name = f"stg_{dataset_name}"

    columns = TABLE_COLUMNS[dataset_name]

    query = sql.SQL(
        "COPY {} ({}) FROM STDIN"
    ).format(
        sql.Identifier("staging", table_name),
        sql.SQL(", ").join(
            sql.Identifier(column)
            for column in columns
        )
    )

    with cursor.copy(query) as copy:

        for row in df[columns].itertuples(
            index=False,
            name=None
        ):

            converted_row = tuple(
                convert_value(value, column)
                for value, column in zip(row, columns)
            )

            copy.write_row(converted_row)

    print(
        f"Loaded staging.{table_name}: "
        f"{len(df)} records"
    )


# ==========================================
# 6. LOADING VALIDATION
# ==========================================

def validate_loaded_data(
    cursor,
    datasets: dict[str, pd.DataFrame]
) -> None:
    """Reconcile source and destination record counts."""

    for dataset_name, df in datasets.items():

        table_name = f"stg_{dataset_name}"

        query = sql.SQL(
            "SELECT COUNT(*) FROM {}"
        ).format(
            sql.Identifier("staging", table_name)
        )

        cursor.execute(query)

        database_count = cursor.fetchone()[0]

        source_count = len(df)

        if database_count != source_count:

            raise ValueError(
                f"{table_name}: Record count mismatch. "
                f"Source={source_count}, "
                f"Database={database_count}"
            )

        print(
            f"[PASS] {table_name}: "
            f"{database_count}/{source_count} records"
        )


# ==========================================
# 7. MAIN PIPELINE
# ==========================================

def main() -> None:

    start_time = perf_counter()

    print("\n--- STAGING DATA LOADING ---")

    datasets = load_datasets()

    try:

        with get_connection() as connection:

            with connection.cursor() as cursor:

                print("\n--- STAGING CLEANUP ---")

                truncate_staging_tables(cursor)

                print("\n--- BULK LOADING ---")

                for dataset_name, df in datasets.items():

                    copy_dataset(
                        cursor,
                        df,
                        dataset_name
                    )

                print("\n--- LOADING VALIDATION ---")

                validate_loaded_data(
                    cursor,
                    datasets
                )

        # The transaction has been committed
        print("\nTransaction committed successfully.")

    except Exception:

        print(
            "\nLoading failed. "
            "Database transaction rolled back."
        )

        raise

    total_records = sum(
        len(df)
        for df in datasets.values()
    )

    elapsed_time = perf_counter() - start_time

    print("\n--- LOADING SUMMARY ---")

    print(f"Total datasets: {len(datasets)}")

    print(f"Total records loaded: {total_records}")

    print(f"Execution time: {elapsed_time:.2f} seconds")

    print("\n--- STAGING LOADING COMPLETED ---")


if __name__ == "__main__":
    main()