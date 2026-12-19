"""Đường cong Recall@10 – độ trễ truy vấn từ mẻ đo chính thức stride 1 (Nhóm 11).

Đọc knn_lsh_faiss_results.csv (do benchmark_knn_lsh_faiss.py ghi nối, mỗi lần chạy một run_id), lấy các dòng
k = 10, stride = --stride và status = ok, gộp các lần lặp theo (dataset, n_base, method, params) bằng trung vị.

Mỗi bộ dữ liệu một ô, ở mốc n_base lớn nhất (hoặc --n-base): mỗi efConstruction của FAISS HNSW là một đường qua
các giá trị efSearch; Exact KNN là một điểm. Thanh ngang là khoảng min–max độ trễ giữa các lần lặp.
In bảng trung vị dạng Markdown để chép vào nhật ký đo.

Chạy:
    python 03_benchmarks_similarity/plot_recall_latency.py
    python 03_benchmarks_similarity/plot_recall_latency.py --latency lat_p50_ms --min-repeats 3
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
DEFAULT_INPUT = HERE / "knn_lsh_faiss_results.csv"
DEFAULT_OUTPUT = HERE / "figures" / "knn_lsh_faiss_recall_latency.png"
DEFAULT_RAW_DATASETS = ["metr_la_sample.parquet", "pems_bay_sample.parquet"]
CANONICAL_ORDER = [
    "metr_la_sample.parquet",
    "pems_bay_sample.parquet",
    "metr_la_cleaned.parquet",
    "pems_bay_cleaned.parquet",
]
LABELS = {"metr_la_sample.parquet": "METR-LA", "pems_bay_sample.parquet": "PEMS-BAY",
          "metr_la_cleaned.parquet": "METR-LA (sau GIGO)", "pems_bay_cleaned.parquet": "PEMS-BAY (sau GIGO)"}
COLORS = ["#2563EB", "#0D9488", "#9333EA", "#D97706"]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--input", default=str(DEFAULT_INPUT))
    p.add_argument("--output", default=str(DEFAULT_OUTPUT))
    p.add_argument("--stride", type=int, default=1)
    p.add_argument("--n-base", type=int, default=None, help="Mốc n_base cần vẽ (mặc định: lớn nhất mỗi bộ dữ liệu)")
    p.add_argument("--latency", default="lat_mean_ms", choices=["lat_mean_ms", "lat_p50_ms", "lat_p95_ms"])
    p.add_argument("--min-repeats", type=int, default=1,
                   help="Cảnh báo khi một cấu hình có ít lần lặp hơn ngưỡng này")
    p.add_argument("--datasets", nargs="+", default=None,
                   help="Danh sách dataset cần vẽ (mặc định: chỉ 2 tập raw cho Hình 3.7; dùng 'all' để vẽ toàn bộ)")
    return p.parse_args(argv)


def select_datasets(available: list[str], requested: list[str] | None) -> list[str]:
    avail_set = set(available)
    if requested:
        if len(requested) == 1 and requested[0].lower() == "all":
            ordered = [d for d in CANONICAL_ORDER if d in avail_set]
            return ordered + sorted(d for d in available if d not in ordered)
        missing = [d for d in requested if d not in avail_set]
        if missing:
            sys.exit(f"Không tìm thấy dataset trong CSV: {', '.join(missing)}")
        return list(dict.fromkeys(requested))
    raw_present = [d for d in DEFAULT_RAW_DATASETS if d in avail_set]
    if raw_present:
        return raw_present
    ordered = [d for d in CANONICAL_ORDER if d in avail_set]
    return ordered + sorted(d for d in available if d not in ordered)


def load(path: str, stride: int, datasets: list[str] | None = None) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df[(df["k"] == 10) & (df["stride"] == stride) & (df["status"] == "ok")].copy()
    if df.empty:
        sys.exit(f"Không có dòng k=10, stride={stride}, status=ok trong {path}")
    chosen = select_datasets(list(dict.fromkeys(df["dataset"])), datasets)
    df = df[df["dataset"].isin(chosen)].copy()
    df["ef_construction"] = df["params"].str.extract(r"efConstruction=(\d+)", expand=False).astype("Int64")
    df["ef_search"] = df["params"].str.extract(r"efSearch=(\d+)", expand=False).astype("Int64")
    # Chỉ rút M cho faiss_hnsw (tránh bắt nhầm M=4 subquantizer của faiss_ivf_pq).
    is_hnsw = df["method"] == "faiss_hnsw"
    df["hnsw_m"] = pd.Series(pd.NA, index=df.index, dtype="Int64")
    df.loc[is_hnsw, "hnsw_m"] = (
        df.loc[is_hnsw, "params"].str.extract(r"\bM=(\d+)", expand=False).astype("Int64")
    )
    return df


def aggregate(df: pd.DataFrame, latency: str) -> pd.DataFrame:
    keys = ["dataset", "n_base", "method", "params", "hnsw_m", "ef_construction", "ef_search"]
    for extra_col in ("split_mode", "dim", "machine", "cpu_logical"):
        if extra_col in df.columns:
            keys.append(extra_col)
    g = df.groupby(keys, dropna=False)
    out = g.agg(repeats=("run_id", "nunique"), recall=("recall_at_k", "median"),
                lat=(latency, "median"), lat_min=(latency, "min"), lat_max=(latency, "max"),
                build_s=("build_s", "median"), index_mb=("index_mb", "median"),
                cand=("candidate_frac", "median")).reset_index()
    return out.sort_values(["dataset", "n_base", "method", "hnsw_m", "ef_construction", "ef_search"])


def markdown(agg: pd.DataFrame, latency: str) -> str:
    head = (f"| Bộ dữ liệu | n_base | Phương pháp | Tham số | Lần lặp | Recall@10 | {latency} | "
            "Dựng chỉ mục (s) | index_mb |")
    lines = [head, "| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | ---: |"]
    for r in agg.itertuples():
        lines.append(f"| {LABELS.get(r.dataset, r.dataset)} | {r.n_base:,} | {r.method} | {r.params} | {r.repeats} | "
                     f"{r.recall:.4f} | {r.lat:.4f} | {r.build_s:.2f} | {r.index_mb:,.1f} |")
    return "\n".join(lines)


def plot(agg: pd.DataFrame, args) -> None:
    datasets = select_datasets(list(dict.fromkeys(agg["dataset"])), getattr(args, "datasets", None))
    if len(datasets) == 4:
        nrows, ncols = 2, 2
    elif len(datasets) > 4:
        ncols = 3
        nrows = math.ceil(len(datasets) / ncols)
    else:
        nrows, ncols = 1, max(1, len(datasets))
    fig, axes = plt.subplots(nrows, ncols, figsize=(6.2 * ncols, 4.6 * nrows), dpi=200, squeeze=False)
    flat_axes = list(axes.ravel())
    for ax in flat_axes[len(datasets):]:
        ax.set_visible(False)
    for ax, ds in zip(flat_axes, datasets):
        sub = agg[agg["dataset"] == ds]
        n = args.n_base or int(sub["n_base"].max())
        sub = sub[sub["n_base"] == n]
        if sub.empty:
            ax.set_visible(False)
            continue
        hnsw = sub[sub["method"] == "faiss_hnsw"]
        # Tinh chỉnh offset theo từng đường efConstruction và từng mức efSearch để tránh chồng nhãn
        point_offsets = {
            (40, 16): (6, -6),
            (40, 32): (6, -9),
            (40, 64): (6, -9),
            (40, 128): (6, -9),
            (100, 16): (6, 4),
            (100, 32): (6, 2),
            (100, 64): (6, 3),
            (100, 128): (4, 6),
            (200, 16): (-18, 4),
            (200, 32): (-19, 3),
            (200, 64): (-19, 4),
            (200, 128): (-23, 5),
        }
        fallback_offsets = [(6, -9), (6, 4), (-19, 4), (-19, -10)]
        has_multi_split = "split_mode" in hnsw.columns and hnsw["split_mode"].nunique(dropna=False) > 1
        hnsw_group_cols = ["hnsw_m", "ef_construction", "split_mode"] if has_multi_split else ["hnsw_m", "ef_construction"]
        for i, (grp_key, line) in enumerate(hnsw.groupby(hnsw_group_cols, dropna=False)):
            if has_multi_split:
                m, efc, smode = grp_key
                lbl = f"HNSW M={m}, efConstruction={efc} ({smode})"
            else:
                m, efc = grp_key
                lbl = f"HNSW M={m}, efConstruction={efc}"
            line = line.sort_values("ef_search")
            err = [line["lat"] - line["lat_min"], line["lat_max"] - line["lat"]]
            ax.errorbar(line["lat"], line["recall"], xerr=err, fmt="-o", ms=5, lw=1.8, capsize=2,
                        color=COLORS[i % len(COLORS)], label=lbl)
            for r in line.itertuples():
                dx, dy = point_offsets.get((int(efc), int(r.ef_search)), fallback_offsets[i % len(fallback_offsets)])
                ax.annotate(f"{r.ef_search}", (r.lat, r.recall), textcoords="offset points",
                            xytext=(dx, dy),
                            fontsize=7.5, fontweight="bold", color=COLORS[i % len(COLORS)],
                            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.75))
        exact = sub[sub["method"] == "exact_knn"]
        if not exact.empty:
            for idx_e, e in enumerate(exact.itertuples()):
                lbl = "Exact KNN (vét cạn)" if idx_e == 0 else None
                ax.errorbar([e.lat], [e.recall], xerr=[[e.lat - e.lat_min], [e.lat_max - e.lat]],
                            fmt="*", ms=13, color="#DC2626", capsize=2, label=lbl)
        ax.set_xscale("log")
        ax.margins(x=0.10, y=0.09)
        ax.set_xlabel(f"Độ trễ truy vấn ({args.latency}, ms, thang log)")
        ax.set_ylabel("Recall@10")
        plotted = pd.concat([hnsw, exact], ignore_index=True)
        reps = int(plotted["repeats"].min()) if not plotted.empty else int(sub["repeats"].min())
        n_txt = f"{n:,}".replace(",", ".")
        ax.set_title(f"{LABELS.get(ds, ds)} — {n_txt} vector (stride {args.stride}, trung vị ≥ {reps} lần)",
                     fontsize=10, fontweight="bold")
        ax.grid(True, which="both", linestyle=":", alpha=0.7)
        ax.legend(loc="lower right", fontsize=8)
    fig.text(0.01, 0.005, "Số ghi cạnh mỗi điểm HNSW là efSearch", fontsize=7, color="#475569")
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, bbox_inches="tight")
    plt.close(fig)
    print(f"Đã lưu {args.output}")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    agg = aggregate(load(args.input, args.stride, args.datasets), args.latency)
    few = agg[agg["repeats"] < args.min_repeats]
    if not few.empty:
        print(f"CẢNH BÁO: {len(few)} cấu hình có ít hơn {args.min_repeats} lần lặp", file=sys.stderr)
    print(markdown(agg, args.latency))
    plot(agg, args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
