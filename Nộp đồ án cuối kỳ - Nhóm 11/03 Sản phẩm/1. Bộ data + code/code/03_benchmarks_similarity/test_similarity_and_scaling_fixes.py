import argparse
import importlib.util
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

HAS_FAISS = importlib.util.find_spec("faiss") is not None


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
        self.assertEqual(k3.resolve_split_mode("auto", window=12, stride=12), "temporal")
        self.assertEqual(k3.resolve_split_mode("auto", window=12, stride=None), "temporal")
        self.assertEqual(k3.resolve_split_mode("random", window=12, stride=12), "random")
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
        # Tách 3 vùng theo đúng thứ tự thời gian: base | buffer | calib | buffer | queries
        self.assertLessEqual(float(base[:, 0].max()), float(calib[:, 0].min()) - 3600.0)
        self.assertLessEqual(float(calib[:, 0].max()), float(queries[:, 0].min()) - 3600.0)
        self.assertTrue(set(queries[:, 0].tolist()).isdisjoint(set(calib[:, 0].tolist())))
        with self.assertRaises(ValueError):
            k3.split_windows(x, n_base=300, n_queries=40, seed=11, split_mode="temporal", timestamps=None)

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
        self.assertEqual(k3.resolve_ivf_nlist(10, 0), 1)
        self.assertLessEqual(k3.resolve_ivf_nlist(200, 0), 5)

    def test_exact_kth_chunked_matches_naive(self):
        rng = np.random.default_rng(13)
        base = rng.normal(loc=55.0, scale=8.0, size=(1000, 12)).astype(np.float32)
        queries = rng.normal(loc=55.0, scale=8.0, size=(15, 12)).astype(np.float32)
        chunked = k3.exact_kth(base, queries, k=10, chunk_size=137)
        b64 = base.astype(np.float64)
        naive = np.array([
            np.partition(np.sqrt(((b64 - q) ** 2).sum(axis=1)), 9)[9]
            for q in queries.astype(np.float64)
        ])
        np.testing.assert_allclose(chunked, naive, rtol=1e-12, atol=1e-12)

    def test_checksum_validators_detect_nan_and_summarise_skips_later_tasks(self):
        df_nan = pd.DataFrame([
            {"rows": 100, "task": "read_scan", "engine": "pandas", "status": "ok", "result_rows": 100, "checksum": 500.0},
            {"rows": 100, "task": "read_scan", "engine": "spark", "status": "ok", "result_rows": 100, "checksum": float("nan")},
        ])
        self.assertTrue(scaling.checksum_problems(df_nan))
        self.assertTrue(smoke.checksum_report(df_nan.to_dict("records")))

        df_fail = pd.DataFrame([
            {"rows": 100, "task": "read_scan", "engine": "pandas", "status": "ok", "wall_s": 0.1, "peak_rss_mb": 100.0},
            {"rows": 100, "task": "groupby_sensor_hour", "engine": "pandas", "status": "mem_limit", "wall_s": None, "peak_rss_mb": 3200.0},
        ])
        summary = scaling.summarise(df_fail)
        by_task = summary.set_index("task")
        self.assertEqual(by_task.loc["groupby_sensor_hour", "status"], "mem_limit")
        self.assertEqual(by_task.loc["rolling_mean_60min", "status"], "skipped")
        self.assertTrue(pd.isna(by_task.loc["rolling_mean_60min", "rss_med"]))

    def test_classify_failure_detects_exit_137(self):
        self.assertEqual(scaling.classify_failure(137, "", ""), "killed")
        self.assertEqual(scaling.classify_failure(-9, "", ""), "killed")
        self.assertEqual(scaling.classify_failure(1, "mem_limit", ""), "mem_limit")

    def test_resolve_sizes_and_prepare_slice_work_on_unpartitioned_parquet_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            pdir = Path(tmp) / "plain_parquet"
            pdir.mkdir()
            ts = pd.date_range("2020-01-01", periods=6, freq="5min")
            pd.DataFrame({"timestamp": ts[:4], "sensor_id": ["s1"] * 4, "speed": [50.0] * 4}).to_parquet(
                pdir / "part-0.parquet", index=False
            )
            pd.DataFrame({"timestamp": ts[4:], "sensor_id": ["s1"] * 2, "speed": [55.0] * 2}).to_parquet(
                pdir / "part-1.parquet", index=False
            )
            self.assertEqual(scaling.resolve_sizes(["3", "all"], pdir), [3, 6])
            out = smoke.prepare_slice(pdir, 5, Path(tmp) / "slices")
            self.assertEqual(len(pd.read_parquet(out)), 5)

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

    def test_temporal_split_multi_sensor_spreads_queries_across_holdout(self):
        # 200 cảm biến dùng chung 100 mốc thời gian (mô phỏng METR-LA/PEMS-BAY nhiều cảm biến trùng end_ts).
        n_sensors = 200
        n_steps = 100
        ts = np.repeat(np.arange(n_steps, dtype=np.int64) * 3600, n_sensors)
        x = ts[:, None].astype(np.float32)
        buffer_sec = 3600
        base, queries, calib = k3.split_windows(
            x, n_base=None, n_queries=200, seed=11,
            calib_queries=50, split_mode="temporal", timestamps=ts, buffer_seconds=buffer_sec,
        )
        self.assertEqual(len(queries), 200)
        self.assertIsNotNone(calib)
        self.assertEqual(len(calib), 50)
        # 12% của 100 mốc cuối = 12 mốc duy nhất (từ 88..99); 200 truy vấn phải trải rộng nhiều mốc, không dồn 1–2 mốc.
        unique_q_ts = np.unique(queries[:, 0])
        self.assertGreaterEqual(len(unique_q_ts), 8)
        holdout_start = 88 * 3600.0
        self.assertGreaterEqual(float(queries[:, 0].min()), holdout_start)
        # calib tách riêng trước queries với vùng đệm >= buffer_sec, và base tách riêng trước calib >= buffer_sec.
        self.assertLessEqual(float(calib[:, 0].max()), holdout_start - buffer_sec)
        self.assertLessEqual(float(base[:, 0].max()), float(calib[:, 0].min()) - buffer_sec)

    @unittest.skipUnless(HAS_FAISS, "Yêu cầu faiss-cpu")
    def test_ivf_pq_recall_uses_exact_float64_not_adc_distance(self):
        from unittest import mock

        rng = np.random.default_rng(42)
        n_base, dim, k = 1200, 12, 5
        base = rng.normal(loc=50.0, scale=10.0, size=(n_base, dim)).astype(np.float32)
        queries = rng.normal(loc=50.0, scale=10.0, size=(20, dim)).astype(np.float32)
        true_kth = k3.exact_kth(base, queries, k)
        base_c, queries_c = k3.center(base, queries)

        # Đặt sẵn 5 vector cực xa ở cuối base; giả lập IndexIVFPQ trả về ADC distance = 0.0 cho các ID cực xa này.
        far_base = base.copy()
        far_base[-k:] = 10_000.0
        far_base_c, far_queries_c = k3.center(far_base, queries)
        far_true_kth = k3.exact_kth(far_base, queries, k)
        fake_adc_dists = [np.zeros(k, dtype=np.float32) for _ in range(len(queries))]
        fake_far_ids = [np.arange(n_base - k, n_base, dtype=np.int64) for _ in range(len(queries))]
        fake_times = [0.001] * len(queries)

        with mock.patch.object(k3, "search_one_by_one", return_value=(fake_adc_dists, fake_far_ids, fake_times)):
            rows = k3.run_ivf_pq(
                far_base_c, far_queries_c, far_true_kth, k,
                nlist=16, m_sub=4, nbits=8, nprobes=[4],
                raw_base=far_base, raw_queries=queries,
            )
        self.assertEqual(len(rows), 1)
        # Nếu dùng ADC distance (=0.0) thì recall sẽ bị thổi phồng thành 1.0; tính lại Euclid thật phải ra 0.0.
        self.assertEqual(rows[0]["recall_at_k"], 0.0)

        # Kiểm chứng thêm trên lời gọi FAISS thật (cả one-by-one và batch) và kích thước tập train IVF.
        real_rows = k3.run_ivf_pq(
            base_c, queries_c, true_kth, k,
            nlist=16, m_sub=4, nbits=8, nprobes=[4, 16],
            raw_base=base, raw_queries=queries,
        )
        self.assertEqual(len(real_rows), 2)
        self.assertGreaterEqual(real_rows[1]["recall_at_k"], real_rows[0]["recall_at_k"])
        self.assertLessEqual(real_rows[1]["recall_at_k"], 1.0)

        big_dummy = np.zeros((250_000, 4), dtype=np.float32)
        self.assertEqual(len(k3._ivf_train_sample(big_dummy, eff_nlist=100, seed=11)), 100_000)
        self.assertEqual(len(k3._ivf_train_sample(big_dummy, eff_nlist=500, seed=11)), 128_000)

    def test_pandas_read_scan_uses_column_pruning_and_matches_full_read(self):
        from unittest import mock

        with tempfile.TemporaryDirectory() as tmp:
            pq_path = Path(tmp) / "scan.parquet"
            ts = pd.date_range("2017-01-01 00:00:00", periods=50, freq="5min")
            pd.DataFrame({
                "sensor_id": [f"s{i % 5}" for i in range(50)],
                "timestamp": ts,
                "speed": np.linspace(10.0, 70.0, 50),
            }).to_parquet(pq_path, index=False)

            real_read_parquet = pd.read_parquet
            seen_columns = []

            def spy_read_parquet(*args, **kwargs):
                seen_columns.append(kwargs.get("columns"))
                return real_read_parquet(*args, **kwargs)

            with mock.patch.object(pd, "read_parquet", side_effect=spy_read_parquet):
                pruned_rows, pruned_sum = smoke.pandas_task("read_scan", pq_path)
                full_rows, full_sum = smoke.pandas_task("read_scan", pq_path, column_pruning=False)

            self.assertEqual(seen_columns[0], ["speed"])
            self.assertIsNone(seen_columns[1])
            self.assertEqual(pruned_rows, full_rows)
            rel_diff = abs(pruned_sum - full_sum) / max(abs(full_sum), 1.0)
            self.assertLessEqual(rel_diff, smoke.CHECKSUM_REL_TOL)


if __name__ == "__main__":
    unittest.main()
