
# Hospitality Data & AI Platform

![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-4479A1)
![Data Engineering](https://img.shields.io/badge/Data-Engineering-blue)
![AI Engineering](https://img.shields.io/badge/AI-Engineering-purple)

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

## Project Objectives

- Collect data from heterogeneous sources.
- Design and implement automated ETL pipelines.
- Ensure data quality, consistency and reliability.
- Build a relational data warehouse.
- Develop interactive business intelligence dashboards.
- Implement machine learning models for demand forecasting.
- Develop an AI assistant for natural language data querying.
- Ensure reproducibility through testing and containerisation.

## Data Sources

| Source | Description | Format |
| --- | --- | --- |
| Bookings | Reservations, stays and revenue | CSV / Excel |
| Weather | Historical meteorological data | REST API / JSON |
| Tourism | Tourism statistics and demand trends | Open Data |
| Calendar | Holidays, weekends and seasonality | Python |
| Local Events | Regional events and attractions | API / Open Data |

## Proposed Architecture

```mermaid
flowchart TD
    A[Booking Data] --> D[Data Ingestion]
    B[Weather API] --> D
    C[Tourism Open Data] --> D
    D --> E[Data Transformation]
    E --> F[Data Quality and Validation]
    F --> G[PostgreSQL Data Warehouse]
    G --> H[Business Intelligence]
    G --> I[Machine Learning]
    G --> J[AI Assistant]
    I --> J
```

## Planned Technology Stack

| Category | Technologies |
| --- | --- |
| Programming | Python, SQL |
| Data Ingestion | REST APIs, Requests, JSON |
| Data Processing | Pandas, NumPy, PySpark |
| Data Storage | PostgreSQL, Delta Lake |
| Orchestration | Apache Airflow |
| Data Visualisation | Power BI |
| Machine Learning | Scikit-learn, XGBoost |
| MLOps | MLflow |
| AI Engineering | LLMs, Text-to-SQL, FastAPI |
| Containerisation | Docker |
| Testing | Pytest |
| Version Control | Git, GitHub |
| CI/CD | GitHub Actions |


## Implemented Features

### Historical Weather Data Pipeline

The first component of the platform is a fully functional
historical weather data ingestion pipeline based on the
Open-Meteo Historical Weather API.

Implemented capabilities:

- REST API integration.
- Configurable geographical coordinates and date ranges.
- Raw data persistence in JSON format.
- Data transformation using Pandas.
- Standardised column names and data types.
- Automated data quality validation.
- Processed data export in CSV format.
- Command-line interface (CLI).
- Structured logging to console and file.
- Exception handling and execution time monitoring.
- Modular Python functions with type hints and docstrings.

## Getting Started

### Prerequisites

- Python 3.12
- Git

### Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/hospitality-data-platform.git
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

Expected output: 2,192 daily records.

### Custom Geographical Location

```bash
python src/ingestion/weather.py --latitude 45.46 --longitude 9.19 --start-date 2025-01-01 --end-date 2025-12-31
```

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

## Weather Pipeline Architecture

```mermaid
flowchart TD
    A[Open-Meteo API] --> B[Data Extraction]
    B --> C[Raw JSON Storage]
    C --> D[Pandas Transformation]
    D --> E{Data Quality Validation}
    E -->|Passed| F[Processed CSV Storage]
    E -->|Failed| G[Pipeline Failure]
    B -.-> H[Logging]
    D -.-> H
    E -.-> H
    F -.-> H
    G -.-> H
```

## Data Quality Rules

| Dimension | Validation Rule |
| --- | --- |
| Completeness | Dataset must not be empty |
| Completeness | No missing values |
| Uniqueness | No duplicate dates |
| Consistency | Maximum temperature must be greater than or equal to minimum temperature |
| Validity | Precipitation must be non-negative |

## Generated Files

| File | Description |
| --- | --- |
| `data/raw/weather.json` | Original API response |
| `data/processed/weather.csv` | Transformed and validated weather data |
| `logs/weather_pipeline.log` | Pipeline execution logs |

Generated datasets and logs are excluded from version control.
They are automatically created during pipeline execution.

## Current Limitations

- Output datasets are overwritten on each execution.
- Incremental data loading is not yet implemented.
- Full schema and date coverage validation are not yet implemented.
- Automated unit tests are planned.
- Database integration is planned.

## Data Source

Weather data is provided by Open-Meteo:

https://open-meteo.com/

## Development Roadmap


### Phase 0 - Project Setup
- [x] Initialise GitHub repository
- [x] Configure local development environment
- [x] Define project objectives and architecture
- [x] Initialise Python virtual environment

### Phase 1 - Data Ingestion
- [x] Connect to weather API
- [x] Collect historical weather data
- [x] Implement raw data storage
- [x] Implement configurable command-line arguments
- [x] Implement error handling and logging
- [ ] Import booking data
- [ ] Integrate tourism open data

### Phase 2 - Data Transformation
- [x] Standardise weather data column names
- [x] Convert weather data types
- [x] Implement basic data quality checks
- [ ] Implement missing value and duplicate handling strategies
- [ ] Integrate multiple data sources
- [ ] Develop automated tests

### Phase 3 - Data Warehouse
- [ ] Configure PostgreSQL
- [ ] Design dimensional data model
- [ ] Implement fact and dimension tables
- [ ] Develop incremental loading strategies

### Phase 4 - Automation and Infrastructure
- [ ] Containerise the application with Docker
- [ ] Implement Apache Airflow workflows
- [ ] Configure automated pipeline execution
- [ ] Implement CI/CD with GitHub Actions

### Phase 5 - Business Intelligence
- [ ] Define business KPIs
- [ ] Develop Power BI dashboards
- [ ] Analyse occupancy and revenue
- [ ] Analyse seasonal demand

### Phase 6 - Machine Learning
- [ ] Perform exploratory data analysis
- [ ] Develop feature engineering pipelines
- [ ] Implement baseline forecasting models
- [ ] Train and evaluate advanced models
- [ ] Track experiments with MLflow
- [ ] Deploy forecasting API

### Phase 7 - AI Engineering
- [ ] Integrate a Large Language Model
- [ ] Implement Text-to-SQL functionality
- [ ] Develop secure database interaction
- [ ] Integrate forecasting capabilities
- [ ] Evaluate AI-generated responses
- [ ] Build an interactive AI assistant

## Expected Business Outcomes

- Automated data collection and processing.
- Improved data quality and accessibility.
- Monitoring of hospitality performance.
- Data-driven demand forecasting.
- AI-powered business decision support.

## Data Privacy

Public datasets and synthetic or anonymised booking data
will be used throughout the project.

No personal guest information or confidential business
credentials will be published.

## Project Status

Currently in development.

The platform is being developed incrementally, with each
phase documented and version-controlled.

## Author

**Michele Bertini**

MSc in Mathematical Engineering - Statistical Learning  
Politecnico di Milano

Interests: Data Engineering, Machine Learning,
Artificial Intelligence and Applied Mathematics.

