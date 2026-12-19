"""Vector hóa cửa sổ trượt + smoke-test Exact KNN vs. Spark LSH vs. FAISS HNSW (Nhóm 11).

Vectorizer (PySpark):
    Đọc Parquet long-format theo Data Contract (timestamp, sensor_id, speed). Với mỗi cảm biến, gom
    `--window` mốc 5 phút liên tiếp (mặc định 12 mốc = 60 phút) thành một vector 12 chiều, đơn vị mph.
    Cửa sổ chỉ được giữ khi:
      - đủ `--window` giá trị không null/NaN và trải đúng (window-1)*5 phút. Cửa sổ đi qua chỗ hở thời gian
        (vd giờ DST bị thiếu của PEMS-BAY 2017-03-12 02:00–02:55) bị loại;
      - không chứa 0.0 (tín hiệu mất kết nối, xem gigo_audit_report.md). Dùng --keep-zero với dữ liệu đã
        làm sạch/chuẩn hóa, nơi 0.0 có thể là giá trị hợp lệ.
    Cửa sổ lấy theo bước `--stride` mốc, căn theo đồng hồ chung để mọi cảm biến có cùng mốc kết thúc.
    Mặc định stride = window (không chồng lấn), tránh các cửa sổ lệch nhau 5 phút gần như trùng nhau.

So sánh (khoảng cách Euclid L2, k = --k):
    exact_knn   faiss.IndexFlatL2 vét cạn lấy REFINE_FACTOR*k ứng viên, sau đó tính lại khoảng cách các ứng viên
                bằng float64 và giữ k phần tử gần nhất (xem run_exact()). Ground truth tính riêng bằng numpy
                float64; các chỉ mục FAISS dùng vector đã trừ trung bình (xem center()).
    spark_lsh   pyspark.ml.feature.BucketedRandomProjectionLSH, truy vấn từng vector bằng
                approxNearestNeighbors (mỗi truy vấn là một Spark job quét toàn bộ tập đã băm).
    spark_lsh_join  cùng mô hình LSH, truy vấn theo lô bằng approxSimilarityJoin (equi-join theo bucket),
                lấy top-k mỗi truy vấn. Ngưỡng khoảng cách mặc định là phân vị --join-quantile của khoảng cách
                láng giềng thứ k trên tập hiệu chỉnh độc lập --calib-queries (tránh rò rỉ oracle).
    faiss_hnsw  faiss.IndexHNSWFlat (M = --hnsw-m, efConstruction = --ef-construction), quét efSearch.

candidate_frac là tỷ lệ vector chỉ mục phải tính khoảng cách thật cho mỗi truy vấn (1.0 với vét cạn;
LSH: tỷ lệ trùng bucket 0-probe ở ít nhất một bảng băm — khớp approxSimilarityJoin, còn approxNearestNeighbors
có thể mở rộng thêm bucket lân cận; HNSW/IVF: số lần tính khoảng cách / n_base).

Recall@k tính theo khoảng cách để không phạt các vector trùng nhau: một kết quả được tính là đúng khi khoảng
cách của nó không lớn hơn khoảng cách láng giềng thứ k chính xác (cộng sai số DIST_EPS = 1e-5 mph).
Mặc định (--split-mode auto) tách temporal theo trục thời gian có vùng đệm chống rò rỉ cửa sổ chồng lấn.

Chạy:
    python 03_benchmarks_similarity/smoke_test_lsh_faiss.py
    python 03_benchmarks_similarity/smoke_test_lsh_faiss.py --n-base 10000 --n-queries 200 --lsh-queries 50
    python 03_benchmarks_similarity/smoke_test_lsh_faiss.py --input data/interim/metr_la_cleaned.parquet --keep-zero

Mã thoát: 0 nếu mọi phương pháp chạy xong và exact_knn tự khớp ground truth (recall = 1.0), 1 nếu ngược lại.
"""
from __future__ import annotations

import argparse
import contextlib
import math
import os
import pickle
import shutil
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(os.path.abspath(__file__)).parent
PROJECT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(PROJECT / "02_pyspark_gigo"))

from benchmark_profiler import append_csv, environment_info, measure  # noqa: E402

STEP_SECONDS = 300  # lưới 5 phút của METR-LA / PEMS-BAY
SPEED_MIN_MPH = 0.0
SPEED_MAX_MPH = 80.0


def default_data_dir() -> Path:
    """Ưu tiên <code_root>/data; nếu chạy trong gói nộp (data/ nằm ngang hàng code/) thì dùng ../data."""
    for candidate in (PROJECT / "data", PROJECT.parent / "data"):
        if candidate.exists():
            return candidate
    return PROJECT.parent / "data" if PROJECT.name == "code" else PROJECT / "data"


DATA_DIR = default_data_dir()
CLEANED_SOURCE = DATA_DIR / "interim/metr_la_cleaned.parquet"
RAW_SOURCE = DATA_DIR / "interim/metr_la_sample.parquet"
DEFAULT_OUTPUT = HERE / "smoke_lsh_faiss_results.csv"
DIST_EPS = 1e-5
REFINE_FACTOR = 4
RESULT_FIELDS = [
    "run_id", "timestamp_utc", "dataset", "n_windows", "n_base", "n_queries", "split_mode", "dim", "k",
    "method", "params", "status", "build_s", "index_mb", "build_peak_rss_mb",
    "queries_timed", "recall_at_k", "candidate_frac", "lat_mean_ms", "lat_p50_ms", "lat_p95_ms", "qps",
]


# --------------------------------------------------------------------------- #
# Vectorizer cửa sổ trượt (PySpark) & Đồ thị không–thời gian
# --------------------------------------------------------------------------- #
def default_scratch_dir() -> Path:
    """Thư mục tạm trên hệ thống tệp cục bộ (/tmp trên Linux/WSL2, %TEMP% trên Windows).

    Tránh ghi Parquet tạm vào ổ /mnt/d/ của Windows trên WSL2 vì DrvFs không hỗ trợ chmod của Hadoop.
    """
    return Path(tempfile.gettempdir()) / "nhom11_spark_tmp"


def default_source() -> Path:
    """Ưu tiên dữ liệu đã làm sạch GIGO; chưa có thì dùng Parquet thô (loại cửa sổ chứa 0.0)."""
    data_dir = default_data_dir()
    cleaned = data_dir / "interim/metr_la_cleaned.parquet"
    raw = data_dir / "interim/metr_la_sample.parquet"
    return cleaned if cleaned.exists() else raw


def to_uri(path: str | Path) -> str:
    value = str(path)
    if "://" in value:
        return value
    resolved = Path(value).resolve()
    if not os.environ.get("HADOOP_CONF_DIR"):
        return str(resolved)
    if os.name == "nt":
        import ctypes

        missing: list[str] = []
        existing = resolved
        while not existing.exists() and existing.parent != existing:
            missing.append(existing.name)
            existing = existing.parent
        short = ctypes.create_unicode_buffer(32768)
        length = ctypes.windll.kernel32.GetShortPathNameW(str(existing), short, len(short))
        if 0 < length < len(short):
            resolved = Path(short.value)
            for part in reversed(missing):
                resolved /= part
    return resolved.as_uri()


def load_adjacency_edges(adj_path: str | Path, exclude_self: bool = True) -> list[tuple[str, str, float]]:
    """Nạp ma trận kề chuẩn hóa theo hàng từ DCRNN `.pkl` hoặc CSV ma trận kề (vd Hàng Xanh).

    Trả về danh sách cạnh `(dst_sensor_id, src_sensor_id, weight)` đã chuẩn hóa tổng trọng số = 1
    trên mỗi nút đích `dst` để tính trung bình có trọng số láng giềng 1-hop $(A \\cdot X_t)$.
    """
    path = Path(adj_path)
    if not path.exists():
        raise FileNotFoundError(f"Không tìm thấy tệp ma trận kề: {path}")

    if path.suffix.lower() == ".pkl":
        with path.open("rb") as stream:
            loaded = pickle.load(stream, encoding="latin1")
        if not isinstance(loaded, (list, tuple)) or len(loaded) < 3:
            raise ValueError(f"Định dạng pickle ma trận kề không hợp lệ trong {path}")
        node_ids = [str(s) for s in loaded[0]]
        matrix = np.asarray(loaded[2], dtype=np.float64)
    elif path.suffix.lower() == ".csv":
        import pandas as pd

        adj_df = pd.read_csv(path, index_col=0, encoding="utf-8-sig")
        node_ids = [str(s) for s in adj_df.index]
        col_ids = [str(c) for c in adj_df.columns]
        if col_ids != node_ids:
            if set(col_ids) == set(node_ids):
                adj_df = adj_df.reindex(columns=adj_df.index)
            else:
                raise ValueError(f"Nhãn cột và hàng ma trận kề trong {path} không khớp nhau")
        matrix = adj_df.to_numpy(dtype=np.float64)
    else:
        raise ValueError(f"Chỉ hỗ trợ ma trận kề .pkl hoặc .csv, nhận {path.suffix}")

    n = len(node_ids)
    if matrix.shape != (n, n):
        raise ValueError(f"Kích thước ma trận kề {matrix.shape} không khớp số nút ({n}, {n})")

    weights = np.where(np.isfinite(matrix) & (matrix > 0.0), matrix, 0.0)
    if exclude_self:
        np.fill_diagonal(weights, 0.0)

    edges: list[tuple[str, str, float]] = []
    for i, dst in enumerate(node_ids):
        row = weights[i]
        row_sum = float(row.sum())
        if row_sum <= 0.0:
            continue
        nz = np.flatnonzero(row > 0.0)
        for j in nz:
            edges.append((dst, node_ids[int(j)], float(row[j] / row_sum)))
    if not edges:
        raise ValueError(f"Ma trận kề {path} không có cạnh hợp lệ nào sau khi chuẩn hóa")
    return edges


def sliding_windows(spark, source: str | Path, window: int = 12, stride: int | None = None,
                    keep_zero: bool = False, enforce_physical_bounds: bool = True):
    """DataFrame (sensor_id, start_ts, end_ts, values: array<double> độ dài `window`)."""
    from pyspark.sql import Window
    from pyspark.sql import functions as F

    stride = stride or window
    # Dùng timestampdiff trên TIMESTAMP_NTZ để không phụ thuộc spark.sql.session.timeZone (tránh lệch DST).
    slot = F.expr(
        f"floor(timestampdiff(SECOND, TIMESTAMP_NTZ '1970-01-01 00:00:00', cast(timestamp as timestamp_ntz)) / {STEP_SECONDS})"
    )
    w = Window.partitionBy("sensor_id").orderBy("timestamp").rowsBetween(-(window - 1), 0)
    valid_speed = F.col("speed").isNotNull() & ~F.isnan("speed") & (F.abs(F.col("speed")) < F.lit(float("inf")))
    if enforce_physical_bounds:
        valid_speed = valid_speed & (F.col("speed") >= SPEED_MIN_MPH) & (F.col("speed") <= SPEED_MAX_MPH)
    ordered_pairs = F.array_sort(
        F.collect_list(
            F.when(F.col("speed").isNotNull(), F.struct(F.col("timestamp").alias("ts"), F.col("speed").alias("v")))
        ).over(w)
    )
    df = (
        spark.read.parquet(to_uri(source))
        .select("sensor_id", "timestamp", "speed")
        .withColumn("speed", F.when(valid_speed, F.col("speed")).otherwise(F.lit(None).cast("double")))
        .select(
            "sensor_id",
            F.col("timestamp").alias("end_ts"),
            slot.alias("slot"),
            F.min("timestamp").over(w).alias("start_ts"),
            F.transform(ordered_pairs, lambda p: p["v"]).alias("values"),  # giữ đúng thứ tự thời gian, loại null
        )
        .where(((F.col("slot") + 1) % stride) == 0)
        .where(F.size("values") == window)
        .where(
            F.expr("timestampdiff(SECOND, cast(start_ts as timestamp_ntz), cast(end_ts as timestamp_ntz))")
            == (window - 1) * STEP_SECONDS
        )
    )
    if not keep_zero:
        df = df.where(F.forall("values", lambda x: x != 0.0))
    return df.select("sensor_id", "start_ts", "end_ts", "values")


def sliding_windows_spatiotemporal(
    spark,
    source: str | Path,
    adj_path: str | Path,
    window: int = 12,
    stride: int | None = None,
    keep_zero: bool = False,
    enforce_physical_bounds: bool = True,
):
    """DataFrame (sensor_id, start_ts, end_ts, values: array<double> độ dài 2*window).

    Ghép chuỗi tốc độ tự thân (window chiều) với chuỗi trung bình có trọng số láng giềng 1-hop
    theo ma trận kề chuẩn hóa A (window chiều), tạo vector đặc trưng không–thời gian 2*window chiều.
    Nếu mọi láng giềng tại một mốc đều thiếu tín hiệu, rơi về tốc độ tự thân của cảm biến tại mốc đó.
    """
    from pyspark.sql import Window
    from pyspark.sql import functions as F
    from pyspark.sql import types as T

    stride = stride or window
    edges = load_adjacency_edges(adj_path, exclude_self=True)
    edge_schema = T.StructType([
        T.StructField("dst_sensor_id", T.StringType(), False),
        T.StructField("src_sensor_id", T.StringType(), False),
        T.StructField("weight", T.DoubleType(), False),
    ])
    edge_df = F.broadcast(spark.createDataFrame(edges, schema=edge_schema))

    valid_speed = F.col("speed").isNotNull() & ~F.isnan("speed") & (F.abs(F.col("speed")) < F.lit(float("inf")))
    if enforce_physical_bounds:
        valid_speed = valid_speed & (F.col("speed") >= SPEED_MIN_MPH) & (F.col("speed") <= SPEED_MAX_MPH)
    if not keep_zero:
        valid_speed = valid_speed & (F.col("speed") != 0.0)

    base = (
        spark.read.parquet(to_uri(source))
        .select(F.col("sensor_id").cast("string").alias("sensor_id"), "timestamp", "speed")
        .withColumn("speed_clean", F.when(valid_speed, F.col("speed")).otherwise(F.lit(None).cast("double")))
    )
    nbr_agg = (
        base.where(F.col("speed_clean").isNotNull())
        .select(F.col("sensor_id").alias("src_sensor_id"), "timestamp", F.col("speed_clean").alias("src_speed"))
        .join(edge_df, on="src_sensor_id", how="inner")
        .groupBy(F.col("dst_sensor_id").alias("sensor_id"), "timestamp")
        .agg((F.sum(F.col("weight") * F.col("src_speed")) / F.sum("weight")).alias("nbr_speed"))
    )
    enriched = (
        base.join(nbr_agg, on=["sensor_id", "timestamp"], how="left")
        .withColumn("nbr_speed", F.coalesce(F.col("nbr_speed"), F.col("speed_clean")))
    )

    slot = F.expr(
        f"floor(timestampdiff(SECOND, TIMESTAMP_NTZ '1970-01-01 00:00:00', cast(timestamp as timestamp_ntz)) / {STEP_SECONDS})"
    )
    w = Window.partitionBy("sensor_id").orderBy("timestamp").rowsBetween(-(window - 1), 0)
    ordered_pairs = F.array_sort(
        F.collect_list(
            F.when(
                F.col("speed_clean").isNotNull() & F.col("nbr_speed").isNotNull(),
                F.struct(
                    F.col("timestamp").alias("ts"),
                    F.col("speed_clean").alias("v"),
                    F.col("nbr_speed").alias("nv"),
                ),
            )
        ).over(w)
    )
    df = (
        enriched.select(
            "sensor_id",
            F.col("timestamp").alias("end_ts"),
            slot.alias("slot"),
            F.min("timestamp").over(w).alias("start_ts"),
            F.concat(
                F.transform(ordered_pairs, lambda p: p["v"]),
                F.transform(ordered_pairs, lambda p: p["nv"]),
            ).alias("values"),
        )
        .where(((F.col("slot") + 1) % stride) == 0)
        .where(F.size("values") == 2 * window)
        .where(
            F.expr("timestampdiff(SECOND, cast(start_ts as timestamp_ntz), cast(end_ts as timestamp_ntz))")
            == (window - 1) * STEP_SECONDS
        )
    )
    return df.select("sensor_id", "start_ts", "end_ts", "values")


def windows_to_numpy(df, window: int, scratch: str | Path | None = None,
                     return_timestamps: bool = False):
    """Thu cửa sổ về driver thành ma trận float32 (n, window), thứ tự (end_ts, sensor_id).

    Tham số `window` là số chiều thực tế của mảng `values` (vd 12 cho đơn cảm biến, 24 cho đồ thị không–thời gian).
    Nếu `return_timestamps=True`, trả về cặp `(x, end_ts_seconds)` để hỗ trợ chia temporal có vùng đệm chống rò rỉ.
    """
    import pyarrow.parquet as pq
    from pyspark.sql import functions as F

    tmp_root = Path(scratch) if scratch else default_scratch_dir()
    tmp_root.mkdir(parents=True, exist_ok=True)
    out = Path(tempfile.mkdtemp(prefix="windows_", dir=tmp_root))
    try:
        cols = [F.col("values")[i].cast("float").alias(f"v{i}") for i in range(window)]
        if return_timestamps:
            ts_sec = F.expr(
                "timestampdiff(SECOND, TIMESTAMP_NTZ '1970-01-01 00:00:00', cast(end_ts as timestamp_ntz))"
            ).cast("long").alias("end_ts_sec")
            cols.append(ts_sec)
        df.orderBy("end_ts", "sensor_id").select(*cols).write.mode("overwrite").parquet(to_uri(out))
        files = sorted(out.glob("part-*.parquet"))
        n = sum(pq.ParquetFile(f).metadata.num_rows for f in files)
        if n == 0:
            raise RuntimeError("Không tạo được cửa sổ nào; kiểm tra nguồn dữ liệu và --keep-zero")
        x = np.empty((n, window), dtype=np.float32)
        ts_arr = np.empty(n, dtype=np.int64) if return_timestamps else None
        pos = 0
        for f in files:
            table = pq.read_table(f)
            rows_f = table.num_rows
            for j in range(window):
                x[pos:pos + rows_f, j] = table.column(j).to_numpy()
            if return_timestamps and ts_arr is not None:
                ts_arr[pos:pos + rows_f] = table.column(window).to_numpy()
            pos += rows_f
        return (x, ts_arr) if return_timestamps else x
    finally:
        shutil.rmtree(out, ignore_errors=True)


def split_windows(
    x: np.ndarray,
    n_base: int | None,
    n_queries: int,
    seed: int,
    *,
    calib_queries: int = 0,
    split_mode: str = "random",
    timestamps: np.ndarray | None = None,
    buffer_seconds: int = 0,
    temporal_holdout_frac: float = 0.12,
    return_indices: bool = False,
):
    """Tách tập dữ liệu thành (base, queries, calib) không giao nhau theo chế độ `random` hoặc `temporal`.

    Chế độ `temporal` chọn vùng holdout gồm 10–15% (mặc định 12%) mốc thời gian duy nhất cuối cùng
    (bao phủ nhiều chu kỳ ngày–đêm và cuối tuần), lấy mẫu ngẫu nhiên `queries` + `calib` trong vùng holdout
    và chỉ lấy `base` nghiêm ngặt với `ts <= holdout_start_ts - buffer_seconds` để chặn rò rỉ chồng lấn.
    """
    if split_mode not in ("random", "temporal"):
        raise ValueError(f"split_mode không hợp lệ: {split_mode}")
    if not (0.0 < temporal_holdout_frac < 1.0):
        raise ValueError(f"temporal_holdout_frac phải thuộc (0, 1), nhận {temporal_holdout_frac}")
    eval_total = n_queries + calib_queries
    if eval_total >= len(x):
        raise ValueError(f"Cần > {eval_total} cửa sổ nhưng chỉ có {len(x)}")

    rng = np.random.default_rng(seed)
    if split_mode == "random":
        order = rng.permutation(len(x))
        query_idx = order[:n_queries]
        calib_idx = order[n_queries:eval_total] if calib_queries > 0 else np.empty(0, dtype=np.int64)
        pool_idx = order[eval_total:]
        use_base = len(pool_idx) if n_base is None else n_base
        if use_base > len(pool_idx):
            raise ValueError(f"Cần {eval_total + use_base} cửa sổ nhưng chỉ có {len(x)}")
        base_idx = pool_idx[:use_base]
    else:
        # Chế độ temporal: tách nghiêm ngặt theo trục thời gian:
        #   base | buffer | calib (nếu calib_queries > 0) | buffer | queries
        # Bắt buộc truyền timestamps để tránh sụp vùng đệm về số dòng trên dữ liệu đa cảm biến.
        if timestamps is None:
            raise ValueError(
                "Chế độ split_mode='temporal' bắt buộc truyền mảng timestamps để tính vùng đệm thời gian chính xác"
            )
        if len(timestamps) != len(x):
            raise ValueError(f"Độ dài timestamps ({len(timestamps)}) != len(x) ({len(x)})")
        buf = max(0, int(buffer_seconds))
        chron = np.argsort(timestamps, kind="stable")
        ts_ord = timestamps[chron]
        unique_ts = np.unique(ts_ord)
        n_holdout_ts = max(1, int(math.ceil(len(unique_ts) * temporal_holdout_frac)))
        holdout_start_ts = int(unique_ts[-n_holdout_ts])
        query_ord_idx = np.flatnonzero(ts_ord >= holdout_start_ts)
        if len(query_ord_idx) < n_queries:
            holdout_start_ts = int(ts_ord[len(ts_ord) - n_queries])
            query_ord_idx = np.flatnonzero(ts_ord >= holdout_start_ts)
        query_pool_idx = chron[query_ord_idx]

        if calib_queries > 0:
            calib_max_ts = holdout_start_ts - buf
            before_q_ord = np.flatnonzero(ts_ord <= calib_max_ts)
            if len(before_q_ord) < calib_queries:
                raise ValueError(
                    f"Không đủ cửa sổ trước vùng đệm truy vấn cho calib_queries={calib_queries} (chỉ có {len(before_q_ord)})"
                )
            unique_pre = np.unique(ts_ord[before_q_ord])
            n_calib_ts = max(1, int(math.ceil(len(unique_pre) * min(0.05, temporal_holdout_frac))))
            calib_start_ts = int(unique_pre[-n_calib_ts])
            calib_ord_idx = before_q_ord[ts_ord[before_q_ord] >= calib_start_ts]
            if len(calib_ord_idx) < calib_queries:
                calib_start_ts = int(ts_ord[before_q_ord[-calib_queries]])
                calib_ord_idx = before_q_ord[ts_ord[before_q_ord] >= calib_start_ts]
            calib_pool_idx = chron[calib_ord_idx]
            pool_cutoff_ts = calib_start_ts - buf
            calib_idx = rng.permutation(calib_pool_idx)[:calib_queries]
        else:
            pool_cutoff_ts = holdout_start_ts - buf
            calib_idx = np.empty(0, dtype=np.int64)

        pool_ord_idx = np.flatnonzero(ts_ord <= pool_cutoff_ts)
        pool_idx = chron[pool_ord_idx]

        if len(pool_idx) == 0:
            raise ValueError("Không còn cửa sổ lịch sử nào cho tập chỉ mục sau khi áp dụng vùng đệm temporal")
        use_base = len(pool_idx) if n_base is None else n_base
        if use_base > len(pool_idx):
            raise ValueError(
                f"Chỉ có {len(pool_idx):,} cửa sổ lịch sử trước vùng đệm temporal, không đủ n_base={use_base:,}"
            )

        query_idx = rng.permutation(query_pool_idx)[:n_queries]
        pool_perm = rng.permutation(pool_idx)
        base_idx = pool_perm[:use_base]

    base = x[base_idx]
    queries = x[query_idx]
    calib = x[calib_idx] if calib_queries > 0 else None
    if return_indices:
        return base, queries, calib, base_idx, query_idx, calib_idx
    return base, queries, calib


def split_base_queries(x: np.ndarray, n_base: int | None, n_queries: int, seed: int):
    """Lấy ngẫu nhiên n_queries truy vấn rồi n_base vector chỉ mục từ phần còn lại (không giao nhau)."""
    base, queries, _ = split_windows(x, n_base, n_queries, seed, split_mode="random")
    return base, queries


# --------------------------------------------------------------------------- #
# Đánh giá
# --------------------------------------------------------------------------- #
def recall_at_k(found_dists: list[np.ndarray], true_kth: np.ndarray, k: int) -> float:
    hits = [np.count_nonzero(d[:k] <= t + DIST_EPS) for d, t in zip(found_dists, true_kth)]
    return float(np.sum(hits) / (k * len(true_kth)))


def latency_stats(seconds: list[float]) -> dict:
    if not seconds:
        return {"queries_timed": 0, "lat_mean_ms": "", "lat_p50_ms": "", "lat_p95_ms": "", "qps": ""}
    ms = np.asarray(seconds, dtype=np.float64) * 1000.0
    mean_ms = float(ms.mean())
    return {
        "queries_timed": len(ms),
        "lat_mean_ms": round(mean_ms, 4),
        "lat_p50_ms": round(float(np.percentile(ms, 50)), 4),
        "lat_p95_ms": round(float(np.percentile(ms, 95)), 4),
        "qps": round(1000.0 / mean_ms, 2) if mean_ms > 0 else "",
    }


class _ByteCounter:
    def __init__(self) -> None:
        self.total = 0

    def __call__(self, data: bytes) -> int:
        self.total += len(data)
        return len(data)


def faiss_index_mb(index) -> float:
    """Kích thước chỉ mục khi tuần tự hóa (MiB), không tạo bản sao trong RAM và không ghi đĩa tạm."""
    import faiss

    counter = _ByteCounter()
    writer = faiss.PyCallbackIOWriter(counter)
    faiss.write_index(index, writer)
    del writer
    return round(counter.total / 1024 ** 2, 3)


def search_one_by_one(index, queries: np.ndarray, k: int) -> tuple[list[np.ndarray], list[np.ndarray], list[float]]:
    dists, ids_list, times = [], [], []
    for q in queries:
        start = time.perf_counter()
        d, idx = index.search(q[None, :], k)
        times.append(time.perf_counter() - start)
        dists.append(np.sqrt(np.maximum(d[0], 0)))  # faiss trả về bình phương L2
        ids_list.append(idx[0])
    return dists, ids_list, times


def search_batch(index, queries: np.ndarray, k: int) -> tuple[list[np.ndarray], np.ndarray, float]:
    """Đo tìm kiếm theo lô (batch throughput) với toàn bộ `queries` trong một lời gọi FAISS."""
    start = time.perf_counter()
    d, ids = index.search(queries, k)
    elapsed = time.perf_counter() - start
    dists = [np.sqrt(np.maximum(row, 0)) for row in d]
    return dists, ids, elapsed


def _exact_dists_from_ids(ref_base: np.ndarray, ref_queries: np.ndarray, ids_list) -> list[np.ndarray]:
    """Tính lại khoảng cách Euclid chính xác bằng float64 giữa queries và base[ids] (dùng đánh giá Recall@k)."""
    exact_dists: list[np.ndarray] = []
    for q_ref, idx in zip(ref_queries, ids_list):
        valid = np.asarray(idx)
        valid = valid[valid >= 0]
        if len(valid) == 0:
            exact_dists.append(np.empty(0, dtype=np.float64))
            continue
        cand = ref_base[valid].astype(np.float64)
        exact_dists.append(np.sqrt(((cand - q_ref.astype(np.float64)) ** 2).sum(axis=1)))
    return exact_dists


def _ivf_train_sample(base: np.ndarray, eff_nlist: int, seed: int = 11) -> np.ndarray:
    """Lấy tập con huấn luyện IVF kích thước min(len(base), max(256 * eff_nlist, 100_000))."""
    train_n = min(len(base), max(256 * eff_nlist, 100_000))
    if train_n >= len(base):
        return base
    idx = np.random.default_rng(seed).choice(len(base), size=train_n, replace=False)
    return np.ascontiguousarray(base[idx], dtype=np.float32)


def exact_kth(base: np.ndarray, queries: np.ndarray, k: int, chunk_size: int = 250_000) -> np.ndarray:
    """Ground truth: khoảng cách láng giềng thứ k, vét cạn float64 theo từng lô để tránh đỉnh RAM nhiều GB."""
    n_base = len(base)
    if k < 1 or k > n_base:
        raise ValueError(f"k={k} không hợp lệ với n_base={n_base}")
    q64 = np.ascontiguousarray(queries, dtype=np.float64)
    n_q = len(q64)
    if n_q == 0:
        return np.empty(0, dtype=np.float64)
    top_sq = np.full((n_q, k), np.inf, dtype=np.float64)
    for start in range(0, n_base, chunk_size):
        chunk = np.ascontiguousarray(base[start:start + chunk_size], dtype=np.float64)
        for qi, q in enumerate(q64):
            diff = chunk - q
            sq = np.einsum("ij,ij->i", diff, diff)
            if len(sq) > k:
                cand = np.partition(sq, k - 1)[:k]
            else:
                cand = sq
            merged = np.concatenate((top_sq[qi], cand))
            top_sq[qi] = np.partition(merged, k - 1)[:k]
    return np.sqrt(np.maximum(top_sq.max(axis=1), 0.0))


def center(base: np.ndarray, queries: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Trừ vector trung bình của tập chỉ mục. Khoảng cách L2 không đổi nhưng chuẩn ‖x‖ nhỏ đi, giảm sai số
    float32 của FAISS (IndexFlatL2 tính ‖x‖² + ‖y‖² − 2x·y; với vận tốc ~58 mph sai số lên tới ~1e-3)."""
    mu = base.astype(np.float64).mean(axis=0)
    return (np.ascontiguousarray((base - mu).astype(np.float32)),
            np.ascontiguousarray((queries - mu).astype(np.float32)))


def _faiss_threads(search_threads: int | None, build_threads: int | None) -> tuple[int, int]:
    cores = os.cpu_count() or 1
    b_threads = cores if build_threads is None or build_threads < 1 else build_threads
    s_threads = 1 if search_threads is None or search_threads < 1 else search_threads
    return b_threads, s_threads


def run_exact(base: np.ndarray, queries: np.ndarray, true_kth: np.ndarray, k: int,
              raw_base: np.ndarray | None = None, raw_queries: np.ndarray | None = None,
              search_threads: int | None = None, build_threads: int | None = None,
              batch_search: bool = False) -> dict:
    """Vét cạn FAISS + tinh chỉnh float64. Riêng IndexFlatL2 (float32, khai triển chuẩn) đảo thứ tự các láng giềng
    cách nhau < ~1e-3 mph, nên trên PEMS-BAY 1,4M vector chỉ đạt recall 0,995 so với ground truth float64."""
    import faiss

    b_threads, s_threads = _faiss_threads(search_threads, build_threads)
    faiss.omp_set_num_threads(b_threads)
    with measure() as m:
        index = faiss.IndexFlatL2(base.shape[1])
        index.add(base)
    faiss.omp_set_num_threads(b_threads if batch_search else s_threads)
    index.search(queries[:10], k)  # khởi động
    ref_base = base if raw_base is None else raw_base
    ref_queries = queries if raw_queries is None else raw_queries
    dists: list[np.ndarray] = []
    if batch_search:
        start = time.perf_counter()
        _, ids_all = index.search(queries, REFINE_FACTOR * k)
        for ids, q_ref in zip(ids_all, ref_queries):
            cand = ref_base[ids[ids >= 0]].astype(np.float64)
            dists.append(np.sort(np.sqrt(((cand - q_ref.astype(np.float64)) ** 2).sum(axis=1)))[:k])
        ms = (time.perf_counter() - start) * 1000.0 / len(queries)
        lat_info = {
            "queries_timed": len(queries),
            "lat_mean_ms": round(ms, 4),
            "lat_p50_ms": "",
            "lat_p95_ms": "",
            "qps": round(1000.0 / ms, 2) if ms > 0 else "",
        }
    else:
        times = []
        for q, q_ref in zip(queries, ref_queries):
            start = time.perf_counter()
            _, ids = index.search(q[None, :], REFINE_FACTOR * k)
            cand = ref_base[ids[0][ids[0] >= 0]].astype(np.float64)
            d = np.sort(np.sqrt(((cand - q_ref.astype(np.float64)) ** 2).sum(axis=1)))[:k]
            times.append(time.perf_counter() - start)
            dists.append(d)
        lat_info = latency_stats(times)
    mode_tag = f";threads={b_threads};batch" if batch_search else f";threads={s_threads}"
    return {
        "method": "exact_knn", "params": f"faiss.IndexFlatL2+refine_fp64(x{REFINE_FACTOR}){mode_tag}",
        "build_s": round(m.wall_s, 4),
        "index_mb": faiss_index_mb(index), "build_peak_rss_mb": round(m.peak_rss_mb, 1),
        "recall_at_k": recall_at_k(dists, true_kth, k), "candidate_frac": 1.0, **lat_info,
    }


def run_hnsw(base: np.ndarray, queries: np.ndarray, true_kth: np.ndarray, k: int, m_links: int,
             ef_construction: int, ef_search: list[int],
             search_threads: int | None = None, build_threads: int | None = None,
             batch_search: bool = False,
             raw_base: np.ndarray | None = None, raw_queries: np.ndarray | None = None) -> list[dict]:
    import faiss

    b_threads, s_threads = _faiss_threads(search_threads, build_threads)
    faiss.omp_set_num_threads(b_threads)
    with measure() as m:
        index = faiss.IndexHNSWFlat(base.shape[1], m_links)
        index.hnsw.efConstruction = ef_construction
        index.add(base)
    size_mb = faiss_index_mb(index)
    ref_base = base if raw_base is None else raw_base
    ref_queries = queries if raw_queries is None else raw_queries
    faiss.omp_set_num_threads(b_threads if batch_search else s_threads)
    rows = []
    for ef in ef_search:
        index.hnsw.efSearch = ef
        index.search(queries[:10], k)  # khởi động
        faiss.cvar.hnsw_stats.reset()
        if batch_search:
            _, ids_list, elapsed = search_batch(index, queries, k)
            ms = elapsed * 1000.0 / len(queries)
            lat_info = {
                "queries_timed": len(queries),
                "lat_mean_ms": round(ms, 4),
                "lat_p50_ms": "",
                "lat_p95_ms": "",
                "qps": round(1000.0 / ms, 2) if ms > 0 else "",
            }
        else:
            _, ids_list, times = search_one_by_one(index, queries, k)
            lat_info = latency_stats(times)
        exact_dists = _exact_dists_from_ids(ref_base, ref_queries, ids_list)
        ndis = faiss.cvar.hnsw_stats.ndis / (len(queries) * len(base))
        rows.append({
            "method": "faiss_hnsw", "params": f"M={m_links};efConstruction={ef_construction};efSearch={ef}",
            "build_s": round(m.wall_s, 4), "index_mb": size_mb, "build_peak_rss_mb": round(m.peak_rss_mb, 1),
            "recall_at_k": recall_at_k(exact_dists, true_kth, k), "candidate_frac": round(ndis, 6),
            **lat_info,
        })
    return rows


def resolve_ivf_nlist(n_base: int, requested_nlist: int) -> int:
    """Tự chọn số cụm Voronoi `nlist` hợp lý cho IVF (đảm bảo tối thiểu ~39 vector/cụm và <= n_base)."""
    max_allowed = max(1, min(n_base, n_base // 39))
    if requested_nlist > 0:
        return min(requested_nlist, max_allowed)
    auto = int(round(math.sqrt(n_base)))
    return min(max(16, auto), 4096, max_allowed)


def run_ivf_flat(base: np.ndarray, queries: np.ndarray, true_kth: np.ndarray, k: int,
                 nlist: int, nprobes: list[int],
                 search_threads: int | None = None, build_threads: int | None = None,
                 batch_search: bool = False, seed: int = 11,
                 raw_base: np.ndarray | None = None, raw_queries: np.ndarray | None = None) -> list[dict]:
    """Đối chứng tiết kiệm RAM: FAISS IndexIVFFlat (chỉ tốn bộ nhớ gần bằng Exact Flat, dựng nhanh)."""
    import faiss

    b_threads, s_threads = _faiss_threads(search_threads, build_threads)
    eff_nlist = resolve_ivf_nlist(len(base), nlist)
    dim = base.shape[1]
    faiss.omp_set_num_threads(b_threads)
    with measure() as m:
        quantizer = faiss.IndexFlatL2(dim)
        index = faiss.IndexIVFFlat(quantizer, dim, eff_nlist, faiss.METRIC_L2)
        train_x = _ivf_train_sample(base, eff_nlist, seed=seed)
        index.train(train_x)
        index.add(base)
    size_mb = faiss_index_mb(index)
    ref_base = base if raw_base is None else raw_base
    ref_queries = queries if raw_queries is None else raw_queries
    faiss.omp_set_num_threads(b_threads if batch_search else s_threads)
    rows = []
    for eff_nprobe in dict.fromkeys(min(np_v, eff_nlist) for np_v in nprobes):
        index.nprobe = eff_nprobe
        index.search(queries[:10], k)
        faiss.cvar.indexIVF_stats.reset()
        if batch_search:
            _, ids_list, elapsed = search_batch(index, queries, k)
            ms = elapsed * 1000.0 / len(queries)
            lat_info = {
                "queries_timed": len(queries),
                "lat_mean_ms": round(ms, 4),
                "lat_p50_ms": "",
                "lat_p95_ms": "",
                "qps": round(1000.0 / ms, 2) if ms > 0 else "",
            }
        else:
            _, ids_list, times = search_one_by_one(index, queries, k)
            lat_info = latency_stats(times)
        exact_dists = _exact_dists_from_ids(ref_base, ref_queries, ids_list)
        ndis = faiss.cvar.indexIVF_stats.ndis / (len(queries) * len(base))
        rows.append({
            "method": "faiss_ivf_flat", "params": f"nlist={eff_nlist};nprobe={eff_nprobe}",
            "build_s": round(m.wall_s, 4), "index_mb": size_mb, "build_peak_rss_mb": round(m.peak_rss_mb, 1),
            "recall_at_k": recall_at_k(exact_dists, true_kth, k), "candidate_frac": round(ndis, 6),
            **lat_info,
        })
    return rows


def run_ivf_pq(base: np.ndarray, queries: np.ndarray, true_kth: np.ndarray, k: int,
               nlist: int, m_sub: int, nbits: int, nprobes: list[int],
               search_threads: int | None = None, build_threads: int | None = None,
               batch_search: bool = False, raw_base: np.ndarray | None = None,
               raw_queries: np.ndarray | None = None, seed: int = 11) -> list[dict]:
    """Đối chứng nén bộ nhớ cực đại: FAISS IndexIVFPQ (Product Quantization).

    Khoảng cách trả về của IndexIVFPQ là khoảng cách xấp xỉ ADC đã lượng tử hóa; để đánh giá
    Recall@k đúng thực tế, tính lại khoảng cách Euclid chính xác bằng float64 giữa `queries`
    và `base[ids]` ở ngoài khối đo thời gian truy vấn.
    """
    import faiss

    dim = base.shape[1]
    if dim % m_sub != 0:
        raise ValueError(f"dim ({dim}) phải chia hết cho ivf-pq-m ({m_sub})")
    b_threads, s_threads = _faiss_threads(search_threads, build_threads)
    eff_nlist = resolve_ivf_nlist(len(base), nlist)
    min_train = max(eff_nlist * 39, 1 << nbits)
    if len(base) < min_train:
        return [{
            "method": "faiss_ivf_pq",
            "params": f"nlist={eff_nlist};M={m_sub};nbits={nbits};n_base<{min_train}",
            "status": "skipped", "build_s": 0.0, "index_mb": 0.0, "build_peak_rss_mb": 0.0,
            "candidate_frac": 0.0, "queries_timed": 0, "lat_mean_ms": "",
        }]
    faiss.omp_set_num_threads(b_threads)
    with measure() as m:
        quantizer = faiss.IndexFlatL2(dim)
        index = faiss.IndexIVFPQ(quantizer, dim, eff_nlist, m_sub, nbits)
        train_x = _ivf_train_sample(base, eff_nlist, seed=seed)
        index.train(train_x)
        index.add(base)
    size_mb = faiss_index_mb(index)
    ref_base = base if raw_base is None else raw_base
    ref_queries = queries if raw_queries is None else raw_queries
    faiss.omp_set_num_threads(b_threads if batch_search else s_threads)
    rows = []
    for eff_nprobe in dict.fromkeys(min(np_v, eff_nlist) for np_v in nprobes):
        index.nprobe = eff_nprobe
        index.search(queries[:10], k)
        faiss.cvar.indexIVF_stats.reset()
        if batch_search:
            _, ids_list, elapsed = search_batch(index, queries, k)
            ms = elapsed * 1000.0 / len(queries)
            lat_info = {
                "queries_timed": len(queries),
                "lat_mean_ms": round(ms, 4),
                "lat_p50_ms": "",
                "lat_p95_ms": "",
                "qps": round(1000.0 / ms, 2) if ms > 0 else "",
            }
        else:
            _, ids_list, times = search_one_by_one(index, queries, k)
            lat_info = latency_stats(times)
        # Tính lại khoảng cách Euclid thật (float64) ngoài khối đo thời gian để không dùng ADC distance khi tính Recall@k.
        exact_dists = _exact_dists_from_ids(ref_base, ref_queries, ids_list)
        ndis = faiss.cvar.indexIVF_stats.ndis / (len(queries) * len(base))
        rows.append({
            "method": "faiss_ivf_pq", "params": f"nlist={eff_nlist};M={m_sub};nbits={nbits};nprobe={eff_nprobe}",
            "build_s": round(m.wall_s, 4), "index_mb": size_mb, "build_peak_rss_mb": round(m.peak_rss_mb, 1),
            "recall_at_k": recall_at_k(exact_dists, true_kth, k), "candidate_frac": round(ndis, 6),
            **lat_info,
        })
    return rows


def spark_cached_mb(spark) -> float:
    infos = spark.sparkContext._jsc.sc().getRDDStorageInfo()
    return round(sum(info.memSize() + info.diskSize() for info in infos) / 1024 ** 2, 3)


def safe_unpersist(df) -> None:
    """Giải phóng cache đồng bộ; bỏ qua lỗi nếu JVM driver đã sập (vd sau OOM)."""
    if df is None:
        return
    try:
        df.unpersist(blocking=True)
    except Exception:  # không che mất bản ghi status=oom đã ghi nhận
        pass


def lsh_candidate_frac(model, base: np.ndarray, queries: np.ndarray, bucket_length: float,
                       chunk_size: int = 200_000, query_batch: int = 64) -> float:
    """Tái tạo hàm băm Spark BRP, h_j(x) = floor(x·v_j / r), theo từng khối int32 để tránh phình RAM."""
    try:
        v = np.array([list(u.toArray()) for u in model._java_obj.randUnitVectors()], dtype=np.float64)
    except Exception:
        return float("nan")
    hq = np.floor((queries.astype(np.float64) @ v.T) / bucket_length).astype(np.int32)
    n_base = len(base)
    n_queries = len(queries)
    if n_base == 0 or n_queries == 0:
        return 0.0

    hit_counts = np.zeros(n_queries, dtype=np.int64)
    for start in range(0, n_base, chunk_size):
        end = min(start + chunk_size, n_base)
        hb_chunk = np.floor((base[start:end].astype(np.float64) @ v.T) / bucket_length).astype(np.int32)
        for q_start in range(0, n_queries, query_batch):
            q_end = min(q_start + query_batch, n_queries)
            # (q_batch, chunk, L) -> any over L -> sum over chunk
            # Với chunk lớn, tính theo từng bảng băm rồi OR để giữ đỉnh RAM nhỏ.
            q_slice = hq[q_start:q_end]
            matched = np.zeros((q_end - q_start, end - start), dtype=bool)
            for t in range(v.shape[0]):
                matched |= (q_slice[:, t:t + 1] == hb_chunk[:, t][None, :])
            hit_counts[q_start:q_end] += matched.sum(axis=1)
    return float(hit_counts.mean() / n_base)


@contextlib.contextmanager
def vectors_df_ctx(spark, x: np.ndarray, id_offset: int = 0, scratch: str | Path | None = None,
                   parquet_threshold: int = 200_000):
    """Chuyển ma trận float (n, d) sang Spark ML Vector; dùng Parquet tạm phân tán khi n lớn để tránh OOM driver."""
    from pyspark.ml.feature import VectorAssembler

    feat_cols = [f"v{j}" for j in range(x.shape[1])]
    assembler = VectorAssembler(inputCols=feat_cols, outputCol="features")
    tmp_dir: Path | None = None
    try:
        if len(x) >= parquet_threshold:
            import pyarrow as pa
            import pyarrow.parquet as pq

            tmp_root = Path(scratch) if scratch else default_scratch_dir()
            tmp_root.mkdir(parents=True, exist_ok=True)
            tmp_dir = Path(tempfile.mkdtemp(prefix="lsh_vecs_", dir=tmp_root))
            chunk_rows = 200_000
            part_idx = 0
            for start in range(0, len(x), chunk_rows):
                end = min(start + chunk_rows, len(x))
                chunk = np.ascontiguousarray(x[start:end], dtype=np.float64)
                arrays = [pa.array(np.arange(id_offset + start, id_offset + end, dtype=np.int64))]
                arrays += [pa.array(chunk[:, j], type=pa.float64()) for j in range(x.shape[1])]
                table = pa.Table.from_arrays(arrays, names=["id", *feat_cols])
                pq.write_table(table, tmp_dir / f"part-{part_idx:05d}.parquet", compression="snappy")
                part_idx += 1
            raw_df = spark.read.parquet(to_uri(tmp_dir))
        else:
            import pandas as pd

            x64 = np.ascontiguousarray(x, dtype=np.float64)
            cols = {"id": np.arange(id_offset, id_offset + len(x64), dtype=np.int64)}
            for j, name in enumerate(feat_cols):
                cols[name] = x64[:, j]
            pdf = pd.DataFrame(cols, copy=False)
            raw_df = spark.createDataFrame(pdf)
        yield assembler.transform(raw_df).select("id", "features")
    finally:
        if tmp_dir is not None:
            shutil.rmtree(tmp_dir, ignore_errors=True)


def vectors_df(spark, x: np.ndarray, id_offset: int = 0):
    """Chuyển ma trận float (n, d) sang Spark ML Vector qua cột phẳng + VectorAssembler (tương thích ngược)."""
    import pandas as pd
    from pyspark.ml.feature import VectorAssembler

    x64 = np.ascontiguousarray(x, dtype=np.float64)
    feat_cols = [f"v{j}" for j in range(x64.shape[1])]
    cols = {"id": np.arange(id_offset, id_offset + len(x64), dtype=np.int64)}
    for j, name in enumerate(feat_cols):
        cols[name] = x64[:, j]
    pdf = pd.DataFrame(cols, copy=False)
    assembler = VectorAssembler(inputCols=feat_cols, outputCol="features")
    return assembler.transform(spark.createDataFrame(pdf)).select("id", "features")


def run_spark_lsh(spark, base: np.ndarray, queries: np.ndarray, true_kth: np.ndarray, k: int,
                  bucket_length: float, num_tables: int, lsh_queries: int, join_quantile: float | None,
                  seed: int, join_skip_reason: str = "", calib_true_kth: np.ndarray | None = None,
                  allow_oracle_join: bool = False) -> list[dict]:
    """Xây mô hình BRP-LSH một lần rồi đo hai cách truy vấn: từng vector và join theo lô."""
    from pyspark.ml.feature import BucketedRandomProjectionLSH
    from pyspark.ml.linalg import Vectors
    from pyspark.sql import Window
    from pyspark.sql import functions as F

    params = f"bucketLength={bucket_length:g};numHashTables={num_tables}"
    hashed = None
    rows = []
    with vectors_df_ctx(spark, base) as raw_base_df:
        base_df = raw_base_df.repartition(spark.sparkContext.defaultParallelism).cache()
        try:
            base_df.count()
            raw_mb = spark_cached_mb(spark)  # index_mb = phần cache tăng thêm của bảng đã băm (vector + hash)

            lsh = BucketedRandomProjectionLSH(inputCol="features", outputCol="hashes",
                                              bucketLength=bucket_length, numHashTables=num_tables, seed=seed)
            with measure() as m:
                model = lsh.fit(base_df)
                hashed = model.transform(base_df).cache()
                hashed.count()
            index_mb = round(spark_cached_mb(spark) - raw_mb, 3)
            # Giải phóng base_df ngay sau khi đã dựng xong bảng băm để nhường bộ nhớ JVM cho truy vấn/join.
            safe_unpersist(base_df)
            base_df = None
            common = {"build_s": round(m.wall_s, 4), "index_mb": index_mb, "build_peak_rss_mb": round(m.peak_rss_mb, 1)}
            cand_all = round(lsh_candidate_frac(model, base, queries, bucket_length), 6)

            # 1) approxNearestNeighbors: một Spark job cho mỗi truy vấn.
            if lsh_queries > 0:
                ann_queries = queries[:lsh_queries]
                cand_ann = (
                    cand_all
                    if len(ann_queries) == len(queries)
                    else round(lsh_candidate_frac(model, base, ann_queries, bucket_length), 6)
                )
                # Khởi động bằng vector nằm ngoài tập đo (nếu có) để tránh thiên lệch cache trên truy vấn đầu.
                warmup_vec = queries[-1] if lsh_queries < len(queries) else base[0]
                model.approxNearestNeighbors(hashed, Vectors.dense(warmup_vec.astype(float)), k).count()
                dists, times = [], []
                for q in ann_queries:
                    start = time.perf_counter()
                    res = model.approxNearestNeighbors(hashed, Vectors.dense(q.astype(float)), k, distCol="dist")
                    found = np.sort([r["dist"] for r in res.select("dist").collect()])
                    times.append(time.perf_counter() - start)
                    dists.append(found)
                rows.append({"method": "spark_lsh", "params": params, **common, "candidate_frac": cand_ann,
                             "recall_at_k": recall_at_k(dists, true_kth[:lsh_queries], k), **latency_stats(times)})

            # 2) approxSimilarityJoin: toàn bộ truy vấn trong một job; bắt buộc dùng tập hiệu chỉnh độc lập (trừ khi bật allow_oracle_join).
            if join_quantile is not None and join_skip_reason:
                rows.append({"method": "spark_lsh_join", "params": f"{params};{join_skip_reason}", **common,
                             "status": "skipped", "candidate_frac": cand_all, "queries_timed": 0, "lat_mean_ms": ""})
            elif join_quantile is not None:
                has_calib = calib_true_kth is not None and len(calib_true_kth) > 0
                if not has_calib and not allow_oracle_join:
                    raise ValueError(
                        "approxSimilarityJoin yêu cầu tập hiệu chỉnh độc lập (calib_true_kth > 0) để tránh "
                        "rò rỉ oracle; đặt --calib-queries >= 1 hoặc truyền --allow-oracle-join nếu cố ý đo oracle."
                    )
                ref_kth = calib_true_kth if has_calib else true_kth
                calib_tag = "calib" if has_calib else "oracle"
                threshold = float(np.quantile(ref_kth, join_quantile))
                # Spark approxSimilarityJoin lọc nghiêm ngặt dist < threshold; cộng epsilon nhỏ để không rơi biên và tránh ngưỡng 0.0.
                join_threshold = max(threshold + 1e-6, 1e-6)
                with vectors_df_ctx(spark, queries) as raw_q_df:
                    q_df = raw_q_df.cache()
                    try:
                        q_df.count()
                        row = {
                            "method": "spark_lsh_join",
                            "params": f"{params};threshold={threshold:.3f}(q{join_quantile:g},{calib_tag})",
                            **common,
                            "candidate_frac": cand_all,
                            "queries_timed": len(queries),
                        }
                        start = time.perf_counter()
                        try:
                            joined = (
                                model.approxSimilarityJoin(hashed, q_df, join_threshold, distCol="dist")
                                .select(
                                    F.col("datasetA.id").alias("base_id"),
                                    F.col("datasetB.id").alias("qid"),
                                    "dist",
                                )
                                .withColumn(
                                    "rank",
                                    F.row_number().over(Window.partitionBy("qid").orderBy("dist", "base_id")),
                                )
                                .where(F.col("rank") <= k)
                                .collect()
                            )
                        except Exception as exc:  # OOM của join là kết quả cần ghi lại, không dừng cả lượt đo
                            msg = str(exc)
                            row["status"] = "oom" if "OutOfMemory" in msg or "UNABLE_TO_ACQUIRE_MEMORY" in msg else "error"
                            row["lat_mean_ms"] = round((time.perf_counter() - start) * 1000 / len(queries), 4)
                            print(f"   spark_lsh_join {params}: {row['status']} sau {time.perf_counter() - start:.1f}s")
                        else:
                            ms = (time.perf_counter() - start) * 1000 / len(queries)
                            per_query: dict[int, list[float]] = {}
                            for r in joined:
                                per_query.setdefault(r["qid"], []).append(r["dist"])
                            dists = [np.sort(per_query.get(i, [])) for i in range(len(queries))]
                            row.update({
                                "recall_at_k": recall_at_k(dists, true_kth, k),
                                "lat_mean_ms": round(ms, 4),
                                "qps": round(1000.0 / ms, 2) if ms > 0 else "",
                            })
                        rows.append(row)
                    finally:
                        safe_unpersist(q_df)
        finally:
            safe_unpersist(hashed)
            safe_unpersist(base_df)
    return rows


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def resolve_split_mode(split_mode: str, window: int, stride: int | None) -> str:
    """Chế độ auto luôn chọn temporal để chặn cả rò rỉ chồng lấn lẫn rò rỉ cùng thời điểm giữa các cảm biến."""
    del window, stride
    if split_mode != "auto":
        return split_mode
    return "temporal"


def add_common_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--input", default=None, help="Parquet long-format (mặc định: dữ liệu sạch nếu có, "
                                                 "không thì metr_la_sample.parquet)")
    p.add_argument("--keep-zero", action="store_true", help="Giữ cửa sổ chứa 0.0 (dữ liệu đã làm sạch)")
    p.add_argument("--no-physical-bounds", action="store_true",
                   help="Không lọc ngoại lai vật lý ngoài [0, 80] mph ở cửa sổ thô (chỉ dùng cho đối chứng)")
    p.add_argument("--adj-mx", default=None,
                   help="Tệp ma trận kề (.pkl DCRNN hoặc .csv) để tạo vector đồ thị không–thời gian 2*window chiều")
    p.add_argument("--window", type=int, default=12, help="Số mốc 5 phút mỗi vector (12 = 60 phút)")
    p.add_argument("--stride", type=int, default=None, help="Bước giữa hai cửa sổ, tính bằng mốc (mặc định = window)")
    p.add_argument("--split-mode", choices=("auto", "temporal", "random"), default="auto",
                   help="Cách chia base/queries: auto luôn chọn temporal có vùng đệm chống rò rỉ chồng lấn và cùng thời điểm")
    p.add_argument("--n-queries", type=int, default=200)
    p.add_argument("--lsh-queries", type=int, default=50, help="Số truy vấn đo với approxNearestNeighbors")
    p.add_argument("-k", "--k", type=int, default=10)
    p.add_argument("--join-quantile", type=float, default=0.95,
                   help="Phân vị khoảng cách láng giềng thứ k làm ngưỡng approxSimilarityJoin (âm để bỏ qua)")
    p.add_argument("--calib-queries", type=int, default=50,
                   help="Số truy vấn hiệu chỉnh tách biệt để tính ngưỡng approxSimilarityJoin (mặc định 50 để chống rò rỉ oracle)")
    p.add_argument("--allow-oracle-join", action="store_true",
                   help="Cho phép --calib-queries 0 dùng ngưỡng oracle từ tập truy vấn (chỉ dùng tái lập thí nghiệm cũ)")
    p.add_argument("--ef-construction", type=int, default=40)
    p.add_argument("--ef-search", type=int, nargs="+", default=[16, 32, 64, 128])
    p.add_argument("--include-ivf", action="store_true",
                   help="Chạy thêm FAISS IndexIVFFlat và IndexIVFPQ để đối chứng tiết kiệm RAM ở quy mô lớn")
    p.add_argument("--ivf-nlist", type=int, default=0, help="Số cụm IVF (0 = tự động ~sqrt(n_base))")
    p.add_argument("--ivf-nprobe", type=int, nargs="+", default=[4, 16, 64])
    p.add_argument("--ivf-pq-m", type=int, default=4, help="Số subquantizer M của IndexIVFPQ (dim phải chia hết)")
    p.add_argument("--ivf-pq-nbits", type=int, default=8, help="Số bit mỗi subquantizer của IndexIVFPQ")
    p.add_argument("--faiss-search-threads", type=int, default=1,
                   help="Số luồng OpenMP khi truy vấn đơn lẻ trên FAISS (mặc định 1 để tránh nhiễu đồng bộ luồng)")
    p.add_argument("--faiss-build-threads", type=int, default=0,
                   help="Số luồng OpenMP khi dựng chỉ mục FAISS (0 = dùng toàn bộ CPU logic)")
    p.add_argument("--batch-search", action="store_true",
                   help="Đo tìm kiếm FAISS theo lô (toàn bộ queries một lần gọi) thay vì từng truy vấn")
    p.add_argument("--seed", type=int, default=11)
    p.add_argument("--master", default="local[*]")
    p.add_argument("--driver-memory", default="4g")
    p.add_argument("--shuffle-partitions", type=int, default=None,
                   help="spark.sql.shuffle.partitions; mặc định 8 × số lõi (48 trên VM 6 lõi). "
                        "Giá trị nhỏ như 8 dễ thiếu bộ nhớ cho approxSimilarityJoin quy mô lớn")


def validate_common_args(p: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    if args.window < 1 or (args.stride is not None and args.stride < 1):
        p.error("--window và --stride phải >= 1")
    if args.n_queries < 1 or args.k < 1:
        p.error("--n-queries và -k phải >= 1")
    if args.lsh_queries < 0:
        p.error("--lsh-queries phải >= 0 (0 để bỏ qua approxNearestNeighbors)")
    if getattr(args, "calib_queries", 0) < 0:
        p.error("--calib-queries phải >= 0")
    if args.join_quantile > 1.0:
        p.error("--join-quantile phải <= 1.0 (hoặc âm để bỏ qua approxSimilarityJoin)")
    if (not getattr(args, "skip_lsh", False)
            and args.join_quantile >= 0 and getattr(args, "calib_queries", 0) == 0
            and not getattr(args, "allow_oracle_join", False)):
        p.error("--calib-queries phải >= 1 khi đo approxSimilarityJoin (hoặc bật --allow-oracle-join nếu cố ý đo oracle)")
    if args.shuffle_partitions is not None and args.shuffle_partitions < 1:
        p.error("--shuffle-partitions phải >= 1")
    if args.ef_construction < 1 or any(ef < 1 for ef in args.ef_search):
        p.error("--ef-construction và --ef-search phải >= 1")
    if getattr(args, "ivf_nlist", 0) < 0:
        p.error("--ivf-nlist phải >= 0")
    if any(np_v < 1 for np_v in getattr(args, "ivf_nprobe", [4])):
        p.error("--ivf-nprobe phải >= 1")
    if getattr(args, "ivf_pq_m", 4) < 1 or not (1 <= getattr(args, "ivf_pq_nbits", 8) <= 16):
        p.error("--ivf-pq-m phải >= 1 và --ivf-pq-nbits trong [1, 16]")
    if getattr(args, "include_ivf", False):
        expected_dim = 2 * args.window if getattr(args, "adj_mx", None) else args.window
        if expected_dim % getattr(args, "ivf_pq_m", 4) != 0:
            p.error(f"Số chiều vector ({expected_dim}) phải chia hết cho --ivf-pq-m ({args.ivf_pq_m})")
    if getattr(args, "faiss_search_threads", 1) < 1 or getattr(args, "faiss_build_threads", 0) < 0:
        p.error("--faiss-search-threads phải >= 1 và --faiss-build-threads phải >= 0")


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    add_common_args(p)
    p.add_argument("--n-base", type=int, default=10_000, help="Số vector trong chỉ mục")
    p.add_argument("--bucket-length", type=float, default=4.0, help="Độ rộng bucket r của BRP-LSH")
    p.add_argument("--hash-tables", type=int, default=8, help="Số bảng băm L (OR-amplification)")
    p.add_argument("--hnsw-m", type=int, default=32, help="Số cạnh mỗi nút của đồ thị HNSW")
    p.add_argument("--output", default=str(DEFAULT_OUTPUT))
    args = p.parse_args()
    validate_common_args(p, args)
    if args.n_base < args.k:
        p.error("--n-base phải >= -k")
    if args.bucket_length <= 0 or args.hash_tables < 1 or args.hnsw_m < 1:
        p.error("--bucket-length phải > 0, --hash-tables và --hnsw-m phải >= 1")
    return args


def build_session(args, app_name: str = "Nhom11-lsh_faiss"):
    from spark_tuning import build_tuned_spark  # cấu hình Spark tinh chỉnh cho quy mô triệu dòng

    os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
    return build_tuned_spark(args.master, args.driver_memory, app_name, args.shuffle_partitions)


def load_vectors(spark, args) -> tuple[np.ndarray, str, float, np.ndarray | None]:
    source = Path(args.input) if args.input else default_source()
    keep_zero = args.keep_zero
    enforce_bounds = not getattr(args, "no_physical_bounds", False)
    adj_mx = getattr(args, "adj_mx", None)
    start = time.perf_counter()
    if adj_mx:
        df = sliding_windows_spatiotemporal(
            spark, source, adj_mx, args.window, args.stride, keep_zero, enforce_bounds
        )
        dim = 2 * args.window
    else:
        df = sliding_windows(spark, source, args.window, args.stride, keep_zero, enforce_bounds)
        dim = args.window
    x, ts_sec = windows_to_numpy(df, dim, return_timestamps=True)
    elapsed = time.perf_counter() - start
    tag = f"{source.name}+graph" if adj_mx else source.name
    print(f"Nguồn: {source} | keep_zero={keep_zero} | bounds={enforce_bounds} | graph={bool(adj_mx)} | "
          f"{len(x):,} cửa sổ × {x.shape[1]} chiều | vectorize {elapsed:.1f}s")
    return x, tag, elapsed, ts_sec


def evaluate(spark, x: np.ndarray, n_base: int | None, args,
             timestamps: np.ndarray | None = None) -> list[dict]:
    calib_n = getattr(args, "calib_queries", 0)
    split_mode = resolve_split_mode(getattr(args, "split_mode", "random"), args.window, getattr(args, "stride", None))
    buffer_sec = args.window * STEP_SECONDS if split_mode == "temporal" else 0
    base, queries, calib = split_windows(
        x, n_base, args.n_queries, args.seed,
        calib_queries=calib_n, split_mode=split_mode, timestamps=timestamps, buffer_seconds=buffer_sec,
    )
    need_calib = calib is not None and args.join_quantile >= 0 and not getattr(args, "skip_lsh", False)
    calib_true_kth = exact_kth(base, calib, args.k) if need_calib else None
    true_kth = exact_kth(base, queries, args.k)
    base_c, queries_c = center(base, queries)
    s_threads = getattr(args, "faiss_search_threads", 1)
    b_threads = getattr(args, "faiss_build_threads", 0) or None
    batch_mode = getattr(args, "batch_search", False)
    rows = [run_exact(base_c, queries_c, true_kth, args.k, raw_base=base, raw_queries=queries,
                      search_threads=s_threads, build_threads=b_threads, batch_search=batch_mode)]
    if not getattr(args, "skip_lsh", False):
        rows += run_spark_lsh(spark, base, queries, true_kth, args.k, args.bucket_length, args.hash_tables,
                              min(args.lsh_queries, len(queries)),
                              args.join_quantile if args.join_quantile >= 0 else None, args.seed,
                              calib_true_kth=calib_true_kth,
                              allow_oracle_join=getattr(args, "allow_oracle_join", False))
    rows += run_hnsw(base_c, queries_c, true_kth, args.k, args.hnsw_m, args.ef_construction, args.ef_search,
                     search_threads=s_threads, build_threads=b_threads, batch_search=batch_mode,
                     raw_base=base, raw_queries=queries)
    if getattr(args, "include_ivf", False):
        rows += run_ivf_flat(base_c, queries_c, true_kth, args.k, args.ivf_nlist, args.ivf_nprobe,
                             search_threads=s_threads, build_threads=b_threads, batch_search=batch_mode,
                             seed=args.seed, raw_base=base, raw_queries=queries)
        rows += run_ivf_pq(base_c, queries_c, true_kth, args.k, args.ivf_nlist,
                           args.ivf_pq_m, args.ivf_pq_nbits, args.ivf_nprobe,
                           search_threads=s_threads, build_threads=b_threads, batch_search=batch_mode,
                           raw_base=base, raw_queries=queries, seed=args.seed)
    meta = {
        "n_base": len(base), "n_queries": len(queries), "split_mode": split_mode,
        "dim": base.shape[1], "k": args.k,
    }
    return with_status([{**meta, **r} for r in rows])


def fmt(value, spec: str) -> str:
    return format(value, spec) if isinstance(value, (int, float)) else "—"


def with_status(rows: list[dict]) -> list[dict]:
    return [{"status": "ok", "recall_at_k": "", "lat_p50_ms": "", "lat_p95_ms": "", "qps": "", **r} for r in rows]


def print_table(rows: list[dict]) -> None:
    print(f"\n{'n_base':>8} {'method':<15} {'params':<52} {'status':<6} {'build_s':>8} {'index_mb':>9} "
          f"{'recall':>7} {'cand':>8} {'lat_ms':>9} {'p95_ms':>9}")
    for r in rows:
        print(f"{r['n_base']:>8} {r['method']:<15} {r['params']:<52} {r['status']:<6} {r['build_s']:>8.3f} "
              f"{r['index_mb']:>9.3f} {fmt(r['recall_at_k'], '>7.3f')} {r['candidate_frac']:>8.4f} "
              f"{fmt(r['lat_mean_ms'], '>9.3f')} {fmt(r['lat_p95_ms'], '>9.3f')}")


def results_succeeded(rows: list[dict]) -> bool:
    exact = [r for r in rows if r["method"] == "exact_knn"]
    return bool(exact) and all(r["recall_at_k"] == 1.0 for r in exact) and all(
        r["status"] == "ok" for r in rows
    )


def finish(rows: list[dict], output: str, dataset: str, n_windows: int) -> int:
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    env = environment_info()
    env["faiss"] = __import__("faiss").__version__
    out = [{"run_id": run_id, "timestamp_utc": run_id, "dataset": dataset, "n_windows": n_windows,
            **{f: r.get(f, "") for f in RESULT_FIELDS if f not in ("run_id", "timestamp_utc", "dataset", "n_windows")},
            **env} for r in rows]
    append_csv(output, out, RESULT_FIELDS + list(env.keys()))
    print_table(rows)
    print(f"\nĐã ghi {len(out)} dòng vào {output} (run_id={run_id})")
    return 0 if results_succeeded(rows) else 1


def main() -> int:
    args = parse_args()
    spark = build_session(args)
    try:
        x, dataset, _, ts_sec = load_vectors(spark, args)
        rows = evaluate(spark, x, args.n_base, args, timestamps=ts_sec)
    finally:
        spark.stop()
    return finish(rows, args.output, dataset, len(x))


if __name__ == "__main__":
    sys.exit(main())
