import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import csv_to_partitioned_parquet as k2  # noqa: E402


class CsvToParquetPathTests(unittest.TestCase):
    def test_to_uri_and_local_path_preserve_unicode_and_spaces(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "thư mục có dấu" / "metr_la_sample.parquet"
            target.mkdir(parents=True)
            part = target / "part-000.parquet"
            part.write_bytes(b"12345")

            with mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop("HADOOP_CONF_DIR", None)
                local_uri = k2.to_uri(target)
                self.assertEqual(Path(local_uri), target.resolve())
                self.assertEqual(k2.local_path(local_uri), target.resolve())
                self.assertEqual(k2.local_size_bytes(local_uri), 5)

            with mock.patch.dict(os.environ, {"HADOOP_CONF_DIR": tmp}, clear=False):
                hdfs_mode_uri = k2.to_uri(target)
                self.assertTrue(hdfs_mode_uri.startswith("file:///"))
                self.assertEqual(k2.local_path(hdfs_mode_uri).resolve(), target.resolve())
                self.assertEqual(k2.local_size_bytes(hdfs_mode_uri), 5)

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
