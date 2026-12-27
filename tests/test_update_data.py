"""Deterministic, offline tests for scripts/update_data.py trimming."""
import os, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
from update_data import num, trim_rows  # noqa: E402


class TestNum(unittest.TestCase):
    def test_sentinel_minus_9999_becomes_none(self):
        self.assertIsNone(num("-9999"))
        self.assertIsNone(num(-9999))
        self.assertIsNone(num(-9999.0))

    def test_missing_and_garbage_become_none(self):
        self.assertIsNone(num(None))
        self.assertIsNone(num(""))
        self.assertIsNone(num("not-a-number"))

    def test_numeric_strings_become_rounded_floats(self):
        self.assertEqual(num("3.14159"), 3.1416)
        self.assertEqual(num("0"), 0.0)
        self.assertEqual(num(12), 12.0)


class TestTrimRows(unittest.TestCase):
    def test_row_without_coordinates_is_dropped(self):
        rows = [
            {"station_name": "NoCoords", "latitude": "", "longitude": "101.0"},
            {"station_name": "HasCoords", "latitude": "3.1", "longitude": "101.7"},
        ]
        out = trim_rows(rows)
        self.assertEqual([r["station_name"] for r in out], ["HasCoords"])

    def test_sentinel_values_become_none_and_fields_are_trimmed(self):
        rows = [{"station_name": "S", "latitude": "3.1", "longitude": "101.7",
                 "cum_daily": "-9999", "clean_water_level": "1.25",
                 "unused_upstream_field": "drop me"}]
        (row,) = trim_rows(rows)
        self.assertIsNone(row["cum_daily"])
        self.assertEqual(row["clean_water_level"], 1.25)
        self.assertNotIn("unused_upstream_field", row)

    def test_empty_input_gives_empty_output(self):
        self.assertEqual(trim_rows([]), [])


if __name__ == "__main__":
    unittest.main()
