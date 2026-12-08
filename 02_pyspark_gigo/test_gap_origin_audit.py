import unittest

import pandas as pd

from gap_origin_audit import COUNT_FIELDS, update_sensor


class GapOriginTests(unittest.TestCase):
    def test_removed_zero_and_imputation(self):
        timestamps = pd.to_datetime(["2020-01-01 00:00", "2020-01-01 00:05", "2020-01-01 00:10",
                                     "2020-01-01 00:15", "2020-01-01 00:20"])
        raw = pd.DataFrame({"timestamp": timestamps, "speed": [30, 0, 0, 40, 0]})
        clean = pd.DataFrame({"timestamp": timestamps[[0, 1, 3]], "speed": [30, 35, 40]})
        counts = dict.fromkeys(COUNT_FIELDS, 0)
        bounds = {"first_ts": timestamps[0], "last_ts": timestamps[3]}
        update_sensor(counts, raw, clean, bounds)
        self.assertEqual(counts["removed_total"], 2)
        self.assertEqual(counts["removed_inside"], 1)
        self.assertEqual(counts["removed_outside"], 1)
        self.assertEqual(counts["removed_zero"], 2)
        self.assertEqual(counts["imputed_invalid"], 1)
        self.assertEqual(counts["raw_off_grid_inside"], 0)

    def test_duplicate_keys_are_rejected(self):
        t = pd.Timestamp("2020-01-01")
        raw = pd.DataFrame({"timestamp": [t, t], "speed": [1.0, 2.0]})
        clean = pd.DataFrame({"timestamp": [t], "speed": [1.0]})
        with self.assertRaises(pd.errors.MergeError):
            update_sensor(dict.fromkeys(COUNT_FIELDS, 0), raw, clean, {"first_ts": t, "last_ts": t})


if __name__ == "__main__":
    unittest.main()
