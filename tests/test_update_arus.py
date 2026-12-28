"""Offline tests for scripts/update_arus.py validation, trimming, and fetching."""
import json
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import update_arus as ua  # noqa: E402


class _FakeResp:
    def __init__(self, body):
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


VALID = {
    "context": {
        "basin_id": "sungai-langat",
        "cycle_iso": "2026-12-28T15:00:16Z",
        "valid_until_iso": "2027-01-02T09:00:14Z",
        "is_stale": False,
        "antecedent_rain_mm": 299.5,
        "wgs84_bounds": [101.339, 2.625, 101.961, 3.245],
        "observed_gauges": [{"station_id": "g1"}, {"station_id": "g2"}],
        "ensemble_15d": {
            "model": "GFS Ensemble",
            "members": 30,
            "days": [
                {"day_iso": "2026-12-28", "p10_mm": 1.8, "p50_mm": 3.3, "p90_mm": 10.0},
                {"day_iso": "2026-12-29", "p10_mm": 1.4, "p50_mm": 5.9, "p90_mm": 21.9},
            ],
        },
        "hourly_tide_m": [1.96, 2.03, "bad", float("nan")],
        "spatial_rain_grid": {
            "nx": 2,
            "ny": 2,
            "hourly_mm": [[0.25, 2.5], [0.0, 1.25]],
        },
        "warnings": [
            {
                "agency": "METMalaysia",
                "level": "Warning",
                "summary": "Thunderstorms and heavy rain expected.",
                "issued_iso": "2026-12-28T15:50:00Z",
            }
        ],
        "unused_huge_field": "x" * 5000,
    }
}


class TestTrimContext(unittest.TestCase):
    def test_valid_payload_is_trimmed_and_summarized(self):
        out = ua.trim_context(VALID)
        self.assertEqual(out["basin_id"], "sungai-langat")
        self.assertEqual(out["antecedent_rain_mm"], 299.5)
        self.assertEqual(len(out["ensemble_15d"]["days"]), 2)
        self.assertEqual(out["hourly_tide_m"], [1.96, 2.03])
        self.assertEqual(out["spatial_rain_grid"]["max_mm"], 2.5)
        self.assertEqual(out["spatial_rain_grid"]["mean_mm"], 1.0)
        self.assertEqual(len(out["warnings"]), 1)
        self.assertEqual(out["observed_count"], 2)
        self.assertNotIn("observed_gauges", out)
        self.assertNotIn("unused_huge_field", out)
        self.assertNotIn("hourly_mm", out["spatial_rain_grid"])
        self.assertTrue(out["fetched_at"].endswith("Z"))

    def test_non_dict_payload_rejected(self):
        for bad in (None, [], "text", 3):
            with self.assertRaises(ValueError, msg=repr(bad)):
                ua.trim_context(bad)

    def test_missing_context_rejected(self):
        with self.assertRaises(ValueError):
            ua.trim_context({"context": []})

    def test_missing_basin_rejected(self):
        with self.assertRaises(ValueError):
            ua.trim_context({"context": {"ensemble_15d": {"days": []}}})

    def test_empty_context_rejected(self):
        with self.assertRaises(ValueError):
            ua.trim_context({"context": {"basin_id": "sungai-langat"}})

    def test_bad_numbers_ignored(self):
        payload = {"context": {
            "basin_id": "sungai-langat",
            "antecedent_rain_mm": float("inf"),
            "hourly_tide_m": [True, None, "bad", 1.5],
            "spatial_rain_grid": {"nx": True, "ny": 2, "hourly_mm": [[float("nan"), -1, 2.0]]},
        }}
        out = ua.trim_context(payload)
        self.assertNotIn("antecedent_rain_mm", out)
        self.assertNotIn("observed_count", out)
        self.assertEqual(out["hourly_tide_m"], [1.5])
        self.assertEqual(out["spatial_rain_grid"]["max_mm"], 2.0)


class TestFetchContext(unittest.TestCase):
    def test_fetch_parses_and_trims_body(self):
        body = json.dumps(VALID).encode("utf-8")
        with patch.object(ua.urllib.request, "urlopen", return_value=_FakeResp(body)):
            data = ua.fetch_context()
        self.assertEqual(data["basin_id"], "sungai-langat")
        self.assertEqual(len(data["ensemble_15d"]["days"]), 2)

    def test_fetch_rejects_invalid_body(self):
        body = json.dumps({"context": {}}).encode("utf-8")
        with patch.object(ua.urllib.request, "urlopen", return_value=_FakeResp(body)):
            with self.assertRaises(ValueError):
                ua.fetch_context()


if __name__ == "__main__":
    unittest.main()
