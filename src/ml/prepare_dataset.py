from pathlib import Path

import pandas as pd

from src.database.connection import get_connection


PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "ml"
    / "occupancy_dataset.parquet"
)


def load_occupancy_data():

    query = """
        SELECT
            property_id,
            date,

            COUNT(*) AS available_rooms,

            SUM(is_occupied) AS occupied_rooms,

            AVG(is_occupied::DOUBLE PRECISION)
                AS occupancy_rate,

            AVG(temperature_max) AS temperature_max,

            AVG(temperature_min) AS temperature_min,

            AVG(precipitation_mm) AS precipitation_mm

        FROM analytics.fact_room_nights

        GROUP BY
            property_id,
            date

        ORDER BY
            date,
            property_id;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(query)

            columns = [
                column.name
                for column in cursor.description
            ]

            rows = cursor.fetchall()

    return pd.DataFrame(rows, columns=columns)


def prepare_features(df):

    df = df.copy()

    df["date"] = pd.to_datetime(df["date"])

    df["month"] = df["date"].dt.month

    df["day_of_week"] = df["date"].dt.day_of_week

    df["is_weekend"] = (
        df["day_of_week"] >= 5
    ).astype(int)

    return df


def validate_dataset(df):

    if df.empty:
        raise ValueError("The dataset is empty.")

    if df.isna().any().any():
        raise ValueError("Missing values detected.")

    if df.duplicated(
        subset=["property_id", "date"]
    ).any():
        raise ValueError("Duplicate records detected.")

    if not df["occupancy_rate"].between(0, 1).all():
        raise ValueError("Invalid occupancy rate.")

    print("Dataset validation passed.")


def save_dataset(df):

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_parquet(
        OUTPUT_PATH,
        index=False
    )

    print(f"\nDataset saved to: {OUTPUT_PATH}")


def main():

    print("Loading data from PostgreSQL...")

    df = load_occupancy_data()

    df = prepare_features(df)

    validate_dataset(df)

    print("\n--- DATASET SUMMARY ---")

    print(f"Records: {len(df)}")

    print(f"Columns: {len(df.columns)}")

    print(f"Properties: {df['property_id'].nunique()}")

    print(f"Start date: {df['date'].min().date()}")

    print(f"End date: {df['date'].max().date()}")

    print(
        f"Average occupancy rate: "
        f"{df['occupancy_rate'].mean():.2%}"
    )

    print("\n--- FIRST RECORDS ---")

    print(df.head().to_string(index=False))

    print("\n--- MISSING VALUES ---")

    print(df.isna().sum())

    save_dataset(df)


if __name__ == "__main__":
    main()