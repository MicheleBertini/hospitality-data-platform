from pathlib import Path

import pandas as pd


# ==========================================
# 1. CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

BOOKINGS_DIR = (
    PROJECT_ROOT / "data" / "processed" / "bookings"
)

OUTPUT_DIR = (
    PROJECT_ROOT / "data" / "processed" / "integrated"
)


# ==========================================
# 2. DATA EXTRACTION
# ==========================================

def load_booking_data() -> dict[str, pd.DataFrame]:
    """Load validated booking datasets."""

    datasets = {}

    for name in [
        "properties",
        "rooms",
        "bookings",
        "booking_rooms"
    ]:

        file_path = BOOKINGS_DIR / f"{name}.parquet"

        datasets[name] = pd.read_parquet(file_path)

        print(
            f"Loaded {name}: "
            f"{len(datasets[name])} records"
        )

    return datasets


# ==========================================
# 3. RELATIONAL JOIN
# ==========================================

def join_booking_data(
    datasets: dict[str, pd.DataFrame]
) -> pd.DataFrame:
    """Combine room-level bookings with master data."""

    booking_rooms = datasets["booking_rooms"]

    bookings = datasets["bookings"]

    rooms = datasets["rooms"]

    properties = datasets["properties"]

    # Join booking information
    df = booking_rooms.merge(
        bookings[
            [
                "booking_id",
                "property_id",
                "booking_channel",
                "check_in",
                "check_out",
                "number_of_nights"
            ]
        ],
        on="booking_id",
        how="left",
        validate="many_to_one"
    )

    # Join room information
    df = df.merge(
        rooms[
            [
                "room_id",
                "room_name",
                "max_guests"
            ]
        ],
        on="room_id",
        how="left",
        validate="many_to_one"
    )

    # Join property information
    df = df.merge(
        properties,
        on="property_id",
        how="left",
        validate="many_to_one"
    )

    # Build geographic location identifier
    df["location"] = (
        df["latitude"].astype(str)
        + "_"
        + df["longitude"].astype(str)
    )

    print(f"Joined records: {len(df)}")

    return df


# ==========================================
# 4. ROOM-NIGHT EXPANSION
# ==========================================

def expand_room_nights(
    df: pd.DataFrame
) -> pd.DataFrame:
    """Expand each room booking into individual nights."""

    df = df.copy()

    # Generate occupied dates
    df["date"] = [
        pd.date_range(
            start=check_in,
            end=check_out,
            freq="D",
            inclusive="left"
        )
        for check_in, check_out in zip(
            df["check_in"],
            df["check_out"]
        )
    ]

    # Calculate daily room revenue
    df["daily_gross_amount"] = (
        df["gross_amount"]
        / df["number_of_nights"]
    )

    # Expand date arrays into individual rows
    df = df.explode(
        "date",
        ignore_index=True
    )

    df["date"] = pd.to_datetime(df["date"])

    # Select analytical columns
    df = df[
        [
            "booking_id",
            "property_id",
            "property_name",
            "room_id",
            "room_name",
            "city",
            "location",
            "date",
            "booking_channel",
            "number_of_guests",
            "max_guests",
            "daily_gross_amount"
        ]
    ]

    df = df.sort_values(
        ["room_id", "date"]
    ).reset_index(drop=True)

    print(f"Room-night records: {len(df)}")

    return df


# ==========================================
# 5. DATA QUALITY VALIDATION
# ==========================================

def validate_room_nights(
    df: pd.DataFrame,
    source_df: pd.DataFrame
) -> None:
    """Validate the expanded room-night dataset."""

    # Check expected number of rows
    expected_records = source_df[
        "number_of_nights"
    ].sum()

    if len(df) != expected_records:

        raise ValueError(
            "Unexpected number of room-night records."
        )

    print("[PASS] Room-night count is correct.")

    # Check missing values
    if df.isna().any().any():

        raise ValueError(
            "Missing room-night values detected."
        )

    print("[PASS] No missing values.")

    # Check room-night uniqueness
    if df.duplicated(
        subset=["room_id", "date"]
    ).any():

        raise ValueError(
            "Duplicate occupied room-night records."
        )

    print("[PASS] No duplicate room-night keys.")

    # Reconcile revenue
    original_revenue = source_df[
        "gross_amount"
    ].sum()

    expanded_revenue = df[
        "daily_gross_amount"
    ].sum()

    if abs(
        original_revenue - expanded_revenue
    ) > 0.000001:

        raise ValueError(
            "Revenue reconciliation failed."
        )

    print("[PASS] Revenue is preserved.")


# ==========================================
# 6. DATA STORAGE
# ==========================================

def save_room_nights(
    df: pd.DataFrame
) -> None:
    """Save room-night data in Parquet format."""

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = OUTPUT_DIR / "room_nights.parquet"

    temp_path = output_path.with_suffix(".tmp")

    df.to_parquet(
        temp_path,
        engine="pyarrow",
        compression="snappy",
        index=False
    )

    temp_path.replace(output_path)

    print(f"Dataset saved: {output_path}")


# ==========================================
# 7. MAIN
# ==========================================

def main() -> None:

    print("\n--- ROOM-NIGHT TRANSFORMATION ---")

    datasets = load_booking_data()

    joined_df = join_booking_data(datasets)

    room_nights_df = expand_room_nights(joined_df)

    validate_room_nights(
        room_nights_df,
        joined_df
    )

    save_room_nights(room_nights_df)

    print("\n--- DATASET SUMMARY ---")

    print(f"Room nights: {len(room_nights_df)}")

    print(
        f"Guest nights: "
        f"{room_nights_df['number_of_guests'].sum()}"
    )

    print(
        f"Gross revenue: "
        f"{room_nights_df['daily_gross_amount'].sum():,.2f} EUR"
    )

    print(
        f"First date: "
        f"{room_nights_df['date'].min()}"
    )

    print(
        f"Last date: "
        f"{room_nights_df['date'].max()}"
    )

    print("\n--- ROOM NIGHTS BY PROPERTY ---")

    print(
        room_nights_df.groupby("property_id").size()
    )

    print("\n--- TRANSFORMATION COMPLETED ---")


if __name__ == "__main__":
    main()