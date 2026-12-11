import hashlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from verify_gate_a import audit_sensor, main, read_frame, sha256, window_ends


class GateATests(unittest.TestCase):
    def test_windows_reject_gap_zero_nan_and_step_mismatch(self):
        ts = np.arange(24) * 300
        self.assertEqual(len(window_ends(ts, np.ones(24))), 13)
        ts[12:] += 3600
        self.assertEqual(len(window_ends(ts, np.ones(24))), 2)
        speeds = np.ones(24)
        speeds[0] = 0
        self.assertEqual(len(window_ends(ts, speeds)), 1)
        speeds_nan = np.ones(24)
        speeds_nan[23] = np.nan
        self.assertEqual(len(window_ends(ts, speeds_nan)), 1)
        # Trùng 1 bước (0s) và nhảy 1 bước (600s) vẫn cho hiệu đầu-cuối 3300s nhưng phải bị chặn.
        bad_ts = np.array([0, 0, 600, 900, 1200, 1500, 1800, 2100, 2400, 2700, 3000, 3300])
        with self.assertRaises(AssertionError):
            window_ends(bad_ts, np.ones(12))

    def test_interpolation_and_boundary_removal(self):
        raw = pd.DataFrame({"timestamp": pd.date_range("2020-01-01", periods=15, freq="5min"),
                            "speed": [10., 0., 0., 40.] + [40.] * 10 + [0.]})
        clean = raw.iloc[:-1].copy()
        clean.loc[1:2, "speed"] = [20., 30.]
        result = audit_sensor("s1", raw, clean)
        self.assertEqual(result["imputed_zero"], 2)
        self.assertEqual(result["removed_outside"], 1)
        self.assertEqual(result["restored_windows"], 3)
        clean.loc[1, "speed"] = 25.
        with self.assertRaises(AssertionError):
            audit_sensor("s1", raw, clean)

    def test_integer_speed_dtype_does_not_truncate_interpolation(self):
        raw = pd.DataFrame({
            "timestamp": pd.date_range("2020-01-01", periods=4, freq="5min"),
            "speed": [10, 0, 0, 20],  # int64
        })
        clean = pd.DataFrame({
            "timestamp": pd.date_range("2020-01-01", periods=4, freq="5min"),
            "speed": [10.0, 10.0 + 10.0 / 3, 10.0 + 20.0 / 3, 20.0],
        })
        result = audit_sensor("s_int", raw, clean)
        self.assertEqual(result["imputed_zero"], 2)

    def test_outlier_interpolation_and_long_cluster_removal(self):
        ts = pd.date_range("2020-01-01", periods=25, freq="5min")
        raw_speed = [50.0] * 25
        raw_speed[2] = 85.0  # 1 điểm >80 mph -> nội suy về 50.0
        raw_speed[10:14] = [82.0, 83.0, 84.0, 85.0]  # 4 điểm >80 mph -> loại bỏ
        raw = pd.DataFrame({"timestamp": ts, "speed": raw_speed})
        clean = raw.drop(index=[10, 11, 12, 13]).copy()
        clean.loc[2, "speed"] = 50.0
        result = audit_sensor("s_out", raw, clean)
        self.assertEqual(result["imputed_outlier"], 1)
        self.assertEqual(result["removed_outlier"], 4)
        self.assertEqual(result["removed_inside"], 4)
        self.assertEqual(result["raw_windows"], 14)
        self.assertEqual(result["clean_windows"], 0)
        self.assertEqual(result["lost_windows"], 14)

    def test_dst_inside_and_outside_clean_bounds(self):
        before = pd.date_range("2017-03-12 01:00:00", periods=12, freq="5min")
        after = pd.date_range("2017-03-12 03:00:00", periods=12, freq="5min")
        raw = pd.DataFrame({"timestamp": before.append(after), "speed": [60.0] * 24})
        result = audit_sensor("s_dst", raw, raw.copy())
        self.assertEqual(result["raw_missing_inside"], 12)
        self.assertEqual(result["dst_missing_slots"], 12)
        self.assertEqual(result["raw_windows"], 2)
        self.assertEqual(result["clean_windows"], 2)

        # Nếu đoạn trước DST toàn 0 bị loại ngoài biên clean, DST nằm ngoài [ct[0], ct[-1]].
        raw_edge = pd.DataFrame({
            "timestamp": before[-4:].append(after[:4]),
            "speed": [0.0, 0.0, 0.0, 0.0, 55.0, 55.0, 55.0, 55.0],
        })
        clean_edge = raw_edge.iloc[4:].copy()
        result_edge = audit_sensor("s_dst_edge", raw_edge, clean_edge)
        self.assertEqual(result_edge["removed_outside"], 4)
        self.assertEqual(result_edge["raw_missing_inside"], 0)
        self.assertEqual(result_edge["dst_missing_slots"], 0)

    def test_sha256_and_read_frame_rejects_null_sensor_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sample = root / "sample.bin"
            payload = b"gate-a-checksum-test"
            sample.write_bytes(payload)
            self.assertEqual(sha256(sample), hashlib.sha256(payload).hexdigest())

            bad_parquet = root / "bad.parquet"
            table = pa.table({
                "sensor_id": pa.array(["101", None], type=pa.string()),
                "timestamp": pa.array(pd.date_range("2020-01-01", periods=2, freq="5min"), type=pa.timestamp("us")),
                "speed": pa.array([50.0, 52.0], type=pa.float64()),
            })
            pq.write_table(table, bad_parquet)
            with self.assertRaises(AssertionError):
                read_frame(bad_parquet)

    def test_main_does_not_create_output_dir_on_missing_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_dir = root / "out"
            argv = [
                "verify_gate_a.py",
                "--metr-raw", str(root / "missing_metr.parquet"),
                "--pems-raw", str(root / "missing_pems.parquet"),
                "--output-dir", str(out_dir),
            ]
            with mock.patch.object(sys, "argv", argv):
                with self.assertRaises(SystemExit):
                    main()
            self.assertFalse(out_dir.exists())


if __name__ == "__main__":
    unittest.main()
