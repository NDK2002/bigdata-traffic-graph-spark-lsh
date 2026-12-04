"""Nạp dữ liệu dùng chung cho Web Dashboard [D4].

Không tính lại số liệu riêng: dùng thẳng các hàm kiểm tra và vẽ bản đồ của build_gis_inspection_map.py ([D2])
và hàm tổng hợp của benchmark_scaling_pandas_vs_spark.py ([D3]), nên dashboard luôn khớp với file trong repo.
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
METHOD_ORDER = ["exact_knn", "spark_lsh", "faiss_hnsw", "spark_lsh_join"]
METHOD_LABELS = {
    "exact_knn": "Exact KNN",
    "spark_lsh": "Spark LSH (từng truy vấn)",
    "faiss_hnsw": "FAISS HNSW",
    "spark_lsh_join": "Spark LSH (join theo lô)",
}
METHOD_COLORS = {"exact_knn": "#2a78d6", "spark_lsh": "#eb6834", "faiss_hnsw": "#1baf7a", "spark_lsh_join": "#eda100"}
METHOD_SHAPES = {"exact_knn": "circle", "spark_lsh": "square", "faiss_hnsw": "diamond", "spark_lsh_join": "triangle-up"}
# Cấu hình đại diện theo knn_lsh_faiss_prelim_log.md của [K6]: LSH bucketLength=4, HNSW M=32 / efSearch=64.
REPRESENTATIVE = {
    "exact_knn": {},
    "spark_lsh": {"bucketLength": "4"},
    "spark_lsh_join": {"bucketLength": "4"},
    "faiss_hnsw": {"M": "32", "efSearch": "64"},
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
    text = f"{value:,.{digits}f}"
    return text.replace(",", "\u2009").replace(".", ",").replace("\u2009", ".")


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
    """Dựng lại bản đồ Folium từ CSV hiện tại (cùng code với [D2]) và trả về HTML."""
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
    """Số mốc thời gian, cảm biến và tổng ô của METR-LA / PEMS-BAY, tính từ bảng audit GIGO của [T3]."""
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
    if "status" not in df:  # smoke CSV ([D1]) không có cột trạng thái: mọi dòng đều chạy xong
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
    """Rút gọn chuỗi tham số; vẫn giữ L hoặc efConstruction nếu khác mặc định [K6] (8 và 40)."""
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
    if "refine_fp64" in params:
        return "vét cạn + refine fp64"
    return params


def is_representative(method: str, params: str) -> bool:
    expected = REPRESENTATIVE.get(method)
    if expected is None or not isinstance(params, str):
        return False
    parts = parse_params(params)
    return all(parts.get(k) == v for k, v in expected.items())


@st.cache_data(show_spinner=False)
def _similarity_results(path: str, mtime_ns: int) -> pd.DataFrame:
    del mtime_ns
    df = pd.read_csv(path, dtype={"run_id": str})
    if df.empty:
        return df
    raw_ds = df["dataset"].astype(str)
    is_cleaned = raw_ds.str.contains("_cleaned", regex=False)
    name = (raw_ds.str.replace(".parquet", "", regex=False)
            .str.replace("_sample", "", regex=False).str.replace("_cleaned", "", regex=False)
            .str.replace("_", "-", regex=False).str.upper())
    df["dataset_name"] = name.where(~is_cleaned, name + " (sạch)")
    df["method_label"] = df["method"].map(METHOD_LABELS).fillna(df["method"])
    df["config"] = [config_label(m, p) for m, p in zip(df["method"], df["params"])]
    df["representative"] = [is_representative(m, p) for m, p in zip(df["method"], df["params"])]
    return df


def summarise_similarity(subset: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Gom trung vị nếu một cấu hình có nhiều lần đo trong cùng run_id (hỗ trợ mẻ lặp [K7])."""
    if subset.empty:
        return subset, 0
    ok = subset[subset["status"] == "ok"].copy()
    if ok.empty:
        return subset.drop_duplicates(subset=["n_base", "method", "params", "status"]), 1
    key_cols = ["dataset", "dataset_name", "n_base", "method", "params", "method_label", "config", "representative", "status"]
    counts = ok.groupby(key_cols, sort=False, dropna=False).size()
    max_repeats = int(counts.max())
    if max_repeats <= 1:
        return subset, 1
    num_cols = [c for c in ("recall_at_k", "candidate_frac", "lat_mean_ms", "lat_p50_ms", "lat_p95_ms",
                            "qps", "build_s", "index_mb", "queries_timed") if c in ok.columns]
    agg_ok = ok.groupby(key_cols, sort=False, dropna=False, as_index=False)[num_cols].median()
    non_ok = subset[subset["status"] != "ok"].drop_duplicates(subset=["n_base", "method", "params", "status"])
    return pd.concat([agg_ok, non_ok], ignore_index=True), max_repeats


def similarity_results() -> pd.DataFrame:
    if not SIMILARITY_CSV.exists():
        return pd.DataFrame()
    return _similarity_results(str(SIMILARITY_CSV), _mtime(SIMILARITY_CSV))


def similarity_run_label(df: pd.DataFrame, run_id: str) -> str:
    row = df[df["run_id"] == run_id].iloc[0]
    stride = int(row["stride"]) if "stride" in row and row["stride"] == row["stride"] else "?"
    return (f"{run_id} · stride={stride} · {row['machine']} {int(row['cpu_logical'])} CPU {row['total_ram_gb']} GB · "
            f"FAISS {row.get('faiss', '?')}")


@st.cache_data(show_spinner=False)
def _weather(path: str, mtime_ns: int) -> pd.DataFrame:
    del mtime_ns
    w = pd.read_csv(path, encoding="utf-8-sig")
    # Giữ giờ địa phương Asia/Ho_Chi_Minh như trong file, bỏ offset để biểu đồ không đổi múi giờ theo trình duyệt.
    w["time"] = pd.to_datetime(w["timestamp"], utc=False).map(lambda t: t.replace(tzinfo=None))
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
