"""Kiểm chứng độc lập tính toàn vẹn dữ liệu Parquet trước và sau làm sạch GIGO, không cần Spark.

Chạy từ gốc repo (hoặc bất kỳ thư mục nào):
    python 02_pyspark_gigo/verify_gate_a.py --output-dir data/interim/gate_a_recheck
    python 02_pyspark_gigo/verify_gate_a.py --metr-raw data/interim/metr_la_sample.parquet \
        --pems-raw data/interim/pems_bay_sample.parquet --output-dir data/interim/gate_a_recheck
Đầu ra gồm JSON tổng hợp và CSV theo cảm biến trong --output-dir.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.dataset as ds
import pyarrow.types as arrow_types

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from gap_origin_audit import COUNT_FIELDS, update_sensor  # noqa: E402

CONTRACT_COLUMNS = ("timestamp", "sensor_id", "speed", "hour", "day_of_week", "year_month")


def require(condition: bool, message: str) -> None:
    """Kiểm tra bất biến luôn chạy kể cả dưới python -O."""
    if not condition:
        raise AssertionError(message)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def default_data_dir() -> Path:
    """Ưu tiên <code_root>/data; nếu chạy trong gói nộp (data/ nằm ngang hàng code/) thì dùng ../data."""
    for candidate in (PROJECT / "data", PROJECT.parent / "data"):
        if candidate.exists():
            return candidate
    return PROJECT.parent / "data" if PROJECT.name == "code" else PROJECT / "data"


def default_raw_path(data_dir: Path, single_name: str, sample_name: str) -> Path:
    single = data_dir / "interim" / single_name
    return single if single.exists() else data_dir / "interim" / sample_name


def display_rel_path(path: Path, base_dir: Path | None = None) -> str:
    resolved = path.resolve()
    roots = [r.resolve() for r in (base_dir, PROJECT, PROJECT.parent) if r is not None]
    for root in roots:
        try:
            return resolved.relative_to(root).as_posix()
        except ValueError:
            continue
    return resolved.as_posix()


def parquet_files(path: Path) -> list[Path]:
    if path.is_dir():
        files = sorted(path.rglob("*.parquet"))
        require(bool(files), f"Không tìm thấy tệp Parquet trong thư mục {path}")
        return files
    return [path]


def read_frame(path: Path) -> pd.DataFrame:
    source = ds.dataset(path, format="parquet", partitioning="hive")
    timestamp = source.schema.field("timestamp").type
    require(
        arrow_types.is_timestamp(timestamp) and timestamp.unit == "us" and timestamp.tz is None,
        f"Kiểu timestamp không đúng Data Contract TIMESTAMP_NTZ(us) trong {path}: {timestamp}",
    )
    frame = source.to_table(
        columns=["sensor_id", "timestamp", "speed"]
    ).to_pandas()
    require(
        not frame[["sensor_id", "timestamp"]].isna().any().any(),
        f"Có sensor_id hoặc timestamp null trong {path}",
    )
    frame["sensor_id"] = frame["sensor_id"].astype(str)
    return frame


def validate_clean_contract(path: Path) -> None:
    """Kiểm chứng đủ 6 cột, đúng thứ tự/kiểu Arrow Data Contract và khớp cột phái sinh theo timestamp."""
    source = ds.dataset(path, format="parquet", partitioning="hive")
    require(
        tuple(source.schema.names) == CONTRACT_COLUMNS,
        f"Thứ tự/danh sách cột trong {path} là {source.schema.names}, Data Contract yêu cầu {list(CONTRACT_COLUMNS)}",
    )
    ts_t = source.schema.field("timestamp").type
    sid_t = source.schema.field("sensor_id").type
    spd_t = source.schema.field("speed").type
    hr_t = source.schema.field("hour").type
    dow_t = source.schema.field("day_of_week").type
    ym_t = source.schema.field("year_month").type
    require(arrow_types.is_timestamp(ts_t) and ts_t.unit == "us" and ts_t.tz is None,
            f"timestamp không đúng TIMESTAMP_NTZ(us) trong {path}: {ts_t}")
    require(arrow_types.is_string(sid_t) or arrow_types.is_large_string(sid_t),
            f"sensor_id phải là string trong {path}: {sid_t}")
    require(arrow_types.is_float64(spd_t), f"speed phải là double (float64) trong {path}: {spd_t}")
    require(arrow_types.is_int32(hr_t) or arrow_types.is_int64(hr_t), f"hour phải là int trong {path}: {hr_t}")
    require(arrow_types.is_int32(dow_t) or arrow_types.is_int64(dow_t), f"day_of_week phải là int trong {path}: {dow_t}")
    require(arrow_types.is_string(ym_t) or arrow_types.is_large_string(ym_t) or arrow_types.is_dictionary(ym_t),
            f"year_month phải là string trong {path}: {ym_t}")
    for batch in source.to_batches(columns=["timestamp", "hour", "day_of_week", "year_month"]):
        frame = batch.to_pandas()
        require(not frame.isna().any().any(), f"Có cột phái sinh Data Contract null trong {path}")
        ts = frame["timestamp"]
        require(
            bool((frame["hour"].to_numpy() == ts.dt.hour.to_numpy()).all()),
            f"Cột hour không khớp timestamp trong {path}",
        )
        require(
            bool((frame["day_of_week"].to_numpy() == (ts.dt.dayofweek + 1).to_numpy()).all()),
            f"Cột day_of_week không khớp timestamp trong {path}",
        )
        ym_series = frame["year_month"].astype(str)
        years = ts.dt.year.to_numpy()
        months = ts.dt.month.to_numpy()
        for ym in ym_series.unique():
            parts = ym.split("-")
            require(
                len(parts) == 2 and len(parts[0]) == 4 and len(parts[1]) == 2
                and parts[0].isdigit() and parts[1].isdigit() and 1 <= int(parts[1]) <= 12,
                f"Định dạng year_month không hợp lệ (cần YYYY-MM) trong {path}: {ym}",
            )
            mask = (ym_series == ym).to_numpy()
            require(
                bool((years[mask] == int(parts[0])).all() and (months[mask] == int(parts[1])).all()),
                f"Cột year_month không khớp timestamp trong {path}: {ym}",
            )


def window_ends(ts, speeds, enforce_physical_bounds: bool = False):
    """So sánh kiểm tra 55 phút với kiểm tra TỪNG bước và giá trị.

    Mặc định (`enforce_physical_bounds=False`) khớp hành vi lịch sử chỉ loại NaN và 0.0;
    khi bật `enforce_physical_bounds=True` sẽ loại thêm ngoại lai vật lý (< 0 hoặc > 80 mph).
    """
    if len(ts) < 12:
        return ts[:0]
    good_step = np.diff(ts) == 300
    bad_steps = np.r_[0, np.cumsum(~good_step)]
    if enforce_physical_bounds:
        invalid = ~np.isfinite(speeds) | (speeds <= 0) | (speeds > 80)
    else:
        invalid = ~np.isfinite(speeds) | (speeds == 0)
    bad_values = np.r_[0, np.cumsum(invalid)]
    all_steps = bad_steps[11:] == bad_steps[:-11]
    endpoints = ts[11:] - ts[:-11] == 3300
    require(np.array_equal(all_steps, endpoints), "Kiểm tra đầu/cuối không khớp từng bước")
    valid_values = bad_values[12:] == bad_values[:-12]
    return ts[11:][all_steps & valid_values]


def audit_sensor(sensor, raw, clean):
    require(
        not raw["timestamp"].isna().any() and not clean["timestamp"].isna().any(),
        f"{sensor}: có timestamp null/NaT",
    )
    raw = raw.sort_values("timestamp")
    clean = clean.sort_values("timestamp")
    rt = raw.timestamp.to_numpy(dtype="datetime64[s]").astype(np.int64)
    ct = clean.timestamp.to_numpy(dtype="datetime64[s]").astype(np.int64)
    rv = raw.speed.to_numpy(dtype=np.float64)
    cv = clean.speed.to_numpy(dtype=np.float64)
    require(
        len(rt) > 0 and len(ct) > 0 and bool(np.all(np.diff(rt) > 0)) and bool(np.all(np.diff(ct) > 0)),
        f"{sensor}: chuỗi rỗng hoặc có timestamp trùng/không tăng dần",
    )
    # Kiểm tra thời gian gốc ở độ chính xác micro giây, không làm tròn trước kiểm tra.
    for label, frame in (("raw", raw), ("clean", clean)):
        micros = frame.timestamp.to_numpy(dtype="datetime64[us]").astype(np.int64)
        require(bool(np.all(micros % 300_000_000 == 0)), f"{sensor} ({label}): timestamp lệch lưới 5 phút")
    require(bool(np.all(np.isfinite(cv) & (cv > 0) & (cv <= 80))), f"{sensor}: dữ liệu sạch còn giá trị ngoài (0, 80]")
    positions = np.searchsorted(rt, ct)
    require(
        bool(np.all(positions < len(rt))) and np.array_equal(rt[positions], ct),
        f"{sensor}: dữ liệu sạch có timestamp không tồn tại trong raw",
    )
    kept = np.zeros(len(rt), dtype=bool)
    kept[positions] = True
    invalid = ~np.isfinite(rv) | (rv <= 0) | (rv > 80)
    anchors = np.flatnonzero(~invalid)
    missing = np.flatnonzero(invalid)
    next_i = np.searchsorted(rt[anchors], rt[missing])
    inside = (next_i > 0) & (next_i < len(anchors))
    candidates = missing[inside]
    left = anchors[next_i[inside] - 1]
    right = anchors[next_i[inside]]
    span = rt[right] - rt[left]
    eligible = (span <= 1200) & (span % 300 == 0)
    candidates, left, right, span = candidates[eligible], left[eligible], right[eligible], span[eligible]
    expected_kept = ~invalid
    expected_kept[candidates] = True
    require(np.array_equal(kept, expected_kept), f"{sensor}: hàng giữ/loại không khớp chính sách nội suy")
    expected = rv.copy()
    expected[candidates] = rv[left] + (rv[right] - rv[left]) * (rt[candidates] - rt[left]) / span
    require(bool(np.allclose(expected[positions], cv, rtol=0, atol=1e-9)), f"{sensor}: tốc độ sau nội suy lệch quá 1e-9")
    raw_ends, clean_ends = window_ends(rt, rv), window_ends(ct, cv)
    raw_valid_ends = window_ends(rt, rv, enforce_physical_bounds=True)
    raw_grid_windows = len(window_ends(rt, np.ones(len(rt))))
    removed = ~kept
    internal = (rt >= ct[0]) & (rt <= ct[-1])
    gap_steps = np.diff(ct)
    raw_inside = rt[internal]
    raw_missing = (ct[-1] - ct[0]) // 300 + 1 - len(raw_inside)
    missing_slots = np.sum(gap_steps // 300 - 1)
    require(
        missing_slots == raw_missing + np.count_nonzero(removed & internal),
        f"{sensor}: cân bằng khoảng thiếu nội bộ không khớp",
    )
    dst_start = np.datetime64("2017-03-12T02:00:00", "s").astype(np.int64)
    dst_slots = dst_start + np.arange(12) * 300
    dst_in_clean = dst_slots[(dst_slots >= ct[0]) & (dst_slots <= ct[-1])]
    dst_missing = int(np.count_nonzero(~np.isin(dst_in_clean, rt)))
    require(raw_missing == dst_missing, f"{sensor}: có khoảng thiếu gốc ngoài DST cần điều tra")
    origin = dict.fromkeys(COUNT_FIELDS, 0)
    update_sensor(origin, raw, clean, {"first_ts": clean.timestamp.iloc[0], "last_ts": clean.timestamp.iloc[-1]})
    finite_rv = np.isfinite(rv)
    removed_zero = int(np.count_nonzero(removed & (rv == 0)))
    removed_outlier = int(np.count_nonzero(removed & finite_rv & ((rv < 0) | (rv > 80))))
    imputed_zero = int(np.count_nonzero(kept & (rv == 0)))
    imputed_outlier = int(np.count_nonzero(kept & finite_rv & ((rv < 0) | (rv > 80))))
    require(origin["removed_inside"] == np.count_nonzero(removed & internal), f"{sensor}: lệch removed_inside")
    require(origin["removed_outside"] == np.count_nonzero(removed & ~internal), f"{sensor}: lệch removed_outside")
    require(origin["removed_zero"] == removed_zero, f"{sensor}: lệch removed_zero")
    require(origin["removed_outlier"] == removed_outlier, f"{sensor}: lệch removed_outlier")
    require(origin["imputed_zero"] == imputed_zero, f"{sensor}: lệch imputed_zero")
    require(origin["imputed_outlier"] == imputed_outlier, f"{sensor}: lệch imputed_outlier")
    require(origin["imputed_invalid"] == len(candidates), f"{sensor}: lệch imputed_invalid")
    require(
        origin["changed_valid"] == origin["clean_only"] == origin["raw_off_grid_inside"] == origin["removed_valid"] == 0,
        f"{sensor}: phát hiện changed_valid/clean_only/raw_off_grid_inside/removed_valid khác 0",
    )
    return dict(sensor_id=sensor, raw_rows=len(rt), clean_rows=len(ct),
                duplicate_steps=0, off_grid_steps=0,
                gap_count=int(np.count_nonzero(gap_steps > 300)),
                missing_internal_slots=int(missing_slots), raw_missing_inside=int(raw_missing),
                dst_missing_slots=int(dst_missing),
                removed_inside=int(np.count_nonzero(removed & internal)),
                removed_outside=int(np.count_nonzero(removed & ~internal)),
                removed_zero=removed_zero,
                removed_outlier=removed_outlier,
                imputed_zero=imputed_zero,
                imputed_outlier=imputed_outlier,
                imputed_invalid=int(len(candidates)),
                raw_windows=len(raw_ends), clean_windows=len(clean_ends),
                raw_valid_windows=len(raw_valid_ends),
                raw_outlier_rejected_windows=len(raw_ends) - len(raw_valid_ends),
                raw_grid_windows=raw_grid_windows,
                raw_zero_rejected_windows=raw_grid_windows - len(raw_ends),
                clean_grid_lost_windows=raw_grid_windows - len(clean_ends),
                restored_windows=int(np.count_nonzero(~np.isin(clean_ends, raw_ends))),
                lost_windows=int(np.count_nonzero(~np.isin(raw_ends, clean_ends))),
                restored_valid_windows=int(np.count_nonzero(~np.isin(clean_ends, raw_valid_ends))),
                lost_valid_windows=int(np.count_nonzero(~np.isin(raw_valid_ends, clean_ends))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default=str(HERE / "evidence_gate_a"))
    parser.add_argument("--data-dir", default=None,
                        help="Thư mục gốc data/ (mặc định tự dò <code_root>/data hoặc ../data)")
    parser.add_argument("--metr-raw", default=None,
                        help="Parquet thô METR-LA (mặc định metr-la.parquet nếu có, không thì metr_la_sample.parquet)")
    parser.add_argument("--pems-raw", default=None,
                        help="Parquet thô PEMS-BAY (mặc định pems-bay.parquet nếu có, không thì pems_bay_sample.parquet)")
    parser.add_argument("--metr-clean", default=None, help="Parquet sạch METR-LA (mặc định <data-dir>/interim/metr_la_cleaned.parquet)")
    parser.add_argument("--pems-clean", default=None, help="Parquet sạch PEMS-BAY (mặc định <data-dir>/interim/pems_bay_cleaned.parquet)")
    args = parser.parse_args()
    output = Path(args.output_dir)
    if output.exists():
        parser.error(f"Thư mục đầu ra đã tồn tại: {output}")

    data_dir = Path(args.data_dir) if args.data_dir else default_data_dir()
    metr_raw = Path(args.metr_raw) if args.metr_raw else default_raw_path(data_dir, "metr-la.parquet", "metr_la_sample.parquet")
    pems_raw = Path(args.pems_raw) if args.pems_raw else default_raw_path(data_dir, "pems-bay.parquet", "pems_bay_sample.parquet")
    metr_clean = Path(args.metr_clean) if args.metr_clean else data_dir / "interim/metr_la_cleaned.parquet"
    pems_clean = Path(args.pems_clean) if args.pems_clean else data_dir / "interim/pems_bay_cleaned.parquet"

    specs = (
        ("METR-LA", "metr_la", metr_raw, metr_clean, metr_clean.parent / f"{metr_clean.stem}_gigo_report.json"),
        ("PEMS-BAY", "pems_bay", pems_raw, pems_clean, pems_clean.parent / f"{pems_clean.stem}_gigo_report.json"),
    )
    for _, _, raw_path, clean_path, report_path in specs:
        for required_path in (raw_path, clean_path, report_path):
            if not required_path.exists():
                parser.error(f"Không tìm thấy đầu vào: {required_path}")

    results = {}
    tables = {}
    for name, stem, raw_path, clean_path, report_path in specs:
        print(f"Đọc {name}...", flush=True)
        validate_clean_contract(clean_path)
        raw, clean = read_frame(raw_path), read_frame(clean_path)
        report = json.loads(report_path.read_text(encoding="utf-8"))
        before = report["before_cleaning"]
        after = report["after_cleaning"]
        require(before.get("max_gap_steps") == 3, f"{name}: báo cáo GIGO không dùng max_gap_steps=3")
        require(before.get("iqr_action") == "flag", f"{name}: báo cáo GIGO không dùng iqr_action='flag'")
        require(not before.get("causal_only", False), f"{name}: verify_gate_a chỉ kiểm chứng chế độ nội suy tuyến tính (causal_only=False)")
        require(before.get("split_ts") is None, f"{name}: verify_gate_a yêu cầu split_ts=None")
        require(before.get("source_null_count", 0) == 0 and before.get("source_nan_count", 0) == 0,
                f"{name}: báo cáo GIGO có source null/NaN khác 0")
        require(
            bool(np.isfinite(raw["speed"].to_numpy(dtype=np.float64)).all()),
            f"{name}: dữ liệu raw có NaN/Inf ngoài báo cáo GIGO",
        )
        raw_groups = raw.groupby("sensor_id", sort=False).indices
        clean_groups = clean.groupby("sensor_id", sort=False).indices
        require(raw_groups.keys() == clean_groups.keys(), f"{name}: tập sensor_id giữa raw và clean không khớp")
        rows = [audit_sensor(sensor, raw.iloc[raw_groups[sensor]], clean.iloc[clean_groups[sensor]])
                for sensor in sorted(raw_groups)]
        table = pd.DataFrame(rows)
        totals = {key: int(table[key].sum()) for key in table.columns if key != "sensor_id"}
        totals["sensor_count"] = len(rows)
        require(totals["raw_rows"] == before["input_rows"], f"{name}: lệch raw_rows")
        require(totals["clean_rows"] == after["output_rows"], f"{name}: lệch clean_rows")
        require(totals["sensor_count"] == after["sensor_count"], f"{name}: lệch sensor_count")
        require(totals["imputed_invalid"] == before["imputed_count"], f"{name}: lệch imputed_count")
        require(totals["raw_rows"] - totals["clean_rows"] == before["unresolved_count"], f"{name}: lệch unresolved_count")
        require(totals["removed_zero"] + totals["imputed_zero"] == before["zero_sentinel_count"],
                f"{name}: lệch zero_sentinel_count")
        require(totals["removed_outlier"] + totals["imputed_outlier"] == before["physical_outlier_count"],
                f"{name}: lệch physical_outlier_count")
        require(totals["clean_windows"] - totals["raw_windows"] == totals["restored_windows"] - totals["lost_windows"],
                f"{name}: lệch cân bằng cửa sổ")
        sources = [*parquet_files(raw_path), *parquet_files(clean_path), report_path]
        totals["sha256"] = {display_rel_path(p, data_dir.parent): sha256(p) for p in sources}
        totals["status"] = "PASS"
        tables[stem] = table
        results[name] = totals
        print(json.dumps({k: v for k, v in totals.items() if k != "sha256"}), flush=True)
        del raw, clean, raw_groups, clean_groups
        gc.collect()

    output.mkdir(parents=True, exist_ok=False)
    for stem, table in tables.items():
        table.to_csv(output / f"{stem}_per_sensor.csv", index=False, encoding="utf-8-sig")
    (output / "summary.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
