import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPORT_DIR = Path(__file__).resolve().parent
if str(REPORT_DIR) not in sys.path:
    sys.path.insert(0, str(REPORT_DIR))

import build_ch3_figures as ch3  # noqa: E402


class BuildCh3FiguresTests(unittest.TestCase):
    def test_build_ch3_figures_renders_into_isolated_dir_without_mixing_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            with mock.patch.object(ch3, "OUT_DIR", tmp_dir):
                ch3.build_fig_3_5()
                ch3.build_fig_3_6()
            self.assertTrue((tmp_dir / "fig_3_5_spark_tuning_scaling.png").is_file())
            self.assertTrue((tmp_dir / "fig_3_6_knn_lsh_faiss_tradeoff.png").is_file())
            self.assertGreater((tmp_dir / "fig_3_6_knn_lsh_faiss_tradeoff.png").stat().st_size, 10_000)


if __name__ == "__main__":
    unittest.main()
