import argparse
import json
import logging
import time
from datetime import date
from pathlib import Path

import pandas as pd
import requests


# ==========================================
# 1. CONFIGURATION
# ==========================================

API_URL = "https://archive-api.open-meteo.com/v1/archive"

DEFAULT_LATITUDE = 45.45
DEFAULT_LONGITUDE = 8.62
DEFAULT_START_DATE = "2025-01-01"
DEFAULT_END_DATE = "2025-01-07"
DEFAULT_TIMEZONE = "Europe/Rome"

PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Original file paths
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "weather.json"

PROCESSED_PATH = (
    PROJECT_ROOT / "data" / "processed" / "weather.csv"
)

# Partitioned data directories
RAW_WEATHER_DIR = (
    PROJECT_ROOT / "data" / "raw" / "weather"
)

PROCESSED_WEATHER_DIR = (
    PROJECT_ROOT / "data" / "processed" / "weather"
)

# Logging configuration
LOG_PATH = PROJECT_ROOT / "logs" / "weather_pipeline.log"

logger = logging.getLogger(__name__)

# ==========================================
# 2. LOGGING CONFIGURATION
# ==========================================

def configure_logging(level: str = "INFO") -> None:
    """Configure console and file logging."""

    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=getattr(logging, level),
        format="%(asctime)s | %(levelname)s | %(message)s",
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
# 3. COMMAND LINE ARGUMENTS
# ==========================================

def parse_arguments() -> argparse.Namespace:
    """Parse command line arguments."""

    parser = argparse.ArgumentParser(
        description="Historical weather data ingestion pipeline."
    )

    parser.add_argument(
        "--latitude",
        type=float,
        default=DEFAULT_LATITUDE
    )

    parser.add_argument(
        "--longitude",
        type=float,
        default=DEFAULT_LONGITUDE
    )

    parser.add_argument(
        "--start-date",
        type=str,
        default=DEFAULT_START_DATE
    )

    parser.add_argument(
        "--end-date",
        type=str,
        default=DEFAULT_END_DATE
    )

    parser.add_argument(
        "--timezone",
        type=str,
        default=DEFAULT_TIMEZONE
    )

    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        default="INFO",
        help="Set the logging verbosity."
    )

    args = parser.parse_args()

    if not -90 <= args.latitude <= 90:
        parser.error("Latitude must be between -90 and 90.")

    if not -180 <= args.longitude <= 180:
        parser.error("Longitude must be between -180 and 180.")

    try:
        start = date.fromisoformat(args.start_date)
        end = date.fromisoformat(args.end_date)

        if (
            start.isoformat() != args.start_date
            or end.isoformat() != args.end_date
        ):
            raise ValueError

    except ValueError:
        parser.error("Dates must use the YYYY-MM-DD format.")

    if start > end:
        parser.error("Start date must not be after end date.")

    return args


def build_api_params(args: argparse.Namespace) -> dict:
    """Build the API request parameters."""

    return {
        "latitude": args.latitude,
        "longitude": args.longitude,
        "start_date": args.start_date,
        "end_date": args.end_date,
        "daily": [
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum"
        ],
        "timezone": args.timezone
    }


# ==========================================
# 4. DATA EXTRACTION
# ==========================================

def extract_weather_data(url: str, params: dict) -> dict:
    """Extract historical weather data from the Open-Meteo API."""

    logger.info("Sending request to Open-Meteo API.")
    logger.debug("API parameters: %s", params)

    response = requests.get(
        url,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    logger.info(
        "API request completed. HTTP status: %s",
        response.status_code
    )

    return response.json()


# ==========================================
# 5. RAW DATA STORAGE
# ==========================================

def save_raw_data(data: dict, path: Path) -> None:
    """Save the original API response as a JSON file."""

    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )

    logger.info("Raw weather data saved to: %s", path)


# ==========================================
# 6. DATA TRANSFORMATION
# ==========================================

def transform_weather_data(data: dict) -> pd.DataFrame:
    """Transform raw weather data into a structured DataFrame."""

    logger.info("Starting data transformation.")

    df = pd.DataFrame(data["daily"])

    df["time"] = pd.to_datetime(
        df["time"],
        format="%Y-%m-%d"
    )

    df = df.rename(columns={
        "time": "date",
        "temperature_2m_max": "temperature_max",
        "temperature_2m_min": "temperature_min",
        "precipitation_sum": "precipitation_mm"
    })

    logger.info(
        "Data transformation completed. Records: %s",
        len(df)
    )

    return df


# ==========================================
# 7. DATA EXPLORATION
# ==========================================

def explore_weather_data(df: pd.DataFrame) -> None:
    """Log dataset information and descriptive statistics."""

    logger.info(
        "Dataset dimensions: %s rows, %s columns.",
        df.shape[0],
        df.shape[1]
    )

    logger.debug("Data types:\n%s", df.dtypes)

    logger.debug(
        "Missing values:\n%s",
        df.isna().sum()
    )

    logger.debug(
        "Duplicate dates: %s",
        df["date"].duplicated().sum()
    )

    logger.debug(
        "Descriptive statistics:\n%s",
        df.describe()
    )

    logger.debug(
        "Weather data preview:\n%s",
        df.head(10)
    )


# ==========================================
# 8. DATA QUALITY VALIDATION
# ==========================================

def validate_weather_data(df: pd.DataFrame) -> None:
    """Validate weather data against predefined quality rules."""

    logger.info("Starting data quality validation.")

    if df.empty:
        raise ValueError("The dataset is empty.")

    logger.info("[PASS] Dataset is not empty.")

    if df.isna().any().any():
        raise ValueError("Missing values detected.")

    logger.info("[PASS] No missing values detected.")

    if df["date"].duplicated().any():
        raise ValueError("Duplicate dates detected.")

    logger.info("[PASS] No duplicate dates detected.")

    if (df["temperature_max"] < df["temperature_min"]).any():
        raise ValueError("Invalid temperature values detected.")

    logger.info("[PASS] Temperature values are consistent.")

    if (df["precipitation_mm"] < 0).any():
        raise ValueError("Negative precipitation values detected.")

    logger.info("[PASS] Precipitation values are valid.")

    logger.info("All data quality checks passed successfully.")


# ==========================================
# 9. PROCESSED DATA STORAGE
# ==========================================
def build_location_id(
    latitude: float,
    longitude: float
) -> str:
    """Create a unique identifier for a geographic location."""

    return f"{latitude}_{longitude}"

def build_raw_weather_path(
    latitude: float,
    longitude: float,
    start_date: str,
    end_date: str
) -> Path:
    """Build the raw weather file path."""

    location_id = build_location_id(
        latitude,
        longitude
    )

    filename = f"{start_date}_{end_date}.json"

    return (
        RAW_WEATHER_DIR
        / f"location={location_id}"
        / filename
    )    

def merge_weather_data(
    existing_df: pd.DataFrame,
    new_df: pd.DataFrame
) -> pd.DataFrame:
    """Merge existing and incoming weather records."""

    merged_df = pd.concat(
        [existing_df, new_df],
        ignore_index=True
    )

    merged_df = merged_df.drop_duplicates(
        subset=["date"],
        keep="last"
    )

    merged_df = merged_df.sort_values(
        by="date"
    ).reset_index(drop=True)

    return merged_df

def save_partitioned_weather_data(
    df: pd.DataFrame,
    base_path: Path,
    latitude: float,
    longitude: float
) -> None:
    """Save weather data using partitioning and upsert."""

    # Identify geographic location
    location_id = build_location_id(
        latitude,
        longitude
    )

    # Create a copy of the original DataFrame
    partitioned_df = df.copy()

    # Extract the year
    partitioned_df["year"] = partitioned_df["date"].dt.year

    # Process each annual partition
    for year, year_df in partitioned_df.groupby("year"):

        partition_path = (
            base_path
            / f"location={location_id}"
            / f"year={year}"
        )

        partition_path.mkdir(
            parents=True,
            exist_ok=True
        )

        file_path = partition_path / "weather.parquet"

        # Remove partition column
        year_df = year_df.drop(columns=["year"])

        year_df = year_df.reset_index(drop=True)

        # Check if the partition already exists
        if file_path.exists():

            existing_df = pd.read_parquet(file_path)

            logger.info(
                "Existing partition found: %s | %s",
                location_id,
                year
            )

            logger.info(
                "Existing records: %d",
                len(existing_df)
            )

            # Merge historical and incoming data
            final_df = merge_weather_data(
                existing_df,
                year_df
            )

        else:

            logger.info(
                "Creating new partition: %s | %s",
                location_id,
                year
            )

            final_df = year_df

        # Validate final dataset
        validate_weather_data(final_df)

        # Write to a temporary file
        temp_path = file_path.with_suffix(".tmp")

        final_df.to_parquet(
            temp_path,
            engine="pyarrow",
            compression="snappy",
            index=False
        )

        # Replace the final file
        temp_path.replace(file_path)

        logger.info(
            "Partition saved: %s | Records: %d",
            file_path,
            len(final_df)
        )    

def save_processed_data(df: pd.DataFrame, path: Path) -> None:
    """Save validated weather data in CSV and Parquet formats."""

    path.parent.mkdir(parents=True, exist_ok=True)

    # Save CSV file
    df.to_csv(
        path,
        index=False,
        encoding="utf-8"
    )

    logger.info("CSV weather data saved to: %s", path)

    # Define Parquet output path
    parquet_path = path.with_suffix(".parquet")

    # Save Parquet file
    df.to_parquet(
        parquet_path,
        engine="pyarrow",
        compression="snappy",
        index=False
    )

    logger.info("Parquet weather data saved to: %s", parquet_path)

    # Compare file sizes
    csv_size = path.stat().st_size
    parquet_size = parquet_path.stat().st_size

    logger.info("CSV file size: %.2f KB", csv_size / 1024)
    logger.info("Parquet file size: %.2f KB", parquet_size / 1024)

    reduction = (1 - parquet_size / csv_size) * 100

    logger.info("Parquet size reduction: %.2f%%", reduction)

# ==========================================
# MAIN PIPELINE
# ==========================================

def main() -> None:

    args = parse_arguments()

    configure_logging(args.log_level)

    start_time = time.perf_counter()

    logger.info("Weather pipeline started.")

    logger.info("Latitude: %s", args.latitude)
    logger.info("Longitude: %s", args.longitude)
    logger.info("Start date: %s", args.start_date)
    logger.info("End date: %s", args.end_date)
    logger.info("Timezone: %s", args.timezone)

    try:

        # 1. Build API parameters
        params = build_api_params(args)

        # 2. Extract weather data
        raw_data = extract_weather_data(
            API_URL,
            params
        )

        # 3. Build dynamic raw file path
        raw_path = build_raw_weather_path(
            args.latitude,
            args.longitude,
            args.start_date,
            args.end_date
        )

        # 4. Save raw data
        save_raw_data(
            raw_data,
            raw_path
        )

        # 5. Transform data
        df = transform_weather_data(raw_data)

        # 6. Explore data
        explore_weather_data(df)

        # 7. Validate data
        validate_weather_data(df)

        # 8. Save partitioned data with upsert
        save_partitioned_weather_data(
            df=df,
            base_path=PROCESSED_WEATHER_DIR,
            latitude=args.latitude,
            longitude=args.longitude
        )

        logger.info(
            "Total records processed: %d",
            len(df)
        )

        logger.info(
            "Weather pipeline completed successfully."
        )

    except Exception:

        logger.exception("Weather pipeline failed.")

        raise

    finally:

        elapsed_time = time.perf_counter() - start_time

        logger.info(
            "Pipeline execution time: %.2f seconds.",
            elapsed_time
        )


if __name__ == "__main__":
    main()