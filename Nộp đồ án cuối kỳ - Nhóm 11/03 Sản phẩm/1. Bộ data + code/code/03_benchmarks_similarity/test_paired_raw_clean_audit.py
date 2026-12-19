import os
import unittest
from datetime import datetime
from pathlib import Path

import numpy as np

import paired_raw_clean_audit as audit
import paired_neighbor_audit as neighbors
import smoke_test_lsh_faiss as k3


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


if __name__ == "__main__":
    unittest.main()
