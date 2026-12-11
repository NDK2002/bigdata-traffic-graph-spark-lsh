"""Kiểm chứng độc lập Cổng A bằng Parquet thực tế, không cần Spark.

Chạy từ gốc repo: python 02_pyspark_gigo/verify_gate_a.py
Đầu ra gồm JSON tổng hợp và CSV theo cảm biến trong 02_pyspark_gigo/evidence_gate_a/.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.dataset as ds
import pyarrow.types as arrow_types

from gap_origin_audit import COUNT_FIELDS, update_sensor


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_frame(path):
    source = ds.dataset(path, format="parquet", partitioning="hive")
    timestamp = source.schema.field("timestamp").type
    assert arrow_types.is_timestamp(timestamp) and timestamp.unit == "us" and timestamp.tz is None
    frame = source.to_table(
        columns=["sensor_id", "timestamp", "speed"]
    ).to_pandas()
    frame["sensor_id"] = frame["sensor_id"].astype(str)
    return frame


def window_ends(ts, speeds):
    """So sánh kiểm tra 55 phút với kiểm tra TỪNG bước và giá trị."""
    if len(ts) < 12:
        return ts[:0]
    good_step = np.diff(ts) == 300
    bad_steps = np.r_[0, np.cumsum(~good_step)]
    invalid = ~np.isfinite(speeds) | (speeds == 0)
    bad_values = np.r_[0, np.cumsum(invalid)]
    all_steps = bad_steps[11:] == bad_steps[:-11]
    endpoints = ts[11:] - ts[:-11] == 3300
    assert np.array_equal(all_steps, endpoints), "Kiểm tra đầu/cuối không khớp từng bước"
    valid_values = bad_values[12:] == bad_values[:-12]
    return ts[11:][all_steps & valid_values]


def audit_sensor(sensor, raw, clean):
    raw = raw.sort_values("timestamp")
    clean = clean.sort_values("timestamp")
    rt = raw.timestamp.to_numpy(dtype="datetime64[s]").astype(np.int64)
    ct = clean.timestamp.to_numpy(dtype="datetime64[s]").astype(np.int64)
    rv, cv = raw.speed.to_numpy(), clean.speed.to_numpy()
    assert len(ct) and np.all(np.diff(rt) > 0) and np.all(np.diff(ct) > 0)
    # Kiểm tra thời gian gốc ở độ chính xác micro giây, không làm tròn trước kiểm tra.
    for frame in (raw, clean):
        micros = frame.timestamp.to_numpy(dtype="datetime64[us]").astype(np.int64)
        assert np.all(micros % 300_000_000 == 0), "Timestamp lệch lưới 5 phút"
    assert np.all(np.isfinite(cv) & (cv > 0) & (cv <= 80))
    positions = np.searchsorted(rt, ct)
    assert np.all(positions < len(rt)) and np.array_equal(rt[positions], ct)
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
    assert np.array_equal(kept, expected_kept), "Hàng giữ/loại không khớp chính sách nội suy"
    expected = rv.copy()
    expected[candidates] = rv[left] + (rv[right] - rv[left]) * (rt[candidates] - rt[left]) / span
    assert np.allclose(expected[positions], cv, rtol=0, atol=1e-9)
    raw_ends, clean_ends = window_ends(rt, rv), window_ends(ct, cv)
    raw_grid_windows = len(window_ends(rt, np.ones(len(rt))))
    removed = ~kept
    internal = (rt >= ct[0]) & (rt <= ct[-1])
    gap_steps = np.diff(ct)
    raw_inside = rt[internal]
    raw_missing = (ct[-1] - ct[0]) // 300 + 1 - len(raw_inside)
    missing_slots = np.sum(gap_steps // 300 - 1)
    assert missing_slots == raw_missing + np.count_nonzero(removed & internal)
    dst_start = np.datetime64("2017-03-12T02:00:00", "s").astype(np.int64)
    dst_slots = dst_start + np.arange(12) * 300
    dst_missing = np.count_nonzero(~np.isin(dst_slots, rt)) if rt[0] < dst_start < rt[-1] else 0
    assert raw_missing == dst_missing, "Có khoảng thiếu gốc ngoài DST cần điều tra"
    origin = dict.fromkeys(COUNT_FIELDS, 0)
    update_sensor(origin, raw, clean, {"first_ts": clean.timestamp.iloc[0], "last_ts": clean.timestamp.iloc[-1]})
    assert origin["removed_inside"] == np.count_nonzero(removed & internal)
    assert origin["removed_outside"] == np.count_nonzero(removed & ~internal)
    assert origin["imputed_invalid"] == len(candidates)
    assert origin["changed_valid"] == origin["clean_only"] == origin["raw_off_grid_inside"] == origin["removed_valid"] == 0
    return dict(sensor_id=sensor, raw_rows=len(rt), clean_rows=len(ct),
                duplicate_steps=0, off_grid_steps=0,
                gap_count=int(np.count_nonzero(gap_steps > 300)),
                missing_internal_slots=int(missing_slots), raw_missing_inside=int(raw_missing),
                dst_missing_slots=int(dst_missing),
                removed_inside=int(np.count_nonzero(removed & internal)),
                removed_outside=int(np.count_nonzero(removed & ~internal)),
                removed_zero=int(np.count_nonzero(removed & (rv == 0))),
                removed_outlier=int(np.count_nonzero(removed & ((rv < 0) | (rv > 80)))),
                imputed_zero=int(np.count_nonzero(kept & (rv == 0))),
                imputed_outlier=int(np.count_nonzero(kept & ((rv < 0) | (rv > 80)))),
                imputed_invalid=int(len(candidates)),
                raw_windows=len(raw_ends), clean_windows=len(clean_ends),
                raw_grid_windows=raw_grid_windows,
                raw_zero_rejected_windows=raw_grid_windows - len(raw_ends),
                clean_grid_lost_windows=raw_grid_windows - len(clean_ends),
                restored_windows=int(np.count_nonzero(~np.isin(clean_ends, raw_ends))),
                lost_windows=int(np.count_nonzero(~np.isin(raw_ends, clean_ends))))


def main():
    if not __debug__:
        raise RuntimeError("Không dùng python -O: chế độ này tắt các kiểm tra assert")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default="02_pyspark_gigo/evidence_gate_a")
    args = parser.parse_args()
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=False)
    results = {}
    for name, stem in (("METR-LA", "metr_la"), ("PEMS-BAY", "pems_bay")):
        raw_path = Path(f"data/interim/{name.lower()}.parquet")
        clean_path = Path(f"data/interim/{stem}_cleaned.parquet")
        report_path = Path(f"data/interim/{stem}_cleaned_gigo_report.json")
        print(f"Đọc {name}...", flush=True)
        raw, clean = read_frame(raw_path), read_frame(clean_path)
        raw_groups = raw.groupby("sensor_id", sort=False).indices
        clean_groups = clean.groupby("sensor_id", sort=False).indices
        assert raw_groups.keys() == clean_groups.keys()
        rows = [audit_sensor(sensor, raw.iloc[raw_groups[sensor]], clean.iloc[clean_groups[sensor]])
                for sensor in sorted(raw_groups)]
        table = pd.DataFrame(rows)
        totals = {key: int(table[key].sum()) for key in table.columns if key != "sensor_id"}
        totals["sensor_count"] = len(rows)
        report = json.loads(report_path.read_text(encoding="utf-8"))
        assert totals["raw_rows"] == report["before_cleaning"]["input_rows"]
        assert totals["clean_rows"] == report["after_cleaning"]["output_rows"]
        assert totals["sensor_count"] == report["after_cleaning"]["sensor_count"]
        assert totals["imputed_invalid"] == report["before_cleaning"]["imputed_count"]
        assert totals["raw_rows"] - totals["clean_rows"] == report["before_cleaning"]["unresolved_count"]
        assert totals["clean_windows"] - totals["raw_windows"] == totals["restored_windows"] - totals["lost_windows"]
        sources = [raw_path, *sorted(clean_path.rglob("*.parquet")), report_path]
        totals["sha256"] = {p.as_posix(): sha256(p) for p in sources}
        totals["status"] = "PASS"
        table.to_csv(output / f"{stem}_per_sensor.csv", index=False, encoding="utf-8-sig")
        results[name] = totals
        print(json.dumps({k: v for k, v in totals.items() if k != "sha256"}), flush=True)
        del raw, clean
    (output / "summary.json").write_text(json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
