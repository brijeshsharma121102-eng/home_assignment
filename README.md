# home_assignment

## Project overview

This repository delivers a complete local data product for launch analytics: API extraction, ETL processing, data quality validation, and an interactive Streamlit dashboard.

Selected API: SpaceX Launches API (`https://api.spacexdata.com/v4/launches`). The product direction is a launch analytics dashboard that surfaces launch volumes, success trends, rocket usage, and data quality checks.

## How to run locally

1. Create and activate a Python virtual environment:

   Windows:

       python -m venv .venv
       .venv\Scripts\activate

   macOS/Linux:

       python -m venv .venv
       source .venv/bin/activate

2. Install dependencies:

       pip install -r requirements.txt

3. Extract raw API data into `data/raw/`:

       python fetch_api_data.py --url https://api.spacexdata.com/v4/launches --output data/raw/spacex_launches.json

4. Run the ETL pipeline:

       python etl.py

5. Run the Streamlit app:

       streamlit run app.py

## Data model and ETL explanation

- Raw data is stored in `data/raw/` as JSON extracts for reproducibility.
- `etl.py` loads raw JSON files using `src/data_pipeline.py`.
- The pipeline normalizes launch records and derives analytical fields:
  - `launch_year`
  - `status` (`Success`, `Failure`, `Upcoming`)
  - `payload_count`, `core_count`, `reused_core_count`, `customer_count`
- Cleaned results are stored as `data/processed/launches_cleaned.csv`.
- Analytics summaries are written to `data/processed/launch_summary.json` and `data/processed/data_quality_summary.json`.

## Dashboard/application overview

The Streamlit app in `app.py` uses processed outputs to present:

- total launches, success rate, upcoming launches, unique rockets
- launch volumes by year
- rocket usage table
- filtered launch sample data
- data quality summary

It supports filtering by launch year, rocket, and status.

## Data quality checks and validation logic

The ETL pipeline computes:

- total record count
- duplicate record count by launch `id`
- invalid or missing launch dates
- missing value summary across cleaned columns

This validation is captured in `data/processed/data_quality_summary.json`.

## Assumptions and known limitations

- The implementation assumes the source API returns a JSON list of launch records.
- The current dashboard uses the SpaceX launch data shape and is optimized for launch metadata.
- No external database or cloud credentials are required.
- The data quality logic is summary-focused; richer validation rules could be added with more time.

## AI usage during the assignment

AI was used to:

- structure the repository and required files
- design the ETL flow, data model, and dashboard
- debug and validate Python code execution
- improve README content and assignment compliance
- generate an AI transcript of the interaction

The full AI conversation transcript is stored in `ai_transcript/transcript.md`.

## What could be improved with more time

- Add sample raw JSON extract and a seeded `data/raw/` example file
- Extend the dashboard with more visualizations and trend analysis
- Add integration tests for end-to-end ETL and data loading
- Improve data quality checks with schema validation and anomaly detection

## Project structure

- `README.md`
- `requirements.txt`
- `fetch_api_data.py`
- `etl.py`
- `app.py`
- `src/`
- `data/raw/`
- `data/processed/`
- `tests/`
- `ai_transcript/`
