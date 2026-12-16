import tempfile
import unittest
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import plot_recall_latency as prl  # noqa: E402


class PlotRecallLatencyTests(unittest.TestCase):
    def test_default_selects_raw_datasets_only_for_fig_3_7(self):
        df = prl.load(str(prl.DEFAULT_INPUT), stride=1)
        self.assertEqual(
            sorted(df["dataset"].unique().tolist()),
            ["metr_la_sample.parquet", "pems_bay_sample.parquet"],
        )

    def test_all_datasets_preserves_canonical_order_and_renders_2x2(self):
        df = prl.load(str(prl.DEFAULT_INPUT), stride=1, datasets=["all"])
        chosen = prl.select_datasets(list(dict.fromkeys(df["dataset"])), ["all"])
        self.assertEqual(
            chosen,
            [
                "metr_la_sample.parquet",
                "pems_bay_sample.parquet",
                "metr_la_cleaned.parquet",
                "pems_bay_cleaned.parquet",
            ],
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "all_2x2.png"
            args = prl.parse_args(["--datasets", "all", "--output", str(out_path)])
            agg = prl.aggregate(df, args.latency)
            prl.plot(agg, args)
            self.assertTrue(out_path.is_file())
            self.assertGreater(out_path.stat().st_size, 50_000)


if __name__ == "__main__":
    unittest.main()
