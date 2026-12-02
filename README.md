# Hospitality Data & AI Platform

![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-4479A1)
![Pandas](https://img.shields.io/badge/Pandas-150458?logo=pandas&logoColor=white)
![Parquet](https://img.shields.io/badge/Apache-Parquet-blue)
![Data Engineering](https://img.shields.io/badge/Data-Engineering-blue)
![AI Engineering](https://img.shields.io/badge/AI-Engineering-purple)
![Tests](https://img.shields.io/badge/Tests-14%20Passed-brightgreen)
![CI](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)

## Project Overview

Hospitality Data & AI Platform is an end-to-end project designed
to build a scalable, automated and intelligent data infrastructure
for the hospitality industry.

Inspired by a real hospitality business, the project aims to
integrate multiple data sources, automate data processing,
generate business insights, forecast demand and enable
AI-powered data interaction.

The project combines Data Engineering, Data Analytics,
Machine Learning and Artificial Intelligence within
a unified architecture.

Particular emphasis is placed on data architecture,
incremental processing, storage optimisation, data quality
and reproducible data pipelines.

## Project Objectives

- Collect data from heterogeneous sources.
- Design and implement automated ETL pipelines.
- Build a structured local data lake.
- Implement efficient data storage and partitioning strategies.
- Develop incremental and idempotent data pipelines.
- Ensure data quality, consistency and reliability.
- Build a relational data warehouse.
- Develop interactive business intelligence dashboards.
- Implement machine learning models for demand forecasting.
- Develop an AI assistant for natural language data querying.
- Ensure reproducibility through testing and containerisation.

## Data Sources

| Source | Description | Format | Status |
| --- | --- | --- | --- |
| Bookings | Reservations, stays and revenue | CSV / Excel | Planned |
| Weather | Historical meteorological data | REST API / JSON | Implemented |
| Tourism | Tourism statistics and demand trends | Open Data | Planned |
| Calendar | Holidays, weekends and seasonality | Python | Planned |
| Local Events | Regional events and attractions | API / Open Data | Planned |

## Proposed Architecture

The platform follows a layered data architecture inspired
by the Medallion Architecture pattern.

```mermaid
flowchart TD
    A[Booking Data] --> D[Data Ingestion]
    B[Weather API] --> D
    C[Tourism Open Data] --> D
    K[Calendar and Events] --> D

    D --> E[Bronze Layer - Raw Data]
    E --> F[Data Transformation]
    F --> G[Data Quality and Validation]
    G --> H[Silver Layer - Partitioned Parquet]
    H --> I[Data Integration]
    I --> J[Gold Layer - Analytical Data Warehouse]

    J --> L[Business Intelligence]
    J --> M[Machine Learning]
    J --> N[AI Assistant]

    M --> N
```

### Bronze Layer

Stores raw data extracted from external sources.

Current implementation:

- Original Open-Meteo API responses.
- JSON file format.
- Geographic organisation.
- Extraction date range identification.
- Preservation of source-level data.

### Silver Layer

Stores transformed, standardised and validated data.

Current implementation:

- Apache Parquet file format.
- Snappy compression.
- Hive-style partitioning.
- Geographic and temporal organisation.
- Incremental loading.
- Upsert operations.
- Duplicate prevention.

### Gold Layer

Will contain integrated business-oriented datasets.

Planned implementation:

- PostgreSQL Data Warehouse.
- Fact and dimension tables.
- Star Schema dimensional modelling.
- Business KPIs and aggregated metrics.
- Machine learning features.
- Analytical datasets for BI and AI applications.

## Technology Stack

| Category | Technologies | Status |
| --- | --- | --- |
| Programming | Python | Implemented |
| Query Languages | SQL | Planned |
| Data Ingestion | REST APIs, Requests, JSON | Implemented |
| Data Processing | Pandas | Implemented |
| Data Storage | Apache Parquet, PyArrow | Implemented |
| Data Compression | Snappy | Implemented |
| Logging | Python Logging | Implemented |
| Testing | Pytest | Implemented |
| Version Control | Git, GitHub | Implemented |
| Continuous Integration | GitHub Actions | Implemented |
| Relational Database | PostgreSQL | Planned |
| Big Data Processing | PySpark | Planned |
| Lakehouse | Delta Lake | Planned |
| Orchestration | Apache Airflow | Planned |
| Data Visualisation | Power BI | Planned |
| Machine Learning | Scikit-learn, XGBoost | Planned |
| MLOps | MLflow | Planned |
| AI Engineering | LLMs, Text-to-SQL, FastAPI | Planned |
| Containerisation | Docker | Planned |

## Implemented Features

### Historical Weather Data Pipeline

The first component of the platform is a historical
weather data ingestion pipeline based on the
Open-Meteo Historical Weather API.

Implemented capabilities:

- REST API integration.
- Configurable geographical coordinates and date ranges.
- Configurable timezone and logging verbosity.
- Raw data persistence in JSON format.
- Data transformation using Pandas.
- Standardised column names and data types.
- Automated data quality validation.
- Apache Parquet storage.
- Snappy compression.
- Geographic and temporal partitioning.
- Incremental data loading with explicit date ranges.
- Upsert logic for overlapping historical records.
- Idempotent record handling.
- Multi-location data ingestion.
- Atomic replacement of individual Parquet files.
- Command-line interface (CLI).
- Structured logging to console and file.
- Exception handling and execution time monitoring.
- Modular Python functions with type hints and docstrings.
- Automated unit testing.
- Continuous Integration with GitHub Actions.

## Weather Pipeline Architecture

```mermaid
flowchart TD
    A[Open-Meteo API] --> B[Data Extraction]
    B --> C[Bronze Layer - Raw JSON Storage]
    B --> D[Pandas Transformation]
    D --> E{Data Quality Validation}

    E -->|Failed| F[Pipeline Failure]
    E -->|Passed| G[Geographic and Temporal Partitioning]

    G --> H{Partition Exists?}

    H -->|Yes| I[Read Existing Data]
    I --> J[Merge and Deduplicate]
    H -->|No| K[Create New Partition]

    J --> L[Final Data Quality Validation]
    K --> L

    L --> M[Temporary Parquet File]
    M --> N[Atomic File Replacement]
    N --> O[Silver Layer - Partitioned Parquet]

    B -.-> P[Logging]
    D -.-> P
    E -.-> P
    J -.-> P
    F -.-> P
    O -.-> P
```

## Data Lake Storage Architecture

The local data lake is organised into raw and
processed storage layers.

### Raw Data - Bronze Layer

Original API responses are stored in JSON format.

Files are organised by geographical coordinates
and extraction date ranges.

```text
data/
└── raw/
    └── weather/
        ├── location=45.45_8.62/
        │   ├── 2020-01-01_2025-12-31.json
        │   ├── 2025-01-01_2025-01-31.json
        │   └── 2026-01-01_2026-01-31.json
        │
        └── location=45.46_9.19/
            └── 2025-01-01_2025-12-31.json
```

### Processed Data - Silver Layer

Validated weather records are stored in Apache Parquet
using Hive-style partitioning.

The partitioning strategy is based on:

- Geographic location.
- Calendar year.

```text
data/
└── processed/
    └── weather/
        ├── location=45.45_8.62/
        │   ├── year=2020/
        │   │   └── weather.parquet
        │   ├── year=2021/
        │   │   └── weather.parquet
        │   ├── year=2022/
        │   │   └── weather.parquet
        │   ├── year=2023/
        │   │   └── weather.parquet
        │   ├── year=2024/
        │   │   └── weather.parquet
        │   ├── year=2025/
        │   │   └── weather.parquet
        │   └── year=2026/
        │       └── weather.parquet
        │
        └── location=45.46_9.19/
            └── year=2025/
                └── weather.parquet
```

Each geographic and annual partition contains
a deterministically named Parquet file.

This architecture supports selective data access,
historical data preservation and incremental updates.

## Weather Data Schema

The processed weather dataset contains the following fields:

| Column | Data Type | Description |
| --- | --- | --- |
| `date` | Datetime | Observation date |
| `temperature_max` | Float | Maximum daily temperature in Celsius |
| `temperature_min` | Float | Minimum daily temperature in Celsius |
| `precipitation_mm` | Float | Total daily precipitation in millimetres |
| `location` | Partition field | Geographic coordinate identifier |
| `year` | Partition field | Calendar year |

The `location` and `year` fields are derived from
the Hive-style partition directory structure when
reading the complete dataset.

### Logical Composite Key

Each weather observation is uniquely identified by:

```sql
PRIMARY KEY (location, date)
```

This is currently a logical uniqueness constraint
managed by the pipeline rather than a database-enforced
primary key.

The location identifier is generated using the
latitude and longitude supplied to the API.

For example:

```text
45.45_8.62
```

This allows observations from multiple geographic
locations to coexist without generating duplicate keys.

## Incremental Loading Strategy

The weather pipeline supports several ingestion scenarios:

| Scenario | Description | Status |
| --- | --- | --- |
| Initial Load | First historical data acquisition | Verified |
| Repeated Load | Re-execution with identical parameters | Verified |
| Overlapping Load | Acquisition of previously stored dates | Verified |
| Incremental Load | Acquisition of additional historical dates | Verified |
| Multi-location Load | Acquisition for different geographic locations | Verified |

### Upsert Logic

Existing annual partitions are updated using
an Upsert (Update + Insert) strategy.

The update process consists of:

1. Reading existing historical records.
2. Concatenating existing and incoming data.
3. Removing duplicate dates.
4. Prioritising incoming records for overlapping dates.
5. Sorting records chronologically.
6. Validating the resulting dataset.
7. Writing the updated dataset to a temporary file.
8. Replacing the existing Parquet file.

```mermaid
flowchart LR
    A[Existing Records] --> C[Concatenate]
    B[Incoming Records] --> C
    C --> D[Deduplicate by Date]
    D --> E[Prioritise Incoming Records]
    E --> F[Sort and Validate]
    F --> G[Updated Partition]
```

This approach preserves historical observations
while allowing previously acquired values to be updated.

### Idempotency

Repeated execution of the same acquisition does not
introduce duplicate records.

If the source data remains unchanged, the resulting
logical dataset remains unchanged.

This behaviour has been verified through repeated
and overlapping historical acquisitions.

### Atomic File Replacement

Updated partitions are initially written to temporary files.

The existing Parquet file is replaced only after
the new file has been successfully written.

This reduces the risk of corrupting an existing partition
during a failed write operation.

Atomicity applies to individual files rather than
the complete multi-partition dataset.

## Data Quality Rules

| Dimension | Validation Rule |
| --- | --- |
| Completeness | Dataset must not be empty |
| Completeness | No missing values |
| Uniqueness | No duplicate dates within an individual location |
| Consistency | Maximum temperature must be greater than or equal to minimum temperature |
| Validity | Precipitation must be non-negative |

Data quality validation is performed both before
partitioned storage and after merging incoming
records with existing historical observations.

Invalid datasets raise exceptions and interrupt
the current processing operation.

## Storage and Query Optimisation

Several local experiments were conducted to investigate
the performance characteristics of different storage formats
and query optimisation techniques.

### CSV vs Parquet

The initial benchmark used 2,192 daily weather observations
covering the period from January 2020 to December 2025.

| Metric | CSV | Parquet |
| --- | ---: | ---: |
| File size | 54.75 KB | 31.46 KB |
| Full dataset reading | 1.4184 ms | 2.1211 ms |
| Single column reading | 1.1756 ms | 1.7933 ms |
| Date type preservation | No | Yes |
| Integrated compression | No | Yes |
| Column-oriented storage | No | Yes |

Parquet achieved a storage reduction of approximately
42.55% compared with CSV.

CSV was faster in this small-scale experiment due to
the limited dataset size and Parquet reading overhead.

The full dataset reading comparison also involves
different date types, as Parquet preserves the
Datetime schema without additional conversion.

### Partitioning Experiment

The original historical dataset was divided into
six annual Parquet partitions.

| Year | Records | File Size |
| --- | ---: | ---: |
| 2020 | 366 | 9.24 KB |
| 2021 | 365 | 9.18 KB |
| 2022 | 365 | 9.20 KB |
| 2023 | 365 | 9.20 KB |
| 2024 | 366 | 9.28 KB |
| 2025 | 365 | 9.22 KB |
| **Total** | **2,192** | **55.32 KB** |

The partitioned dataset occupied more space than
the original non-partitioned Parquet file.

This demonstrates the trade-off between partitioning
granularity, file metadata overhead and compression
efficiency.

It also illustrates the Small Files Problem commonly
encountered in large-scale data engineering systems.

### Query Optimisation

Three query strategies were evaluated:

- Full dataset scan.
- Partition pruning.
- Combined partition and column pruning.

All strategies returned the same analytical result:
an average daily maximum temperature of 18.8058 degrees
Celsius for 2025.

| Query Strategy | Execution Time | Time Reduction |
| --- | ---: | ---: |
| Full Scan | 5.1938 ms | Baseline |
| Partition Pruning | 3.9729 ms | 23.51% |
| Partition and Column Pruning | 3.4999 ms | 32.61% |

Execution times represent the median of 100 repetitions.

The experiments demonstrate the following concepts:

- Column Pruning.
- Partition Pruning.
- Predicate Pushdown.
- Column-oriented storage.
- Schema preservation.
- Storage compression.
- Partitioning granularity.
- Small Files Problem.

These benchmarks were performed on a small local dataset
and are not intended to represent production-scale
performance.

## Current Dataset

The following metrics describe the locally generated
reference dataset after the incremental and multi-location
ingestion experiments.

| Metric | Value |
| --- | ---: |
| Daily weather records | 2,588 |
| Geographic locations | 2 |
| Physical partitions | 8 |
| Duplicate composite keys | 0 |
| Automated unit tests implemented | 14 |

### Geographic and Temporal Coverage

| Location | Coordinates | Period | Records |
| --- | --- | --- | ---: |
| Novara, Italy | 45.45, 8.62 | 2020-01-01 to 2026-01-31 | 2,223 |
| Milan, Italy | 45.46, 9.19 | 2025-01-01 to 2025-12-31 | 365 |
| **Total** | | | **2,588** |

The dataset can be extended dynamically through
additional pipeline executions.

Generated data files are not included in the repository
and must be reproduced through pipeline execution.

## Project Structure

```text
hospitality-data-platform/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── data/
│   ├── raw/
│   │   └── weather/
│   └── processed/
│       └── weather/
│
├── docs/
│
├── logs/
│   └── weather_pipeline.log
│
├── src/
│   ├── ingestion/
│   │   └── weather.py
│   │
│   └── experiments/
│       ├── benchmark_formats.py
│       ├── partition_weather.py
│       └── query_weather.py
│
├── tests/
│   └── test_weather.py
│
├── .gitignore
├── README.md
├── requirements.txt
└── requirements-dev.txt
```

Generated datasets, logs and virtual environments
are excluded from version control.

## Getting Started

### Prerequisites

- Python 3.12
- Git

### Installation

Clone the repository:

```bash
git clone https://github.com/MicheleBertini/hospitality-data-platform.git
cd hospitality-data-platform
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

On Linux or macOS:

```bash
source .venv/bin/activate
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

### Development Dependencies

To install both runtime and development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Development dependencies include Pytest for
automated testing.

## Usage

### Default Execution

```bash
python src/ingestion/weather.py
```

### Historical Data Extraction

Extract six years of daily weather data for Novara, Italy:

```bash
python src/ingestion/weather.py --start-date 2020-01-01 --end-date 2025-12-31
```

Expected input records: 2,192 daily observations.

The pipeline automatically creates annual partitions
and merges the incoming data with existing records.

### Custom Geographical Location

Extract weather data for Milan, Italy:

```bash
python src/ingestion/weather.py --latitude 45.46 --longitude 9.19 --start-date 2025-01-01 --end-date 2025-12-31
```

Expected input records: 365 daily observations.

### Overlapping Historical Update

Update a previously acquired period:

```bash
python src/ingestion/weather.py --start-date 2025-01-01 --end-date 2025-01-31
```

Existing records outside the selected date range
are preserved.

### Incremental Data Acquisition

Extend the historical dataset with additional dates:

```bash
python src/ingestion/weather.py --start-date 2026-01-01 --end-date 2026-01-31
```

New annual partitions are created automatically
when required.

### Debug Mode

```bash
python src/ingestion/weather.py --log-level DEBUG
```

### Available Arguments

| Argument | Description | Default |
| --- | --- | --- |
| `--latitude` | Geographical latitude | 45.45 |
| `--longitude` | Geographical longitude | 8.62 |
| `--start-date` | Start date | 2025-01-01 |
| `--end-date` | End date | 2025-01-07 |
| `--timezone` | Timezone | Europe/Rome |
| `--log-level` | Logging verbosity | INFO |

For additional information:

```bash
python src/ingestion/weather.py --help
```

Use a consistent timezone for all acquisitions
associated with the same geographic location.

## Reading the Processed Data

The complete partitioned dataset can be loaded
directly into Pandas.

### Read the Complete Dataset

```python
import pandas as pd

df = pd.read_parquet("data/processed/weather")

print(df.head())
print(df.shape)
```

### Read a Specific Location

```python
df = pd.read_parquet(
    "data/processed/weather",
    filters=[
        ("location", "==", "45.45_8.62")
    ]
)
```

### Apply Partition Pruning

```python
df = pd.read_parquet(
    "data/processed/weather",
    filters=[
        ("location", "==", "45.45_8.62"),
        ("year", "==", 2025)
    ]
)
```

### Combine Partition and Column Pruning

```python
df = pd.read_parquet(
    "data/processed/weather",
    filters=[
        ("location", "==", "45.45_8.62"),
        ("year", "==", 2025)
    ],
    columns=["temperature_max"]
)

print(df["temperature_max"].mean())
```

### Check Composite Key Uniqueness

```python
df = pd.read_parquet("data/processed/weather")

duplicates = df.duplicated(
    subset=["location", "date"]
).sum()

print("Total records:", len(df))
print("Duplicate keys:", duplicates)
```

## Logging and Monitoring

The pipeline uses structured logging to monitor
data processing operations.

Logged information includes:

- Pipeline execution parameters.
- API request status.
- Dataset dimensions.
- Data transformation results.
- Data quality validation results.
- Existing and newly created partitions.
- Number of records written to each partition.
- Pipeline execution time.
- Exceptions and error details.

Logs are stored in:

```text
logs/weather_pipeline.log
```

Available logging levels:

- DEBUG
- INFO
- WARNING
- ERROR
- CRITICAL

## Automated Testing

The project includes an automated test suite
implemented using Pytest.

| Test Category | Number of Tests |
| --- | ---: |
| Data Transformation | 1 |
| Data Quality | 6 |
| API Extraction | 1 |
| API Error Handling | 4 |
| Data Storage | 2 |
| **Total** | **14** |

Implemented testing scenarios include:

- Data transformation correctness.
- Empty datasets.
- Missing values.
- Duplicate dates.
- Invalid temperature values.
- Negative precipitation values.
- Successful API extraction.
- HTTP 400 errors.
- HTTP 500 errors.
- API timeouts.
- Connection errors.
- JSON persistence.
- CSV persistence.

API tests use mocked HTTP responses to avoid
dependencies on external network availability.

Storage tests use temporary directories to avoid
modifying existing project datasets.

The original storage tests do not yet provide
dedicated coverage for the partitioned Parquet
upsert implementation.

### Run Automated Tests

```bash
python -m pytest -v
```

## Continuous Integration

GitHub Actions is used to automatically execute
the test suite.

The workflow is triggered by:

- Pushes to the main branch.
- Pull requests targeting the main branch.

The workflow performs the following operations:

1. Checkout the GitHub repository.
2. Configure Python 3.12.
3. Install project dependencies.
4. Execute the automated test suite.

```mermaid
flowchart LR
    A[Git Push or Pull Request] --> B[GitHub Actions]
    B --> C[Configure Python]
    C --> D[Install Dependencies]
    D --> E[Run Pytest]
    E --> F{Tests Passed?}
    F -->|Yes| G[Success]
    F -->|No| H[Failure]
```

The CI workflow is defined in:

```text
.github/workflows/ci.yml
```

Continuous Integration has been successfully configured
and executed. Continuous Delivery and Continuous
Deployment are not yet implemented.

## Experimental Scripts

The project includes separate experimental scripts
used to investigate data engineering concepts.

| Script | Purpose |
| --- | --- |
| `benchmark_formats.py` | Compare CSV and Parquet storage and reading performance |
| `partition_weather.py` | Evaluate annual Hive-style partitioning |
| `query_weather.py` | Compare full scans and pruning strategies |

These experiments are independent of the main
weather ingestion pipeline.

They were originally executed using the legacy
non-partitioned CSV and Parquet datasets.

The current ingestion pipeline writes directly
to partitioned storage, so reproducing the original
experiments requires regenerating the legacy inputs.

The partitioning experiment should not be repeatedly
executed against an existing experimental output
directory without cleaning it first, as this may
introduce duplicate files.

## Current Limitations

- Incremental extraction requires explicit date ranges.
- Automatic watermark management is not yet implemented.
- Full schema validation is not yet implemented.
- Expected date coverage validation is not yet implemented.
- API retry mechanisms are not yet implemented.
- Concurrent writes are not supported.
- Dataset-level transactions are not implemented.
- Updated annual partitions are rewritten entirely.
- Raw responses with identical location and date ranges
  are overwritten.
- Consistent timezones are assumed for each location.
- Partitioned storage and upsert operations have been
  manually verified but are not yet covered by
  dedicated automated tests.
- Database integration is planned.
- Pipeline orchestration is planned.
- Large-scale distributed processing is planned.

## Data Source

Weather data is provided by Open-Meteo.

Website:

https://open-meteo.com/

Historical Weather API:

https://open-meteo.com/en/docs/historical-weather-api

The project uses publicly accessible historical
meteorological data.

## Development Roadmap

### Phase 0 - Project Setup

- [x] Initialise GitHub repository
- [x] Configure local development environment
- [x] Define project objectives and architecture
- [x] Initialise Python virtual environment
- [x] Configure project dependencies
- [x] Separate runtime and development dependencies

### Phase 1 - Data Ingestion

- [x] Connect to weather API
- [x] Collect historical weather data
- [x] Implement raw JSON storage
- [x] Implement configurable command-line arguments
- [x] Implement error handling and logging
- [x] Implement multi-location data ingestion
- [x] Organise raw data by location and date range
- [ ] Import booking data
- [ ] Integrate tourism open data
- [ ] Generate calendar data
- [ ] Integrate local events data

### Phase 2 - Data Transformation and Quality

- [x] Standardise weather data column names
- [x] Convert weather data types
- [x] Implement basic data quality checks
- [x] Implement duplicate handling through upsert
- [x] Develop automated unit tests
- [ ] Implement complete schema validation
- [ ] Implement expected date coverage validation
- [ ] Develop missing value remediation strategies
- [ ] Integrate multiple data sources

### Phase 3 - Data Lake and Storage Optimisation

- [x] Implement Bronze and Silver storage layers
- [x] Introduce Apache Parquet
- [x] Implement Snappy compression
- [x] Compare CSV and Parquet performance
- [x] Implement Hive-style partitioning
- [x] Evaluate partitioning storage overhead
- [x] Implement geographic and temporal partitioning
- [x] Evaluate column pruning
- [x] Evaluate partition pruning
- [x] Investigate predicate pushdown
- [x] Implement logical composite keys
- [x] Implement upsert operations
- [x] Verify idempotent record handling
- [x] Implement incremental loading with explicit dates
- [x] Implement atomic individual file replacement
- [ ] Implement automatic watermark management
- [ ] Implement dedicated partitioned storage tests

### Phase 4 - Data Warehouse

- [ ] Configure PostgreSQL
- [ ] Design relational data model
- [ ] Define primary and foreign keys
- [ ] Implement relational database constraints
- [ ] Develop SQL-based transformation processes
- [ ] Design dimensional data model
- [ ] Implement Star Schema
- [ ] Implement fact and dimension tables
- [ ] Integrate weather and booking data
- [ ] Develop incremental database loading strategies
- [ ] Implement database upsert operations
- [ ] Develop analytical SQL queries
- [ ] Implement Gold Layer datasets

### Phase 5 - Big Data and Lakehouse

- [ ] Introduce PySpark
- [ ] Implement Spark DataFrame transformations
- [ ] Develop Spark SQL queries
- [ ] Explore distributed data processing
- [ ] Introduce Delta Lake
- [ ] Implement Delta Lake merge operations
- [ ] Explore transactional data storage
- [ ] Evaluate large-scale data processing strategies

### Phase 6 - Automation and Infrastructure

- [x] Configure GitHub Actions
- [x] Implement Continuous Integration
- [x] Automate unit test execution
- [ ] Containerise the application with Docker
- [ ] Implement Apache Airflow workflows
- [ ] Define pipeline dependencies
- [ ] Implement scheduled data ingestion
- [ ] Configure automated incremental processing
- [ ] Implement pipeline monitoring and alerting
- [ ] Implement API retry strategies

### Phase 7 - Business Intelligence

- [ ] Define business KPIs
- [ ] Develop Power BI dashboards
- [ ] Analyse occupancy and revenue
- [ ] Analyse seasonal demand
- [ ] Investigate weather and occupancy relationships
- [ ] Analyse booking behaviour

### Phase 8 - Machine Learning

- [ ] Perform exploratory data analysis
- [ ] Develop feature engineering pipelines
- [ ] Implement baseline forecasting models
- [ ] Train and evaluate advanced models
- [ ] Track experiments with MLflow
- [ ] Develop demand forecasting pipelines
- [ ] Deploy forecasting API

### Phase 9 - AI Engineering

- [ ] Integrate a Large Language Model
- [ ] Implement Text-to-SQL functionality
- [ ] Develop secure database interaction
- [ ] Integrate forecasting capabilities
- [ ] Evaluate AI-generated responses
- [ ] Build an interactive AI assistant

## Expected Business Outcomes

- Automated data collection and processing.
- Centralised integration of heterogeneous data sources.
- Improved data quality and accessibility.
- Efficient historical data storage.
- Monitoring of hospitality performance.
- Analysis of seasonal and meteorological demand patterns.
- Data-driven demand forecasting.
- AI-powered business decision support.

## Data Privacy

Public datasets and synthetic or anonymised booking data
will be used throughout the project.

No personal guest information or confidential business
credentials will be published.

Generated datasets, logs and local environment files
are excluded from version control.

## Project Status

Currently in development.

The historical weather ingestion pipeline and the initial
local data lake architecture have been implemented.

Completed components include:

- Historical REST API ingestion.
- Data transformation and validation.
- Bronze and Silver storage layers.
- Partitioned Parquet storage.
- Incremental upsert processing.
- Multi-location data ingestion.
- Storage and query optimisation experiments.
- Automated unit testing.
- Continuous Integration.

The next development phase focuses on booking data
ingestion, integration of heterogeneous data sources
and PostgreSQL Data Warehouse implementation.

The platform is being developed incrementally,
with each phase documented and version-controlled.

## Author

**Michele Bertini**

MSc in Mathematical Engineering - Statistical Learning  
Politecnico di Milano

Interests: Data Engineering, Machine Learning,
Artificial Intelligence and Applied Mathematics.