from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Iterable, List

import pandas as pd


def read_raw_json_file(file_path: Path) -> List[Dict[str, Any]]:
    with file_path.open("r", encoding="utf-8") as handle:
        raw = json.load(handle)

    if isinstance(raw, dict):
        return [raw]
    if isinstance(raw, list):
        return raw
    raise ValueError(f"Unsupported raw JSON structure in {file_path}")


def load_raw_data(raw_dir: Path) -> pd.DataFrame:
    raw_files = sorted(raw_dir.glob("*.json"))
    if not raw_files:
        raise FileNotFoundError(f"No raw JSON files found in {raw_dir}")

    records: List[Dict[str, Any]] = []
    for path in raw_files:
        raw_records = read_raw_json_file(path)
        records.extend(raw_records)

    if not records:
        raise ValueError("Raw data files are empty or contain no records.")

    return pd.DataFrame.from_records(records)


def normalize_launch_record(record: Dict[str, Any]) -> Dict[str, Any]:
    payloads = record.get("payloads") or []
    cores = record.get("cores") or []
    customers: List[str] = []

    for payload in payloads:
        if isinstance(payload, dict):
            customers.extend([customer for customer in payload.get("customers", []) if customer])
        elif isinstance(payload, (list, tuple)):
            customers.extend([customer for customer in payload if isinstance(customer, str) and customer])
        # payload IDs (strings) do not carry customer details in the launch record

    valid_cores = [core for core in cores if isinstance(core, dict)]

    return {
        "id": record.get("id"),
        "name": record.get("name"),
        "flight_number": record.get("flight_number"),
        "date_utc": record.get("date_utc"),
        "success": record.get("success"),
        "upcoming": record.get("upcoming"),
        "rocket": record.get("rocket"),
        "launchpad": record.get("launchpad"),
        "payload_count": len(payloads),
        "core_count": len(cores),
        "reused_core_count": sum(1 for core in valid_cores if core.get("reused") is True),
        "customer_count": len(set(customers)),
        "details": record.get("details"),
    }


def clean_launch_dataframe(raw_df: pd.DataFrame) -> pd.DataFrame:
    if raw_df.empty:
        return raw_df.copy()

    normalized = pd.DataFrame([normalize_launch_record(record) for record in raw_df.to_dict(orient="records")])
    normalized.drop_duplicates(subset=["id"], inplace=True)

    normalized["date_utc"] = pd.to_datetime(normalized["date_utc"], errors="coerce")
    normalized["launch_year"] = normalized["date_utc"].dt.year
    normalized["success"] = normalized["success"].astype("boolean")
    normalized["upcoming"] = normalized["upcoming"].astype("boolean")

    normalized["status"] = normalized["success"].map({True: "Success", False: "Failure"})
    normalized.loc[normalized["upcoming"].fillna(False), "status"] = "Upcoming"

    return normalized


def compute_quality_report(df: pd.DataFrame) -> Dict[str, Any]:
    missing = df.isna().sum().to_dict()
    duplicate_count = int(df.duplicated(subset=["id"]).sum())
    invalid_dates = int(df["date_utc"].isna().sum())

    return {
        "total_records": len(df),
        "duplicate_records": duplicate_count,
        "invalid_date_count": invalid_dates,
        "missing_values": missing,
    }


def compute_analytics(df: pd.DataFrame) -> Dict[str, Any]:
    if df.empty:
        return {
            "total_launches": 0,
            "success_rate": None,
            "upcoming_count": 0,
            "launches_by_year": {},
            "rocket_usage": {},
            "success_rate_by_year": {},
        }

    total_launches = int(len(df))
    success_rate = float(df["success"].mean()) if df["success"].notna().any() else None
    upcoming_count = int(df["upcoming"].sum())

    launches_by_year = (
        df.dropna(subset=["launch_year"]).groupby("launch_year").size().sort_index().astype(int).to_dict()
    )

    success_rate_by_year = (
        df.dropna(subset=["launch_year"]).groupby("launch_year")["success"].mean().round(2).to_dict()
    )

    rocket_usage = df["rocket"].fillna("Unknown").value_counts().head(10).astype(int).to_dict()

    return {
        "total_launches": total_launches,
        "success_rate": round(success_rate, 3) if success_rate is not None else None,
        "upcoming_count": upcoming_count,
        "launches_by_year": launches_by_year,
        "success_rate_by_year": success_rate_by_year,
        "rocket_usage": rocket_usage,
    }


def load_processed_data(processed_path: Path) -> pd.DataFrame:
    return pd.read_csv(processed_path, parse_dates=["date_utc"])


def load_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)
