import json
from pathlib import Path

import pandas as pd
import streamlit as st
from src.data_pipeline import load_processed_data

DATA_CSV = Path("data/processed/launches_cleaned.csv")
SUMMARY_JSON = Path("data/processed/launch_summary.json")
QUALITY_JSON = Path("data/processed/data_quality_summary.json")


def load_summary_data(path: Path) -> dict:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def main() -> None:
    st.set_page_config(page_title="Launch Data Dashboard", layout="wide")
    st.title("Launch Data Dashboard")
    st.markdown(
        "This app visualizes processed launch data from raw API extracts. "
        "Run `python fetch_api_data.py --url https://api.spacexdata.com/v4/launches --output data/raw/spacex_launches.json` "
        "and then `python etl.py` to populate the dashboard."
    )

    if not DATA_CSV.exists():
        st.warning("Processed launch data is not available. Run the ETL pipeline first.")
        return

    data = load_processed_data(DATA_CSV)
    summary = load_summary_data(SUMMARY_JSON)
    quality = load_summary_data(QUALITY_JSON)

    sidebar = st.sidebar
    sidebar.header("Filters")

    year_options = sorted(data["launch_year"].dropna().unique().astype(int).tolist())
    selected_year = sidebar.selectbox("Launch year", [None] + year_options, format_func=lambda x: "All" if x is None else str(x))

    rocket_options = sorted(data["rocket"].fillna("Unknown").unique().tolist())
    selected_rocket = sidebar.selectbox("Rocket", ["All"] + rocket_options)

    status_options = ["All", "Success", "Failure", "Upcoming"]
    selected_status = sidebar.selectbox("Launch status", status_options)

    filtered = data.copy()
    if selected_year is not None:
        filtered = filtered[filtered["launch_year"] == selected_year]
    if selected_rocket != "All":
        filtered = filtered[filtered["rocket"] == selected_rocket]
    if selected_status != "All":
        filtered = filtered[filtered["status"] == selected_status]

    st.subheader("Top-level metrics")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total launches", len(filtered))
    success_rate = filtered["success"].mean()
    col2.metric(
        "Success rate",
        f"{success_rate * 100:.1f}%" if filtered["success"].notna().any() else "N/A",
    )
    col3.metric("Upcoming launches", int(filtered["upcoming"].sum()))
    col4.metric("Unique rockets", int(filtered["rocket"].nunique()))

    st.subheader("Launch volume by year")
    launches_by_year = (
        filtered.dropna(subset=["launch_year"])
        .groupby("launch_year")
        .size()
        .sort_index()
        .astype(int)
        .rename("count")
        .reset_index()
        .rename(columns={"launch_year": "year"})
    )
    if not launches_by_year.empty:
        st.bar_chart(launches_by_year.rename(columns={"year": "index"}).set_index("index"))
    else:
        st.info("No filtered launch year data available.")

    st.subheader("Rocket usage")
    rocket_usage = (
        filtered["rocket"].fillna("Unknown")
        .value_counts()
        .head(10)
        .astype(int)
        .rename_axis("rocket")
        .reset_index(name="count")
    )
    if not rocket_usage.empty:
        st.table(rocket_usage)
    else:
        st.info("No rocket usage data available for the selected filters.")

    st.subheader("Filtered launch sample")
    st.dataframe(filtered.drop(columns=["details"] if "details" in filtered.columns else filtered.columns).head(50))

    st.subheader("Data quality summary")
    if quality:
        st.json(quality)
    else:
        st.info("No data quality summary found.")


if __name__ == "__main__":
    main()
