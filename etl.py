import argparse
import json
from pathlib import Path

from src.data_pipeline import (
    clean_launch_dataframe,
    compute_analytics,
    compute_quality_report,
    load_raw_data,
)


DEFAULT_RAW_DIR = Path("data/raw")
DEFAULT_PROCESSED_DIR = Path("data/processed")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run ETL on raw launch API extracts and save processed outputs.")
    parser.add_argument("--raw-dir", default=DEFAULT_RAW_DIR, help="Directory containing raw JSON API extracts.")
    parser.add_argument("--processed-dir", default=DEFAULT_PROCESSED_DIR, help="Directory to write processed outputs.")
    args = parser.parse_args()

    raw_dir = Path(args.raw_dir)
    processed_dir = Path(args.processed_dir)
    processed_dir.mkdir(parents=True, exist_ok=True)

    try:
        raw_df = load_raw_data(raw_dir)
    except (FileNotFoundError, ValueError) as error:
        print(f"ETL failed: {error}")
        return 1

    cleaned_df = clean_launch_dataframe(raw_df)
    quality_report = compute_quality_report(cleaned_df)
    analytics_report = compute_analytics(cleaned_df)

    output_csv = processed_dir / "launches_cleaned.csv"
    output_summary = processed_dir / "launch_summary.json"
    output_quality = processed_dir / "data_quality_summary.json"

    cleaned_df.to_csv(output_csv, index=False)
    output_summary.write_text(json.dumps(analytics_report, indent=2), encoding="utf-8")
    output_quality.write_text(json.dumps(quality_report, indent=2), encoding="utf-8")

    print(f"ETL completed successfully.")
    print(f"Processed data saved to: {output_csv}")
    print(f"Analytics summary saved to: {output_summary}")
    print(f"Data quality report saved to: {output_quality}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
