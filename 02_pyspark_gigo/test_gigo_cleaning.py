import importlib.util
import sys
import unittest
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import gigo_cleaning as gigo  # noqa: E402

HAS_PYSPARK = importlib.util.find_spec("pyspark") is not None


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

    def test_clean_frame_validates_arguments_before_spark(self):
        with self.assertRaises(ValueError):
            gigo.clean_frame(None, max_gap_steps=3, iqr_action="flag", iqr_accuracy=10000, split_ts="bad'sql")
        with self.assertRaises(ValueError):
            gigo.clean_frame(None, max_gap_steps=3, iqr_action="drop", iqr_accuracy=10000)

    def test_display_path_returns_relative_path_for_sibling_data(self):
        sibling_file = gigo.default_data_dir() / "interim" / "metr_la_cleaned.parquet"
        shown = gigo.display_path(sibling_file)
        self.assertEqual(shown, "data/interim/metr_la_cleaned.parquet")


@unittest.skipUnless(HAS_PYSPARK, "Yêu cầu PySpark để kiểm thử clean_frame()")
class GigoCleaningSparkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spark = gigo.build_spark("local[1]", "1g", app_name="test-gigo-cleaning")

    @classmethod
    def tearDownClass(cls):
        cls.spark.stop()

    def _make_df(self, rows):
        from pyspark.sql import types as T

        schema = T.StructType([
            T.StructField("timestamp", T.TimestampNTZType(), True),
            T.StructField("sensor_id", T.StringType(), True),
            T.StructField("speed_raw", T.DoubleType(), True),
        ])
        return self.spark.createDataFrame(rows, schema=schema)

    def test_infinity_not_counted_as_physical_outlier_and_offgrid_not_interpolated(self):
        rows = [
            (datetime(2020, 1, 1, 0, 0, 0), "s1", 40.0),
            (datetime(2020, 1, 1, 0, 2, 0), "s1", 0.0),          # off-grid: must NOT interpolate
            (datetime(2020, 1, 1, 0, 5, 0), "s1", float("inf")), # +Inf: missing, not physical_outlier
            (datetime(2020, 1, 1, 0, 10, 0), "s1", 60.0),
            (datetime(2020, 1, 1, 0, 15, 0), "s1", 95.0),        # physical outlier > 80
            (datetime(2020, 1, 1, 0, 20, 0), "s1", 50.0),
        ]
        out, stats, cached = gigo.clean_frame(self._make_df(rows), max_gap_steps=3, iqr_action="flag", iqr_accuracy=10000)
        try:
            res = {r.timestamp: r.speed for r in out.collect()}
        finally:
            cached.unpersist(blocking=True)
        self.assertEqual(stats["physical_outlier_count"], 1)
        self.assertNotIn(datetime(2020, 1, 1, 0, 2, 0), res)
        self.assertAlmostEqual(res[datetime(2020, 1, 1, 0, 5, 0)], 50.0, places=6)
        self.assertAlmostEqual(res[datetime(2020, 1, 1, 0, 15, 0)], 55.0, places=6)

    def test_split_ts_enforces_causal_test_split_and_no_cross_boundary_fill(self):
        rows = [
            (datetime(2020, 1, 1, 0, 0, 0), "s1", 40.0),
            (datetime(2020, 1, 1, 0, 5, 0), "s1", 0.0),
            (datetime(2020, 1, 1, 0, 10, 0), "s1", 60.0),  # split boundary starts here
            (datetime(2020, 1, 1, 0, 15, 0), "s1", 0.0),
            (datetime(2020, 1, 1, 0, 20, 0), "s1", 20.0),
        ]
        out, _, cached = gigo.clean_frame(
            self._make_df(rows), max_gap_steps=3, iqr_action="flag", iqr_accuracy=10000,
            causal_only=False, split_ts="2020-01-01 00:10:00",
        )
        try:
            res = {r.timestamp: r.speed for r in out.collect()}
        finally:
            cached.unpersist(blocking=True)
        # 00:05 cannot look across split_ts=00:10 to 60.0 -> unresolved
        self.assertNotIn(datetime(2020, 1, 1, 0, 5, 0), res)
        # 00:15 inside test split uses causal forward-fill (60.0), NOT future 20.0 (40.0)
        self.assertAlmostEqual(res[datetime(2020, 1, 1, 0, 15, 0)], 60.0, places=6)

    def test_duplicate_keys_rejected(self):
        rows = [
            (datetime(2020, 1, 1, 0, 0, 0), "s1", 40.0),
            (datetime(2020, 1, 1, 0, 0, 0), "s1", 45.0),
        ]
        with self.assertRaisesRegex(ValueError, "bị trùng"):
            gigo.clean_frame(self._make_df(rows), max_gap_steps=3, iqr_action="flag", iqr_accuracy=10000)


if __name__ == "__main__":
    unittest.main()
