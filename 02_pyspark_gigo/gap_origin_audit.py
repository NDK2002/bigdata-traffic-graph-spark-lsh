"""Reconcile raw and cleaned timestamps one month and one sensor at a time."""
from __future__ import annotations

import argparse
import gc
import json
import os
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd


COUNT_FIELDS = (
    "raw_rows", "clean_rows", "raw_inside", "removed_total", "removed_inside", "removed_outside",
    "removed_zero", "removed_outlier", "removed_invalid", "removed_valid",
    "imputed_invalid", "imputed_zero", "imputed_outlier", "changed_valid",
    "clean_only", "raw_off_grid_inside",
)


def partitions(path: Path) -> dict[str, Path]:
    result = {p.name.removeprefix("year_month="): p for p in path.iterdir()
              if p.is_dir() and p.name.startswith("year_month=")}
    if not result:
        raise ValueError(f"No year_month partitions found: {path}")
    return result


def read_month(path: Path | None, month: str) -> pd.DataFrame:
    if path is None:
        return pd.DataFrame({"sensor_id": pd.Series(dtype="str"),
                             "timestamp": pd.Series(dtype="datetime64[us]"),
                             "speed": pd.Series(dtype="float64")})
    frame = pd.read_parquet(path, columns=["sensor_id", "timestamp", "speed"])
    if frame[["sensor_id", "timestamp"]].isna().any().any():
        raise ValueError(f"Null sensor_id or timestamp: {path}")
    frame["sensor_id"] = frame["sensor_id"].astype(str)
    frame["timestamp"] = frame["timestamp"].astype("datetime64[us]")
    start = pd.Timestamp(f"{month}-01")
    end = start + pd.offsets.MonthBegin(1)
    if not frame["timestamp"].between(start, end, inclusive="left").all():
        raise ValueError(f"Timestamp outside {month} partition: {path}")
    return frame


def update_sensor(counts: dict, raw: pd.DataFrame, clean: pd.DataFrame, bounds: dict | None) -> None:
    raw_df = raw[["timestamp", "speed"]].copy()
    clean_df = clean[["timestamp", "speed"]].copy()
    raw_df["timestamp"] = pd.to_datetime(raw_df["timestamp"]).astype("datetime64[us]")
    clean_df["timestamp"] = pd.to_datetime(clean_df["timestamp"]).astype("datetime64[us]")
    pair = raw_df.merge(
        clean_df, on="timestamp", how="outer", suffixes=("_raw", "_clean"),
        indicator=True, validate="one_to_one",
    )
    raw_present = pair["_merge"] != "right_only"
    clean_present = pair["_merge"] != "left_only"
    removed = raw_present & ~clean_present
    raw_num = pd.to_numeric(pair["speed_raw"], errors="coerce")
    clean_num = pd.to_numeric(pair["speed_clean"], errors="coerce")
    finite_raw = raw_present & np.isfinite(raw_num.to_numpy(dtype=np.float64, na_value=np.nan))
    finite_clean = clean_present & np.isfinite(clean_num.to_numpy(dtype=np.float64, na_value=np.nan))
    invalid = raw_present & (~finite_raw | (raw_num <= 0) | (raw_num > 80))
    zero = raw_present & (raw_num == 0)
    outlier = raw_present & finite_raw & ((raw_num < 0) | (raw_num > 80))
    if bounds is None:
        inside = pd.Series(False, index=pair.index)
        off_grid = inside
    else:
        inside = pair["timestamp"].between(bounds["first_ts"], bounds["last_ts"])
        offset = (pair["timestamp"] - bounds["first_ts"]).dt.total_seconds()
        off_grid = raw_present & inside & (offset % 300 != 0)
    conditions = {
        "raw_rows": raw_present, "clean_rows": clean_present, "raw_inside": raw_present & inside,
        "removed_total": removed, "removed_inside": removed & inside, "removed_outside": removed & ~inside,
        "removed_zero": removed & zero, "removed_outlier": removed & outlier, "removed_invalid": removed & invalid,
        "removed_valid": removed & ~invalid, "imputed_invalid": raw_present & clean_present & invalid,
        "imputed_zero": raw_present & clean_present & zero,
        "imputed_outlier": raw_present & clean_present & outlier,
        "changed_valid": raw_present & clean_present & ~invalid
                         & (~finite_clean | ((raw_num - clean_num).abs() > 1e-9)),
        "clean_only": ~raw_present & clean_present, "raw_off_grid_inside": off_grid,
    }
    for field, condition in conditions.items():
        counts[field] += int(condition.sum())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", required=True)
    parser.add_argument("--clean", required=True)
    parser.add_argument("--gap-report", required=True)
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()
    raw_path, clean_path, gap_path, output = map(Path, (args.raw, args.clean, args.gap_report, args.output_dir))
    for path in (raw_path, clean_path, gap_path):
        if not path.exists():
            parser.error(f"Input does not exist: {path}")
    if output.exists():
        parser.error(f"Output directory already exists: {output}")
    gap_frame = pd.read_csv(gap_path, dtype={"sensor_id": str})
    if gap_frame.empty:
        raise ValueError("Gap report is empty")
    required = ["sensor_id", "rows", "first_timestamp", "last_timestamp",
                "duplicate_steps", "off_grid_steps", "missing_internal_slots"]
    if gap_frame[required].isna().any().any() or gap_frame["sensor_id"].duplicated().any():
        raise ValueError("Gap report contains null or duplicate sensor records")
    if (gap_frame["duplicate_steps"] != 0).any() or (gap_frame["off_grid_steps"] != 0).any():
        raise ValueError("Gap report has duplicate/off-grid clean timestamps")
    bounds = {
        row.sensor_id: {
            "first_ts": pd.Timestamp(row.first_timestamp), "last_ts": pd.Timestamp(row.last_timestamp),
            "reported_clean_rows": int(row.rows), "reported_missing": int(row.missing_internal_slots),
        }
        for row in gap_frame.itertuples(index=False)
    }
    raw_parts, clean_parts = partitions(raw_path), partitions(clean_path)
    totals: dict[str, dict] = defaultdict(lambda: {field: 0 for field in COUNT_FIELDS})
    for month in sorted(raw_parts.keys() | clean_parts.keys()):
        print(f"Processing {month}...", flush=True)
        raw = read_month(raw_parts.get(month), month)
        clean = read_month(clean_parts.get(month), month)
        raw_groups = raw.groupby("sensor_id", sort=False).indices
        clean_groups = clean.groupby("sensor_id", sort=False).indices
        raw_sensor, clean_sensor = None, None
        for sensor in raw_groups.keys() | clean_groups.keys():
            raw_sensor = raw.iloc[raw_groups[sensor]] if sensor in raw_groups else raw.iloc[:0]
            clean_sensor = clean.iloc[clean_groups[sensor]] if sensor in clean_groups else clean.iloc[:0]
            update_sensor(totals[sensor], raw_sensor, clean_sensor, bounds.get(sensor))
        del raw_groups, clean_groups, raw, clean, raw_sensor, clean_sensor
        gc.collect()
        print(f"Completed {month}.", flush=True)

    records = []
    for sensor in sorted(totals.keys() | bounds.keys()):
        row = {"sensor_id": sensor, **totals[sensor]}
        bound = bounds.get(sensor)
        if bound is None:
            if row["clean_rows"] != 0:
                raise ValueError(f"Clean rows found for sensor missing from gap report: {sensor}")
            row.update({"first_ts": None, "last_ts": None, "reported_clean_rows": None,
                        "reported_missing": None, "raw_missing_inside": None, "sensor_missing_clean": True})
        else:
            first, last = bound["first_ts"], bound["last_ts"]
            span = (last - first).total_seconds()
            if span < 0 or span % 300:
                raise ValueError(f"Invalid clean timestamp range: {sensor}")
            row.update({"first_ts": first.isoformat(sep=" "), "last_ts": last.isoformat(sep=" "),
                        "reported_clean_rows": bound["reported_clean_rows"],
                        "reported_missing": bound["reported_missing"],
                        "raw_missing_inside": int(span // 300 + 1 - row["raw_inside"]),
                        "sensor_missing_clean": False})
            if row["clean_only"] or row["raw_off_grid_inside"]:
                raise ValueError(f"Cannot reconcile clean-only or off-grid keys: {sensor}")
            if row["clean_rows"] != row["reported_clean_rows"]:
                raise ValueError(f"Clean row count disagrees with gap report: {sensor}")
            if row["raw_missing_inside"] < 0 or row["raw_missing_inside"] + row["removed_inside"] != row["reported_missing"]:
                raise ValueError(f"Gap accounting does not balance: {sensor}")
        records.append(row)
    if not records:
        raise ValueError("No sensor records found")
    result = pd.DataFrame(records)
    summary = {field: int(result[field].sum()) for field in COUNT_FIELDS}
    summary.update({
        "sensor_count": len(records), "sensor_missing_clean": int(result["sensor_missing_clean"].sum()),
        "reported_missing": int(result["reported_missing"].fillna(0).sum()),
        "raw_missing_inside": int(result["raw_missing_inside"].fillna(0).sum()),
        "raw": os.path.abspath(args.raw), "clean": os.path.abspath(args.clean),
        "gap_report": os.path.abspath(args.gap_report),
        "note": "Original missing slots are measured only within each cleaned sensor's first/last timestamp.",
    })
    output.mkdir(parents=True, exist_ok=False)
    result.to_csv(output / "per_sensor.csv", index=False, mode="x", encoding="utf-8-sig")
    with (output / "summary.json").open("x", encoding="utf-8") as stream:
        json.dump(summary, stream, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=True), flush=True)
    print(f"Reports written to {output}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
