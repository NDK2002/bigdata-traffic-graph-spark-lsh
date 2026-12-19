import argparse
import sys
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import benchmark_scaling_pandas_vs_spark as scaling  # noqa: E402
import smoke_test_lsh_faiss as k3  # noqa: E402
import smoke_test_pandas_vs_spark as smoke  # noqa: E402


class _FakeVec:
    def __init__(self, arr: np.ndarray) -> None:
        self._arr = arr

    def toArray(self):
        return self._arr.tolist()


class _FakeLSHModel:
    def __init__(self, rand_vecs: np.ndarray) -> None:
        self._java_obj = SimpleNamespace(randUnitVectors=lambda: [_FakeVec(v) for v in rand_vecs])


class SimilarityAndScalingFixTests(unittest.TestCase):
    def test_resolve_split_mode_auto(self):
        self.assertEqual(k3.resolve_split_mode("auto", window=12, stride=1), "temporal")
        self.assertEqual(k3.resolve_split_mode("auto", window=12, stride=12), "random")
        self.assertEqual(k3.resolve_split_mode("auto", window=12, stride=None), "random")
        self.assertEqual(k3.resolve_split_mode("temporal", window=12, stride=12), "temporal")

    def test_temporal_split_enforces_buffer_without_overlap(self):
        n = 500
        ts = np.arange(n, dtype=np.int64) * 300
        x = ts[:, None].astype(np.float32)  # mã hóa timestamp vào cột 0 để kiểm tra biên
        base, queries, calib = k3.split_windows(
            x, n_base=300, n_queries=40, seed=11,
            calib_queries=20, split_mode="temporal", timestamps=ts, buffer_seconds=3600,
        )
        self.assertEqual(len(base), 300)
        self.assertEqual(len(queries), 40)
        self.assertIsNotNone(calib)
        self.assertEqual(len(calib), 20)
        min_eval_ts = min(float(queries[:, 0].min()), float(calib[:, 0].min()))
        max_base_ts = float(base[:, 0].max())
        self.assertLessEqual(max_base_ts, min_eval_ts - 3600.0)
        self.assertTrue(set(queries[:, 0].tolist()).isdisjoint(set(calib[:, 0].tolist())))

    def test_oracle_join_blocked_by_default_unless_explicit(self):
        p = argparse.ArgumentParser()
        k3.add_common_args(p)
        args_default = p.parse_args([])
        self.assertEqual(args_default.calib_queries, 50)
        k3.validate_common_args(p, args_default)

        args_zero = p.parse_args(["--calib-queries", "0"])
        with self.assertRaises(SystemExit):
            k3.validate_common_args(p, args_zero)

        args_oracle = p.parse_args(["--calib-queries", "0", "--allow-oracle-join"])
        k3.validate_common_args(p, args_oracle)

        args_no_join = p.parse_args(["--calib-queries", "0", "--join-quantile", "-1"])
        k3.validate_common_args(p, args_no_join)

    def test_lsh_candidate_frac_chunked_matches_naive(self):
        rng = np.random.default_rng(7)
        base = rng.normal(loc=55.0, scale=8.0, size=(1200, 12)).astype(np.float32)
        queries = rng.normal(loc=55.0, scale=8.0, size=(35, 12)).astype(np.float32)
        v = rng.normal(size=(8, 12))
        v /= np.linalg.norm(v, axis=1, keepdims=True)
        model = _FakeLSHModel(v)
        r = 4.0

        hb = np.floor(base.astype(np.float64) @ v.T / r)
        hq = np.floor(queries.astype(np.float64) @ v.T / r)
        naive = float(np.mean([(hb == h).any(axis=1).mean() for h in hq]))
        chunked = k3.lsh_candidate_frac(model, base, queries, r, chunk_size=250, query_batch=10)
        self.assertAlmostEqual(chunked, naive, places=12)

    def test_load_adjacency_edges_pkl_and_csv(self):
        data_dir = k3.default_data_dir()
        for rel in ("raw/adj_mx.pkl", "raw/adj_mx_bay.pkl"):
            adj_path = data_dir / rel
            if adj_path.exists():
                edges = k3.load_adjacency_edges(adj_path, exclude_self=True)
                self.assertGreater(len(edges), 0)
                sums = defaultdict(float)
                for dst, src, w in edges:
                    self.assertNotEqual(dst, src)
                    self.assertGreater(w, 0.0)
                    sums[dst] += w
                for total in sums.values():
                    self.assertAlmostEqual(total, 1.0, places=6)

        hx_adj = HERE.parent / "01_data_ingestion/hang_xanh_adjacency_gaussian.csv"
        if hx_adj.exists():
            edges = k3.load_adjacency_edges(hx_adj, exclude_self=True)
            self.assertGreater(len(edges), 0)
            sums = defaultdict(float)
            for dst, src, w in edges:
                self.assertNotEqual(dst, src)
                sums[dst] += w
            for total in sums.values():
                self.assertAlmostEqual(total, 1.0, places=6)

    def test_resolve_ivf_nlist(self):
        self.assertEqual(k3.resolve_ivf_nlist(10_000, 0), 100)
        self.assertEqual(k3.resolve_ivf_nlist(16_000_000, 0), 4000)
        self.assertEqual(k3.resolve_ivf_nlist(1_000, 500), 25)

    def test_classify_failure_detects_exit_137(self):
        self.assertEqual(scaling.classify_failure(137, "", ""), "killed")
        self.assertEqual(scaling.classify_failure(-9, "", ""), "killed")
        self.assertEqual(scaling.classify_failure(1, "mem_limit", ""), "mem_limit")

    def test_resolve_sizes_works_on_unpartitioned_parquet_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdir = Path(tmp) / "plain_parquet"
            pdir.mkdir()
            pd.DataFrame({"a": [1, 2, 3, 4]}).to_parquet(pdir / "part-0.parquet", index=False)
            pd.DataFrame({"a": [5, 6]}).to_parquet(pdir / "part-1.parquet", index=False)
            self.assertEqual(scaling.resolve_sizes(["3", "all"], pdir), [3, 6])

    def test_write_summary_md_handles_pandas_only_without_nan(self):
        with tempfile.TemporaryDirectory() as tmp:
            md_path = Path(tmp) / "summary.md"
            df = pd.DataFrame([{
                "run_id": "abc12345", "run_started_utc": "2026-12-19T00:00:00+00:00",
                "dataset": "metr_la", "engine": "pandas", "task": "read_scan", "rows": 1000,
                "repeat": 1, "wall_s": 0.01, "peak_rss_mb": 100.0, "status": "ok",
                "machine": "x86_64", "cpu_logical": 4, "total_ram_gb": 8.0,
                "python": "3.10", "pandas": "2.2", "pyarrow": "20.0", "pyspark": "",
                "spark_master": "", "spark_driver_memory": "",
            }])
            summary = scaling.summarise(df)
            scaling.write_summary_md(df, summary, "abc12345", md_path, [])
            text = md_path.read_text(encoding="utf-8")
            self.assertNotIn("nan s", text)
            self.assertIn("median —", text)

    def test_pandas_rolling_time_mode_respects_dst_gap(self):
        with tempfile.TemporaryDirectory() as tmp:
            pq_path = Path(tmp) / "dst.parquet"
            ts = pd.date_range("2017-03-12 01:50:00", periods=3, freq="5min").append(
                pd.date_range("2017-03-12 03:00:00", periods=3, freq="5min")
            )
            pd.DataFrame({
                "sensor_id": ["s1"] * 6,
                "timestamp": ts,
                "speed": [10.0, 20.0, 30.0, 60.0, 70.0, 80.0],
            }).to_parquet(pq_path, index=False)
            rows_t, sum_t = smoke.pandas_task("rolling_mean_60min", pq_path, rolling_mode="time")
            rows_s, sum_s = smoke.pandas_task("rolling_mean_60min", pq_path, rolling_mode="steps")
            self.assertEqual(rows_t, 6)
            self.assertEqual(rows_s, 6)
            # Với time mode, cụm sau DST (60, 70, 80) có rolling mean [60, 65, 70] -> tổng 10+15+20+60+65+70 = 240
            self.assertAlmostEqual(sum_t, 240.0, places=6)
            # Với steps mode, cụm sau DST bị gộp với cụm trước DST nên nhỏ hơn 240
            self.assertLess(sum_s, sum_t)


if __name__ == "__main__":
    unittest.main()
