from pathlib import Path
from statistics import median
from time import perf_counter

import pandas as pd


# ==========================================
# 1. CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATASET_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "weather_partitioned"
)

TARGET_YEAR = 2025

N_RUNS = 100


# ==========================================
# 2. QUERY FUNCTIONS
# ==========================================

def full_scan() -> pd.DataFrame:
    """Read the entire dataset and filter afterwards."""

    df = pd.read_parquet(DATASET_PATH)

    return df.loc[df["year"] == TARGET_YEAR]


def partition_pruning() -> pd.DataFrame:
    """Read only the required partition."""

    return pd.read_parquet(
        DATASET_PATH,
        filters=[("year", "==", TARGET_YEAR)]
    )


def optimized_query() -> pd.DataFrame:
    """Combine partition pruning and column pruning."""

    return pd.read_parquet(
        DATASET_PATH,
        filters=[("year", "==", TARGET_YEAR)],
        columns=["temperature_max"]
    )


# ==========================================
# 3. BENCHMARK FUNCTION
# ==========================================

def benchmark(function, n_runs=N_RUNS) -> float:

    execution_times = []

    for _ in range(n_runs):

        start = perf_counter()

        function()

        elapsed = perf_counter() - start

        execution_times.append(elapsed)

    return median(execution_times) * 1000


# ==========================================
# 4. MAIN EXPERIMENT
# ==========================================

def main() -> None:

    print("\n--- FULL DATASET SCAN ---")

    full_df = full_scan()

    print(f"Records returned: {len(full_df)}")

    print("\n--- PARTITION PRUNING ---")

    partition_df = partition_pruning()

    print(f"Records returned: {len(partition_df)}")

    print("\n--- OPTIMIZED QUERY ---")

    optimized_df = optimized_query()

    print(f"Records returned: {len(optimized_df)}")

    print(f"Columns returned: {list(optimized_df.columns)}")

    # Compare query results
    print("\n--- AVERAGE MAXIMUM TEMPERATURE ---")

    print(
        f"Full scan: "
        f"{full_df['temperature_max'].mean():.4f}"
    )

    print(
        f"Partition pruning: "
        f"{partition_df['temperature_max'].mean():.4f}"
    )

    print(
        f"Optimized query: "
        f"{optimized_df['temperature_max'].mean():.4f}"
    )

    # Benchmark query performance
    print("\n--- QUERY PERFORMANCE ---")

    print(f"Full scan:         {benchmark(full_scan):.4f} ms")

    print(
        f"Partition pruning: "
        f"{benchmark(partition_pruning):.4f} ms"
    )

    print(
        f"Optimized query:   "
        f"{benchmark(optimized_query):.4f} ms"
    )

    print("\n--- EXPERIMENT COMPLETED ---")


if __name__ == "__main__":
    main()