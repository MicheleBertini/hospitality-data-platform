import logging
from pathlib import Path
from time import perf_counter

from src.database.connection import get_connection

from src.database.load_staging import (
    load_datasets,
    truncate_staging_tables,
    copy_dataset,
    validate_loaded_data
)


# ==========================================
# 1. CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SQL_DIR = PROJECT_ROOT / "sql"

LOG_PATH = (
    PROJECT_ROOT
    / "logs"
    / "database_pipeline.log"
)

logger = logging.getLogger(__name__)


# ==========================================
# 2. LOGGING
# ==========================================

def configure_logging() -> None:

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
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(
                LOG_PATH,
                encoding="utf-8"
            )
        ]
    )


# ==========================================
# 3. SQL SCRIPT EXECUTION
# ==========================================

def read_sql_script(filename: str) -> str:
    """Read a SQL script from the SQL directory."""

    path = SQL_DIR / filename

    if not path.exists():

        raise FileNotFoundError(
            f"SQL script not found: {path}"
        )

    return path.read_text(
        encoding="utf-8-sig"
    )


def execute_sql_script(
    cursor,
    filename: str
) -> list:
    """Execute a SQL script and collect its results."""

    logger.info(
        "Executing SQL script: %s",
        filename
    )

    script = read_sql_script(filename)

    cursor.execute(
        script,
        prepare=False
    )

    results = []

    for result_cursor in cursor.results():

        if result_cursor.description is not None:

            columns = [
                column.name
                for column in result_cursor.description
            ]

            rows = result_cursor.fetchall()

            results.append({
                "columns": columns,
                "rows": rows
            })

    return results


# ==========================================
# 4. STAGING DATA QUALITY
# ==========================================

def validate_staging(cursor, datasets) -> None:

    results = execute_sql_script(
        cursor,
        "04_validate_staging.sql"
    )

    if len(results) != 9:

        raise ValueError(
            "Expected 9 staging validation results."
        )

    check_names = [
        "Record Counts",
        "Completeness Checks",
        "Primary Key Duplicates",
        "Referential Integrity",
        "Business Rules",
        "Cross-table Consistency",
        "Booking Reconciliation",
        "Overlapping Bookings",
        "Financial Summary"
    ]

    expected_counts = {
        name: len(df)
        for name, df in datasets.items()
    }

    actual_counts = dict(
        results[0]["rows"]
    )

    if actual_counts != expected_counts:

        raise ValueError(
            "Staging record counts do not match."
        )

    logger.info(
        "[PASS] Record Counts"
    )

    # Sections 2 to 8

    for index in range(1, 8):

        rows = results[index]["rows"]

        if not rows:

            raise ValueError(
                f"Empty validation result: "
                f"{check_names[index]}"
            )

        for check_name, invalid_records in rows:

            if invalid_records != 0:

                raise ValueError(
                    f"{check_name}: "
                    f"{invalid_records} anomalies detected."
                )

        logger.info(
            "[PASS] %s",
            check_names[index]
        )

    # Section 9: financial summary

    summary_rows = results[8]["rows"]

    if len(summary_rows) != 1:

        raise ValueError(
            "Unexpected financial summary."
        )

    summary = dict(
        zip(
            results[8]["columns"],
            summary_rows[0]
        )
    )

    if any(
        value is None
        for value in summary.values()
    ):

        raise ValueError(
            "Missing financial summary values."
        )

    if (
        summary["total_gross_amount"]
        - summary["total_tax_amount"]
        != summary["total_net_amount"]
    ):

        raise ValueError(
            "Financial totals do not reconcile."
        )

    logger.info(
        "[PASS] Financial Summary"
    )

    for name, value in summary.items():

        logger.info(
            "%s: %s",
            name,
            value
        )


# ==========================================
# 5. CORE UPSERT
# ==========================================

def upsert_core(cursor) -> None:

    execute_sql_script(
        cursor,
        "05_upsert_core.sql"
    )

    logger.info(
        "Core upsert completed."
    )


# ==========================================
# 6. CORE RECONCILIATION
# ==========================================

def validate_core(cursor, datasets) -> None:

    results = execute_sql_script(
        cursor,
        "06_validate_core.sql"
    )

    if len(results) != 4:

        raise ValueError(
            "Expected 4 core validation results."
        )

    # Section 1: record counts

    count_rows = results[0]["rows"]

    expected_counts = {
        name: len(df)
        for name, df in datasets.items()
    }

    actual_counts = {}

    for row in count_rows:

        (
            dataset,
            staging_records,
            core_records,
            difference,
            status
        ) = row

        if (
            difference != 0
            or status != "PASS"
            or staging_records != core_records
        ):

            raise ValueError(
                f"Record count mismatch: {dataset}"
            )

        actual_counts[dataset] = core_records

    if actual_counts != expected_counts:

        raise ValueError(
            "Core counts do not match source datasets."
        )

    logger.info(
        "[PASS] Record Count Reconciliation"
    )

    # Sections 2 and 3: EXCEPT ALL

    comparison_names = [
        "Staging EXCEPT ALL Core",
        "Core EXCEPT ALL Staging"
    ]

    for index in range(1, 3):

        rows = results[index]["rows"]

        differences = dict(rows)

        if (
            set(differences) != set(expected_counts)
            or any(
                value != 0
                for value in differences.values()
            )
        ):

            raise ValueError(
                f"Data reconciliation failed: "
                f"{comparison_names[index - 1]}"
            )

        logger.info(
            "[PASS] %s",
            comparison_names[index - 1]
        )

    # Section 4: financial reconciliation

    rows = results[3]["rows"]

    if len(rows) != 1 or len(rows[0]) != 6:

        raise ValueError(
            "Unexpected financial reconciliation result."
        )

    financial_differences = rows[0]

    if any(
        value != 0
        for value in financial_differences
    ):

        raise ValueError(
            "Financial reconciliation failed."
        )

    logger.info(
        "[PASS] Financial Reconciliation"
    )


# ==========================================
# 7. MAIN PIPELINE
# ==========================================

def main() -> None:

    configure_logging()

    start_time = perf_counter()

    logger.info(
        "DATABASE PIPELINE STARTED"
    )

    try:

        # STEP 1: Extract

        logger.info(
            "STEP 1 - Extract Parquet datasets"
        )

        datasets = load_datasets()

        total_records = sum(
            len(df)
            for df in datasets.values()
        )

        # SINGLE DATABASE TRANSACTION

        with get_connection() as connection:

            with connection.cursor() as cursor:

                # STEP 2: Load staging

                logger.info(
                    "STEP 2 - Load staging tables"
                )

                truncate_staging_tables(cursor)

                for name, df in datasets.items():

                    copy_dataset(
                        cursor,
                        df,
                        name
                    )

                validate_loaded_data(
                    cursor,
                    datasets
                )

                # STEP 3: Validate staging

                logger.info(
                    "STEP 3 - Validate staging"
                )

                validate_staging(
                    cursor,
                    datasets
                )

                # STEP 4: Upsert core

                logger.info(
                    "STEP 4 - Upsert core"
                )

                upsert_core(cursor)

                # STEP 5: Validate core

                logger.info(
                    "STEP 5 - Validate core"
                )

                validate_core(
                    cursor,
                    datasets
                )

        # COMMIT completed successfully

        logger.info(
            "Transaction committed successfully."
        )

        logger.info(
            "Total datasets: %s",
            len(datasets)
        )

        logger.info(
            "Total records processed: %s",
            total_records
        )

        logger.info(
            "DATABASE PIPELINE COMPLETED"
        )

    except Exception:

        logger.exception(
            "DATABASE PIPELINE FAILED"
        )

        raise

    finally:

        elapsed_time = (
            perf_counter() - start_time
        )

        logger.info(
            "Execution time: %.2f seconds",
            elapsed_time
        )


if __name__ == "__main__":
    main()