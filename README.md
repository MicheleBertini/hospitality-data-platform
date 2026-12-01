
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

## Development Roadmap

### Phase 0 - Project Setup
- [x] Initialise GitHub repository
- [x] Configure local development environment
- [x] Define project objectives and architecture
- [ ] Initialise Python virtual environment

### Phase 1 - Data Ingestion
- [ ] Connect to weather API
- [ ] Collect historical weather data
- [ ] Import booking data
- [ ] Integrate tourism open data
- [ ] Implement error handling and logging

### Phase 2 - Data Transformation
- [ ] Clean and standardise datasets
- [ ] Handle missing values and duplicates
- [ ] Implement data quality checks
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

