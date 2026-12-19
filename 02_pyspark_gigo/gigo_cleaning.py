"""Làm sạch Parquet giao thông theo quy tắc GIGO của Nhóm 11 bằng PySpark.

Ví dụ (chạy từ thư mục gốc repo):
    python 02_pyspark_gigo/gigo_cleaning.py
    python 02_pyspark_gigo/gigo_cleaning.py \
        --input data/interim/pems_bay_sample.parquet \
        --output data/interim/pems_bay_cleaned.parquet

Đầu ra giữ schema Data Contract, phân vùng year_month và nén Snappy.
"""
from __future__ import annotations

import argparse
import json
import os
import posixpath
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import unquote, urlsplit

if TYPE_CHECKING:
    from pyspark.sql import DataFrame, SparkSession

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from spark_env_check import build_spark  # noqa: E402

SPEED_MIN_MPH = 0.0
SPEED_MAX_MPH = 80.0
STEP_SECONDS = 300
STEP_MICROS = STEP_SECONDS * 1_000_000
OUTPUT_COLUMNS = ["timestamp", "sensor_id", "speed", "hour", "day_of_week", "year_month"]


def default_data_dir() -> Path:
    """Ưu tiên <code_root>/data; nếu chạy trong gói nộp (data/ nằm ngang hàng code/) thì dùng ../data."""
    for candidate in (PROJECT / "data", PROJECT.parent / "data"):
        if candidate.exists():
            return candidate
    return PROJECT.parent / "data" if PROJECT.name == "code" else PROJECT / "data"


def local_path(path: str | Path) -> Path:
    """Đường dẫn cục bộ tuyệt đối (giữ nguyên chữ hoa/thường) từ đường dẫn thường hoặc URI file:."""
    value = str(path)
    if value.lower().startswith("file:"):
        parsed = urlsplit(value)
        local = unquote(parsed.path)
        if parsed.netloc and parsed.netloc.lower() != "localhost":
            local = f"//{parsed.netloc}{local}"
        elif os.name == "nt" and len(local) >= 3 and local[0] == "/" and local[2] == ":":
            local = local[1:]
        return Path(local).resolve()
    return Path(value).resolve()


def canonical_location(path: str | Path) -> tuple[str, ...]:
    """Normalize equivalent local paths and filesystem URIs before safety checks."""
    value = str(path)
    if value.lower().startswith("file:"):
        return "file", os.path.normcase(str(local_path(value)))

    if "://" in value:
        parsed = urlsplit(value)
        return (
            parsed.scheme.lower(),
            parsed.netloc.lower(),
            posixpath.normpath(unquote(parsed.path)),
            parsed.query,
            parsed.fragment,
        )

    return "file", os.path.normcase(str(Path(value).resolve()))


def is_same_or_within(path: str | Path, parent: str | Path) -> bool:
    """Return whether path resolves to parent or a descendant of it."""
    path_location = canonical_location(path)
    parent_location = canonical_location(parent)
    if path_location[0] != parent_location[0]:
        return False

    if path_location[0] == "file":
        try:
            Path(path_location[1]).relative_to(Path(parent_location[1]))
            return True
        except ValueError:
            return False

    if path_location[1] != parent_location[1]:
        return False
    path_name, parent_name = path_location[2], parent_location[2].rstrip("/")
    if not parent_name:
        return path_name.startswith("/")
    return path_name == parent_name or path_name.startswith(parent_name + "/")


def to_uri(path: str | Path) -> str:
    value = str(path)
    if "://" in value:
        return value
    resolved = Path(value).resolve()
    # Without HADOOP_CONF_DIR, Spark's default filesystem is local; passing a
    # raw absolute path also avoids Hadoop mishandling percent-encoded spaces.
    if not os.environ.get("HADOOP_CONF_DIR"):
        return str(resolved)
    if os.name == "nt":
        # Hadoop's Windows Path handling may treat %20 from Path.as_uri() as a
        # literal sequence. Prefer 8.3 aliases for existing path components,
        # including when the output leaf has not been created yet.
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


def read_source(spark: SparkSession, source: str) -> DataFrame:
    """Đọc Parquet long-format (6 cột hoặc 3 cột), nhận cả tên cột speed_mph của bản cũ.

    Kiểm tra kiểu timestamp *trước* khi ghi để không ghi đè --output bằng dữ liệu sai kiểu: Data Contract yêu cầu
    TIMESTAMP_NTZ (Parquet isAdjustedToUTC=false). Không tự ép từ TIMESTAMP có múi giờ vì phép ép phụ thuộc
    spark.sql.session.timeZone, tức là đổi nhãn giờ nguồn (quy tắc 1 của Data Contract).
    """
    from pyspark.sql import functions as F

    df = spark.read.parquet(to_uri(source))
    if "speed" not in df.columns and "speed_mph" in df.columns:
        df = df.withColumnRenamed("speed_mph", "speed")
    required = {"timestamp", "sensor_id", "speed"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Thiếu cột bắt buộc trong {source}: {sorted(missing)}")
    ts_type = dict(df.dtypes)["timestamp"]
    if ts_type != "timestamp_ntz":
        raise ValueError(
            f"Cột timestamp của {source} có kiểu {ts_type}, Data Contract yêu cầu timestamp_ntz "
            "(Parquet INT64 TIMESTAMP(MICROS, isAdjustedToUTC=false)). Tạo lại nguồn bằng "
            "csv_to_partitioned_parquet.py hoặc convert_traffic_to_parquet.py."
        )
    return df.select(
        F.col("timestamp"),
        F.col("sensor_id").cast("string").alias("sensor_id"),
        F.col("speed").cast("double").alias("speed_raw"),
    )


def validate_split_ts(split_ts: str) -> str:
    """Kiểm định chuỗi ISO timestamp không múi giờ trước khi đưa vào biểu thức SQL `timestamp_ntz`."""
    if not isinstance(split_ts, str) or not split_ts.strip():
        raise ValueError(f"split_ts không hợp lệ: {split_ts!r}")
    try:
        parsed = datetime.fromisoformat(split_ts.strip())
    except ValueError as exc:
        raise ValueError(
            f"split_ts sai định dạng ISO ('YYYY-MM-DD HH:MM:SS' hoặc 'YYYY-MM-DDTHH:MM:SS'): {split_ts!r}"
        ) from exc
    if parsed.tzinfo is not None:
        raise ValueError(f"split_ts không được chứa múi giờ (Data Contract dùng timestamp_ntz): {split_ts!r}")
    return parsed.isoformat(sep=" ")


def clean_frame(
    df: DataFrame,
    max_gap_steps: int,
    iqr_action: str,
    iqr_accuracy: int,
    causal_only: bool = False,
    split_ts: str | None = None,
) -> tuple[DataFrame, dict, DataFrame]:
    """Đánh dấu lỗi, nội suy khoảng trống ngắn và loại hàng không thể khôi phục.

    - Nếu `causal_only=True`: chỉ nội suy tiền phương (LOCF có giới hạn `max_gap_steps`), tuyệt đối
      không dùng `next_anchor` để tránh rò rỉ tương lai cho các bài toán dự báo trực tuyến.
    - Nếu `split_ts` khác None (ISO timestamp, vd `'2012-06-01 00:00:00'`): tính ngưỡng IQR chỉ trên
      miền `timestamp < split_ts` và không cho phép các mốc neo nội suy bắc cầu qua ranh giới `split_ts`.
    """
    if max_gap_steps < 0:
        raise ValueError("max_gap_steps phải lớn hơn hoặc bằng 0")
    if iqr_action not in ("flag", "interpolate"):
        raise ValueError(f"iqr_action không hợp lệ (chỉ nhận 'flag' hoặc 'interpolate'): {iqr_action!r}")
    if iqr_accuracy < 100:
        raise ValueError("iqr_accuracy phải từ 100 trở lên")
    normalized_split_ts = validate_split_ts(split_ts) if split_ts is not None else None

    from pyspark.sql import Window
    from pyspark.sql import functions as F
    from pyspark.storagelevel import StorageLevel

    # Persist nhẹ để kiểm tra khóa null và thực hiện window/IQR trên cùng nguồn.
    base_df = df.persist(StorageLevel.MEMORY_AND_DISK)
    cleaned = None
    try:
        key_check = (
            base_df.agg(
                F.sum((F.col("timestamp").isNull() | F.col("sensor_id").isNull()).cast("long")).alias("null_keys"),
            )
            .first()
        )
        if key_check["null_keys"]:
            raise ValueError("Nguồn có timestamp hoặc sensor_id null; cần sửa dữ liệu nguồn trước khi làm sạch")

        # 0 là sentinel mất tín hiệu theo kiểm toán GIGO. Giá trị ngoài (0, 80] mph
        # được xem là lỗi vật lý; NaN/±Inf/null cũng chuyển thành khoảng trống cần nội suy.
        non_null_non_nan = F.col("speed_raw").isNotNull() & ~F.isnan("speed_raw")
        is_finite_raw = non_null_non_nan & (F.abs(F.col("speed_raw")) < F.lit(float("inf")))
        finite = (
            is_finite_raw
            & (F.col("speed_raw") > SPEED_MIN_MPH)
            & (F.col("speed_raw") <= SPEED_MAX_MPH)
        )
        staged = base_df.withColumn(
            "speed_observed", F.when(finite, F.col("speed_raw")).otherwise(F.lit(None).cast("double"))
        )

        # IQR tính riêng theo cảm biến trên vận tốc quan sát hợp lệ. Nếu truyền split_ts, chỉ dùng
        # phần lịch sử (< split_ts) để tránh rò rỉ phân bố tương lai vào ngưỡng IQR.
        if normalized_split_ts is not None:
            split_expr = F.expr(f"timestamp_ntz '{normalized_split_ts}'")
            staged = staged.withColumn("_split_part", F.when(F.col("timestamp") < split_expr, F.lit(0)).otherwise(F.lit(1)))
            iqr_source = staged.where(F.col("_split_part") == 0)
            part_cols = ["sensor_id", "_split_part"]
        else:
            iqr_source = staged
            part_cols = ["sensor_id"]

        quantiles = iqr_source.groupBy("sensor_id").agg(
            F.percentile_approx("speed_observed", F.lit(0.25), iqr_accuracy).alias("q1"),
            F.percentile_approx("speed_observed", F.lit(0.75), iqr_accuracy).alias("q3"),
        ).withColumn("iqr", F.col("q3") - F.col("q1"))
        staged = staged.join(F.broadcast(quantiles), "sensor_id", "left").withColumn(
            "iqr_candidate",
            F.col("speed_observed").isNotNull()
            & F.col("q1").isNotNull()
            & F.col("q3").isNotNull()
            & (
                (F.col("speed_observed") < F.col("q1") - F.lit(1.5) * F.col("iqr"))
                | (F.col("speed_observed") > F.col("q3") + F.lit(1.5) * F.col("iqr"))
            ),
        )

        if iqr_action == "interpolate":
            staged = staged.withColumn(
                "speed_for_fill",
                F.when(F.col("iqr_candidate"), F.lit(None).cast("double")).otherwise(F.col("speed_observed")),
            )
        else:
            staged = staged.withColumn("speed_for_fill", F.col("speed_observed"))

        order_w = Window.partitionBy(*part_cols).orderBy("timestamp")
        before = order_w.rowsBetween(Window.unboundedPreceding, Window.currentRow)
        staged = (
            staged.withColumn("_is_dup_key", F.lag("timestamp").over(order_w) == F.col("timestamp"))
            .withColumn(
                "anchor",
                F.when(
                    F.col("speed_for_fill").isNotNull(),
                    F.struct(F.col("timestamp").alias("ts"), F.col("speed_for_fill").alias("speed")),
                ),
            )
            .withColumn("prev_anchor", F.last("anchor", True).over(before))
        )

        elapsed_us = F.expr("timestampdiff(MICROSECOND, prev_anchor.ts, timestamp)")
        max_causal_us = max_gap_steps * STEP_MICROS
        can_causal = (
            F.lit(max_gap_steps > 0)
            & F.col("speed_for_fill").isNull()
            & F.col("prev_anchor").isNotNull()
            & (elapsed_us > 0)
            & (elapsed_us <= max_causal_us)
            & ((elapsed_us % STEP_MICROS) == 0)
        )
        if causal_only:
            can_interpolate = can_causal
            interpolated = F.col("prev_anchor.speed")
        else:
            # Quét ngược thời gian bằng last(..., ignorenulls=True) để lấy mốc hợp lệ kế tiếp.
            reverse_before = Window.partitionBy(*part_cols).orderBy(F.col("timestamp").desc()).rowsBetween(
                Window.unboundedPreceding, Window.currentRow
            )
            staged = staged.withColumn("next_anchor", F.last("anchor", True).over(reverse_before))
            gap_us = F.expr("timestampdiff(MICROSECOND, prev_anchor.ts, next_anchor.ts)")
            max_anchor_us = (max_gap_steps + 1) * STEP_MICROS
            can_bidir = (
                F.lit(max_gap_steps > 0)
                & F.col("speed_for_fill").isNull()
                & F.col("prev_anchor").isNotNull()
                & F.col("next_anchor").isNotNull()
                & (elapsed_us > 0)
                & ((elapsed_us % STEP_MICROS) == 0)
                & (gap_us > elapsed_us)
                & (gap_us <= max_anchor_us)
                & ((gap_us % STEP_MICROS) == 0)
            )
            bidir_val = (
                F.col("prev_anchor.speed")
                + (F.col("next_anchor.speed") - F.col("prev_anchor.speed"))
                * elapsed_us.cast("double") / gap_us.cast("double")
            )
            if normalized_split_ts is not None:
                # Chặn rò rỉ nội bộ tập test (_split_part == 1): dùng tiền phương (LOCF) trên miền test.
                is_test = F.col("_split_part") == 1
                can_interpolate = F.when(is_test, can_causal).otherwise(can_bidir)
                interpolated = F.when(is_test, F.col("prev_anchor.speed")).otherwise(bidir_val)
            else:
                can_interpolate = can_bidir
                interpolated = bidir_val

        # Tỉa bỏ các cột struct/phụ trợ rộng trước khi persist (MEMORY_AND_DISK thay vì DISK_ONLY).
        cleaned = (
            staged.withColumn(
                "speed_clean",
                F.when(F.col("speed_for_fill").isNotNull(), F.col("speed_for_fill"))
                .when(can_interpolate, interpolated)
                .otherwise(F.lit(None).cast("double")),
            )
            .select("timestamp", "sensor_id", "speed_raw", "speed_for_fill", "iqr_candidate", "speed_clean", "_is_dup_key")
            .persist(StorageLevel.MEMORY_AND_DISK)
        )

        # Spark SQL xem NaN/±Inf > 80.0 là True, nên bắt buộc dùng is_finite_raw để khớp verify_gate_a.py.
        physical_outlier = is_finite_raw & (
            (F.col("speed_raw") < SPEED_MIN_MPH) | (F.col("speed_raw") > SPEED_MAX_MPH)
        )
        counts = cleaned.agg(
            F.count("*").alias("input_rows"),
            F.sum(F.coalesce(F.col("_is_dup_key"), F.lit(False)).cast("long")).alias("dup_keys"),
            F.sum(F.col("speed_raw").isNull().cast("long")).alias("source_null_count"),
            F.sum(F.isnan("speed_raw").cast("long")).alias("source_nan_count"),
            F.sum((is_finite_raw & (F.col("speed_raw") == 0)).cast("long")).alias("zero_sentinel_count"),
            F.sum(physical_outlier.cast("long")).alias("physical_outlier_count"),
            F.sum(F.col("iqr_candidate").cast("long")).alias("iqr_candidate_count"),
            F.sum((F.col("speed_for_fill").isNull() & F.col("speed_clean").isNotNull()).cast("long")).alias("imputed_count"),
            F.sum(F.col("speed_clean").isNull().cast("long")).alias("unresolved_count"),
        ).first().asDict()
        if counts.pop("dup_keys", 0):
            raise ValueError("Nguồn có khóa (sensor_id, timestamp) bị trùng; cần khử trùng trước khi chạy nội suy cửa sổ")
    except Exception:
        if cleaned is not None:
            cleaned.unpersist(blocking=False)
        raise
    finally:
        base_df.unpersist(blocking=False)

    # Không gán lại timestamp hoặc kéo nội suy qua DST: các điểm không có hai
    # mốc neo cách nhau đúng bội số 5 phút và trong giới hạn sẽ bị loại.
    output = (
        cleaned.where(F.col("speed_clean").isNotNull())
        .select(
            "timestamp",
            "sensor_id",
            F.col("speed_clean").alias("speed"),
            F.hour("timestamp").cast("int").alias("hour"),
            (F.weekday("timestamp") + 1).cast("int").alias("day_of_week"),
            F.date_format("timestamp", "yyyy-MM").alias("year_month"),
        )
    )
    return output, {key: int(value or 0) for key, value in counts.items()} | {
        "iqr_action": iqr_action,
        "max_gap_steps": max_gap_steps,
        "max_gap_minutes": max_gap_steps * 5,
        "causal_only": causal_only,
        "split_ts": normalized_split_ts,
    }, cleaned


def validate_output(spark: SparkSession, output_uri: str) -> dict:
    from pyspark.sql import functions as F

    result = spark.read.parquet(output_uri)
    if result.columns != OUTPUT_COLUMNS:
        raise AssertionError(f"Schema cột {result.columns} không khớp Data Contract {OUTPUT_COLUMNS}")
    types = dict(result.dtypes)
    expected = {
        "timestamp": "timestamp_ntz", "sensor_id": "string", "speed": "double",
        "hour": "int", "day_of_week": "int", "year_month": "string",
    }
    if types != expected:
        raise AssertionError(f"Kiểu dữ liệu {types} không khớp Data Contract {expected}")
    stats = result.agg(
        F.count("*").alias("output_rows"),
        F.countDistinct("sensor_id").alias("sensor_count"),
        F.sum((F.col("speed").isNull() | F.isnan("speed")).cast("long")).alias("null_or_nan_speed"),
        F.sum((F.col("speed") <= 0).cast("long")).alias("nonpositive_speed"),
        F.sum((F.col("speed") > SPEED_MAX_MPH).cast("long")).alias("above_physical_limit"),
        F.min("speed").alias("speed_min_mph"),
        F.max("speed").alias("speed_max_mph"),
        F.collect_set("year_month").alias("year_month_partitions"),
    ).first().asDict()
    stats["year_month_partitions"] = sorted(stats["year_month_partitions"] or [])
    for key in ("output_rows", "sensor_count", "null_or_nan_speed", "nonpositive_speed", "above_physical_limit"):
        stats[key] = int(stats[key] or 0)
    if stats["null_or_nan_speed"] or stats["nonpositive_speed"] or stats["above_physical_limit"]:
        raise AssertionError(f"Đầu ra còn vi phạm quy tắc GIGO: {stats}")
    return stats


def is_remote(path: str | Path) -> bool:
    value = str(path)
    return "://" in value and not value.lower().startswith("file:")


def display_path(path: str | Path) -> str:
    """Đường dẫn ghi vào báo cáo JSON: tương đối với gốc repo hoặc gói nộp (không lộ thư mục máy cá nhân)."""
    value = str(path)
    if is_remote(value):
        return value
    location = local_path(value)
    for root in (PROJECT.resolve(), PROJECT.parent.resolve()):
        try:
            return location.relative_to(root).as_posix()
        except ValueError:
            continue
    return location.as_posix()


def check_paths(input_arg: str, output_arg: str, report_path: str | Path) -> None:
    """Chặn mọi tổ hợp đường dẫn khiến write.mode('overwrite') xóa nguồn hoặc báo cáo làm bẩn dataset."""
    if is_same_or_within(output_arg, input_arg):
        raise SystemExit("--output không được trùng hoặc nằm bên trong --input")
    if is_same_or_within(input_arg, output_arg):
        # overwrite xóa cả thư mục --output trước khi ghi, nên nguồn nằm bên trong sẽ mất.
        raise SystemExit("--input không được nằm bên trong --output (overwrite sẽ xóa dữ liệu nguồn)")
    if is_same_or_within(report_path, input_arg):
        raise SystemExit("--report không được trùng hoặc nằm bên trong --input")
    if is_same_or_within(report_path, output_arg):
        raise SystemExit("--report không được trùng hoặc nằm bên trong --output")


def default_report_path(output_arg: str) -> Path:
    if is_remote(output_arg):
        raise SystemExit("--output là URI từ xa; cần truyền --report là đường dẫn JSON cục bộ")
    output_local = local_path(output_arg)
    return output_local.parent / f"{output_local.stem}_gigo_report.json"


def parse_args() -> argparse.Namespace:
    data_dir = default_data_dir()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", default=str(data_dir / "interim/metr_la_sample.parquet"),
                        help="Parquet long-format theo Data Contract")
    parser.add_argument("--output", default=str(data_dir / "interim/metr_la_cleaned.parquet"),
                        help="Thư mục Parquet sạch, phân vùng theo year_month")
    parser.add_argument("--report", default=None, help="Đường dẫn JSON báo cáo chất lượng")
    parser.add_argument("--master", default="local[*]")
    parser.add_argument("--driver-memory", default=os.environ.get("SPARK_DRIVER_MEMORY", "4g"))
    parser.add_argument("--shuffle-partitions", type=int, default=None,
                        help="Số shuffle partition (mặc định 8 × số luồng CPU)")
    parser.add_argument("--max-gap-steps", type=int, default=3,
                        help="Số điểm thiếu liên tiếp tối đa để nội suy (mỗi điểm cách 5 phút)")
    parser.add_argument("--iqr-action", choices=("flag", "interpolate"), default="flag",
                        help="flag giữ nguyên ứng viên IQR; interpolate nội suy ứng viên IQR")
    parser.add_argument("--iqr-accuracy", type=int, default=10000,
                        help="Độ chính xác percentile_approx theo cảm biến")
    parser.add_argument("--causal-only", action="store_true",
                        help="Chỉ điền tiền phương (LOCF giới hạn max-gap-steps), không dùng mốc tương lai")
    parser.add_argument("--split-ts", default=None,
                        help="Mốc chia train/test dạng 'YYYY-MM-DD HH:MM:SS' để chặn rò rỉ IQR và nội suy qua biên")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.max_gap_steps < 0:
        raise SystemExit("--max-gap-steps phải lớn hơn hoặc bằng 0")
    if args.split_ts is not None:
        try:
            args.split_ts = validate_split_ts(args.split_ts)
        except ValueError as exc:
            raise SystemExit(str(exc)) from exc
    if args.report and is_remote(args.report):
        raise SystemExit("--report phải là đường dẫn cục bộ")
    report_path = local_path(args.report) if args.report else default_report_path(args.output)
    check_paths(args.input, args.output, report_path)

    shuffle_partitions = 8 * (os.cpu_count() or 1) if args.shuffle_partitions is None else args.shuffle_partitions
    if shuffle_partitions < 1:
        raise SystemExit("--shuffle-partitions phải lớn hơn 0")
    spark = build_spark(
        args.master,
        args.driver_memory,
        conf={
            "spark.sql.shuffle.partitions": str(shuffle_partitions),
            "spark.sql.adaptive.enabled": "true",
            "spark.sql.adaptive.coalescePartitions.enabled": "true",
            "spark.sql.adaptive.advisoryPartitionSizeInBytes": "16m",
        },
        app_name="Nhom11-GIGO-cleaning",
    )
    # Ép Parquet timestamp chuẩn microsecond, giữ timestamp không múi giờ của Data Contract.
    spark.conf.set("spark.sql.parquet.outputTimestampType", "TIMESTAMP_MICROS")
    cached_cleaned = None
    try:
        start = time.perf_counter()
        source = read_source(spark, args.input)
        output, before_stats, cached_cleaned = clean_frame(
            source, args.max_gap_steps, args.iqr_action, args.iqr_accuracy,
            causal_only=args.causal_only, split_ts=args.split_ts,
        )
        (
            output.repartition("year_month")
            .sortWithinPartitions("year_month", "timestamp", "sensor_id")
            .write.mode("overwrite")
            .option("compression", "snappy")
            .partitionBy("year_month")
            .parquet(to_uri(args.output))
        )
        after_stats = validate_output(spark, to_uri(args.output))
        elapsed_s = time.perf_counter() - start
    finally:
        if cached_cleaned is not None:
            cached_cleaned.unpersist(blocking=True)
        spark.stop()

    interp_desc = (
        "causal forward-fill (LOCF) up to max_gap_steps on exact 5-minute grid (no future look-ahead)"
        if args.causal_only
        else "linear by timestamp, only internal gaps up to max_gap_steps on exact 5-minute grid"
    )
    if args.split_ts:
        interp_desc += f"; anchors do not cross split_ts={args.split_ts} (test split uses causal forward-fill)"
    iqr_desc = (
        f"per-sensor 1.5*IQR candidates fitted on timestamp < {args.split_ts}; preserved by default because low speeds may be real congestion"
        if args.split_ts
        else "per-sensor 1.5*IQR candidates; preserved by default because low speeds may be real congestion"
    )
    report = {
        "input": display_path(args.input),
        "output": display_path(args.output),
        "method": {
            "zero_nan_and_physical_outliers": "convert to missing; physical range is (0, 80] mph",
            "interpolation": interp_desc,
            "iqr": iqr_desc,
            "iqr_action": args.iqr_action,
            "causal_only": args.causal_only,
            "split_ts": args.split_ts,
            "unresolved": "rows still missing after interpolation are dropped; the 5-minute grid is not continuous",
        },
        "before_cleaning": before_stats,
        "after_cleaning": after_stats,
        "elapsed_seconds": round(elapsed_s, 3),
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2, default=str))
    print(f"Báo cáo GIGO: {report_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
