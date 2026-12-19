"""Nạp dữ liệu dùng chung cho Web Dashboard.

Không tính lại số liệu riêng: dùng thẳng các hàm kiểm tra và vẽ bản đồ của build_gis_inspection_map.py
và hàm tổng hợp của benchmark_scaling_pandas_vs_spark.py, nên dashboard luôn khớp với dữ liệu thực nghiệm.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
INGESTION = PROJECT / "01_data_ingestion"
BENCH = PROJECT / "03_benchmarks_similarity"
for path in (HERE, BENCH):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import benchmark_scaling_pandas_vs_spark as scaling  # noqa: E402
import build_gis_inspection_map as gis  # noqa: E402

BENCH_SOURCES = {
    "Scaling 1M → 17M (benchmark_results.csv)": BENCH / "benchmark_results.csv",
    "Smoke test 100K → 1M (smoke_benchmark_results.csv)": BENCH / "smoke_benchmark_results.csv",
}
ENGINE_LABELS = scaling.ENGINE_LABELS
ENGINE_COLORS = scaling.ENGINE_COLORS
TASK_LABELS = scaling.TASK_LABELS
TASKS = scaling.smoke.TASKS
FAIL_STATUSES = scaling.FAIL_STATUSES


DATASET_COLUMNS = ["Bộ dữ liệu", "Cảm biến", "Mốc thời gian (5 phút)", "Tổng bản ghi", "Tỷ lệ giá trị 0 (%)"]

SIMILARITY_CSV = BENCH / "knn_lsh_faiss_results.csv"
WEATHER_CSV = INGESTION / "open_meteo_hcm_sample.csv"
HANG_XANH_CENTER = gis.HANG_XANH_CENTER
METHOD_ORDER = ["exact_knn", "spark_lsh", "faiss_hnsw", "faiss_ivf_flat", "faiss_ivf_pq", "spark_lsh_join"]
METHOD_LABELS = {
    "exact_knn": "Exact KNN",
    "spark_lsh": "Spark LSH (từng truy vấn)",
    "faiss_hnsw": "FAISS HNSW",
    "faiss_ivf_flat": "FAISS IVF-Flat",
    "faiss_ivf_pq": "FAISS IVF-PQ",
    "spark_lsh_join": "Spark LSH (join theo lô)",
}
METHOD_COLORS = {
    "exact_knn": "#2a78d6",
    "spark_lsh": "#eb6834",
    "faiss_hnsw": "#1baf7a",
    "faiss_ivf_flat": "#8b5cf6",
    "faiss_ivf_pq": "#ec4899",
    "spark_lsh_join": "#eda100",
}
METHOD_SHAPES = {
    "exact_knn": "circle",
    "spark_lsh": "square",
    "faiss_hnsw": "diamond",
    "faiss_ivf_flat": "cross",
    "faiss_ivf_pq": "triangle-down",
    "spark_lsh_join": "triangle-up",
}
# Cấu hình đại diện: Spark LSH bucketLength=4, FAISS HNSW M=32 / efConstruction=40 / efSearch=64.
REPRESENTATIVE = {
    "exact_knn": {},
    "spark_lsh": {"bucketLength": "4", "numHashTables": "8"},
    "spark_lsh_join": {"bucketLength": "4", "numHashTables": "8"},
    "faiss_hnsw": {"M": "32", "efConstruction": "40", "efSearch": "64"},
    "faiss_ivf_flat": {"nprobe": "16"},
    "faiss_ivf_pq": {"nprobe": "16"},
}
HEAVY_RAIN_MM = 2.0


def _mtime(path: Path) -> int:
    return path.stat().st_mtime_ns if path.exists() else -1


def fmt_int(value) -> str:
    """Số nguyên có dấu chấm phân cách nghìn kiểu Việt Nam: 16937700 -> 16.937.700."""
    if isinstance(value, str):
        return value
    if pd.isna(value):
        return "—"
    return f"{int(round(value)):,}".replace(",", ".")


def fmt_float(value, digits: int = 3) -> str:
    """Số thập phân kiểu Việt Nam: 0.015 -> 0,015, 1234.5 -> 1.234,5."""
    if isinstance(value, str):
        return value
    if pd.isna(value):
        return "—"
    text = f"{value:,.{digits}f}"
    return text.replace(",", "\u2009").replace(".", ",").replace("\u2009", ".")


def fmt_float_half_up(value, digits: int = 3) -> str:
    """Như fmt_float nhưng làm tròn nửa lên (0,5155 -> 0,516), khớp quy ước bảng §3.4.2 Chương 3."""
    if isinstance(value, str):
        return value
    if pd.isna(value):
        return "—"
    from decimal import ROUND_HALF_UP, Decimal

    rounded = Decimal(repr(float(value))).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)
    return fmt_float(float(rounded), digits)


def checks_frame(checks) -> pd.DataFrame:
    return pd.DataFrame([{"Kiểm tra": c.name, "Kết quả": c.status, "Chi tiết": c.detail or "—"} for c in checks])


@st.cache_data(show_spinner=False)
def _hang_xanh(mtimes: tuple[int, int]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    del mtimes
    nodes = gis.read_csv(INGESTION / "hang_xanh_nodes.csv")
    edges = gis.read_csv(INGESTION / "hang_xanh_edges.csv")
    checks, edges = gis.check_hang_xanh(nodes, edges)
    return nodes, edges, checks_frame(checks)


def hang_xanh() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    mtimes = (_mtime(INGESTION / "hang_xanh_nodes.csv"), _mtime(INGESTION / "hang_xanh_edges.csv"))
    return _hang_xanh(mtimes)


@st.cache_data(show_spinner=False)
def _metr_la(mtimes: tuple[int, int]) -> tuple[pd.DataFrame, pd.DataFrame | None, pd.DataFrame]:
    del mtimes
    sensors = gis.read_csv(INGESTION / "graph_sensor_locations.csv")
    audit_path = INGESTION / "metr-la_sensor_audit.csv"
    audit = gis.read_csv(audit_path) if audit_path.exists() else None
    return sensors, audit, checks_frame(gis.check_metr_la(sensors, audit))


def metr_la() -> tuple[pd.DataFrame, pd.DataFrame | None, pd.DataFrame]:
    mtimes = (_mtime(INGESTION / "graph_sensor_locations.csv"), _mtime(INGESTION / "metr-la_sensor_audit.csv"))
    return _metr_la(mtimes)


@st.cache_data(show_spinner="Đang dựng bản đồ…")
def _map_html(kind: str, mtimes: tuple[int, int]) -> str:
    """Dựng lại bản đồ Folium từ CSV hiện tại và trả về HTML."""
    del mtimes
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / f"{kind}.html"
        if kind == "hang_xanh":
            nodes, edges, _ = hang_xanh()
            gis.build_hang_xanh_map(nodes, edges, out)
        elif kind == "metr_la":
            sensors, audit, _ = metr_la()
            gis.build_metr_la_map(sensors, audit, out)
        else:
            raise ValueError(kind)
        return out.read_text(encoding="utf-8")


def map_html(kind: str) -> str:
    if kind == "hang_xanh":
        mtimes = (_mtime(INGESTION / "hang_xanh_nodes.csv"), _mtime(INGESTION / "hang_xanh_edges.csv"))
    elif kind == "metr_la":
        mtimes = (_mtime(INGESTION / "graph_sensor_locations.csv"), _mtime(INGESTION / "metr-la_sensor_audit.csv"))
    else:
        raise ValueError(kind)
    return _map_html(kind, mtimes)


@st.cache_data(show_spinner=False)
def _dataset_sizes(mtimes: tuple[int, int]) -> pd.DataFrame:
    """Số mốc thời gian, cảm biến và tổng ô của METR-LA / PEMS-BAY, tính từ bảng audit GIGO."""
    del mtimes
    rows = []
    for name, file in (("METR-LA", "metr-la_sensor_audit.csv"), ("PEMS-BAY", "pems-bay_sensor_audit.csv")):
        path = INGESTION / file
        if not path.exists():
            continue
        audit = pd.read_csv(path, encoding="utf-8-sig")
        if audit.empty:
            continue
        per_sensor = (audit["zero_count"] + audit["nonfinite_count"] + audit["physical_outlier_count"]
                      + audit["observed_speed_count"])
        rows.append({"Bộ dữ liệu": name, "Cảm biến": len(audit), "Mốc thời gian (5 phút)": int(per_sensor.iloc[0]),
                     "Tổng bản ghi": int(per_sensor.sum()),
                     "Tỷ lệ giá trị 0 (%)": round(100 * audit["zero_count"].sum() / per_sensor.sum(), 3)})
    return pd.DataFrame(rows, columns=DATASET_COLUMNS)


def dataset_sizes() -> pd.DataFrame:
    mtimes = (_mtime(INGESTION / "metr-la_sensor_audit.csv"), _mtime(INGESTION / "pems-bay_sensor_audit.csv"))
    return _dataset_sizes(mtimes)


@st.cache_data(show_spinner=False)
def _benchmark_results(path: str, mtime_ns: int) -> pd.DataFrame:
    del mtime_ns
    df = pd.read_csv(path, dtype={"run_id": str})
    if "status" not in df:  # smoke CSV không có cột trạng thái: mọi dòng đều chạy xong
        df["status"] = "ok"
        df["error"] = ""
    if "dataset" not in df:
        df["dataset"] = df["slice_file"].str.replace(r"_\d+\.parquet$", "", regex=True).str.replace("_sample", "")
    return df


def benchmark_results(path: str) -> pd.DataFrame:
    return _benchmark_results(path, _mtime(Path(path)))


def run_options(df: pd.DataFrame) -> list[str]:
    """run_id theo thứ tự mới nhất trước."""
    if df.empty:
        return []
    order = df.groupby("run_id")["run_started_utc"].first().sort_values(ascending=False)
    return list(order.index)


def run_label(df: pd.DataFrame, run_id: str) -> str:
    row = df[df["run_id"] == run_id].iloc[0]
    return (f"{run_id} · {row['dataset']} · {row['run_started_utc'][:16].replace('T', ' ')} UTC · "
            f"{row['machine']} {int(row['cpu_logical'])} CPU {row['total_ram_gb']} GB")


def summarise(run: pd.DataFrame) -> pd.DataFrame:
    if run.empty:
        return pd.DataFrame()
    return scaling.summarise(run)


def speedups(summary: pd.DataFrame) -> pd.DataFrame:
    if summary.empty or not {"status", "wall_med"} <= set(summary.columns):
        return pd.DataFrame(columns=["rows", "task", "pandas", "spark", "speedup"])
    return scaling.speedups(summary)


def parse_params(params: str) -> dict[str, str]:
    if not isinstance(params, str):
        return {}
    return {k.strip(): v.strip() for kv in params.split(";") if "=" in kv for k, v in (kv.split("=", 1),)}


def config_label(method: str, params: str) -> str:
    """Rút gọn chuỗi tham số; vẫn giữ L hoặc efConstruction nếu khác mặc định (8 và 40)."""
    if not isinstance(params, str):
        return "—"
    parts = parse_params(params)
    if method in ("spark_lsh", "spark_lsh_join"):
        items = [f"bucketLength={parts.get('bucketLength', '?')}"]
        tables = parts.get("numHashTables")
        if tables and tables != "8":
            items.append(f"L={tables}")
        return ", ".join(items)
    if method == "faiss_hnsw":
        items = [f"M={parts.get('M', '?')}"]
        ef_c = parts.get("efConstruction")
        if ef_c and ef_c != "40":
            items.append(f"efC={ef_c}")
        items.append(f"efSearch={parts.get('efSearch', '?')}")
        return ", ".join(items)
    if method == "faiss_ivf_flat":
        return f"nlist={parts.get('nlist', '?')}, nprobe={parts.get('nprobe', '?')}"
    if method == "faiss_ivf_pq":
        return (f"nlist={parts.get('nlist', '?')}, M={parts.get('M', '?')}, "
                f"nbits={parts.get('nbits', '?')}, nprobe={parts.get('nprobe', '?')}")
    if "refine_fp64" in params:
        threads = parts.get("threads")
        return f"vét cạn + refine fp64 (threads={threads})" if threads else "vét cạn + refine fp64"
    return params


def scaling_config_key(method: str, params: str) -> str:
    """Khóa cấu hình bất biến theo quy mô n_base (bỏ nlist thay đổi theo sqrt(n_base) ở IVF)."""
    parts = parse_params(params)
    if method == "faiss_ivf_flat":
        return f"nprobe={parts.get('nprobe', '?')}"
    if method == "faiss_ivf_pq":
        return f"M={parts.get('M', '?')}, nbits={parts.get('nbits', '?')}, nprobe={parts.get('nprobe', '?')}"
    return config_label(method, params)


def is_representative(method: str, params: str) -> bool:
    expected = REPRESENTATIVE.get(method)
    if expected is None or not isinstance(params, str):
        return False
    parts = parse_params(params)
    return all(parts.get(k) == v for k, v in expected.items())


def _fmt_num_col(series: pd.Series) -> pd.Series:
    return series.map(lambda v: str(int(v)) if pd.notna(v) else "?")


@st.cache_data(show_spinner=False)
def _similarity_results(path: str, mtime_ns: int) -> pd.DataFrame:
    del mtime_ns
    df = pd.read_csv(path, dtype={"run_id": str})
    if df.empty:
        return df
    raw_ds = df["dataset"].astype(str)
    is_cleaned = raw_ds.str.contains("_cleaned", regex=False)
    is_graph = raw_ds.str.contains("+graph", regex=False)
    name = (raw_ds.str.replace("+graph", "", regex=False).str.replace(".parquet", "", regex=False)
            .str.replace("_sample", "", regex=False).str.replace("_cleaned", "", regex=False)
            .str.replace("_", "-", regex=False).str.upper())
    suffix = is_cleaned.map({True: "sạch", False: "thô"}) + is_graph.map({True: " · đồ thị 24D", False: ""})
    df["dataset_name"] = name + " (" + suffix + ")"
    df["method_label"] = df["method"].map(METHOD_LABELS).fillna(df["method"])
    df["config"] = [config_label(m, p) for m, p in zip(df["method"], df["params"])]
    df["representative"] = [is_representative(m, p) for m, p in zip(df["method"], df["params"])]
    stride_s = _fmt_num_col(df["stride"]) if "stride" in df.columns else pd.Series("?", index=df.index)
    k_s = _fmt_num_col(df["k"]) if "k" in df.columns else pd.Series("10", index=df.index)
    split_s = (
        df["split_mode"].fillna("random").astype(str)
        if "split_mode" in df.columns
        else pd.Series("random", index=df.index)
    )
    cpu_s = _fmt_num_col(df["cpu_logical"]) if "cpu_logical" in df.columns else pd.Series("?", index=df.index)
    df["batch_id"] = (
        stride_s + "|" + k_s + "|" + split_s + "|"
        + df.get("machine", pd.Series("?", index=df.index)).astype(str) + "|"
        + cpu_s + "|"
        + df.get("total_ram_gb", pd.Series("?", index=df.index)).astype(str) + "|"
        + df.get("faiss", pd.Series("?", index=df.index)).astype(str)
    )
    return df


def _summarise_non_ok(non_ok_raw: pd.DataFrame, dedup_cols: list[str]) -> pd.DataFrame:
    if non_ok_raw.empty:
        return non_ok_raw.copy()
    dedup = non_ok_raw.drop_duplicates(subset=dedup_cols).copy()
    if not dedup_cols:
        dedup["repeats"] = len(non_ok_raw)
        return dedup
    grouped = non_ok_raw.groupby(dedup_cols, sort=False, dropna=False)
    counts = grouped.size().rename("repeats")
    return dedup.drop(columns=["repeats"], errors="ignore").merge(counts.reset_index(), on=dedup_cols, how="left")


def summarise_similarity(subset: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Gom trung vị nếu một cấu hình có nhiều lần đo (trong cùng run_id hoặc một mẻ gộp)."""
    if subset.empty:
        return subset, 0
    ok = subset[subset["status"] == "ok"].copy()
    dedup_cols = [
        c for c in ("dataset", "stride", "k", "split_mode", "n_base", "method", "params", "status")
        if c in subset.columns
    ]
    non_ok = _summarise_non_ok(subset[subset["status"] != "ok"], dedup_cols)
    if ok.empty:
        max_repeats = int(non_ok["repeats"].max()) if not non_ok.empty else 0
        return non_ok, max_repeats
    key_cols = [
        c for c in (
            "dataset", "dataset_name", "stride", "k", "split_mode", "n_base",
            "method", "params", "method_label", "config", "representative", "status",
        )
        if c in ok.columns
    ]
    grouped = ok.groupby(key_cols, sort=False, dropna=False)
    counts = grouped.size().rename("repeats")
    max_ok_repeats = int(counts.max())
    max_non_ok_repeats = int(non_ok["repeats"].max()) if not non_ok.empty else 1
    max_repeats = max(max_ok_repeats, max_non_ok_repeats)
    if max_ok_repeats <= 1:
        agg_ok = ok.copy()
        agg_ok["repeats"] = 1
    else:
        num_cols = [c for c in ("recall_at_k", "candidate_frac", "lat_mean_ms", "lat_p50_ms", "lat_p95_ms",
                                "qps", "build_s", "index_mb", "queries_timed") if c in ok.columns]
        agg_ok = ok.groupby(key_cols, sort=False, dropna=False, as_index=False)[num_cols].median()
        agg_ok = agg_ok.merge(counts.reset_index(), on=key_cols, how="left")
    if non_ok.empty:
        return agg_ok, max_repeats
    return pd.concat([agg_ok, non_ok], ignore_index=True), max_repeats


def representative_subset(ok: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    """Lấy cấu hình đại diện; fallback sang LSH tuning (r=0.5, L=16) nếu mẻ đo không có bucketLength=4."""
    if ok.empty:
        return ok, ""
    rep_mask = ok["representative"].copy()
    lsh_methods = ("spark_lsh", "spark_lsh_join")
    has_lsh = ok["method"].isin(lsh_methods).any()
    has_default_lsh = (ok["method"].isin(lsh_methods) & rep_mask).any()
    lsh_note = "Spark LSH bucketLength=4"
    if has_lsh and not has_default_lsh:
        for cand_r, cand_l in (("0.5", "16"), ("1", "16")):
            lsh_match = pd.Series(
                [
                    parse_params(p).get("bucketLength") == cand_r and parse_params(p).get("numHashTables") == cand_l
                    for p in ok["params"]
                ],
                index=ok.index,
            )
            fallback = ok["method"].isin(lsh_methods) & lsh_match
            if fallback.any():
                rep_mask = rep_mask | fallback
                lsh_note = f"Spark LSH bucketLength={cand_r}, L={cand_l}"
                break
        else:
            lsh_note = ""
    rep = ok[rep_mask]
    has_rep_lsh = rep["method"].isin(lsh_methods).any()
    has_hnsw = (rep["method"] == "faiss_hnsw").any()
    has_ivf_flat = (rep["method"] == "faiss_ivf_flat").any()
    has_ivf_pq = (rep["method"] == "faiss_ivf_pq").any()
    parts = [p for p in (
        lsh_note if has_rep_lsh else "",
        "FAISS HNSW M=32 / efC=40 / efSearch=64" if has_hnsw else "",
        "FAISS IVF-Flat nprobe=16" if has_ivf_flat else "",
        "FAISS IVF-PQ nprobe=16" if has_ivf_pq else "",
    ) if p]
    return rep, ", ".join(parts)


def similarity_batches(df: pd.DataFrame) -> list[str]:
    """Danh sách batch_id, ưu tiên mẻ quy mô lớn nhất (stride=1) rồi mới nhất."""
    if df.empty or "batch_id" not in df.columns:
        return []
    meta = (
        df.groupby("batch_id", sort=False)
        .agg(max_n=("n_base", "max"), latest=("timestamp_utc", "max"))
        .sort_values(["max_n", "latest"], ascending=[False, False])
    )
    return list(meta.index)


def similarity_batch_label(df: pd.DataFrame, batch_id: str) -> str:
    sub = df[df["batch_id"] == batch_id]
    row = sub.iloc[0]
    stride = int(row["stride"]) if "stride" in row and pd.notna(row["stride"]) else "?"
    k_val = int(row["k"]) if "k" in row and pd.notna(row["k"]) else "?"
    ds_txt = ", ".join(sorted(sub["dataset_name"].unique()))
    n_runs = int(sub["run_id"].nunique()) if "run_id" in sub.columns else 1
    max_n = fmt_int(sub["n_base"].max())
    split_val = str(row["split_mode"]) if "split_mode" in row and pd.notna(row["split_mode"]) else ""
    split_txt = f" · {split_val}" if split_val else ""
    return (f"Mẻ stride={stride} · k={k_val}{split_txt} · {ds_txt} (đến {max_n}) · {n_runs} lượt chạy · "
            f"{row['machine']} {int(row['cpu_logical'])} CPU {row['total_ram_gb']} GB")


def similarity_results() -> pd.DataFrame:
    if not SIMILARITY_CSV.exists():
        return pd.DataFrame()
    return _similarity_results(str(SIMILARITY_CSV), _mtime(SIMILARITY_CSV))


def similarity_run_label(df: pd.DataFrame, run_id: str) -> str:
    sub = df[df["run_id"] == run_id]
    row = sub.iloc[0]
    stride = int(row["stride"]) if "stride" in row and pd.notna(row["stride"]) else "?"
    ds_txt = ", ".join(sorted(sub["dataset_name"].unique()))
    n_min, n_max = int(sub["n_base"].min()), int(sub["n_base"].max())
    n_txt = fmt_int(n_min) if n_min == n_max else f"{fmt_int(n_min)}–{fmt_int(n_max)}"
    efc_vals = sorted({
        parse_params(p).get("efConstruction")
        for p in sub["params"] if isinstance(p, str) and "efConstruction=" in p
    })
    efc_txt = f" · efC={','.join(efc_vals)}" if efc_vals and efc_vals != ["40"] else ""
    return (f"{run_id} · {ds_txt} ({n_txt}){efc_txt} · stride={stride} · "
            f"{row['machine']} {int(row['cpu_logical'])} CPU {row['total_ram_gb']} GB")


@st.cache_data(show_spinner=False)
def _weather(path: str, mtime_ns: int) -> pd.DataFrame:
    del mtime_ns
    w = pd.read_csv(path, encoding="utf-8-sig")
    # Giữ giờ địa phương Asia/Ho_Chi_Minh như trong file, bỏ offset để biểu đồ không đổi múi giờ theo trình duyệt.
    naive_ts = w["timestamp"].astype(str).str.strip().str.replace(r"(?:Z|[+-]\d{2}:?\d{2})$", "", regex=True)
    w["time"] = pd.to_datetime(naive_ts)
    w["date"] = w["time"].dt.normalize()
    w["hour"] = w["time"].dt.hour
    return w


def weather() -> pd.DataFrame:
    if not WEATHER_CSV.exists():
        return pd.DataFrame()
    return _weather(str(WEATHER_CSV), _mtime(WEATHER_CSV))


def weather_summary(w: pd.DataFrame) -> dict:
    daily = w.groupby("date")["precipitation"].sum()
    peak = w.loc[w["precipitation"].idxmax()]
    grid = (float(w["latitude"].iloc[0]), float(w["longitude"].iloc[0]))
    requested = (float(w["requested_latitude"].iloc[0]), float(w["requested_longitude"].iloc[0]))
    return {
        "hours": len(w),
        "days": int(daily.size),
        "start": w["time"].min(),
        "end": w["time"].max(),
        "rain_hours": int((w["precipitation"] > 0).sum()),
        "rain_days": int((daily > 0).sum()),
        "total_mm": float(w["precipitation"].sum()),
        "max_day_mm": float(daily.max()),
        "max_day": daily.idxmax(),
        "max_hour_mm": float(peak["precipitation"]),
        "max_hour": peak["time"],
        "heavy_hours": int((w["precipitation"] >= HEAVY_RAIN_MM).sum()),
        "temp_mean": float(w["temperature_2m"].mean()),
        "temp_min": float(w["temperature_2m"].min()),
        "temp_max": float(w["temperature_2m"].max()),
        "humidity_mean": float(w["relative_humidity_2m"].mean()),
        "wind_mean": float(w["wind_speed_10m"].mean()),
        "grid": grid,
        "requested": requested,
        "grid_offset_m": gis.haversine_m(*grid, *requested),
    }


@st.cache_data(show_spinner=False)
def _weather_map_html(grid: tuple[float, float], requested: tuple[float, float]) -> str:
    import folium

    fmap = folium.Map(location=requested, zoom_start=14, tiles="OpenStreetMap", control_scale=True)
    folium.Circle(HANG_XANH_CENTER, radius=gis.EXTRACT_RADIUS_M, color="#555", weight=1, dash_array="6,6",
                  fill=False, tooltip="Bán kính trích xuất đồ thị Hàng Xanh (1000 m)").add_to(fmap)
    folium.Marker(requested, tooltip=f"Tọa độ yêu cầu Open-Meteo {requested}",
                  icon=folium.Icon(color="gray", icon="screenshot", prefix="glyphicon")).add_to(fmap)
    folium.Marker(grid, tooltip=f"Ô lưới mô hình Open-Meteo trả về {grid}",
                  icon=folium.Icon(color="blue", icon="cloud", prefix="glyphicon")).add_to(fmap)
    folium.PolyLine([requested, grid], color="#2a78d6", weight=2, dash_array="4,6").add_to(fmap)
    return fmap.get_root().render()


def weather_map_html(summary: dict) -> str:
    return _weather_map_html(summary["grid"], summary["requested"])
