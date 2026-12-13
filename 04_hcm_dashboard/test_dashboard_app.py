from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest


APP = Path(__file__).with_name("app.py")
VIEWS = Path(__file__).with_name("views")
PAGES = (
    ("Tổng quan pipeline", None),
    ("GIS kiểm chứng", VIEWS / "gis.py"),
    ("Benchmark Explorer: Pandas vs PySpark", VIEWS / "benchmark.py"),
    ("LSH/ANN Explorer: Exact KNN vs. Spark LSH vs. FAISS HNSW", VIEWS / "similarity.py"),
)


class DashboardAppTests(unittest.TestCase):
    def test_all_pages_run_without_exceptions(self):
        app = AppTest.from_file(str(APP)).run(timeout=60)

        for title, page_path in PAGES:
            if page_path is not None:
                app.switch_page(str(page_path)).run(timeout=60)

            self.assertFalse(app.exception, f"{title}: {app.exception}")
            self.assertTrue(app.title, f"{title}: page rendered without a title")
