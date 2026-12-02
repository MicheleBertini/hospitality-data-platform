import logging
from pathlib import Path

import pandas as pd


# ==========================================
# 1. CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DIR = PROJECT_ROOT / "data" / "raw" / "bookings"

PROCESSED_DIR = (
    PROJECT_ROOT / "data" / "processed" / "bookings"
)

LOG_PATH = (
    PROJECT_ROOT / "logs" / "booking_pipeline.log"
)

DATASETS = [
    "properties",
    "rooms",
    "bookings",
    "booking_rooms"
]

REQUIRED_COLUMNS = {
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
    ]
}

logger = logging.getLogger(__name__)


# ==========================================
# 2. LOGGING
# ==========================================

def configure_logging() -> None:
    """Configure console and file logging."""

    LOG_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(
                LOG_PATH,
                encoding="utf-8"
            )
        ]
    )


# ==========================================
# 3. DATA EXTRACTION
# ==========================================

def extract_booking_data() -> dict[str, pd.DataFrame]:
    """Load all raw booking datasets."""

    datasets = {}

    for dataset_name in DATASETS:

        file_path = RAW_DIR / f"{dataset_name}.csv"

        logger.info(
            "Loading dataset: %s",
            dataset_name
        )

        if not file_path.is_file():

            raise FileNotFoundError(
                f"Dataset not found: {file_path}"
            )

        df = pd.read_csv(file_path)

        datasets[dataset_name] = df

        logger.info(
            "Dataset loaded: %s | Rows: %d | Columns: %d",
            dataset_name,
            len(df),
            len(df.columns)
        )

    return datasets


# ==========================================
# 4. SCHEMA VALIDATION
# ==========================================

def validate_schema(
    df: pd.DataFrame,
    dataset_name: str
) -> None:
    """Validate required dataset columns."""

    required_columns = REQUIRED_COLUMNS[dataset_name]

    missing_columns = (
        set(required_columns) - set(df.columns)
    )

    if missing_columns:

        raise ValueError(
            f"{dataset_name}: "
            f"Missing columns: {sorted(missing_columns)}"
        )

    if df.empty:

        raise ValueError(
            f"{dataset_name}: Dataset is empty."
        )

    logger.info(
        "[PASS] Schema validation: %s",
        dataset_name
    )


# ==========================================
# 5. DATA TRANSFORMATION
# ==========================================

def transform_booking_data(
    datasets: dict[str, pd.DataFrame]
) -> dict[str, pd.DataFrame]:
    """Standardise booking dataset data types."""

    transformed = {
        name: df.copy()
        for name, df in datasets.items()
    }

    bookings = transformed["bookings"]

    # Convert dates
    bookings["check_in"] = pd.to_datetime(
        bookings["check_in"],
        format="%Y-%m-%d",
        errors="raise"
    )

    bookings["check_out"] = pd.to_datetime(
        bookings["check_out"],
        format="%Y-%m-%d",
        errors="raise"
    )

    # Standardise integer columns
    integer_columns = {
        "rooms": [
            "max_guests"
        ],
        "bookings": [
            "number_of_guests",
            "number_of_nights"
        ],
        "booking_rooms": [
            "number_of_guests"
        ]
    }

    for dataset_name, columns in integer_columns.items():

        for column in columns:

            values = pd.to_numeric(
                transformed[dataset_name][column],
                errors="raise"
            )

            if ((values.dropna() % 1) != 0).any():

                raise ValueError(
                    f"{dataset_name}.{column}: "
                    "Non-integer values detected."
                )

            transformed[dataset_name][column] = (
                values.astype("Int64")
            )

    # Standardise financial columns
    financial_columns = {
        "rooms": [
            "base_price"
        ],
        "bookings": [
            "gross_amount",
            "tax_amount",
            "net_amount"
        ],
        "booking_rooms": [
            "gross_amount"
        ]
    }

    for dataset_name, columns in financial_columns.items():

        for column in columns:

            transformed[dataset_name][column] = (
                pd.to_numeric(
                    transformed[dataset_name][column],
                    errors="raise"
                ).astype("float64")
            )

    # Standardise nullable text columns
    bookings["notes"] = bookings["notes"].astype("string")

    bookings["b_flag"] = bookings["b_flag"].astype("string")

    logger.info("Data transformation completed.")

    return transformed


# ==========================================
# 6. PRIMARY KEY VALIDATION
# ==========================================

def validate_primary_key(
    df: pd.DataFrame,
    columns: list[str],
    dataset_name: str
) -> None:
    """Validate primary key uniqueness and completeness."""

    if df[columns].isna().any().any():

        raise ValueError(
            f"{dataset_name}: "
            f"Null primary key values detected."
        )

    if df.duplicated(subset=columns).any():

        raise ValueError(
            f"{dataset_name}: "
            f"Duplicate primary key values detected."
        )

    logger.info(
        "[PASS] Primary key validation: %s | %s",
        dataset_name,
        columns
    )


# ==========================================
# 7. FOREIGN KEY VALIDATION
# ==========================================

def validate_foreign_key(
    child_df: pd.DataFrame,
    parent_df: pd.DataFrame,
    child_column: str,
    parent_column: str,
    relationship_name: str
) -> None:
    """Validate referential integrity between datasets."""

    if child_df[child_column].isna().any():

        raise ValueError(
            f"{relationship_name}: "
            "Null foreign key values detected."
        )

    invalid_records = child_df.loc[
        ~child_df[child_column].isin(
            parent_df[parent_column]
        )
    ]

    if not invalid_records.empty:

        raise ValueError(
            f"{relationship_name}: "
            f"{len(invalid_records)} invalid foreign keys."
        )

    logger.info(
        "[PASS] Foreign key validation: %s",
        relationship_name
    )


# ==========================================
# 8. RELATIONAL INTEGRITY
# ==========================================

def validate_relational_integrity(
    datasets: dict[str, pd.DataFrame]
) -> None:
    """Validate primary and foreign keys."""

    properties = datasets["properties"]

    rooms = datasets["rooms"]

    bookings = datasets["bookings"]

    booking_rooms = datasets["booking_rooms"]

    # Primary keys

    validate_primary_key(
        properties,
        ["property_id"],
        "properties"
    )

    validate_primary_key(
        rooms,
        ["room_id"],
        "rooms"
    )

    validate_primary_key(
        bookings,
        ["booking_id"],
        "bookings"
    )

    validate_primary_key(
        booking_rooms,
        ["booking_id", "room_id"],
        "booking_rooms"
    )

    # Foreign keys

    validate_foreign_key(
        rooms,
        properties,
        "property_id",
        "property_id",
        "rooms -> properties"
    )

    validate_foreign_key(
        bookings,
        properties,
        "property_id",
        "property_id",
        "bookings -> properties"
    )

    validate_foreign_key(
        booking_rooms,
        bookings,
        "booking_id",
        "booking_id",
        "booking_rooms -> bookings"
    )

    validate_foreign_key(
        booking_rooms,
        rooms,
        "room_id",
        "room_id",
        "booking_rooms -> rooms"
    )

    logger.info(
        "All primary and foreign key checks passed."
    )

# ==========================================
# 9. BUSINESS RULE VALIDATION
# ==========================================

def validate_business_rules(
    datasets: dict[str, pd.DataFrame]
) -> None:
    """Validate hospitality business rules."""

    properties = datasets["properties"]

    rooms = datasets["rooms"]

    bookings = datasets["bookings"]

    booking_rooms = datasets["booking_rooms"]

    logger.info("Starting business rule validation.")

    # --------------------------------------
    # 1. Missing values
    # --------------------------------------

    nullable_columns = {
        "notes",
        "b_flag"
    }

    for dataset_name, df in datasets.items():

        mandatory_columns = [
            column
            for column in REQUIRED_COLUMNS[dataset_name]
            if column not in nullable_columns
        ]

        if df[mandatory_columns].isna().any().any():

            raise ValueError(
                f"{dataset_name}: Missing mandatory values."
            )

    logger.info("[PASS] No missing mandatory values.")

    # --------------------------------------
    # 2. Booking channels
    # --------------------------------------

    valid_channels = [
        "Airbnb",
        "Booking",
        "Google"
    ]

    if not bookings["booking_channel"].isin(
        valid_channels
    ).all():

        raise ValueError(
            "Invalid booking channels detected."
        )

    logger.info("[PASS] Booking channels are valid.")

    # --------------------------------------
    # 3. Check-in and check-out
    # --------------------------------------

    if (
        bookings["check_out"] <= bookings["check_in"]
    ).any():

        raise ValueError(
            "Invalid check-in or check-out dates."
        )

    logger.info("[PASS] Stay dates are valid.")

    # --------------------------------------
    # 4. Number of nights
    # --------------------------------------

    calculated_nights = (
        bookings["check_out"] - bookings["check_in"]
    ).dt.days

    if (
        calculated_nights != bookings["number_of_nights"]
    ).any():

        raise ValueError(
            "Inconsistent number of nights."
        )

    logger.info("[PASS] Number of nights is consistent.")

    # --------------------------------------
    # 5. Geographic coordinates
    # --------------------------------------

    if not properties["latitude"].between(
        -90, 90
    ).all():

        raise ValueError("Invalid latitude values.")

    if not properties["longitude"].between(
        -180, 180
    ).all():

        raise ValueError("Invalid longitude values.")

    logger.info("[PASS] Geographic coordinates are valid.")

    # --------------------------------------
    # 6. Join bookings and room information
    # --------------------------------------

    detailed_bookings = booking_rooms.merge(
        rooms,
        on="room_id",
        how="left",
        validate="many_to_one"
    )

    detailed_bookings = detailed_bookings.merge(
        bookings[
            [
                "booking_id",
                "property_id",
                "check_in",
                "check_out"
            ]
        ],
        on="booking_id",
        how="left",
        suffixes=("_room", "_booking"),
        validate="many_to_one"
    )

    # --------------------------------------
    # 7. Room capacity
    # --------------------------------------

    if (rooms["max_guests"] <= 0).any():

        raise ValueError(
            "Invalid room capacity."
        )

    if (
        detailed_bookings["number_of_guests"] <= 0
    ).any():

        raise ValueError(
            "Invalid number of room guests."
        )

    if (
        detailed_bookings["number_of_guests"]
        > detailed_bookings["max_guests"]
    ).any():

        raise ValueError(
            "Room capacity exceeded."
        )

    logger.info("[PASS] Room capacity is respected.")

    # --------------------------------------
    # 8. Property consistency
    # --------------------------------------

    if (
        detailed_bookings["property_id_room"]
        != detailed_bookings["property_id_booking"]
    ).any():

        raise ValueError(
            "Rooms assigned to incorrect properties."
        )

    logger.info("[PASS] Room and property assignments match.")

    # --------------------------------------
    # 9. Booking completeness
    # --------------------------------------

    if not bookings["booking_id"].isin(
        booking_rooms["booking_id"]
    ).all():

        raise ValueError(
            "Bookings without assigned rooms detected."
        )

    logger.info("[PASS] Every booking has assigned rooms.")

    # --------------------------------------
    # 10. Aggregate room-level data
    # --------------------------------------

    room_totals = booking_rooms.groupby(
        "booking_id",
        as_index=False
    ).agg(
        calculated_guests=("number_of_guests", "sum"),
        calculated_gross=("gross_amount", "sum")
    )

    reconciled_bookings = bookings.merge(
        room_totals,
        on="booking_id",
        how="left",
        validate="one_to_one"
    )

    # --------------------------------------
    # 11. Guest reconciliation
    # --------------------------------------

    if (
        reconciled_bookings["number_of_guests"]
        != reconciled_bookings["calculated_guests"]
    ).any():

        raise ValueError(
            "Guest reconciliation failed."
        )

    logger.info("[PASS] Guest totals are consistent.")

    # --------------------------------------
    # 12. Revenue reconciliation
    # --------------------------------------

    revenue_difference = (
        reconciled_bookings["gross_amount"]
        - reconciled_bookings["calculated_gross"]
    ).abs()

    if (revenue_difference > 0.000001).any():

        raise ValueError(
            "Gross revenue reconciliation failed."
        )

    logger.info("[PASS] Gross revenue totals are consistent.")

    # --------------------------------------
    # 13. Financial validity
    # --------------------------------------

    financial_columns = {
        "rooms": ["base_price"],
        "bookings": [
            "gross_amount",
            "tax_amount",
            "net_amount"
        ],
        "booking_rooms": ["gross_amount"]
    }

    for dataset_name, columns in financial_columns.items():

        amounts = datasets[dataset_name][columns]

        if amounts.isin(
            [float("inf"), float("-inf")]
        ).any().any():

            raise ValueError(
                f"{dataset_name}: Non-finite amounts detected."
            )

        if (amounts < 0).any().any():

            raise ValueError(
                f"{dataset_name}: Negative amounts detected."
            )

    if (
        bookings["tax_amount"] > bookings["gross_amount"]
    ).any():

        raise ValueError(
            "Taxes exceed gross booking amount."
        )

    logger.info("[PASS] Financial amounts are valid.")

    # --------------------------------------
    # 14. Net amount consistency
    # --------------------------------------

    calculated_net = (
        bookings["gross_amount"]
        - bookings["tax_amount"]
    )

    net_difference = (
        calculated_net - bookings["net_amount"]
    ).abs()

    if (net_difference > 0.000001).any():

        raise ValueError(
            "Inconsistent net booking amounts."
        )

    logger.info("[PASS] Net amounts are consistent.")

    # --------------------------------------
    # 15. B flag validation
    # --------------------------------------

    non_null_flags = bookings["b_flag"].dropna()

    if not non_null_flags.isin(["X"]).all():

        raise ValueError(
            "Invalid B flag values."
        )

    flagged_bookings = bookings.loc[
        bookings["b_flag"] == "X"
    ]

    if (
        flagged_bookings["tax_amount"] != 0
    ).any():

        raise ValueError(
            "Bookings with B flag X must have zero taxes."
        )

    logger.info("[PASS] B flag rules are respected.")

    # --------------------------------------
    # 16. Overbooking validation
    # --------------------------------------

    ordered_bookings = detailed_bookings.sort_values(
        ["room_id", "check_in", "check_out"]
    ).copy()

    ordered_bookings["previous_max_check_out"] = (
        ordered_bookings.groupby("room_id")["check_out"]
        .transform(
            lambda dates: dates.cummax().shift(1)
        )
    )

    overlapping_bookings = ordered_bookings.loc[
        ordered_bookings["check_in"]
        < ordered_bookings["previous_max_check_out"]
    ]

    if not overlapping_bookings.empty:

        raise ValueError(
            f"Overbooking detected: "
            f"{len(overlapping_bookings)} conflicting records."
        )

    logger.info("[PASS] No overlapping room bookings.")

    logger.info(
        "All business rule validations passed."
    )

# ==========================================
# 10. SILVER LAYER STORAGE
# ==========================================

def save_processed_data(
    datasets: dict[str, pd.DataFrame]
) -> None:
    """Save validated booking datasets in Parquet format."""

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    logger.info("Starting Silver Layer storage.")

    for dataset_name, df in datasets.items():

        output_path = (
            PROCESSED_DIR / f"{dataset_name}.parquet"
        )

        temp_path = output_path.with_suffix(".tmp")

        # Write the validated dataset
        df.to_parquet(
            temp_path,
            engine="pyarrow",
            compression="snappy",
            index=False
        )

        # Replace the existing file
        temp_path.replace(output_path)

        # Calculate file sizes
        raw_path = RAW_DIR / f"{dataset_name}.csv"

        raw_size = raw_path.stat().st_size

        processed_size = output_path.stat().st_size

        size_reduction = (
            1 - processed_size / raw_size
        ) * 100

        logger.info(
            "Dataset saved: %s",
            output_path
        )

        logger.info(
            "%s | Records: %d | "
            "CSV: %.2f KB | Parquet: %.2f KB | "
            "Size reduction: %.2f%%",
            dataset_name,
            len(df),
            raw_size / 1024,
            processed_size / 1024,
            size_reduction
        )

    logger.info("Silver Layer storage completed.")

# ==========================================
# 11. MAIN PIPELINE
# ==========================================

def main() -> None:

    configure_logging()

    logger.info("Booking pipeline started.")

    try:

        # 1. Extract
        datasets = extract_booking_data()

        # 2. Validate schemas
        for dataset_name, df in datasets.items():

            validate_schema(
                df,
                dataset_name
            )

        # 3. Transform
        datasets = transform_booking_data(
            datasets
        )

        # 4. Validate primary and foreign keys
        validate_relational_integrity(
            datasets
        )

        # 5. Validate business rules
        validate_business_rules(
            datasets
        )

        # 6. Save validated datasets
        save_processed_data(
            datasets
        )

        # 7. Dataset summary
        logger.info("--- DATASET SUMMARY ---")

        for dataset_name, df in datasets.items():

            logger.info(
                "%s | Records: %d",
                dataset_name,
                len(df)
            )

        logger.info(
            "Booking pipeline completed successfully."
        )

    except Exception:

        logger.exception("Booking pipeline failed.")

        raise


if __name__ == "__main__":
    main()
