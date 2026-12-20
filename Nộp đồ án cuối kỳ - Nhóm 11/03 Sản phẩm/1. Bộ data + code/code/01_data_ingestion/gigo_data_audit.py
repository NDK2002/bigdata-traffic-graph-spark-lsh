"""Audit raw METR-LA and PEMS-BAY traffic speeds for GIGO issues."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def default_data_dir() -> Path:
    project = Path(__file__).resolve().parents[1]
    for candidate in (project / "data", project.parent / "data"):
        if candidate.exists():
            return candidate
    return project.parent / "data" if project.name == "code" else project / "data"


def _temporal_integrity(timestamps: pd.DatetimeIndex, step_seconds: int = 300) -> dict[str, int]:
    valid_ts = timestamps[~timestamps.isna()]
    if len(valid_ts) == 0:
        return {
            "duplicate_timestamp_count": 0,
            "non_monotonic_timestamp_count": 0,
            "missing_5min_step_count": 0,
        }
    ts_sec = valid_ts.as_unit("s").asi8
    diffs = np.diff(ts_sec)
    dup_count = int(len(ts_sec) - len(np.unique(ts_sec)))
    non_mono = int(np.count_nonzero(diffs <= 0))
    sorted_unique = np.unique(ts_sec)
    u_diffs = np.diff(sorted_unique)
    missing_steps = int(
        np.sum((u_diffs[u_diffs > step_seconds] // step_seconds) - 1)
    ) if len(u_diffs) else 0
    return {
        "duplicate_timestamp_count": dup_count,
        "non_monotonic_timestamp_count": non_mono,
        "missing_5min_step_count": missing_steps,
    }


def audit_file(path: Path) -> tuple[dict, pd.DataFrame, pd.DataFrame]:
    # Files are wide (time x sensor), with timestamps in the first column.
    df = pd.read_csv(path, index_col=0, low_memory=False)
    timestamps = pd.to_datetime(df.index, errors="coerce")
    invalid_ts_count = int(timestamps.isna().sum())
    temporal = _temporal_integrity(timestamps)
    df.index = timestamps
    non_num = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]
    for c in non_num:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    values = df.to_numpy(dtype=np.float64, copy=False)
    finite = np.isfinite(values)
    # In these traffic files, zero is a missing-sensor sentinel. Exclude zero,
    # non-finite, and physically impossible speeds from the IQR reference set;
    # report each excluded class separately below.
    observed = finite & (values > 0) & (values <= 80)
    valid = values[observed]
    if not valid.size:
        raise ValueError(f"No physically plausible positive speeds in {path}")
    q1, q3 = np.quantile(valid, [0.25, 0.75])
    iqr = q3 - q1
    low_iqr, high_iqr = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    zero = values == 0
    missing = np.isnan(values)
    physical = finite & ((values < 0) | (values > 80))
    iqr_outlier = observed & ((values < low_iqr) | (values > high_iqr))
    total = values.size

    # Vectorized per-sensor counts; per-sensor quantiles only slice positive observed values.
    zero_per_col = zero.sum(axis=0)
    nan_per_col = missing.sum(axis=0)
    nonfin_per_col = (~finite).sum(axis=0)
    phys_per_col = physical.sum(axis=0)
    obs_per_col = observed.sum(axis=0)
    per_sensor = []
    for idx, column in enumerate(df.columns):
        s = values[:, idx]
        obs_mask = observed[:, idx]
        sv = s[obs_mask]
        if sv.size:
            sq1, sq3 = np.quantile(sv, [0.25, 0.75])
            siqr = float(sq3 - sq1)
            sl, sh = float(sq1 - 1.5 * siqr), float(sq3 + 1.5 * siqr)
            s_iqr_cnt = int(np.count_nonzero((sv < sl) | (sv > sh)))
        else:
            sq1 = sq3 = siqr = sl = sh = np.nan
            s_iqr_cnt = 0
        per_sensor.append({
            "sensor_id": str(column),
            "zero_count": int(zero_per_col[idx]),
            "nan_count": int(nan_per_col[idx]),
            "nonfinite_count": int(nonfin_per_col[idx]),
            "physical_outlier_count": int(phys_per_col[idx]),
            "observed_speed_count": int(obs_per_col[idx]),
            "q1": float(sq1), "q3": float(sq3), "iqr": float(siqr),
            "iqr_lower_fence": float(sl), "iqr_upper_fence": float(sh),
            "iqr_outlier_count": s_iqr_cnt,
        })
    detail = pd.DataFrame(per_sensor)
    denom_rows = max(1, len(df))
    detail["zero_pct"] = detail["zero_count"] / denom_rows * 100
    detail["nan_pct"] = detail["nan_count"] / denom_rows * 100
    detail["physical_outlier_pct"] = detail["physical_outlier_count"] / denom_rows * 100

    per_sensor_iqr_total = int(detail["iqr_outlier_count"].sum())
    stats = {
        "dataset": path.stem,
        "rows": int(df.shape[0]),
        "invalid_timestamp_count": invalid_ts_count,
        **temporal,
        "sensors": int(df.shape[1]),
        "start": str(df.index.min()),
        "end": str(df.index.max()),
        "total_cells": int(total),
        "observed_speed_count": int(observed.sum()),
        "observed_speed_pct": float(observed.sum() / total * 100),
        "zero_count": int(zero.sum()),
        "zero_pct": float(zero.sum() / total * 100),
        "nan_count": int(missing.sum()),
        "nan_pct": float(missing.sum() / total * 100),
        "nonfinite_count": int((~finite).sum()),
        "physical_outlier_count": int(physical.sum()),
        "physical_outlier_pct": float(physical.sum() / total * 100),
        "iqr_outlier_count": int(iqr_outlier.sum()),
        "iqr_outlier_pct": float(iqr_outlier.sum() / valid.size * 100),
        "iqr_outlier_total_pct": float(iqr_outlier.sum() / total * 100),
        "per_sensor_iqr_outlier_count": per_sensor_iqr_total,
        "per_sensor_iqr_outlier_pct": float(per_sensor_iqr_total / valid.size * 100),
        "min": float(np.min(valid)),
        "q1": float(q1),
        "median": float(np.median(valid)),
        "q3": float(q3),
        "max": float(np.max(valid)),
        "iqr": float(iqr),
        "iqr_lower_fence": float(low_iqr),
        "iqr_upper_fence": float(high_iqr),
    }

    hourly_cols = [
        "recorded_hour", "records", "zero_count", "zero_pct",
        "nan_count", "nan_pct", "physical_outlier_count", "physical_outlier_pct",
    ]
    hourly = []
    hour_values = df.index.hour
    for hour in range(24):
        mask = hour_values == hour
        if not np.any(mask):
            continue
        block = values[mask]
        denominator = block.size
        z_cnt = int(zero[mask].sum())
        n_cnt = int(missing[mask].sum())
        p_cnt = int(physical[mask].sum())
        hourly.append({
            "recorded_hour": hour,
            "records": int(block.shape[0]),
            "zero_count": z_cnt,
            "zero_pct": float(z_cnt / denominator * 100),
            "nan_count": n_cnt,
            "nan_pct": float(n_cnt / denominator * 100),
            "physical_outlier_count": p_cnt,
            "physical_outlier_pct": float(p_cnt / denominator * 100),
        })
    return stats, detail, pd.DataFrame(hourly, columns=hourly_cols)


def markdown_table(frame: pd.DataFrame) -> str:
    cols = list(frame.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for row in frame.itertuples(index=False, name=None):
        lines.append("| " + " | ".join(f"{v:.4f}" if isinstance(v, (float, np.floating)) else str(v) for v in row) + " |")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("gigo_audit_report.md"))
    parser.add_argument("--detail-dir", type=Path, help="Directory for per-sensor CSV tables")
    args = parser.parse_args()
    data_dir = default_data_dir()
    files = args.files or [data_dir / "raw/METR-LA.csv", data_dir / "raw/PEMS-BAY.csv"]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    detail_dir = args.detail_dir or args.output.parent
    detail_dir.mkdir(parents=True, exist_ok=True)
    report = [
        "# Báo cáo kiểm toán chất lượng dữ liệu giao thông (GIGO)", "",
        "> Kiểm toán dữ liệu thô trước tiền xử lý; vận tốc tính bằng mph. Ngưỡng vật lý: `< 0` hoặc `> 80 mph`.",
        "> Tỷ lệ 0/NaN tính trên tổng ô cảm biến-thời gian. Giá trị 0 được xem là sentinel mất tín hiệu. Q1/Q3/IQR tính trên vận tốc hữu hạn trong (0, 80] mph; zero sentinel, NaN và ngoại lai vật lý được loại khỏi phân bố tham chiếu IQR và báo riêng. Ngoại lai IQR dùng hàng rào Q1 − 1.5×IQR / Q3 + 1.5×IQR.",
        "> Cờ IQR là ứng viên cần kiểm tra, không đồng nghĩa lỗi chắc chắn và không tự động bị xóa; vận tốc thấp có thể là ùn tắc thật. Giờ trong ngày là giờ ghi trong timestamp nguồn (không tự gán múi giờ).",
        "> Kiểm toán thô dùng `np.quantile` để tính phân vị. Pipeline PySpark dùng `percentile_approx`; số ứng viên của lượt chạy GIGO được ghi trong `*_cleaned_gigo_report.json`.",
        "> Nguồn: METR-LA và PEMS-BAY CSV, [Zenodo record 5146275](https://zenodo.org/records/5146275); dữ liệu gốc được giữ nguyên trong `data/raw/`.", "",
    ]
    generated_details: list[Path] = []
    generated_hourlies: list[Path] = []
    for path in files:
        stats, detail, hourly = audit_file(path)
        detail_path = detail_dir / f"{path.stem.lower()}_sensor_audit.csv"
        hourly_path = detail_dir / f"{path.stem.lower()}_hourly_audit.csv"
        detail.to_csv(detail_path, index=False, encoding="utf-8-sig")
        hourly.to_csv(hourly_path, index=False, encoding="utf-8-sig")
        generated_details.append(detail_path)
        generated_hourlies.append(hourly_path)
        report += [f"## {stats['dataset']}", "", "| Chỉ số | Kết quả |", "|---|---:|"]
        labels = [
            ("Số mốc thời gian", "rows"),
            ("Mốc thời gian không hợp lệ (NaT)", "invalid_timestamp_count"),
            ("Mốc thời gian bị trùng", "duplicate_timestamp_count"),
            ("Bước thời gian không tăng nghiêm ngặt", "non_monotonic_timestamp_count"),
            ("Số bước 5 phút bị thiếu trên trục thời gian (vd DST)", "missing_5min_step_count"),
            ("Số cảm biến", "sensors"),
            ("Khoảng thời gian", None), ("Tổng số ô", "total_cells"),
            ("Vận tốc quan sát hợp lệ (0 < speed ≤ 80 mph)", "observed_speed_count"),
            ("Tỷ lệ vận tốc quan sát hợp lệ (%)", "observed_speed_pct"),
            ("Giá trị 0", "zero_count"), ("Tỷ lệ 0 (%)", "zero_pct"),
            ("NaN", "nan_count"), ("Tỷ lệ NaN (%)", "nan_pct"),
            ("Giá trị không hữu hạn (NaN/±Inf)", "nonfinite_count"),
            ("Ngoại lai vật lý (<0 hoặc >80 mph)", "physical_outlier_count"),
            ("Tỷ lệ ngoại lai vật lý (%)", "physical_outlier_pct"),
            ("Ngoại lai IQR gộp toàn mạng trong vận tốc quan sát hợp lệ", "iqr_outlier_count"),
            ("Tỷ lệ ngoại lai IQR gộp toàn mạng (%)", "iqr_outlier_pct"),
            ("Tỷ lệ ngoại lai IQR gộp trên tổng số ô (%)", "iqr_outlier_total_pct"),
            ("Tổng ứng viên IQR theo từng cảm biến (kiểm toán thô)", "per_sensor_iqr_outlier_count"),
            ("Tỷ lệ ứng viên IQR theo từng cảm biến (%)", "per_sensor_iqr_outlier_pct"),
            ("Min", "min"), ("Q1", "q1"), ("Median", "median"), ("Q3", "q3"),
            ("Max", "max"), ("IQR = Q3 − Q1", "iqr"),
            ("Hàng rào IQR dưới", "iqr_lower_fence"), ("Hàng rào IQR trên", "iqr_upper_fence"),
        ]
        for label, key in labels:
            value = f"{stats['start']} đến {stats['end']}" if key is None else stats[key]
            report.append(f"| {label} | {value:.6f} |" if isinstance(value, float) else f"| {label} | {value} |")
        report += ["", f"Thống kê từng cảm biến: `{detail_path.name}`.",
                   f"Phân bố chất lượng theo giờ trong ngày: `{hourly_path.name}`.", "",
                   "Cảm biến có nhiều nhất giá trị 0:", "",
                   markdown_table(detail.nlargest(5, "zero_count")[["sensor_id", "zero_count", "zero_pct"]]), "",
                   "Cảm biến có nhiều nhất NaN:", "",
                   markdown_table(detail.nlargest(5, "nan_count")[["sensor_id", "nan_count", "nan_pct"]]), ""]
        if not hourly.empty:
            report += ["Tỷ lệ số 0 theo giờ ghi nhận trong dữ liệu:", "",
                       markdown_table(hourly[["recorded_hour", "zero_count", "zero_pct"]]), "",
                       "Tỷ lệ ngoại lai vật lý theo giờ ghi nhận trong dữ liệu:", "",
                       markdown_table(hourly[["recorded_hour", "physical_outlier_count", "physical_outlier_pct"]]), ""]
    args.output.write_text("\n".join(report), encoding="utf-8")
    print(f"Report: {args.output}")
    for p in generated_details:
        print(f"Sensor details: {p}")
    for p in generated_hourlies:
        print(f"Hourly details: {p}")


if __name__ == "__main__":
    main()
