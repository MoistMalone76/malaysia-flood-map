"""Offline tests for jps_proxy pure helpers and rainfall-table parsing.

Note: importing jps_proxy fetches coordinate feeds at module load (best-effort,
with retries). These tests only assert pure-function behaviour and parsing of a
fake HTML table, so they pass whether or not the network/pools are available.
"""
import os, sys, unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import jps_proxy as jp  # noqa: E402


class TestNormName(unittest.TestCase):
    def test_parenthetical_suffix_is_stripped(self):
        self.assertEqual(jp._norm_name("SMK SS 17 (F2)"), "smk ss 17")

    def test_punctuation_and_case_normalised(self):
        self.assertEqual(jp._norm_name("Sg. Petani  di-Kg. Bkt Belah"), "sg petani di kg bkt belah")

    def test_none_becomes_empty(self):
        self.assertEqual(jp._norm_name(None), "")


class TestIdCore(unittest.TestCase):
    def test_letters_stripped_and_leading_zeros_removed(self):
        self.assertEqual(jp._id_core("0232371RF"), "232371")
        self.assertEqual(jp._id_core("_CJRT0047"), "47")

    def test_no_digits_becomes_empty(self):
        self.assertEqual(jp._id_core("RF"), "")


class TestF(unittest.TestCase):
    def test_sentinel_and_negative_become_none(self):
        self.assertIsNone(jp._f("-9999"))
        self.assertIsNone(jp._f(-1))

    def test_numeric_and_garbage(self):
        self.assertEqual(jp._f("2.5"), 2.5)
        self.assertIsNone(jp._f(None))
        self.assertIsNone(jp._f("abc"))

    def test_nan_and_infinity_become_none(self):
        self.assertIsNone(jp._f("nan"))
        self.assertIsNone(jp._f("inf"))
        self.assertIsNone(jp._f("-inf"))


class TestHaversine(unittest.TestCase):
    def test_same_point_is_zero(self):
        self.assertEqual(jp.haversine_km(3.14, 101.69, 3.14, 101.69), 0.0)

    def test_kl_to_penang_is_about_300km(self):
        km = jp.haversine_km(3.14, 101.69, 5.41, 100.33)
        self.assertTrue(290 < km < 325, km)


class _FakeResp:
    def __init__(self, body):
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


# One fake rainfall table row: No, ID, Name, District, Updated, 6 daily, today, extra
FAKE_HTML = b"""<table><tr>
<td>1</td><td>001RF</td><td>Test Station (F2)</td><td>Petaling</td><td>27/12/2026 09:00:00</td>
<td>1.0</td><td>-9999</td><td>3.0</td><td>0.0</td><td>2.5</td><td>10.0</td><td>4.5</td><td>0.0</td>
</tr></table>"""


class TestParseRainfall(unittest.TestCase):
    def test_daily_sentinel_becomes_none_not_minus_9999(self):
        with patch.object(jp.urllib.request, "urlopen", return_value=_FakeResp(FAKE_HTML)):
            rows = jp.parse_rainfall("SEL", "Selangor")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["rainfall_today"], 4.5)
        self.assertEqual(rows[0]["rainfall_daily"], [1.0, None, 3.0, 0.0, 2.5, 10.0, 4.5])
        self.assertNotIn(-9999.0, rows[0]["rainfall_daily"])


class TestClimateValidation(unittest.TestCase):
    def setUp(self):
        jp._climate_cache.update(t=0, data=None)

    def test_non_feature_collection_is_rejected_and_not_cached(self):
        with patch.object(jp.urllib.request, "urlopen", return_value=_FakeResp(b'{"type":"x"}')):
            with self.assertRaises(ValueError):
                jp.get_climate()
        self.assertIsNone(jp._climate_cache["data"])

    def test_valid_feature_collection_is_returned(self):
        body = b'{"type":"FeatureCollection","features":[{"type":"Feature","geometry":{"type":"Point","coordinates":[101.5,3.2]},"properties":{}}]}'
        with patch.object(jp.urllib.request, "urlopen", return_value=_FakeResp(body)):
            data = jp.get_climate()
        self.assertEqual(data["type"], "FeatureCollection")


if __name__ == "__main__":
    unittest.main()
