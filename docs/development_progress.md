# Development Progress

Last updated: 2026-12-02

## Completed

- GitHub repository and local development environment.
- Python 3.12 virtual environment.
- Open-Meteo REST API ingestion.
- Weather data transformation and validation.
- Structured logging and exception handling.
- Command-line interface.
- 14 automated tests.
- GitHub Actions Continuous Integration.
- Bronze and Silver data lake layers.
- Apache Parquet with Snappy compression.
- Geographic and temporal partitioning.
- Column pruning and partition pruning.
- Incremental loading and upsert operations.
- Idempotent record handling.
- Multi-location data ingestion.
- Updated project README.

## Current Weather Dataset

- 2,588 records.
- 2 geographic locations.
- 8 physical partitions.
- 0 duplicate composite keys.

## Current Step

Step 43 - Booking Data Modelling.

The relational data model has been defined but
not yet implemented.

### Proposed Tables

- properties
- rooms
- bookings
- booking_rooms

### Business Rules

- Each property can contain multiple rooms.
- Each booking can include multiple rooms.
- Each room can belong to multiple bookings over time.
- The booking_rooms table links bookings and rooms.
- Composite key: booking_id + room_id.
- Room combinations must not be stored as A-B or A-B-C.
- Overlapping reservations for the same room are forbidden.
- Check-out dates are excluded from occupied nights.
- All rooms within a booking share the same stay dates.
- Booking amounts must not be double-counted.
- Synthetic data will be used to protect guest privacy.

### Decisions Still Required

- Booking channels.
- Meaning of b_flag.
- Tax and commission calculation.
- Gross and net revenue calculation.
- Revenue allocation across booked rooms.

## Next Steps

- [ ] Finalise booking business rules.
- [ ] Implement src/generators/generate_bookings.py.
- [ ] Generate synthetic properties and rooms.
- [ ] Generate realistic non-overlapping bookings.
- [ ] Generate booking_rooms associations.
- [ ] Implement src/ingestion/bookings.py.
- [ ] Validate relational integrity.
- [ ] Save booking datasets in Parquet.
- [ ] Integrate booking and weather data.
- [ ] Configure PostgreSQL.
- [ ] Develop SQL queries and dimensional models.

## Development Priorities

Focus primarily on Data Engineering:

- SQL and PostgreSQL.
- Relational and dimensional modelling.
- Multi-source data integration.
- Incremental processing.
- PySpark and Delta Lake.
- Data orchestration.

The project must remain executable locally without
requiring a corporate Databricks account.