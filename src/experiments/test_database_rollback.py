from src.database.connection import get_connection

from src.database.load_staging import (
    load_datasets,
    truncate_staging_tables,
    copy_dataset
)

from src.database.run_pipeline import (
    configure_logging,
    validate_staging,
    validate_core
)


def main() -> None:

    configure_logging()

    print("\n--- DATABASE ROLLBACK TEST ---")

    # 1. Load original datasets

    datasets = load_datasets()

    # 2. Introduce an invalid booking value in memory

    bookings = datasets["bookings"].copy()

    booking_index = bookings.index[0]

    original_guests = bookings.loc[
        booking_index,
        "number_of_guests"
    ]

    bookings.loc[
        booking_index,
        "number_of_guests"
    ] = -5

    datasets["bookings"] = bookings

    print("\nSimulated data anomaly:")

    print(f"Original guests: {original_guests}")
    print("Invalid guests: -5")

    # 3. Attempt to load invalid data

    try:

        with get_connection() as connection:

            with connection.cursor() as cursor:

                truncate_staging_tables(cursor)

                for name, df in datasets.items():

                    copy_dataset(
                        cursor,
                        df,
                        name
                    )

                validate_staging(
                    cursor,
                    datasets
                )

                # Prevent a commit if validation fails
                # to detect the simulated anomaly.

                raise RuntimeError(
                    "TEST FAILED: anomaly was not detected."
                )

    except ValueError as error:

        if "Invalid booking guests:" not in str(error):
            raise

        print("\nExpected validation error:")

        print(error)

        print("\nTransaction rolled back.")

    # 4. Verify database consistency

    original_datasets = load_datasets()

    with get_connection() as connection:

        with connection.cursor() as cursor:

            validate_staging(
                cursor,
                original_datasets
            )

            validate_core(
                cursor,
                original_datasets
            )

    print("\n--- ROLLBACK TEST PASSED ---")

    print("Previous staging data restored.")
    print("Core data remains consistent.")


if __name__ == "__main__":
    main()