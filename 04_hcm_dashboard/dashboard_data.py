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


def _mtime(path: Path) -> int:
    return path.stat().st_mtime_ns if path.exists() else -1


def fmt_int(value) -> str:
    """Số nguyên có dấu chấm phân cách nghìn kiểu Việt Nam: 16937700 -> 16.937.700."""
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
