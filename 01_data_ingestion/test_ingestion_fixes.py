import sys
import tempfile
import unittest
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import convert_traffic_to_parquet as ctp  # noqa: E402
import extract_hang_xanh_graph as hx  # noqa: E402
import gigo_data_audit as audit  # noqa: E402


class IngestionFixTests(unittest.TestCase):
    def test_parse_bool_handles_graphml_strings(self):
        self.assertFalse(hx._parse_bool("False", default=True))
        self.assertFalse(hx._parse_bool("false", default=True))
        self.assertFalse(hx._parse_bool("0", default=True))
        self.assertFalse(hx._parse_bool("no", default=True))
        self.assertTrue(hx._parse_bool("True", default=False))
        self.assertTrue(hx._parse_bool("1", default=False))
        self.assertTrue(hx._parse_bool(None, default=True))

    def test_merge_edge_attrs_combines_both_edges(self):
        d1 = {"name": "A", "highway": "secondary", "lanes": "4", "maxspeed": "60", "length": 120.0, "oneway": "False"}
        d2 = {"name": "A", "highway": "primary", "lanes": "2", "maxspeed": "50", "length": 80.0, "oneway": "True"}
        merged = hx._merge_edge_attrs(d1, d2)
        self.assertEqual(merged["length"], 200.0)
        self.assertEqual(merged["highway"], "primary")
        self.assertEqual(merged["lanes"], 2)
        self.assertEqual(merged["maxspeed"], "50")
        self.assertTrue(merged["oneway"])

    def test_gaussian_adjacency_handles_zero_sigma(self):
        G = nx.MultiDiGraph()
        G.add_edge(1, 2, length=100.0)
        G.add_edge(2, 1, length=100.0)
        nodes_df = pd.DataFrame([
            {"node_id": 1, "node_code": "HX_01"},
            {"node_id": 2, "node_code": "HX_02"},
        ])
        adj_bin, adj_gauss, stats = hx.compute_gaussian_adjacency(G, nodes_df, epsilon=0.1)
        self.assertEqual(adj_bin.shape, (2, 2))
        self.assertTrue(np.isfinite(adj_gauss.to_numpy()).all())
        self.assertGreater(stats["std_distance_m"], 0.0)
        self.assertEqual(adj_gauss.loc["HX_01", "HX_01"], 1.0)

    def test_gigo_audit_reports_invalid_timestamps(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "sample.csv"
            csv_path.write_text(
                ",s1,s2\n"
                "2020-01-01 00:00:00,50.0,60.0\n"
                "bad-timestamp,55.0,65.0\n",
                encoding="utf-8",
            )
            stats, detail, hourly = audit.audit_file(csv_path)
            self.assertEqual(stats["invalid_timestamp_count"], 1)
            self.assertEqual(len(detail), 2)
            self.assertEqual(len(hourly), 1)

    def test_default_data_dir_detects_sibling_data(self):
        self.assertTrue(ctp.default_data_dir().exists())
        self.assertTrue(audit.default_data_dir().exists())
        self.assertEqual(ctp.default_data_dir().name, "data")

    def test_dedup_and_normalize_edges_handles_list_highway_and_units(self):
        G = nx.MultiDiGraph()
        G.add_node(1, x=0.0, y=0.0)
        G.add_node(2, x=100.0, y=0.0)
        G.add_edge(1, 2, name="Đường A", highway=["secondary", "primary"], lanes="4.0", maxspeed="50 km/h", length=100.0, oneway=True)
        clean = hx.dedup_and_normalize_edges(G)
        attrs = next(iter(clean.edges(data=True)))[2]
        self.assertEqual(attrs["highway"], "primary")
        self.assertEqual(attrs["lanes"], 4)
        self.assertEqual(attrs["maxspeed"], "50")

    def test_contract_short_splits_preserves_asymmetric_directed_edges(self):
        G = nx.MultiDiGraph()
        G.add_edge(1, 2, name="A", length=50.0, oneway=True)
        G.add_edge(2, 1, name="A", length=50.0, oneway=True)
        G.add_edge(3, 2, name="A", length=50.0, oneway=True)
        H = hx.contract_short_splits(G, max_combined_len=450.0)
        self.assertIn(2, H.nodes())

    def test_convert_handles_submicrosecond_timestamps(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "subus.csv"
            pq_path = Path(tmp) / "subus.parquet"
            csv_path.write_text(
                ",s1,s2\n"
                "2020-01-01 00:00:00.000000500,45.0,55.0\n",
                encoding="utf-8",
            )
            res = ctp.convert(csv_path, pq_path)
            self.assertEqual(res["parquet_records"], 2)

    def test_gigo_audit_handles_all_nat_and_detects_missing_steps(self):
        with tempfile.TemporaryDirectory() as tmp:
            all_nat = Path(tmp) / "all_nat.csv"
            all_nat.write_text(",s1\nbad1,50.0\nbad2,60.0\n", encoding="utf-8")
            stats, _, hourly = audit.audit_file(all_nat)
            self.assertEqual(stats["invalid_timestamp_count"], 2)
            self.assertTrue(hourly.empty)
            self.assertIn("recorded_hour", hourly.columns)

            gapped = Path(tmp) / "gapped.csv"
            gapped.write_text(
                ",s1\n"
                "2017-03-12 01:55:00,60.0\n"
                "2017-03-12 03:00:00,61.0\n",
                encoding="utf-8",
            )
            g_stats, _, _ = audit.audit_file(gapped)
            self.assertEqual(g_stats["missing_5min_step_count"], 12)

    def test_hang_xanh_artifacts_consistency(self):
        nodes_df = pd.read_csv(HERE / "hang_xanh_nodes.csv", encoding="utf-8-sig")
        edges_df = pd.read_csv(HERE / "hang_xanh_edges.csv", encoding="utf-8-sig")
        bidir_oneway = edges_df[edges_df["bidirectional_pair"] & edges_df["oneway"]]
        self.assertTrue(bidir_oneway.empty, "Cạnh hai chiều không được gắn cờ oneway=True")
        self.assertGreater(nodes_df["highway_classes"].nunique(), 1)


if __name__ == "__main__":
    unittest.main()
