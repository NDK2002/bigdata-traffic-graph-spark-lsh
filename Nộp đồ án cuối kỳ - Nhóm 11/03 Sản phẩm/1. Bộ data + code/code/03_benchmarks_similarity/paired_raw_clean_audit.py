"""Compare similarity search methods on the same raw/clean window keys, base keys and query keys."""
from __future__ import annotations

import argparse
import csv
import json
import os
import time
from pathlib import Path

import numpy as np

import smoke_test_lsh_faiss as k3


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
    parser.add_argument("--raw-keep-zero", action="store_true",
                        help="Include raw windows containing zero sentinels for exploratory comparison")
    parser.add_argument("--master", default="local[4]")
    parser.add_argument("--driver-memory", default="3g")
    parser.add_argument("--shuffle-partitions", type=int, default=16)
    args = parser.parse_args()
    if args.n_base < 10 or args.n_queries < 1 or args.window < 1 or args.stride < 1:
        parser.error("n-base must be >= 10; n-queries, window and stride must be positive")
    if not 0 <= args.lsh_queries <= args.n_queries or args.shuffle_partitions < 1:
        parser.error("lsh-queries must be between 0 and n-queries; shuffle-partitions must be positive")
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
    args.split_mode = "random"
    args.hnsw_m = 32
    args.ef_construction = 40
    args.ef_search = [16, 32, 64, 128]
    started = time.perf_counter()
    print("Creating raw and clean windows and selecting shared keys...", flush=True)
    spark = k3.build_session(args, "Nhom11-paired-raw-clean")
    try:
        from pyspark.sql import functions as F

        raw = k3.sliding_windows(spark, args.raw, args.window, args.stride, args.raw_keep_zero).select(
            "sensor_id", "start_ts", "end_ts", F.col("values").alias("raw_values")
        )
        clean = k3.sliding_windows(spark, args.clean, args.window, args.stride).select(
            "sensor_id", "start_ts", "end_ts", F.col("values").alias("clean_values")
        )
        shared = raw.join(clean, ["sensor_id", "start_ts", "end_ts"], "inner")
        ordered = shared.orderBy(
            F.xxhash64("sensor_id", "start_ts", "end_ts", F.lit(args.seed)),
            "sensor_id", "start_ts", "end_ts",
        ).limit(args.n_base + args.n_queries)
        keys, raw_x, clean_x = paired_arrays(ordered.collect(), args.window)
        needed = args.n_base + args.n_queries
        if len(keys) != needed:
            raise ValueError(f"Need {needed} shared windows; found {len(keys)}")
        print(f"Selected {len(keys)} shared window keys in {time.perf_counter() - started:.1f}s", flush=True)
        print("Evaluating raw...", flush=True)
        raw_results = k3.evaluate(spark, raw_x, args.n_base, args)
        print("Evaluating clean on identical keys...", flush=True)
        clean_results = k3.evaluate(spark, clean_x, args.n_base, args)
    finally:
        spark.stop()

    if any(row["status"] != "ok" for row in raw_results + clean_results):
        raise RuntimeError("At least one similarity search method did not complete successfully")
    if any(row["recall_at_k"] != 1.0 for row in raw_results + clean_results if row["method"] == "exact_knn"):
        raise RuntimeError("Exact KNN recall differs from 1.0")
    order = np.random.default_rng(args.seed).permutation(len(keys))
    query_indices = set(order[:args.n_queries].tolist())
    output.mkdir(parents=True, exist_ok=False)
    with (output / "selected_windows.csv").open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["sensor_id", "start_ts", "end_ts", "role", "raw_values", "clean_values"])
        for i, (sensor, start, end) in enumerate(keys):
            writer.writerow([sensor, start.isoformat(), end.isoformat(), "query" if i in query_indices else "base",
                             json.dumps(raw_x[i].tolist()), json.dumps(clean_x[i].tolist())])
    fields = ["dataset", "n_base", "n_queries", "dim", "k", "method", "params", "status", "build_s", "index_mb",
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
        "n_base": args.n_base, "n_queries": args.n_queries, "lsh_queries": args.lsh_queries,
        "window": args.window, "stride": args.stride, "seed": args.seed, "master": args.master,
        "raw_keep_zero": args.raw_keep_zero,
        "driver_memory": args.driver_memory, "shuffle_partitions": args.shuffle_partitions,
        "selection": "inner join by sensor_id/start_ts/end_ts; order by xxhash64(key, seed), then key",
        "split": "numpy default_rng(seed).permutation; first n_queries are queries; remainder are base",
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
