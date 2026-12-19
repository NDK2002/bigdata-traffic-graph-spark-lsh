import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from gap_origin_audit import COUNT_FIELDS, main, read_month, update_sensor  # noqa: E402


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

    def test_read_month_normalizes_numeric_sensor_id_and_main_rejects_unreported_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw_part = root / "raw" / "year_month=2020-01"
            clean_part = root / "clean" / "year_month=2020-01"
            raw_part.mkdir(parents=True)
            clean_part.mkdir(parents=True)
            ts = pd.to_datetime(["2020-01-01 00:00", "2020-01-01 00:05"])
            pd.DataFrame({"sensor_id": [101, 101], "timestamp": ts, "speed": [50.0, 52.0]}).to_parquet(
                raw_part / "part.parquet", index=False
            )
            pd.DataFrame({"sensor_id": [101, 102], "timestamp": ts, "speed": [50.0, 52.0]}).to_parquet(
                clean_part / "part.parquet", index=False
            )
            loaded = read_month(raw_part, "2020-01")
            self.assertEqual(loaded["sensor_id"].tolist(), ["101", "101"])

            gap_csv = root / "gaps.csv"
            pd.DataFrame([{
                "sensor_id": "101",
                "rows": 1,
                "first_timestamp": "2020-01-01 00:00:00",
                "last_timestamp": "2020-01-01 00:00:00",
                "duplicate_steps": 0,
                "off_grid_steps": 0,
                "missing_internal_slots": 0,
            }]).to_csv(gap_csv, index=False)

            out_dir = root / "out"
            argv = [
                "gap_origin_audit.py",
                "--raw", str(root / "raw"),
                "--clean", str(root / "clean"),
                "--gap-report", str(gap_csv),
                "--output-dir", str(out_dir),
            ]
            with mock.patch.object(sys, "argv", argv):
                with self.assertRaisesRegex(ValueError, "missing from gap report"):
                    main()
            self.assertFalse(out_dir.exists())

    def test_read_month_none_merges_with_us_timestamps_and_detects_clean_nan(self):
        empty = read_month(None, "2020-01")
        self.assertEqual(str(empty["timestamp"].dtype), "datetime64[us]")
        ts_us = pd.Series(pd.to_datetime(["2020-01-01 00:00", "2020-01-01 00:05"])).astype("datetime64[us]")
        raw = pd.DataFrame({"timestamp": ts_us, "speed": [50.0, 60.0]})
        counts_empty = dict.fromkeys(COUNT_FIELDS, 0)
        update_sensor(counts_empty, raw, empty, None)
        self.assertEqual(counts_empty["removed_total"], 2)

        clean_nan = pd.DataFrame({"timestamp": ts_us, "speed": [50.0, float("nan")]})
        counts_nan = dict.fromkeys(COUNT_FIELDS, 0)
        update_sensor(counts_nan, raw, clean_nan, {"first_ts": ts_us.iloc[0], "last_ts": ts_us.iloc[1]})
        self.assertEqual(counts_nan["changed_valid"], 1)


if __name__ == "__main__":
    unittest.main()
