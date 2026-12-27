"""Offline tests for scripts/update_climate.py validation and fetching."""
import json
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import update_climate as uc  # noqa: E402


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
    "type": "FeatureCollection",
    "features": [{
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [101.5, 3.2]},
        "properties": {"original_location": "Test", "district": "Klang"},
    }],
}


class TestValidateGeojson(unittest.TestCase):
    def test_valid_feature_collection_passes_through(self):
        self.assertIs(uc.validate_geojson(VALID), VALID)

    def test_non_feature_collection_rejected(self):
        with self.assertRaises(ValueError):
            uc.validate_geojson({"type": "Feature", "features": []})

    def test_empty_features_rejected(self):
        with self.assertRaises(ValueError):
            uc.validate_geojson({"type": "FeatureCollection", "features": []})

    def test_feature_without_numeric_coordinates_rejected(self):
        for coords in (None, [101.5], ["a", "b"], [True, 3.2],
                       [float("nan"), 3.2], [float("inf"), 3.2],
                       [181, 3.2], [101.5, 91]):
            bad = {"type": "FeatureCollection", "features": [{
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": coords},
                "properties": {},
            }]}
            with self.assertRaises(ValueError, msg=repr(coords)):
                uc.validate_geojson(bad)

    def test_non_dict_feature_rejected(self):
        bad = {"type": "FeatureCollection", "features": ["not a feature"]}
        with self.assertRaises(ValueError):
            uc.validate_geojson(bad)


class TestFetchGeojson(unittest.TestCase):
    def test_fetch_parses_and_validates_body(self):
        body = json.dumps(VALID).encode("utf-8")
        with patch.object(uc.urllib.request, "urlopen", return_value=_FakeResp(body)):
            data = uc.fetch_geojson()
        self.assertEqual(data["type"], "FeatureCollection")
        self.assertEqual(len(data["features"]), 1)

    def test_fetch_rejects_invalid_body(self):
        body = json.dumps({"type": "FeatureCollection", "features": []}).encode("utf-8")
        with patch.object(uc.urllib.request, "urlopen", return_value=_FakeResp(body)):
            with self.assertRaises(ValueError):
                uc.fetch_geojson()


if __name__ == "__main__":
    unittest.main()
