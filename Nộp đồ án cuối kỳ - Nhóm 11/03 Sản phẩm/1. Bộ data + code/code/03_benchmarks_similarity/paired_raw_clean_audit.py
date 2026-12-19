"""Compare similarity search methods on the same raw/clean window keys, base keys and query keys."""
from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import sys
import tempfile
import time
from datetime import timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import smoke_test_lsh_faiss as k3  # noqa: E402

MAX_PAIRED_WINDOWS = 500_000


def paired_arrays(rows, window: int):
    keys, raw, clean = [], [], []
    seen = set()
    for row in rows:
        key = (row["sensor_id"], row["start_ts"], row["end_ts"])
        if key in seen:
            raise ValueError(f"Duplicate window key: {key}")
        seen.add(key)
        if len(row["raw_values"]) != window or len(row["clean_values"]) != window:
            raise ValueError(f"Invalid vector length for {key}")
        keys.append(key)
        raw.append(row["raw_values"])
        clean.append(row["clean_values"])
    return keys, np.asarray(raw, dtype=np.float32), np.asarray(clean, dtype=np.float32)


def paired_from_parquet_dir(parquet_dir: str | Path, window: int) -> tuple[list[tuple], np.ndarray, np.ndarray]:
    """Đọc các tệp Parquet trung gian đã phẳng hóa (sensor_id, start_ts, end_ts, r0.., c0..) thành mảng numpy."""
    import pyarrow.parquet as pq

    files = sorted(Path(parquet_dir).glob("part-*.parquet"))
    n = sum(pq.ParquetFile(f).metadata.num_rows for f in files)
    if n == 0:
        return [], np.empty((0, window), dtype=np.float32), np.empty((0, window), dtype=np.float32)
    raw_cols = [f"r{j}" for j in range(window)]
    clean_cols = [f"c{j}" for j in range(window)]
    expected_cols = {"sensor_id", "start_ts", "end_ts", *raw_cols, *clean_cols}

    raw_x = np.empty((n, window), dtype=np.float32)
    clean_x = np.empty((n, window), dtype=np.float32)
    keys: list[tuple] = []
    seen: set[tuple] = set()
    pos = 0
    for f in files:
        table = pq.read_table(f)
        missing = expected_cols.difference(table.column_names)
        if missing:
            raise ValueError(f"Missing expected columns in {f.name}: {sorted(missing)}")
        rows_f = table.num_rows
        sensors = table.column("sensor_id").to_pylist()
        starts = table.column("start_ts").to_pylist()
        ends = table.column("end_ts").to_pylist()
        for key in zip(sensors, starts, ends):
            if key in seen:
                raise ValueError(f"Duplicate window key: {key}")
            seen.add(key)
            keys.append(key)
        for j, col in enumerate(raw_cols):
            raw_x[pos:pos + rows_f, j] = table.column(col).to_numpy()
        for j, col in enumerate(clean_cols):
            clean_x[pos:pos + rows_f, j] = table.column(col).to_numpy()
        pos += rows_f
    return keys, raw_x, clean_x


def load_paired_windows(ordered_df, window: int, scratch: str | Path | None = None) -> tuple[list[tuple], np.ndarray, np.ndarray]:
    """Ghi DataFrame cửa sổ ghép cặp ra Parquet trung gian phẳng rồi đọc bằng pyarrow để tránh collect() lên heap driver."""
    from pyspark.sql import functions as F

    tmp_root = Path(scratch) if scratch else k3.default_scratch_dir()
    tmp_root.mkdir(parents=True, exist_ok=True)
    out = Path(tempfile.mkdtemp(prefix="paired_windows_", dir=tmp_root))
    try:
        cols = [
            F.col("sensor_id"),
            F.col("start_ts"),
            F.col("end_ts"),
            *[F.col("raw_values")[j].cast("float").alias(f"r{j}") for j in range(window)],
            *[F.col("clean_values")[j].cast("float").alias(f"c{j}") for j in range(window)],
        ]
        # Kiểm tra độ dài mảng phía executor trước khi phẳng hóa và ghi Parquet trung gian.
        bad_len = ordered_df.where(
            (F.size("raw_values") != window) | (F.size("clean_values") != window)
        ).limit(1).count()
        if bad_len:
            raise ValueError(f"Invalid vector length: expected {window}")
        ordered_df.select(*cols).write.mode("overwrite").parquet(k3.to_uri(out))
        return paired_from_parquet_dir(out, window)
    finally:
        shutil.rmtree(out, ignore_errors=True)


def main() -> int:
    data_dir = k3.default_data_dir()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", default=str(data_dir / "interim/metr_la_sample.parquet"))
    parser.add_argument("--clean", default=str(data_dir / "interim/metr_la_cleaned.parquet"))
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--n-base", type=int, default=10000)
    parser.add_argument("--n-queries", type=int, default=50)
    parser.add_argument("--lsh-queries", type=int, default=10)
    parser.add_argument("--window", type=int, default=12)
    parser.add_argument("--stride", type=int, default=12)
    parser.add_argument("--seed", type=int, default=11)
    parser.add_argument("--split-mode", choices=("auto", "temporal", "random"), default="auto",
                        help="Chế độ tách base/queries (mặc định auto -> temporal chống rò rỉ)")
    parser.add_argument("--raw-keep-zero", action="store_true",
                        help="Include raw windows containing zero sentinels for exploratory comparison")
    parser.add_argument("--raw-enforce-bounds", action="store_true",
                        help="Drop raw windows with physical outliers (>80 mph) before pairing (off by default)")
    parser.add_argument("--master", default="local[4]")
    parser.add_argument("--driver-memory", default="3g")
    parser.add_argument("--shuffle-partitions", type=int, default=16)
    args = parser.parse_args()
    if args.n_base < 10 or args.n_queries < 1 or args.window < 1 or args.stride < 1:
        parser.error("n-base must be >= 10; n-queries, window and stride must be positive")
    if not 0 <= args.lsh_queries <= args.n_queries or args.shuffle_partitions < 1:
        parser.error("lsh-queries must be between 0 and n-queries; shuffle-partitions must be positive")
    needed = args.n_base + args.n_queries
    if needed > MAX_PAIRED_WINDOWS:
        parser.error(f"n-base + n-queries ({needed:,}) exceeds safety limit {MAX_PAIRED_WINDOWS:,}")
    for source in (args.raw, args.clean):
        if not Path(source).exists():
            parser.error(f"Source does not exist: {source}")
    output = Path(args.output_dir)
    if output.exists():
        parser.error(f"Output directory already exists: {output}")

    args.k = 10
    args.bucket_length = 4.0
    args.hash_tables = 8
    args.join_quantile = -1.0
    args.calib_queries = 0
    args.split_mode = k3.resolve_split_mode(args.split_mode, args.window, args.stride)
    args.hnsw_m = 32
    args.ef_construction = 40
    args.ef_search = [16, 32, 64, 128]
    started = time.perf_counter()
    print("Creating raw and clean windows and selecting shared keys...", flush=True)
    spark = k3.build_session(args, "Nhom11-paired-raw-clean")
    try:
        from pyspark.sql import functions as F

        raw = k3.sliding_windows(
            spark, args.raw, args.window, args.stride, args.raw_keep_zero,
            enforce_physical_bounds=args.raw_enforce_bounds,
        ).select(
            "sensor_id", "start_ts", "end_ts", F.col("values").alias("raw_values")
        )
        clean = k3.sliding_windows(spark, args.clean, args.window, args.stride).select(
            "sensor_id", "start_ts", "end_ts", F.col("values").alias("clean_values")
        )
        shared = raw.join(clean, ["sensor_id", "start_ts", "end_ts"], "inner")
        ordered = shared.orderBy(
            F.xxhash64("sensor_id", "start_ts", "end_ts", F.lit(args.seed)),
            "sensor_id", "start_ts", "end_ts",
        ).limit(needed)
        keys, raw_x, clean_x = load_paired_windows(ordered, args.window)
        if len(keys) != needed:
            raise ValueError(f"Need {needed} shared windows; found {len(keys)}")
        ts_sec = np.asarray(
            [int((end if end.tzinfo is not None else end.replace(tzinfo=timezone.utc)).timestamp()) for _, _, end in keys],
            dtype=np.int64,
        )
        buffer_sec = args.window * k3.STEP_SECONDS if args.split_mode == "temporal" else 0
        if args.split_mode == "temporal":
            # Khi chia temporal, cần thêm cửa sổ cho vùng đệm nên tự điều chỉnh n_base khả dụng.
            pool_tmp, _, _ = k3.split_windows(
                raw_x, None, args.n_queries, args.seed,
                calib_queries=0, split_mode="temporal", timestamps=ts_sec, buffer_seconds=buffer_sec,
            )
            eff_n_base = min(args.n_base, len(pool_tmp))
        else:
            eff_n_base = args.n_base
        print(f"Selected {len(keys)} shared window keys (split={args.split_mode}, n_base={eff_n_base}) "
              f"in {time.perf_counter() - started:.1f}s", flush=True)
        print("Evaluating raw...", flush=True)
        raw_results = k3.evaluate(spark, raw_x, eff_n_base, args, timestamps=ts_sec)
        print("Evaluating clean on identical keys...", flush=True)
        clean_results = k3.evaluate(spark, clean_x, eff_n_base, args, timestamps=ts_sec)
    finally:
        spark.stop()

    if any(row["status"] != "ok" for row in raw_results + clean_results):
        raise RuntimeError("At least one similarity search method did not complete successfully")
    if any(row["recall_at_k"] != 1.0 for row in raw_results + clean_results if row["method"] == "exact_knn"):
        raise RuntimeError("Exact KNN recall differs from 1.0")
    _, _, _, base_idx, query_idx, _ = k3.split_windows(
        raw_x, eff_n_base, args.n_queries, args.seed,
        calib_queries=args.calib_queries, split_mode=args.split_mode,
        timestamps=ts_sec, buffer_seconds=buffer_sec, return_indices=True,
    )
    query_indices = set(query_idx.tolist())
    base_indices = set(base_idx.tolist())
    output.mkdir(parents=True, exist_ok=False)
    with (output / "selected_windows.csv").open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["sensor_id", "start_ts", "end_ts", "role", "raw_values", "clean_values"])
        for i, (sensor, start, end) in enumerate(keys):
            role = "query" if i in query_indices else ("base" if i in base_indices else "buffer")
            writer.writerow([sensor, start.isoformat(), end.isoformat(), role,
                             json.dumps(raw_x[i].tolist()), json.dumps(clean_x[i].tolist())])
    fields = ["dataset", "n_base", "n_queries", "split_mode", "dim", "k", "method", "params", "status", "build_s", "index_mb",
              "build_peak_rss_mb", "queries_timed", "recall_at_k", "candidate_frac", "lat_mean_ms", "lat_p50_ms",
              "lat_p95_ms", "qps"]
    with (output / "results.csv").open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for dataset, results in (("raw", raw_results), ("clean", clean_results)):
            for result in results:
                writer.writerow({"dataset": dataset, **result})
    changed = np.any(raw_x != clean_x, axis=1)
    metadata = {
        "raw": os.path.abspath(args.raw), "clean": os.path.abspath(args.clean),
        "n_base": eff_n_base, "n_queries": args.n_queries, "lsh_queries": args.lsh_queries,
        "window": args.window, "stride": args.stride, "seed": args.seed, "split_mode": args.split_mode,
        "master": args.master, "raw_keep_zero": args.raw_keep_zero,
        "raw_enforce_bounds": args.raw_enforce_bounds,
        "driver_memory": args.driver_memory, "shuffle_partitions": args.shuffle_partitions,
        "selection": "inner join by sensor_id/start_ts/end_ts; order by xxhash64(key, seed), then key; staged via Parquet",
        "split": f"k3.split_windows(split_mode={args.split_mode}, seed=seed, return_indices=True)",
        "changed_selected_windows": int(changed.sum()),
        "changed_selected_values": int(np.count_nonzero(raw_x != clean_x)),
        "join_tested": False, "elapsed_seconds": round(time.perf_counter() - started, 2),
    }
    with (output / "metadata.json").open("x", encoding="utf-8") as stream:
        json.dump(metadata, stream, ensure_ascii=False, indent=2)
    print(json.dumps(metadata, ensure_ascii=True), flush=True)
    print(f"Results written to {output}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
