from pathlib import Path

import pandas as pd


# ==========================================
# 1. CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_PATH = (
    PROJECT_ROOT / "data" / "processed" / "weather.parquet"
)

OUTPUT_PATH = (
    PROJECT_ROOT / "data" / "processed" / "weather_partitioned"
)


# ==========================================
# 2. MAIN EXPERIMENT
# ==========================================

def main() -> None:

    # Read the original Parquet file
    df = pd.read_parquet(INPUT_PATH)

    # Extract the year from the date
    df["year"] = df["date"].dt.year

    print("\n--- RECORDS PER YEAR ---")
    print(df.groupby("year").size())

    # Create output directory
    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

    # Save the partitioned dataset
    df.to_parquet(
        OUTPUT_PATH,
        engine="pyarrow",
        compression="snappy",
        partition_cols=["year"],
        index=False
    )

    print("\n--- PARTITIONED DATASET CREATED ---")

    # Display generated Parquet files
    for path in sorted(OUTPUT_PATH.rglob("*.parquet")):

        size_kb = path.stat().st_size / 1024

        print(
            f"{path.relative_to(OUTPUT_PATH)} "
            f"| {size_kb:.2f} KB"
        )

    print("\n--- PARTITIONING COMPLETED ---")


if __name__ == "__main__":
    main()