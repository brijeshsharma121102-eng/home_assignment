import unittest

import pandas as pd
from src.data_pipeline import clean_launch_dataframe, compute_analytics, compute_quality_report


class TestDataPipeline(unittest.TestCase):
    def test_clean_launch_dataframe(self):
        raw_df = pd.DataFrame(
            [
                {
                    "id": "1",
                    "name": "Test Launch",
                    "date_utc": "2022-01-01T00:00:00.000Z",
                    "success": True,
                    "upcoming": False,
                    "rocket": "Falcon 9",
                    "payloads": [{"customers": ["NASA"]}],
                    "cores": [{"reused": False}],
                },
                {
                    "id": "2",
                    "name": "Future Launch",
                    "date_utc": "2025-05-20T00:00:00.000Z",
                    "success": None,
                    "upcoming": True,
                    "rocket": "Falcon Heavy",
                    "payloads": [],
                    "cores": [],
                },
            ]
        )

        cleaned = clean_launch_dataframe(raw_df)

        self.assertEqual(cleaned.loc[cleaned["id"] == "1", "launch_year"].iloc[0], 2022)
        self.assertEqual(cleaned.loc[cleaned["id"] == "1", "payload_count"].iloc[0], 1)
        self.assertEqual(cleaned.loc[cleaned["id"] == "1", "status"].iloc[0], "Success")
        self.assertEqual(cleaned.loc[cleaned["id"] == "2", "status"].iloc[0], "Upcoming")

    def test_clean_launch_dataframe_with_payload_ids(self):
        raw_df = pd.DataFrame(
            [
                {
                    "id": "3",
                    "name": "ID Payload Launch",
                    "date_utc": "2023-06-01T00:00:00.000Z",
                    "success": True,
                    "upcoming": False,
                    "rocket": "Falcon 9",
                    "payloads": ["647330f5a2c0d10014a1fce4"],
                    "cores": [{"reused": False}],
                }
            ]
        )

        cleaned = clean_launch_dataframe(raw_df)
        self.assertEqual(cleaned.loc[cleaned["id"] == "3", "payload_count"].iloc[0], 1)
        self.assertEqual(cleaned.loc[cleaned["id"] == "3", "customer_count"].iloc[0], 0)

    def test_compute_analytics_and_quality(self):
        df = pd.DataFrame(
            [
                {"id": "1", "date_utc": pd.to_datetime("2021-01-01"), "success": True, "upcoming": False, "launch_year": 2021, "rocket": "Falcon 9"},
                {"id": "2", "date_utc": pd.to_datetime("2022-02-01"), "success": False, "upcoming": False, "launch_year": 2022, "rocket": "Falcon Heavy"},
            ]
        )

        quality = compute_quality_report(df)
        analytics = compute_analytics(df)

        self.assertEqual(quality["total_records"], 2)
        self.assertEqual(analytics["total_launches"], 2)
        self.assertEqual(analytics["success_rate"], 0.5)
        self.assertEqual(analytics["launches_by_year"], {2021: 1, 2022: 1})
        self.assertEqual(analytics["rocket_usage"]["Falcon 9"], 1)
