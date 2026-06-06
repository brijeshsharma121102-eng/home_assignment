# ETL Pipeline Architecture Diagram

This diagram shows the architecture of the SpaceX launch ETL pipeline implemented in this repository.

```mermaid
flowchart TB
    subgraph Extraction
        A[fetch_api_data.py] -->|HTTP GET JSON| B[data/raw/spacex_launches.json]
    end

    subgraph Transformation
        B --> C[src/data_pipeline.py]
        C -->|load_raw_data| D[Raw DataFrame]
        C -->|clean_launch_dataframe| E[Cleaned Launch DataFrame]
        C -->|compute_analytics| F[Analytics Summary]
        C -->|compute_quality_report| G[Data Quality Report]
    end

    subgraph Load
        E --> H[data/processed/launches_cleaned.csv]
        F --> I[data/processed/launch_summary.json]
        G --> J[data/processed/data_quality_summary.json]
    end

    subgraph Presentation
        K[app.py] --> H
        K --> I
        K --> J
    end

    style Extraction fill:#f9f,stroke:#333,stroke-width:1px
    style Transformation fill:#fffae6,stroke:#333,stroke-width:1px
    style Load fill:#e6ffed,stroke:#333,stroke-width:1px
    style Presentation fill:#e6f0ff,stroke:#333,stroke-width:1px
```

## Pipeline components

- `fetch_api_data.py`
  - Extracts launch data from the SpaceX API.
  - Saves raw JSON extracts to `data/raw/` for reproducibility.

- `src/data_pipeline.py`
  - Loads raw JSON files into a pandas DataFrame.
  - Normalizes nested record fields such as payloads, cores, and customers.
  - Cleans, deduplicates, and enriches the dataset with analytic columns.
  - Computes analytics and data quality reports.

- `etl.py`
  - Orchestrates the ETL flow.
  - Reads raw files using `load_raw_data()`.
  - Applies transformation and validation logic.
  - Writes cleaned output and summary JSON files to `data/processed/`.

- `app.py`
  - Consumes processed outputs.
  - Displays metrics, charts, and tables in a Streamlit dashboard.

## Output files

- `data/processed/launches_cleaned.csv`
- `data/processed/launch_summary.json`
- `data/processed/data_quality_summary.json`

## Notes

- The raw JSON extract is the source of truth for ETL replay.
- The transformed data is stored as a CSV for dashboard loading.
- The summary JSON files support analytical display and quality monitoring.
