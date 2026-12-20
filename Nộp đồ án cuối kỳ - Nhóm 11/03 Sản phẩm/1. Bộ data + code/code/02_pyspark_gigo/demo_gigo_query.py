"""Chạy GIGO và truy vấn Exact KNN trên một lát cắt METR-LA có thể tái lập."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from gigo_cleaning import clean_frame, default_data_dir, read_source, to_uri
from spark_env_check import build_spark

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "03_benchmarks_similarity"))
from smoke_test_lsh_faiss import STEP_SECONDS, sliding_windows  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=default_data_dir() / "interim/metr-la.parquet")
    args = parser.parse_args()
    if not args.input.is_file():
        parser.error(f"Thiếu Parquet thô: {args.input}. Xem hướng dẫn chuẩn bị dữ liệu trong README.")

    from pyspark.sql import functions as F

    spark = build_spark("local[2]", "1g", app_name="demo-gigo-query")
    try:
        # Một cảm biến có cả mốc hợp lệ và mất tín hiệu trong tuần đầu của METR-LA.
        raw = (
            read_source(spark, to_uri(args.input))
            .where(F.col("sensor_id") == "718076")
            .where(F.col("timestamp") < F.lit("2012-03-08 00:00:00").cast("timestamp_ntz"))
        )
        clean, counts, details = clean_frame(raw, max_gap_steps=3, iqr_action="flag", iqr_accuracy=10000)
        try:
            with TemporaryDirectory(prefix="gigo-demo-") as tmp:
                output = Path(tmp) / "clean.parquet"
                # PyArrow có thể ghi lát cắt nhỏ trên Windows khi chưa cài Hadoop native.
                columns = {"timestamp": [], "sensor_id": [], "speed": []}
                for row in clean.select(*columns).toLocalIterator():
                    for name in columns:
                        columns[name].append(row[name])
                columns["timestamp"] = pa.array(columns["timestamp"], type=pa.timestamp("us"))
                pq.write_table(pa.table(columns), output)
                windows = sliding_windows(spark, output, stride=12).orderBy("end_ts").collect()
        finally:
            details.unpersist()
    finally:
        spark.stop()

    if len(windows) < 11:
        parser.error(f"Cần ít nhất 11 cửa sổ hợp lệ, chỉ tìm được {len(windows)}.")

    base, query = windows[:-1], windows[-1]
    x = np.asarray([row.values for row in base], dtype=np.float64)
    q = np.asarray(query.values, dtype=np.float64)
    distances = np.linalg.norm(x - q, axis=1)
    top = np.argsort(distances, kind="stable")[:10]
    print(f"METR-LA | cảm biến {query.sensor_id} | mẫu demo một tuần")
    print(f"GIGO: {len(columns['speed'])} dòng sạch, {counts['imputed_count']} nội suy, "
          f"{counts['unresolved_count']} loại.")
    print(f"Cửa sổ truy vấn: {query.start_ts} → {query.end_ts} "
          f"({len(q)} mốc, cách nhau {STEP_SECONDS // 60} phút)")
    print("Vận tốc (mph):", ", ".join(f"{v:.2f}" for v in q))
    print(f"Exact KNN: 10 cửa sổ gần nhất trong {len(base)} cửa sổ lịch sử")
    for rank, i in enumerate(top, 1):
        row = base[int(i)]
        print(f"{rank:2}. {row.start_ts} → {row.end_ts} | L2 = {distances[i]:.3f}")


if __name__ == "__main__":
    main()
