import sys
import unittest
from pathlib import Path

import pandas as pd

DASH_DIR = Path(__file__).resolve().parent
if str(DASH_DIR) not in sys.path:
    sys.path.insert(0, str(DASH_DIR))

import dashboard_data as data  # noqa: E402


class DashboardSimilarityTests(unittest.TestCase):
    def _sample_rows(self, rows: list[dict]) -> pd.DataFrame:
        base = {
            "dataset": "metr_la_sample.parquet",
            "dataset_name": "METR-LA",
            "stride": 12,
            "k": 10,
            "n_base": 10000,
            "method": "exact_knn",
            "params": "faiss.IndexFlatL2+refine_fp64(x4)",
            "method_label": "Exact KNN",
            "config": "vét cạn + refine fp64",
            "representative": True,
            "status": "ok",
            "recall_at_k": 1.0,
            "candidate_frac": 1.0,
            "lat_mean_ms": 1.0,
            "lat_p50_ms": 1.0,
            "lat_p95_ms": 1.2,
            "qps": 1000.0,
            "build_s": 0.01,
            "index_mb": 1.0,
            "queries_timed": 200,
        }
        return pd.DataFrame([{**base, **r} for r in rows])

    def test_summarise_dedups_repeated_non_ok_even_when_ok_has_single_run(self):
        df = self._sample_rows([
            {"run_id": "r1", "method": "exact_knn", "status": "ok"},
            {
                "run_id": "r1",
                "method": "spark_lsh_join",
                "params": "bucketLength=0.5;numHashTables=16",
                "method_label": "Spark LSH (join theo lô)",
                "config": "bucketLength=0.5, L=16",
                "status": "skipped",
                "recall_at_k": float("nan"),
                "lat_mean_ms": float("nan"),
            },
            {
                "run_id": "r2",
                "method": "spark_lsh_join",
                "params": "bucketLength=0.5;numHashTables=16",
                "method_label": "Spark LSH (join theo lô)",
                "config": "bucketLength=0.5, L=16",
                "status": "skipped",
                "recall_at_k": float("nan"),
                "lat_mean_ms": float("nan"),
            },
        ])
        out, max_repeats = data.summarise_similarity(df)
        self.assertEqual(max_repeats, 2)
        skipped = out[out["status"] == "skipped"]
        self.assertEqual(len(skipped), 1)
        self.assertEqual(int(skipped.iloc[0]["repeats"]), 2)

    def test_summarise_ok_medians_and_repeats_align_by_key(self):
        df = self._sample_rows([
            {"run_id": "r1", "method": "exact_knn", "lat_mean_ms": 1.0},
            {"run_id": "r2", "method": "exact_knn", "lat_mean_ms": 3.0},
            {"run_id": "r3", "method": "exact_knn", "lat_mean_ms": 2.0},
            {
                "run_id": "r1",
                "method": "faiss_hnsw",
                "params": "M=32;efConstruction=40;efSearch=64",
                "method_label": "FAISS HNSW",
                "config": "M=32, efSearch=64",
                "lat_mean_ms": 0.2,
            },
        ])
        out, max_repeats = data.summarise_similarity(df)
        self.assertEqual(max_repeats, 3)
        exact = out[out["method"] == "exact_knn"].iloc[0]
        hnsw = out[out["method"] == "faiss_hnsw"].iloc[0]
        self.assertEqual(float(exact["lat_mean_ms"]), 2.0)
        self.assertEqual(int(exact["repeats"]), 3)
        self.assertEqual(int(hnsw["repeats"]), 1)

    def test_summarise_all_non_ok_counts_repeats(self):
        df = self._sample_rows([
            {"run_id": "r1", "method": "spark_lsh_join", "status": "skipped"},
            {"run_id": "r2", "method": "spark_lsh_join", "status": "skipped"},
        ])
        out, max_repeats = data.summarise_similarity(df)
        self.assertEqual(len(out), 1)
        self.assertEqual(max_repeats, 2)
        self.assertEqual(int(out.iloc[0]["repeats"]), 2)

    def test_summarise_aggregates_duplicate_rows_within_same_run_id(self):
        df = self._sample_rows([
            {"run_id": "same_run", "method": "exact_knn", "lat_mean_ms": 1.0},
            {"run_id": "same_run", "method": "exact_knn", "lat_mean_ms": 5.0},
        ])
        out, max_repeats = data.summarise_similarity(df)
        self.assertEqual(len(out), 1)
        self.assertEqual(max_repeats, 2)
        self.assertEqual(float(out.iloc[0]["lat_mean_ms"]), 3.0)
        self.assertEqual(int(out.iloc[0]["repeats"]), 2)

    def test_representative_pins_ef_construction_and_guards_hnsw_caption(self):
        self.assertTrue(data.is_representative("faiss_hnsw", "M=32;efConstruction=40;efSearch=64"))
        self.assertFalse(data.is_representative("faiss_hnsw", "M=32;efConstruction=100;efSearch=64"))
        self.assertFalse(data.is_representative("faiss_hnsw", "M=32;efConstruction=200;efSearch=64"))

        only_exact = self._sample_rows([{"run_id": "r1", "method": "exact_knn", "representative": True}])
        rep, note = data.representative_subset(only_exact)
        self.assertEqual(len(rep), 1)
        self.assertNotIn("FAISS HNSW", note)

        non_rep_hnsw = self._sample_rows([
            {"run_id": "r1", "method": "exact_knn", "representative": True},
            {
                "run_id": "r1",
                "method": "faiss_hnsw",
                "params": "M=32;efConstruction=100;efSearch=64",
                "method_label": "FAISS HNSW",
                "config": "M=32, efC=100, efSearch=64",
                "representative": False,
            },
        ])
        rep2, note2 = data.representative_subset(non_rep_hnsw)
        self.assertEqual(len(rep2), 1)
        self.assertNotIn("FAISS HNSW", note2)

    def test_summarise_keeps_random_and_temporal_split_modes_separate(self):
        df = self._sample_rows([
            {"run_id": "r1", "split_mode": "random", "lat_mean_ms": 1.0},
            {"run_id": "r2", "split_mode": "temporal", "lat_mean_ms": 5.0},
        ])
        out, max_repeats = data.summarise_similarity(df)
        self.assertEqual(len(out), 2)
        self.assertEqual(max_repeats, 1)
        self.assertEqual(set(out["split_mode"]), {"random", "temporal"})

    def test_scaling_config_key_groups_ivf_across_nlist_values(self):
        k1 = data.scaling_config_key("faiss_ivf_flat", "nlist=100;nprobe=16")
        k2 = data.scaling_config_key("faiss_ivf_flat", "nlist=688;nprobe=16")
        self.assertEqual(k1, k2)
        pq1 = data.scaling_config_key("faiss_ivf_pq", "nlist=100;M=4;nbits=8;nprobe=16")
        pq2 = data.scaling_config_key("faiss_ivf_pq", "nlist=1114;M=4;nbits=8;nprobe=16")
        self.assertEqual(pq1, pq2)
        self.assertEqual(
            data.config_label("exact_knn", "faiss.IndexFlatL2+refine_fp64(x4);threads=1"),
            "vét cạn + refine fp64 (threads=1)",
        )



class DashboardFormatTests(unittest.TestCase):
    def test_fmt_float_half_up_matches_chapter3_rounding(self):
        self.assertEqual(data.fmt_float_half_up(0.5155), "0,516")
        self.assertEqual(data.fmt_float_half_up(0.3675), "0,368")
        self.assertEqual(data.fmt_float_half_up(0.0885), "0,089")
        self.assertEqual(data.fmt_float_half_up(1234.5, 1), "1.234,5")
        self.assertEqual(data.fmt_float_half_up(float("nan")), "—")


if __name__ == "__main__":
    unittest.main()
