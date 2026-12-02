from pathlib import Path

import pandas as pd


# ==========================================
# 1. CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

WEATHER_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "weather"
)

ROOM_NIGHTS_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "integrated"
    / "room_nights.parquet"
)

OUTPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "integrated"
    / "room_nights_enriched.parquet"
)

WEATHER_COLUMNS = [
    "temperature_max",
    "temperature_min",
    "precipitation_mm"
]


# ==========================================
# 2. DATA EXTRACTION
# ==========================================

def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load room-night and weather datasets."""

    room_nights = pd.read_parquet(
        ROOM_NIGHTS_PATH
    )

    weather = pd.read_parquet(
        WEATHER_PATH,
        columns=[
            "location",
            "date",
            *WEATHER_COLUMNS
        ]
    )

    print(f"Room-night records: {len(room_nights)}")

    print(f"Weather records: {len(weather)}")

    return room_nights, weather


# ==========================================
# 3. DATA STANDARDISATION
# ==========================================

def standardise_join_keys(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Standardise geographic and temporal join keys."""

    df = df.copy()

    df["location"] = df["location"].astype("string")

    df["date"] = (
        pd.to_datetime(df["date"])
        .dt.normalize()
    )

    return df


# ==========================================
# 4. DATA INTEGRATION
# ==========================================

def integrate_weather(
    room_nights: pd.DataFrame,
    weather: pd.DataFrame
) -> pd.DataFrame:
    """Enrich room-night records with daily weather data."""

    room_nights = standardise_join_keys(
        room_nights
    )

    weather = standardise_join_keys(
        weather
    )

    # Validate join keys
    for name, df in [
        ("room_nights", room_nights),
        ("weather", weather)
    ]:

        if df[["location", "date"]].isna().any().any():

            raise ValueError(
                f"{name}: Missing join keys."
            )

    # Validate weather uniqueness
    if weather.duplicated(
        subset=["location", "date"]
    ).any():

        raise ValueError(
            "Duplicate weather keys detected."
        )

    print("[PASS] Join keys are valid.")

    # Join the two data sources
    integrated_df = room_nights.merge(
        weather,
        on=["location", "date"],
        how="left",
        validate="many_to_one",
        indicator=True
    )

    print("\n--- JOIN RESULTS ---")

    print(
        integrated_df["_merge"].value_counts()
    )

    # Check unmatched records
    unmatched = integrated_df.loc[
        integrated_df["_merge"] != "both"
    ]

    if not unmatched.empty:

        print(
            unmatched[
                ["location", "date"]
            ].drop_duplicates().head(10)
        )

        raise ValueError(
            f"Missing weather matches: "
            f"{len(unmatched)} records."
        )

    print("[PASS] All room nights matched weather data.")

    integrated_df = integrated_df.drop(
        columns=["_merge"]
    )

    # Derived weather features
    integrated_df["temperature_range"] = (
        integrated_df["temperature_max"]
        - integrated_df["temperature_min"]
    )

    integrated_df["temperature_midpoint"] = (
        integrated_df["temperature_max"]
        + integrated_df["temperature_min"]
    ) / 2

    integrated_df["is_rainy_day"] = (
        integrated_df["precipitation_mm"] > 0
    )

    return integrated_df


# ==========================================
# 5. DATA QUALITY VALIDATION
# ==========================================

def validate_integrated_data(
    integrated_df: pd.DataFrame,
    original_df: pd.DataFrame
) -> None:
    """Validate the integrated analytical dataset."""

    # Row count preservation
    if len(integrated_df) != len(original_df):

        raise ValueError(
            "Record count changed after integration."
        )

    print("[PASS] Record count is preserved.")

    # Missing values
    if integrated_df.isna().any().any():

        raise ValueError(
            "Missing values in integrated dataset."
        )

    print("[PASS] No missing values.")

    # Composite key uniqueness
    if integrated_df.duplicated(
        subset=["room_id", "date"]
    ).any():

        raise ValueError(
            "Duplicate room-night records."
        )

    print("[PASS] Room-night uniqueness is preserved.")

    # Revenue reconciliation
    original_revenue = original_df[
        "daily_gross_amount"
    ].sum()

    integrated_revenue = integrated_df[
        "daily_gross_amount"
    ].sum()

    if abs(
        original_revenue - integrated_revenue
    ) > 0.000001:

        raise ValueError(
            "Revenue changed after integration."
        )

    print("[PASS] Revenue is preserved.")

    # Weather consistency
    if (
        integrated_df["temperature_range"] < 0
    ).any():

        raise ValueError(
            "Invalid temperature range."
        )

    if (
        integrated_df["precipitation_mm"] < 0
    ).any():

        raise ValueError(
            "Negative precipitation values."
        )

    print("[PASS] Weather values are consistent.")


# ==========================================
# 6. DATA STORAGE
# ==========================================

def save_integrated_data(
    df: pd.DataFrame
) -> None:
    """Save enriched room-night data."""

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temp_path = OUTPUT_PATH.with_suffix(".tmp")

    df.to_parquet(
        temp_path,
        engine="pyarrow",
        compression="snappy",
        index=False
    )

    temp_path.replace(OUTPUT_PATH)

    print(f"Dataset saved: {OUTPUT_PATH}")


# ==========================================
# 7. MAIN
# ==========================================

def main() -> None:

    print("\n--- WEATHER DATA INTEGRATION ---")

    room_nights, weather = load_data()

    integrated_df = integrate_weather(
        room_nights,
        weather
    )

    validate_integrated_data(
        integrated_df,
        room_nights
    )

    save_integrated_data(integrated_df)

    print("\n--- DATASET SUMMARY ---")

    print(f"Records: {len(integrated_df)}")

    print(f"Columns: {len(integrated_df.columns)}")

    print(
        f"Gross revenue: "
        f"{integrated_df['daily_gross_amount'].sum():,.2f} EUR"
    )

    print(
        f"Room nights on rainy days: "
        f"{integrated_df['is_rainy_day'].sum()}"
    )

    print("\n--- DATASET PREVIEW ---")

    print(
        integrated_df[
            [
                "room_id",
                "date",
                "temperature_max",
                "temperature_min",
                "precipitation_mm",
                "daily_gross_amount"
            ]
        ].head(10).to_string(index=False)
    )

    print("\n--- INTEGRATION COMPLETED ---")


if __name__ == "__main__":
    main()