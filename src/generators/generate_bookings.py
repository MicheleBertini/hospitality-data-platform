import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd


# ==========================================
# 1. CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = (
    PROJECT_ROOT / "data" / "raw" / "bookings"
)

RANDOM_SEED = 42

START_DATE = "2020-01-01"
END_DATE = "2025-12-31"

BOOKING_CHANNELS = [
    "Airbnb",
    "Booking",
    "Google"
]

CHANNEL_WEIGHTS = [
    0.40,
    0.40,
    0.20
]

SYNTHETIC_SURNAMES = [
    "Rossi",
    "Bianchi",
    "Verdi",
    "Ferrari",
    "Romano",
    "Gallo",
    "Costa",
    "Conti",
    "Ricci",
    "Marino",
    "Smith",
    "Johnson",
    "Brown",
    "Martin",
    "Dubois",
    "Muller",
    "Schmidt",
    "Garcia",
    "Lopez",
    "Silva"
]

SEASONAL_PROBABILITY = {
    1: 0.35,
    2: 0.35,
    3: 0.45,
    4: 0.60,
    5: 0.70,
    6: 0.75,
    7: 0.85,
    8: 0.90,
    9: 0.75,
    10: 0.60,
    11: 0.40,
    12: 0.55
}

# Synthetic tax amounts entered independently
# of the gross booking amount.
TAX_VALUES = [
    0.00,
    5.00,
    10.00,
    15.00,
    20.00,
    25.00,
    30.00,
    40.00,
    50.00
]

rng = random.Random(RANDOM_SEED)


# ==========================================
# 2. PROPERTY CONFIGURATION
# ==========================================

PROPERTY_CONFIG = [
    {
        "property_id": "P001",
        "property_name": "Country House",
        "city": "Novara",
        "latitude": 45.45,
        "longitude": 8.62,
        "number_of_rooms": 3
    },
    {
        "property_id": "P002",
        "property_name": "Garden Residence",
        "city": "Novara",
        "latitude": 45.45,
        "longitude": 8.62,
        "number_of_rooms": 4
    },
    {
        "property_id": "P003",
        "property_name": "Rural Retreat",
        "city": "Novara",
        "latitude": 45.45,
        "longitude": 8.62,
        "number_of_rooms": 2
    },
    {
        "property_id": "P004",
        "property_name": "Urban Stay",
        "city": "Milan",
        "latitude": 45.46,
        "longitude": 9.19,
        "number_of_rooms": 5
    },
    {
        "property_id": "P005",
        "property_name": "City Residence",
        "city": "Milan",
        "latitude": 45.46,
        "longitude": 9.19,
        "number_of_rooms": 6
    }
]


# ==========================================
# 3. PROPERTY GENERATION
# ==========================================

def generate_properties() -> pd.DataFrame:
    """Generate synthetic property master data."""

    df = pd.DataFrame(PROPERTY_CONFIG)

    return df.drop(columns=["number_of_rooms"])


# ==========================================
# 4. ROOM GENERATION
# ==========================================

def generate_rooms() -> pd.DataFrame:
    """Generate synthetic rooms for each property."""

    records = []

    for property_data in PROPERTY_CONFIG:

        property_id = property_data["property_id"]

        number_of_rooms = property_data["number_of_rooms"]

        for room_number in range(1, number_of_rooms + 1):

            room_id = f"{property_id}_R{room_number:02d}"

            room_name = chr(64 + room_number)

            max_guests = rng.randint(2, 4)

            base_price = rng.randint(50, 150)

            records.append({
                "room_id": room_id,
                "property_id": property_id,
                "room_name": room_name,
                "max_guests": max_guests,
                "base_price": base_price
            })

    return pd.DataFrame(records)


# ==========================================
# 5. DATE UTILITIES
# ==========================================

def get_stay_dates(
    check_in: date,
    check_out: date
) -> list:
    """Return all occupied dates, excluding check-out."""

    number_of_nights = (check_out - check_in).days

    return [
        check_in + timedelta(days=i)
        for i in range(number_of_nights)
    ]


def generate_stay_length() -> int:
    """Generate a realistic length of stay."""

    return rng.choices(
        population=[1, 2, 3, 4, 5, 6, 7, 10, 14],
        weights=[20, 30, 20, 10, 7, 4, 5, 3, 1],
        k=1
    )[0]


# ==========================================
# 6. ROOM AVAILABILITY
# ==========================================

def get_available_rooms(
    property_rooms: list,
    occupancy: dict,
    stay_dates: list
) -> list:
    """Identify rooms available for the entire stay."""

    available_rooms = []

    for room in property_rooms:

        room_id = room["room_id"]

        occupied_dates = occupancy[room_id]

        is_available = all(
            stay_date not in occupied_dates
            for stay_date in stay_dates
        )

        if is_available:

            available_rooms.append(room)

    return available_rooms


# ==========================================
# 7. BOOKING GENERATION
# ==========================================

def generate_bookings(
    properties_df: pd.DataFrame,
    rooms_df: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Generate bookings and room-level associations."""

    booking_records = []

    booking_room_records = []

    booking_counter = 1

    start_date = date.fromisoformat(START_DATE)

    end_date = date.fromisoformat(END_DATE)

    # Track occupied dates for each room
    occupancy = {
        room_id: set()
        for room_id in rooms_df["room_id"]
    }

    for property_data in properties_df.to_dict("records"):

        property_id = property_data["property_id"]

        property_rooms = rooms_df.loc[
            rooms_df["property_id"] == property_id
        ].to_dict("records")

        current_date = start_date

        while current_date <= end_date:

            probability = SEASONAL_PROBABILITY[
                current_date.month
            ]

            # Determine whether a booking is generated
            if rng.random() >= probability:

                current_date += timedelta(days=1)

                continue

            number_of_nights = generate_stay_length()

            check_in = current_date

            check_out = (
                check_in
                + timedelta(days=number_of_nights)
            )

            # Keep all occupied nights inside the period
            if check_out > end_date + timedelta(days=1):

                current_date += timedelta(days=1)

                continue

            stay_dates = get_stay_dates(
                check_in,
                check_out
            )

            available_rooms = get_available_rooms(
                property_rooms,
                occupancy,
                stay_dates
            )

            if not available_rooms:

                current_date += timedelta(days=1)

                continue

            # Determine how many rooms are booked
            requested_rooms = rng.choices(
                population=[1, 2, 3, 4, 5, 6],
                weights=[65, 20, 8, 4, 2, 1],
                k=1
            )[0]

            number_of_rooms = min(
                requested_rooms,
                len(available_rooms)
            )

            selected_rooms = rng.sample(
                available_rooms,
                number_of_rooms
            )

            booking_id = f"BK{booking_counter:07d}"

            guest_surname = rng.choice(
                SYNTHETIC_SURNAMES
            )

            booking_channel = rng.choices(
                BOOKING_CHANNELS,
                weights=CHANNEL_WEIGHTS,
                k=1
            )[0]

            total_guests = 0

            gross_amount = 0.0

            # Generate individual room records
            for room in selected_rooms:

                room_id = room["room_id"]

                room_guests = rng.randint(
                    1,
                    room["max_guests"]
                )

                room_gross = round(
                    room["base_price"] * number_of_nights,
                    2
                )

                booking_room_records.append({
                    "booking_id": booking_id,
                    "room_id": room_id,
                    "number_of_guests": room_guests,
                    "gross_amount": room_gross
                })

                total_guests += room_guests

                gross_amount += room_gross

                # Mark the room as occupied
                occupancy[room_id].update(stay_dates)

            # Generate booking flag
            b_flag = rng.choices(
                population=["X", None],
                weights=[20, 80],
                k=1
            )[0]

            # Taxes are independent synthetic inputs
            if b_flag == "X":

                tax_amount = 0.0

            else:

                tax_amount = rng.choice([
                    value
                    for value in TAX_VALUES
                    if value <= gross_amount
                ])

            gross_amount = round(gross_amount, 2)

            net_amount = round(
                gross_amount - tax_amount,
                2
            )

            booking_records.append({
                "booking_id": booking_id,
                "property_id": property_id,
                "guest_surname": guest_surname,
                "booking_channel": booking_channel,
                "number_of_guests": total_guests,
                "check_in": check_in.isoformat(),
                "check_out": check_out.isoformat(),
                "number_of_nights": number_of_nights,
                "notes": None,
                "b_flag": b_flag,
                "gross_amount": gross_amount,
                "tax_amount": tax_amount,
                "net_amount": net_amount
            })

            booking_counter += 1

            current_date += timedelta(days=1)

    bookings_df = pd.DataFrame(booking_records)

    booking_rooms_df = pd.DataFrame(
        booking_room_records
    )

    return bookings_df, booking_rooms_df


# ==========================================
# 8. CSV STORAGE
# ==========================================

def save_dataset(
    df: pd.DataFrame,
    filename: str
) -> None:
    """Save a synthetic dataset as a CSV file."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT_DIR / filename

    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8"
    )

    print(f"Dataset saved: {output_path}")

    print(f"Records: {len(df)}")


# ==========================================
# 9. MAIN
# ==========================================

def main() -> None:

    print("\n--- SYNTHETIC DATA GENERATION ---")

    rng.seed(RANDOM_SEED)

    # Generate master data
    properties_df = generate_properties()

    rooms_df = generate_rooms()

    # Generate transactional data
    bookings_df, booking_rooms_df = generate_bookings(
        properties_df,
        rooms_df
    )

    # Save datasets
    save_dataset(
        properties_df,
        "properties.csv"
    )

    save_dataset(
        rooms_df,
        "rooms.csv"
    )

    save_dataset(
        bookings_df,
        "bookings.csv"
    )

    save_dataset(
        booking_rooms_df,
        "booking_rooms.csv"
    )

    # Summary
    print("\n--- GENERATION SUMMARY ---")

    print(f"Total properties: {len(properties_df)}")

    print(f"Total rooms: {len(rooms_df)}")

    print(f"Total bookings: {len(bookings_df)}")

    print(f"Total booked rooms: {len(booking_rooms_df)}")

    print(
        f"Total guest capacity: "
        f"{rooms_df['max_guests'].sum()}"
    )

    print(
        f"Total guests: "
        f"{bookings_df['number_of_guests'].sum()}"
    )

    print(
        f"Total gross revenue: "
        f"{bookings_df['gross_amount'].sum():,.2f} EUR"
    )

    print(
        f"Total taxes: "
        f"{bookings_df['tax_amount'].sum():,.2f} EUR"
    )

    print(
        f"Total net revenue: "
        f"{bookings_df['net_amount'].sum():,.2f} EUR"
    )

    print("\n--- BOOKINGS BY CHANNEL ---")

    print(
        bookings_df.groupby("booking_channel").size()
    )

    print("\n--- BOOKINGS BY PROPERTY ---")

    print(
        bookings_df.groupby("property_id").size()
    )

    print("\n--- GENERATION COMPLETED ---")


if __name__ == "__main__":
    main()