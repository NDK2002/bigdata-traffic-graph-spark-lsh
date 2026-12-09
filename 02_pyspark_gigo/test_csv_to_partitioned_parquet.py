import tempfile
import unittest
from pathlib import Path

import csv_to_partitioned_parquet as k2


class CsvToParquetPathTests(unittest.TestCase):
    def test_to_uri_and_local_path_preserve_unicode_and_spaces(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "thư mục có dấu" / "metr_la_sample.parquet"
            target.mkdir(parents=True)
            part = target / "part-000.parquet"
            part.write_bytes(b"12345")

            uri = k2.to_uri(target)
            self.assertTrue(uri.startswith("file:///"))
            self.assertIn("thư mục có dấu/metr_la_sample.parquet", uri)
            self.assertNotIn("%20", uri)
            self.assertEqual(k2.local_path(uri), target.resolve())
            self.assertEqual(k2.local_size_bytes(uri), 5)

    def test_remote_uri_returns_none_for_local_size(self):
        self.assertEqual(k2.to_uri("hdfs://namenode:9000/data/out"), "hdfs://namenode:9000/data/out")
        self.assertIsNone(k2.local_size_bytes("hdfs://namenode:9000/data/out"))
        self.assertIsNone(k2.local_size_bytes("s3a://bucket/path"))

    def test_percent_encoded_file_uri_still_resolves(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "space folder"
            target.mkdir()
            encoded_uri = target.resolve().as_uri()
            self.assertEqual(k2.local_path(encoded_uri), target.resolve())


if __name__ == "__main__":
    unittest.main()
