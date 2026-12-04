## Development Update — 2026-12-03

### Completed
- PostgreSQL staging and core validation.
- Automated database loading pipeline with transaction management.
- Database rollback test.
- SQL revenue and occupancy analysis.
- Five reusable analytical SQL views.
- Analytical Data Warehouse with a simplified Star Schema.
- Integration of booking and weather data.
- Power BI dashboard connected to PostgreSQL.
- Business Overview page.
- Weather & Occupancy page.
- DAX measures, relationships and interactive filters.

### Current Dataset

| Metric | Value |
|---|---:|
| Properties | 5 |
| Rooms | 20 |
| Bookings | 5,509 |
| Available room nights | 43,840 |
| Occupied room nights | 24,502 |
| Occupancy rate | 55.89% |
| Gross revenue | €2,227,342 |
| ADR | €90.90 |
| RevPAR | €50.81 |

### Current Limitations
- Synthetic booking data.
- Static Data Warehouse tables requiring a refresh process.
- Weather conditions are not directly involved in the synthetic booking generation.

### Next Steps
1. Build a simple occupancy forecasting model in Python.
2. Develop an AI chatbot connected to the analytical database.
3. Finalise the README and project documentation.

### Development Approach
Keep the remaining implementation simple, practical and focused
on the final chatbot, avoiding unnecessary infrastructure complexity.

### Current Project Status
- **Last completed step:** Step 65 — Power BI Dashboard.
- **Next step:** Step 66 — Machine Learning: Occupancy Forecasting.

---

## December 4, 2026 — Machine Learning, Generative AI and Final Release

### Machine Learning

- Created a property-level daily occupancy dataset.
- Generated 10,960 observations covering 2020–2025.
- Implemented a chronological train-test split.
- Trained a Random Forest regression model.
- Compared model performance against a constant-mean baseline.
- Exported predictions and trained model artefacts.

Final model performance:

| Metric | Baseline | Random Forest |
|---|---:|---:|
| MAE | 0.3223 | 0.2842 |
| RMSE | 0.3629 | 0.3387 |
| R² | Approximately 0 | 0.1292 |

### Generative AI

- Installed and configured Ollama.
- Integrated the local Qwen 2.5 1.5B language model.
- Implemented a hybrid Text-to-SQL architecture.
- Developed predefined SQL queries for common business KPIs.
- Enabled AI-generated SQL for custom analytical questions.
- Implemented SQL validation using SQLGlot.
- Created a dedicated read-only PostgreSQL user.
- Restricted database access to analytical tables.
- Implemented deterministic response formatting.
- Tested analytical queries and rejection of destructive statements.

### Streamlit Application

- Developed an interactive chatbot interface.
- Implemented conversation history.
- Added SQL query inspection.
- Added database result visualisation.
- Integrated machine learning evaluation metrics.
- Added actual versus predicted occupancy charts.
- Implemented property-level prediction filtering.
- Verified application functionality locally.

### Final Documentation

- Rewrote the project README.
- Documented the system architecture.
- Documented the dimensional data model.
- Added project reproduction instructions.
- Documented machine learning and LLM limitations.
- Updated the Git ignore configuration.
- Successfully executed the existing automated test suite.
- Verified that local credentials and generated artefacts
  are excluded from version control.

### Known Limitations

- Synthetic hospitality booking data.
- Limited predictive performance of the ML model.
- Potential semantic errors in AI-generated SQL.
- No conversational context between questions.
- Historical predictions rather than operational forecasts.
- Explicit refresh required for warehouse snapshots.

### Project Status

Core development completed.

The platform integrates:

- Data Engineering
- ETL and Data Quality
- PostgreSQL
- Dimensional Data Warehouse
- SQL Analytics
- Power BI
- Machine Learning
- Generative AI
- Streamlit
- Automated Testing
- GitHub Actions

Remaining optional activities:

- Add dashboard screenshots.
- Add chatbot screenshots.
- Add machine learning visualisations.
- Verify the full installation procedure in a clean environment.