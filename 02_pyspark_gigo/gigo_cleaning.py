"""Làm sạch Parquet giao thông theo quy tắc GIGO của Nhóm 11 bằng PySpark.

Ví dụ (chạy từ thư mục gốc repo):
    python 02_pyspark_gigo/gigo_cleaning.py
    python 02_pyspark_gigo/gigo_cleaning.py \
        --input data/interim/pems_bay_sample.parquet \
        --output data/interim/pems_bay_cleaned.parquet

Đầu ra giữ schema Data Contract [K2], phân vùng year_month và nén Snappy.
"""
from __future__ import annotations

import argparse
import json
import os
import posixpath
import sys
import time
from pathlib import Path
from urllib.parse import unquote, urlsplit

from pyspark.sql import DataFrame, SparkSession, Window
from pyspark.sql import functions as F
from pyspark.storagelevel import StorageLevel

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(HERE))

from spark_env_check import build_spark  # noqa: E402

SPEED_MIN_MPH = 0.0
SPEED_MAX_MPH = 80.0
STEP_SECONDS = 300
OUTPUT_COLUMNS = ["timestamp", "sensor_id", "speed", "hour", "day_of_week", "year_month"]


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
    """Đọc Parquet long-format ([K2] 6 cột hoặc [T1] 3 cột), nhận cả tên cột speed_mph của bản cũ.

    Kiểm tra kiểu timestamp *trước* khi ghi để không ghi đè --output bằng dữ liệu sai kiểu: Data Contract yêu cầu
    TIMESTAMP_NTZ (Parquet isAdjustedToUTC=false). Không tự ép từ TIMESTAMP có múi giờ vì phép ép phụ thuộc
    spark.sql.session.timeZone, tức là đổi nhãn giờ nguồn (quy tắc 1 của Data Contract).
    """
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
            "csv_to_partitioned_parquet.py [K2] hoặc convert_traffic_to_parquet.py [T1]."
        )
    return df.select(
        F.col("timestamp"),
        F.col("sensor_id").cast("string").alias("sensor_id"),
        F.col("speed").cast("double").alias("speed_raw"),
    )


def clean_frame(df: DataFrame, max_gap_steps: int, iqr_action: str, iqr_accuracy: int) -> tuple[DataFrame, dict, DataFrame]:
    """Đánh dấu lỗi, nội suy khoảng trống ngắn và loại hàng không thể khôi phục."""
    if max_gap_steps < 0:
        raise ValueError("max_gap_steps phải lớn hơn hoặc bằng 0")
    if iqr_accuracy < 100:
        raise ValueError("iqr_accuracy phải từ 100 trở lên")

    invalid_ts = df.where(F.col("timestamp").isNull() | F.col("sensor_id").isNull()).limit(1).count()
    if invalid_ts:
        raise ValueError("Nguồn có timestamp hoặc sensor_id null; cần sửa dữ liệu nguồn trước khi làm sạch")

    # 0 là sentinel mất tín hiệu theo kiểm toán [T3]. Giá trị ngoài [0, 80] mph
    # được xem là lỗi vật lý; NaN/null cũng chuyển thành khoảng trống cần nội suy.
    finite = (
        F.col("speed_raw").isNotNull()
        & ~F.isnan("speed_raw")
        & (F.col("speed_raw") > SPEED_MIN_MPH)
        & (F.col("speed_raw") <= SPEED_MAX_MPH)
    )
    staged = df.withColumn(
        "speed_observed", F.when(finite, F.col("speed_raw")).otherwise(F.lit(None).cast("double"))
    )

    # IQR tính riêng theo cảm biến trên vận tốc quan sát hợp lệ. IQR chỉ là cờ
    # nghi vấn: tốc độ thấp có thể là ùn tắc thật nên mặc định không xóa các điểm này.
    quantiles = staged.groupBy("sensor_id").agg(
        F.percentile_approx("speed_observed", F.lit(0.25), iqr_accuracy).alias("q1"),
        F.percentile_approx("speed_observed", F.lit(0.75), iqr_accuracy).alias("q3"),
    ).withColumn("iqr", F.col("q3") - F.col("q1"))
    staged = staged.join(quantiles, "sensor_id", "left").withColumn(
        "iqr_candidate",
        F.col("speed_observed").isNotNull()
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

    before = Window.partitionBy("sensor_id").orderBy("timestamp").rowsBetween(Window.unboundedPreceding, Window.currentRow)
    # Quét ngược thời gian bằng last(..., ignorenulls=True) để lấy mốc hợp lệ kế tiếp.
    # Cả hai cửa sổ đều là unbounded-preceding, cho phép Spark xử lý tuần tự thay vì
    # giữ toàn bộ khung current-to-end cho mỗi hàng.
    reverse_before = Window.partitionBy("sensor_id").orderBy(F.col("timestamp").desc()).rowsBetween(
        Window.unboundedPreceding, Window.currentRow
    )
    staged = staged.withColumn(
        "anchor",
        F.when(
            F.col("speed_for_fill").isNotNull(),
            F.struct(F.col("timestamp").alias("ts"), F.col("speed_for_fill").alias("speed")),
        ),
    ).withColumn("prev_anchor", F.last("anchor", True).over(before)).withColumn(
        "next_anchor", F.last("anchor", True).over(reverse_before)
    )

    gap_seconds = F.expr("timestampdiff(SECOND, prev_anchor.ts, next_anchor.ts)")
    elapsed_seconds = F.expr("timestampdiff(SECOND, prev_anchor.ts, timestamp)")
    max_anchor_gap = (max_gap_steps + 1) * STEP_SECONDS
    can_interpolate = (
        F.col("speed_for_fill").isNull()
        & F.col("prev_anchor").isNotNull()
        & F.col("next_anchor").isNotNull()
        & (gap_seconds > 0)
        & (gap_seconds <= max_anchor_gap)
        & ((gap_seconds % STEP_SECONDS) == 0)
    )
    interpolated = (
        F.col("prev_anchor.speed")
        + (F.col("next_anchor.speed") - F.col("prev_anchor.speed"))
        * elapsed_seconds.cast("double") / gap_seconds.cast("double")
    )
    cleaned = staged.withColumn(
        "speed_clean",
        F.when(F.col("speed_for_fill").isNotNull(), F.col("speed_for_fill"))
        .when(can_interpolate, interpolated)
        .otherwise(F.lit(None).cast("double")),
    ).persist(StorageLevel.DISK_ONLY)

    counts = cleaned.agg(
        F.count("*").alias("input_rows"),
        F.sum(F.col("speed_raw").isNull().cast("long")).alias("source_null_count"),
        F.sum(F.isnan("speed_raw").cast("long")).alias("source_nan_count"),
        F.sum((F.col("speed_raw") == 0).cast("long")).alias("zero_sentinel_count"),
        F.sum(((F.col("speed_raw") < 0) | (F.col("speed_raw") > SPEED_MAX_MPH)).cast("long")).alias("physical_outlier_count"),
        F.sum(F.col("iqr_candidate").cast("long")).alias("iqr_candidate_count"),
        F.sum((F.col("speed_for_fill").isNull() & F.col("speed_clean").isNotNull()).cast("long")).alias("imputed_count"),
        F.sum(F.col("speed_clean").isNull().cast("long")).alias("unresolved_count"),
    ).first().asDict()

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
    }, cleaned


def validate_output(spark: SparkSession, output_uri: str) -> dict:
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
    ).first().asDict()
    stats["year_month_partitions"] = sorted(r.year_month for r in result.select("year_month").distinct().collect())
    for key in ("output_rows", "sensor_count", "null_or_nan_speed", "nonpositive_speed", "above_physical_limit"):
        stats[key] = int(stats[key] or 0)
    if stats["null_or_nan_speed"] or stats["nonpositive_speed"] or stats["above_physical_limit"]:
        raise AssertionError(f"Đầu ra còn vi phạm quy tắc GIGO: {stats}")
    return stats


def is_remote(path: str | Path) -> bool:
    value = str(path)
    return "://" in value and not value.lower().startswith("file:")


def display_path(path: str | Path) -> str:
    """Đường dẫn ghi vào báo cáo JSON: tương đối với gốc repo nếu nằm trong repo (không lộ thư mục máy cá nhân)."""
    value = str(path)
    if is_remote(value):
        return value
    location = local_path(value)
    try:
        return location.relative_to(PROJECT.resolve()).as_posix()
    except ValueError:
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
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--input", default=str(PROJECT / "data/interim/metr_la_sample.parquet"),
                        help="Parquet long-format theo Data Contract [K2]")
    parser.add_argument("--output", default=str(PROJECT / "data/interim/metr_la_cleaned.parquet"),
                        help="Thư mục Parquet sạch, phân vùng theo year_month")
    parser.add_argument("--report", default=None, help="Đường dẫn JSON báo cáo chất lượng")
    parser.add_argument("--master", default="local[*]")
    parser.add_argument("--driver-memory", default=os.environ.get("SPARK_DRIVER_MEMORY", "4g"))
    parser.add_argument("--shuffle-partitions", type=int, default=None,
                        help="Số shuffle partition (mặc định 8 × số luồng CPU, theo profile K4)")
    parser.add_argument("--max-gap-steps", type=int, default=3,
                        help="Số điểm thiếu liên tiếp tối đa để nội suy (mỗi điểm cách 5 phút)")
    parser.add_argument("--iqr-action", choices=("flag", "interpolate"), default="flag",
                        help="flag giữ nguyên ứng viên IQR; interpolate nội suy ứng viên IQR")
    parser.add_argument("--iqr-accuracy", type=int, default=10000,
                        help="Độ chính xác percentile_approx theo cảm biến")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.max_gap_steps < 0:
        raise SystemExit("--max-gap-steps phải lớn hơn hoặc bằng 0")
    if args.report and is_remote(args.report):
        raise SystemExit("--report phải là đường dẫn cục bộ")
    report_path = local_path(args.report) if args.report else default_report_path(args.output)
    check_paths(args.input, args.output, report_path)

    shuffle_partitions = args.shuffle_partitions or 8 * (os.cpu_count() or 1)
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
        app_name="Nhom11-T5-GIGO-cleaning",
    )
    # Ép Parquet timestamp chuẩn microsecond, giữ timestamp không múi giờ của Data Contract.
    spark.conf.set("spark.sql.parquet.outputTimestampType", "TIMESTAMP_MICROS")
    cached_cleaned = None
    try:
        start = time.perf_counter()
        source = read_source(spark, args.input)
        output, before_stats, cached_cleaned = clean_frame(
            source, args.max_gap_steps, args.iqr_action, args.iqr_accuracy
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

    report = {
        "input": display_path(args.input),
        "output": display_path(args.output),
        "method": {
            "zero_nan_and_physical_outliers": "convert to missing; physical range is (0, 80] mph",
            "interpolation": "linear by timestamp, only internal gaps up to max_gap_steps on exact 5-minute grid",
            "iqr": "per-sensor 1.5*IQR candidates; preserved by default because low speeds may be real congestion",
            "iqr_action": args.iqr_action,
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
