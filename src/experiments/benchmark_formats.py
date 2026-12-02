from pathlib import Path
from statistics import median
from time import perf_counter

import pandas as pd


# ==========================================
# 1. CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CSV_PATH = PROJECT_ROOT / "data" / "processed" / "weather.csv"

PARQUET_PATH = (
    PROJECT_ROOT / "data" / "processed" / "weather.parquet"
)

N_RUNS = 100


# ==========================================
# 2. BENCHMARK FUNCTION
# ==========================================

def benchmark(function, n_runs: int = N_RUNS) -> float:
    """Calculate the median execution time in milliseconds."""

    execution_times = []

    for _ in range(n_runs):

        start = perf_counter()

        function()

        elapsed = perf_counter() - start

        execution_times.append(elapsed)

    return median(execution_times) * 1000


# ==========================================
# 3. MAIN EXPERIMENT
# ==========================================

def main() -> None:

    print("\n--- FILE SIZE COMPARISON ---")

    print(f"CSV:     {CSV_PATH.stat().st_size / 1024:.2f} KB")

    print(
        f"Parquet: {PARQUET_PATH.stat().st_size / 1024:.2f} KB"
    )

    # Read both datasets
    csv_df = pd.read_csv(CSV_PATH)

    parquet_df = pd.read_parquet(PARQUET_PATH)

    print("\n--- DATA TYPE COMPARISON ---")

    print("\nCSV data types:")
    print(csv_df.dtypes)

    print("\nParquet data types:")
    print(parquet_df.dtypes)

    # Benchmark full dataset reading
    csv_time = benchmark(
        lambda: pd.read_csv(CSV_PATH)
    )

    parquet_time = benchmark(
        lambda: pd.read_parquet(PARQUET_PATH)
    )

    print("\n--- FULL DATASET READING ---")

    print(f"CSV:     {csv_time:.4f} ms")
    print(f"Parquet: {parquet_time:.4f} ms")

    # Benchmark reading a single column
    csv_column_time = benchmark(
        lambda: pd.read_csv(
            CSV_PATH,
            usecols=["temperature_max"]
        )
    )

    parquet_column_time = benchmark(
        lambda: pd.read_parquet(
            PARQUET_PATH,
            columns=["temperature_max"]
        )
    )

    print("\n--- SINGLE COLUMN READING ---")

    print(f"CSV:     {csv_column_time:.4f} ms")
    print(f"Parquet: {parquet_column_time:.4f} ms")

    print("\n--- BENCHMARK COMPLETED ---")


if __name__ == "__main__":
    main()