import os
import sys
import unittest
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import paired_raw_clean_audit as audit  # noqa: E402
import paired_neighbor_audit as neighbors  # noqa: E402
import smoke_test_lsh_faiss as k3  # noqa: E402


class PairedAuditTests(unittest.TestCase):
    def test_failed_join_causes_unsuccessful_result(self):
        exact = {"method": "exact_knn", "status": "ok", "recall_at_k": 1.0}
        join = {"method": "spark_lsh_join", "status": "error", "recall_at_k": ""}
        self.assertTrue(k3.results_succeeded([exact]))
        self.assertFalse(k3.results_succeeded([exact, join]))
        self.assertFalse(k3.results_succeeded([join]))
        self.assertFalse(k3.results_succeeded([{**exact, "recall_at_k": 0.9}]))

    def test_exact_neighbors_ties_use_seeded_base_order(self):
        base = np.asarray([[0.0], [2.0], [1.0], [1.0]], dtype=np.float32)
        np.testing.assert_array_equal(neighbors.exact_neighbors(base, np.asarray([1.0]), 3), [2, 3, 0])

    def test_arrays_share_key_order(self):
        rows = [
            {"sensor_id": "b", "start_ts": datetime(2020, 1, 1), "end_ts": datetime(2020, 1, 1, 1),
             "raw_values": [1.0, 2.0], "clean_values": [1.0, 3.0]},
            {"sensor_id": "a", "start_ts": datetime(2020, 1, 2), "end_ts": datetime(2020, 1, 2, 1),
             "raw_values": [4.0, 5.0], "clean_values": [4.0, 5.0]},
        ]
        keys, raw, clean = audit.paired_arrays(rows, 2)
        self.assertEqual([key[0] for key in keys], ["b", "a"])
        np.testing.assert_array_equal(raw, [[1, 2], [4, 5]])
        np.testing.assert_array_equal(clean, [[1, 3], [4, 5]])

    def test_duplicate_keys_are_rejected(self):
        row = {"sensor_id": "a", "start_ts": datetime(2020, 1, 1), "end_ts": datetime(2020, 1, 1, 1),
               "raw_values": [1.0], "clean_values": [1.0]}
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            audit.paired_arrays([row, row], 1)

    def test_bad_vector_length_is_rejected(self):
        row = {"sensor_id": "a", "start_ts": datetime(2020, 1, 1), "end_ts": datetime(2020, 1, 1, 1),
               "raw_values": [1.0], "clean_values": [1.0, 2.0]}
        with self.assertRaisesRegex(ValueError, "length"):
            audit.paired_arrays([row], 1)

    def test_file_uri_preserves_unicode_and_existing_uri(self):
        from unittest import mock

        path = Path("folder with spaces") / "dữ liệu"
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("HADOOP_CONF_DIR", None)
            uri = k3.to_uri(path)
            self.assertEqual(Path(uri), path.resolve())
            self.assertEqual(k3.to_uri(os.path.abspath(path)), uri)
        with mock.patch.dict(os.environ, {"HADOOP_CONF_DIR": "/etc/hadoop"}, clear=False):
            uri_hadoop = k3.to_uri(path)
            self.assertTrue(uri_hadoop.startswith("file:///"))
        self.assertEqual(k3.to_uri("hdfs://host/data"), "hdfs://host/data")

    def test_latency_stats_handles_empty_and_zero(self):
        self.assertEqual(k3.latency_stats([])["queries_timed"], 0)
        self.assertEqual(k3.latency_stats([0.0])["qps"], "")

    def test_paired_from_parquet_dir_preserves_order_and_rejects_duplicates(self):
        import tempfile
        import pandas as pd

        with tempfile.TemporaryDirectory() as tmp:
            pdir = Path(tmp)
            pd.DataFrame({
                "sensor_id": ["b", "a"],
                "start_ts": [datetime(2020, 1, 1), datetime(2020, 1, 2)],
                "end_ts": [datetime(2020, 1, 1, 1), datetime(2020, 1, 2, 1)],
                "r0": np.array([1.0, 4.0], dtype=np.float32),
                "r1": np.array([2.0, 5.0], dtype=np.float32),
                "c0": np.array([1.0, 4.0], dtype=np.float32),
                "c1": np.array([3.0, 5.0], dtype=np.float32),
            }).to_parquet(pdir / "part-00000.parquet", index=False)

            keys, raw, clean = audit.paired_from_parquet_dir(pdir, window=2)
            self.assertEqual([k[0] for k in keys], ["b", "a"])
            np.testing.assert_array_equal(raw, [[1.0, 2.0], [4.0, 5.0]])
            np.testing.assert_array_equal(clean, [[1.0, 3.0], [4.0, 5.0]])

            pd.DataFrame({
                "sensor_id": ["b"],
                "start_ts": [datetime(2020, 1, 1)],
                "end_ts": [datetime(2020, 1, 1, 1)],
                "r0": np.array([1.0], dtype=np.float32),
                "r1": np.array([2.0], dtype=np.float32),
                "c0": np.array([1.0], dtype=np.float32),
                "c1": np.array([3.0], dtype=np.float32),
            }).to_parquet(pdir / "part-00001.parquet", index=False)
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                audit.paired_from_parquet_dir(pdir, window=2)

    def test_split_windows_return_indices_matches_arrays(self):
        rng = np.random.default_rng(3)
        x = rng.normal(size=(100, 4)).astype(np.float32)
        base1, q1, c1 = k3.split_windows(x, n_base=60, n_queries=15, seed=11, calib_queries=0, split_mode="random")
        base2, q2, c2, base_idx, q_idx, c_idx = k3.split_windows(
            x, n_base=60, n_queries=15, seed=11, calib_queries=0, split_mode="random", return_indices=True
        )
        np.testing.assert_array_equal(base1, base2)
        np.testing.assert_array_equal(q1, q2)
        self.assertIsNone(c1)
        self.assertIsNone(c2)
        self.assertEqual(len(c_idx), 0)
        np.testing.assert_array_equal(x[base_idx], base1)
        np.testing.assert_array_equal(x[q_idx], q1)

    def test_paired_neighbor_audit_accepts_temporal_buffer_rows(self):
        import csv
        import json
        import tempfile
        from unittest import mock

        with tempfile.TemporaryDirectory() as tmp:
            pdir = Path(tmp)
            metadata = {
                "n_base": 2,
                "n_queries": 1,
                "window": 2,
                "seed": 11,
                "split_mode": "temporal",
                "raw_keep_zero": False,
            }
            (pdir / "metadata.json").write_text(json.dumps(metadata), encoding="utf-8")
            with (pdir / "selected_windows.csv").open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(["sensor_id", "start_ts", "end_ts", "role", "raw_values", "clean_values"])
                writer.writerow(["s1", "2020-01-01T00:00:00", "2020-01-01T00:05:00", "base", "[10.0, 10.0]", "[10.0, 10.0]"])
                writer.writerow(["s1", "2020-01-01T00:10:00", "2020-01-01T00:15:00", "base", "[20.0, 20.0]", "[20.0, 20.0]"])
                writer.writerow(["s1", "2020-01-01T00:20:00", "2020-01-01T00:25:00", "buffer", "[15.0, 15.0]", "[15.0, 15.0]"])
                writer.writerow(["s1", "2020-01-01T01:30:00", "2020-01-01T01:35:00", "query", "[11.0, 11.0]", "[11.0, 11.0]"])
            with mock.patch.object(sys, "argv", ["paired_neighbor_audit.py", "--paired-dir", str(pdir), "--k", "1"]):
                rc = neighbors.main()
            self.assertEqual(rc, 0)
            summary = json.loads((pdir / "neighbor_agreement_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["n_base"], 2)
            self.assertEqual(summary["n_queries"], 1)
            self.assertEqual(summary["mean_neighbor_overlap"], 1.0)


if __name__ == "__main__":
    unittest.main()
