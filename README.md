# Hospitality Data & AI Platform

An end-to-end data engineering and analytics platform
for the hospitality industry, integrating automated
data ingestion, data quality, relational databases,
dimensional modelling, business intelligence,
machine learning and generative AI.

## 1. Project Overview

This project simulates a complete data platform for
a hospitality business operating five properties
across Novara and Milan, Italy.

The main objective is to demonstrate how raw data
can be transformed into reliable, structured and
actionable information through an end-to-end
data engineering architecture.

The platform combines real historical weather data
with synthetic hospitality booking data.

## 2. Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Data Ingestion | REST API, Open-Meteo |
| Data Storage | JSON, CSV, Apache Parquet |
| Database | PostgreSQL |
| Data Analytics | SQL |
| Data Modelling | Star Schema |
| Business Intelligence | Power BI, DAX |
| Machine Learning | Scikit-learn, Random Forest |
| Generative AI | Qwen 2.5 1.5B, Ollama |
| SQL Validation | SQLGlot |
| Web Application | Streamlit |
| Testing | Pytest |
| Continuous Integration | GitHub Actions |
| Version Control | Git, GitHub |

## 3. System Architecture

```mermaid
flowchart TD
    A[Open-Meteo API] --> C[Raw Data Layer]
    B[Synthetic Booking Generator] --> C

    C --> D[Python ETL Pipeline]
    D --> E[Data Quality Validation]
    E --> F[Processed Parquet Storage]

    F --> G[PostgreSQL Staging Layer]
    G --> H[PostgreSQL Core Layer]
    H --> I[Analytics Data Warehouse]

    I --> J[Power BI Dashboard]
    I --> K[Machine Learning Pipeline]
    I --> L[Hybrid Text-to-SQL Assistant]

    K --> M[Streamlit Application]
    L --> M

    N[Local Qwen LLM via Ollama] --> L
```

## 4. Dataset

The dataset covers the period from January 2020
to December 2025.

| Metric | Value |
|---|---:|
| Properties | 5 |
| Rooms | 20 |
| Bookings | 5,509 |
| Booking-room records | 7,588 |
| Guests | 15,835 |
| Available room nights | 43,840 |
| Occupied room nights | 24,502 |
| Guest nights | 50,892 |
| Historical period | 2020–2025 |

Weather data is retrieved from the Open-Meteo
Historical Weather API.

All hospitality booking records are synthetic.
No confidential customer or company data is used.

## 5. Data Engineering

### Data Ingestion

The ingestion layer retrieves historical weather
data from an external REST API and generates
synthetic hospitality booking records.

Raw data is preserved before being transformed
into structured analytical datasets.

### Data Transformation

The transformation pipeline includes:

- Data type conversion
- Missing-value validation
- Duplicate detection
- Booking date validation
- Data integration
- Room-night granularity transformation
- Weather data enrichment

### Data Storage

Processed datasets are stored using Apache Parquet.

Weather data is partitioned by geographical location
and year to support efficient analytical queries
and partition pruning.

The project also includes experiments comparing
CSV and Parquet storage formats and query performance.

### Data Quality

Data quality controls are implemented at multiple
stages of the pipeline:

- Python ingestion
- Data transformation
- PostgreSQL staging
- PostgreSQL core

Automated tests are implemented using Pytest.

GitHub Actions provides continuous integration
for the repository.

## 6. PostgreSQL Database Architecture

The relational database is organised into three
separate schemas:

| Schema | Purpose |
|---|---|
| staging | Temporary ingestion and validation |
| core | Structured relational business data |
| analytics | Analytical views and dimensional tables |

The database loading pipeline supports:

- Bulk data loading
- SQL-based validation
- Upsert operations
- Transaction management
- Rollback in case of failure
- Referential integrity

The staging and core loading operations are executed
within a database transaction to prevent incomplete
updates.

## 7. Dimensional Data Warehouse

The analytical layer follows a star schema design.

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_ROOM_NIGHTS : date
    DIM_PROPERTY ||--o{ FACT_ROOM_NIGHTS : property_id
    DIM_ROOM ||--o{ FACT_ROOM_NIGHTS : room_id

    DIM_DATE {
        date date
        int year
        int month
        int quarter
        int day_of_week
    }

    DIM_PROPERTY {
        string property_id
        string property_name
        string city
        float latitude
        float longitude
    }

    DIM_ROOM {
        string room_id
        string property_id
        string room_name
        int max_guests
        decimal base_price
    }

    FACT_ROOM_NIGHTS {
        date date
        string property_id
        string room_id
        string booking_id
        string booking_channel
        int is_occupied
        int number_of_guests
        decimal daily_gross_revenue
        float temperature_max
        float temperature_min
        float precipitation_mm
    }
```

The fact table contains 43,840 records.

Each record represents one room on one specific
date, regardless of whether the room is occupied.

This granularity supports consistent calculations
of revenue, occupancy and hospitality performance
indicators.

## 8. Business Intelligence

An interactive Power BI dashboard was developed
using the PostgreSQL analytical data warehouse.

The dashboard includes two analytical pages:

### Business Overview

- Gross revenue
- Occupancy rate
- Average Daily Rate (ADR)
- Revenue per Available Room (RevPAR)
- Monthly revenue trends
- Property performance
- Interactive geographical and temporal filters

### Weather & Occupancy

- Temperature trends
- Monthly occupancy
- Rainy versus dry days
- Weather and occupancy comparison
- Interactive property filters

### Key Business Results

| KPI | Value |
|---|---:|
| Total gross revenue | EUR 2,227,342 |
| Occupancy rate | 55.89% |
| ADR | EUR 90.90 |
| RevPAR | EUR 50.81 |
| Guest nights | 50,892 |
| Highest-revenue property | City Residence |

## 9. Machine Learning

A Random Forest regression model was developed
to estimate daily occupancy rates at property level.

### Input Features

- Property identifier
- Month
- Day of the week
- Weekend indicator
- Maximum temperature
- Minimum temperature
- Daily precipitation

### Training Strategy

A chronological train-test split was used to
preserve the temporal structure of the data.

| Dataset | Period | Observations |
|---|---|---:|
| Training | 2020–2024 | 9,135 |
| Testing | 2025 | 1,825 |
| Total | 2020–2025 | 10,960 |

### Model Evaluation

| Metric | Baseline | Random Forest |
|---|---:|---:|
| MAE | 0.3223 | 0.2842 |
| RMSE | 0.3629 | 0.3387 |
| R² | Approximately 0 | 0.1292 |

The Random Forest achieves approximately a 12%
reduction in MAE compared with a constant-mean
baseline.

The relatively low R² indicates limited predictive
power, which is an important limitation of this
experimental model.

Predictions and model artefacts are generated
locally by the machine learning pipeline.

## 10. Generative AI: Hybrid Text-to-SQL Assistant

A natural language analytical assistant was
implemented using a local Qwen 2.5 1.5B model
through Ollama.

The chatbot converts natural language questions
into PostgreSQL analytical queries.

It uses a hybrid architecture combining
predefined SQL queries with dynamically generated
SQL for custom questions.

```mermaid
flowchart TD
    A[User Question] --> B[Intent Recognition]

    B --> C{Known Question?}

    C -->|Yes| D[Predefined SQL]
    C -->|No| E[Local Qwen LLM]

    E --> F[AI-generated SQL]
    D --> G[SQL Validation]
    F --> G

    G --> H[Read-only PostgreSQL Connection]
    H --> I[Database Results]
    I --> J[Deterministic Response Formatting]
    J --> K[Streamlit Interface]
```

### Example Questions

- What is the total gross revenue?
- Which property generated the highest revenue?
- What is the overall occupancy rate?
- What was the gross revenue in 2025?
- How does occupancy differ between rainy
  and dry days?

The predefined question patterns currently
primarily support Italian.

### Security Controls

- Dedicated read-only database user
- Restricted analytical schema access
- SELECT-only query validation
- Table and function allowlists
- SQL statement parsing using SQLGlot
- Database statement timeout
- Result size limitation
- Rejection of data modification statements

Numerical responses are formatted directly
from database results rather than being
rewritten by the language model.

This reduces numerical hallucinations but
does not guarantee semantic SQL correctness.

The security controls are intended for a local
portfolio application and have not undergone
a production security audit.

## 11. Streamlit Web Application

A local web application provides a unified
interface for:

- Natural language data exploration
- SQL query inspection
- Database result visualisation
- Conversation history
- Machine learning evaluation metrics
- Actual versus predicted occupancy charts
- Property-level prediction filtering

The application integrates traditional analytics,
machine learning and generative AI within a
single user interface.

## 12. Running the Application

### Prerequisites

- Python 3.12
- PostgreSQL
- Ollama
- Git
- Power BI Desktop (optional)

### Clone the Repository

```bash
git clone https://github.com/MicheleBertini/hospitality-data-platform.git
cd hospitality-data-platform
```

### Create a Virtual Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Database Configuration

Create a local `.env` file using `.env.example`
as a reference.

Configure the PostgreSQL database connection
and the dedicated chatbot database user.

Database credentials are excluded from
version control.

Before running the application, generate and
process the source datasets, initialise the
database schemas, execute the database loading
pipeline and create the analytical warehouse.

The SQL scripts are available in the `sql/`
directory.

### Machine Learning

After creating the analytical warehouse:

```bash
python -m src.ml.prepare_dataset
python -m src.ml.train_model
```

### Local Language Model

Install and start Ollama, then download
the required model:

```bash
ollama pull qwen2.5:1.5b
```

### Launch the Web Application

```bash
python -m streamlit run app.py --server.address 127.0.0.1
```

Open the application at:

http://localhost:8501

### Run Automated Tests

```bash
python -m pytest
```

## 13. Project Structure

```text
hospitality-data-platform/
|
|-- .github/workflows/
|-- data/
|-- docs/
|-- models/
|-- powerbi/
|-- sql/
|   |-- analytics/
|-- src/
|   |-- ingestion/
|   |-- generators/
|   |-- transformation/
|   |-- database/
|   |-- experiments/
|   |-- ml/
|   |-- chatbot/
|-- tests/
|-- app.py
|-- .env.example
|-- .gitignore
|-- requirements.txt
|-- README.md
```

Generated datasets and local credentials
are not intended to be committed to GitHub.

## 14. Limitations

This project is designed as a technical portfolio
and educational data platform rather than a
production-ready hospitality management system.

Current limitations include:

- Synthetic hospitality booking data
- Limited number of properties
- No causal relationship established between
  weather and booking behaviour
- Limited machine learning predictive performance
- Historical test-set predictions rather than
  operational future forecasts
- Potential semantic errors in AI-generated SQL
- Limited reasoning capabilities of the local
  1.5-billion-parameter language model
- Independent question processing without
  conversational context
- Analytical warehouse snapshots requiring
  explicit refresh
- Local application deployment

AI-generated results should be verified before
being used for business decisions.

## 15. Future Improvements

Potential extensions include:

- Scheduled pipeline orchestration
- Incremental data warehouse refresh
- Cloud-based deployment
- Advanced time-series forecasting
- Parameterised analytical query templates
- More powerful language models
- Expanded automated testing
- Data observability and monitoring

## 16. Skills Demonstrated

- End-to-end data engineering
- REST API integration
- ETL pipeline development
- Data quality management
- Columnar storage and partitioning
- Relational database design
- Dimensional data modelling
- Advanced SQL analytics
- Database transaction management
- Business intelligence and KPI development
- Machine learning evaluation
- Local LLM integration
- Text-to-SQL architecture
- Secure database access
- Interactive application development
- Version control and continuous integration

## 17. Author

**Michele Bertini**

MSc in Mathematical Engineering — Statistical Learning

Politecnico di Milano

GitHub: https://github.com/MicheleBertini