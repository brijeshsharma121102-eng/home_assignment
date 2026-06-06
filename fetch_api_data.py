import argparse
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

import requests
from requests import Response


class APIClient:
    def __init__(self, timeout: int = 10, default_headers: Optional[Dict[str, str]] = None):
        self.timeout = timeout
        self.default_headers = default_headers or {}

    def fetch(self, url: str, params: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None) -> Response:
        merged_headers = {**self.default_headers, **(headers or {})}
        try:
            response = requests.get(url, params=params, headers=merged_headers, timeout=self.timeout)
            response.raise_for_status()
            return response
        except requests.exceptions.HTTPError as exc:
            raise RuntimeError(f"HTTP error while fetching {url}: {exc}") from exc
        except requests.exceptions.RequestException as exc:
            raise RuntimeError(f"Connection error while fetching {url}: {exc}") from exc


def save_raw_data(raw_data: bytes, output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(raw_data)
    return output_path


def build_default_output_path(url: str) -> Path:
    timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    safe_name = url.replace("https://", "").replace("http://", "").replace("/", "_")
    return Path("data/raw") / f"raw_{safe_name}_{timestamp}.json"


def parse_kv_pairs(raw_pairs: Optional[str]) -> Dict[str, str]:
    if not raw_pairs:
        return {}

    result: Dict[str, str] = {}
    for segment in raw_pairs.split(","):
        if "=" not in segment:
            continue
        key, value = segment.split("=", 1)
        result[key.strip()] = value.strip()
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch API data and persist raw response locally.")
    parser.add_argument("--url", required=True, help="The API URL or endpoint to request.")
    parser.add_argument("--output", help="Local file path to save raw output. Defaults to data/raw/raw_<url>_<timestamp>.json.")
    parser.add_argument("--params", help="Query string parameters in key=value form, comma-separated.")
    parser.add_argument("--headers", help="Request headers in key=value form, comma-separated.")
    parser.add_argument("--timeout", type=int, default=10, help="HTTP request timeout in seconds.")

    args = parser.parse_args()

    client = APIClient(timeout=args.timeout)
    params = parse_kv_pairs(args.params)
    headers = parse_kv_pairs(args.headers)

    try:
        response = client.fetch(args.url, params=params, headers=headers)
    except RuntimeError as error:
        print(f"Error: {error}")
        return 1

    raw_data = response.content
    output_path = Path(args.output) if args.output else build_default_output_path(args.url)

    try:
        save_raw_data(raw_data, output_path)
    except OSError as error:
        print(f"Failed to save raw data to {output_path}: {error}")
        return 1

    try:
        json.loads(raw_data)
        data_type = "JSON"
    except json.JSONDecodeError:
        data_type = "raw bytes"

    print(f"Successfully fetched data from {args.url}")
    print(f"Saved raw {data_type} output to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
