import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import gigo_cleaning as gigo  # noqa: E402


class GigoCleaningValidationTests(unittest.TestCase):
    def test_validate_split_ts_accepts_valid_iso_timestamps(self):
        self.assertEqual(gigo.validate_split_ts("2012-06-01 00:00:00"), "2012-06-01 00:00:00")
        self.assertEqual(gigo.validate_split_ts("2012-06-01T12:30:00"), "2012-06-01 12:30:00")
        self.assertEqual(gigo.validate_split_ts(" 2017-03-12 03:00:00 "), "2017-03-12 03:00:00")

    def test_validate_split_ts_rejects_malformed_and_sql_injection(self):
        bad_values = [
            "",
            "   ",
            "not-a-timestamp",
            "2012-13-45 00:00:00",
            "2012-06-01 00:00:00' OR 1=1 --",
            "2012-06-01 00:00:00'; DROP TABLE t; --",
            "2012-06-01T00:00:00+07:00",
        ]
        for bad in bad_values:
            with self.subTest(split_ts=bad):
                with self.assertRaises(ValueError):
                    gigo.validate_split_ts(bad)

    def test_clean_frame_raises_value_error_for_invalid_split_ts(self):
        with self.assertRaises(ValueError):
            gigo.clean_frame(None, max_gap_steps=3, iqr_action="flag", iqr_accuracy=10000, split_ts="bad'sql")


if __name__ == "__main__":
    unittest.main()
