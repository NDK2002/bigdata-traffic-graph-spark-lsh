"""[K7] Đường cong Recall@10 – độ trễ truy vấn từ mẻ đo chính thức stride 1 (Nhóm 11).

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
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
DEFAULT_INPUT = HERE / "knn_lsh_faiss_results.csv"
DEFAULT_OUTPUT = HERE / "figures" / "knn_lsh_faiss_recall_latency.png"
LABELS = {"metr_la_sample.parquet": "METR-LA", "pems_bay_sample.parquet": "PEMS-BAY",
          "metr_la_cleaned.parquet": "METR-LA (sau GIGO)", "pems_bay_cleaned.parquet": "PEMS-BAY (sau GIGO)"}
COLORS = ["#2563EB", "#0D9488", "#9333EA", "#D97706"]


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--input", default=str(DEFAULT_INPUT))
    p.add_argument("--output", default=str(DEFAULT_OUTPUT))
    p.add_argument("--stride", type=int, default=1)
    p.add_argument("--n-base", type=int, default=None, help="Mốc n_base cần vẽ (mặc định: lớn nhất mỗi bộ dữ liệu)")
    p.add_argument("--latency", default="lat_mean_ms", choices=["lat_mean_ms", "lat_p50_ms", "lat_p95_ms"])
    p.add_argument("--min-repeats", type=int, default=1,
                   help="Cảnh báo khi một cấu hình có ít lần lặp hơn ngưỡng này")
    return p.parse_args()


def load(path: str, stride: int) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df[(df["k"] == 10) & (df["stride"] == stride) & (df["status"] == "ok")].copy()
    if df.empty:
        sys.exit(f"Không có dòng k=10, stride={stride}, status=ok trong {path}")
    df["ef_construction"] = df["params"].str.extract(r"efConstruction=(\d+)", expand=False).astype("Int64")
    df["ef_search"] = df["params"].str.extract(r"efSearch=(\d+)", expand=False).astype("Int64")
    df["hnsw_m"] = df["params"].str.extract(r"\bM=(\d+)", expand=False).astype("Int64")
    return df


def aggregate(df: pd.DataFrame, latency: str) -> pd.DataFrame:
    keys = ["dataset", "n_base", "method", "params", "hnsw_m", "ef_construction", "ef_search"]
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
    datasets = list(dict.fromkeys(agg["dataset"]))
    fig, axes = plt.subplots(1, len(datasets), figsize=(6.2 * len(datasets), 4.6), dpi=200, squeeze=False)
    for ax, ds in zip(axes[0], datasets):
        sub = agg[agg["dataset"] == ds]
        n = args.n_base or int(sub["n_base"].max())
        sub = sub[sub["n_base"] == n]
        if sub.empty:
            ax.set_visible(False)
            continue
        hnsw = sub[sub["method"] == "faiss_hnsw"]
        offsets = [(5, -9), (5, 4), (-17, 4), (-17, -10)]
        for i, ((m, efc), line) in enumerate(hnsw.groupby(["hnsw_m", "ef_construction"])):
            line = line.sort_values("ef_search")
            err = [line["lat"] - line["lat_min"], line["lat_max"] - line["lat"]]
            ax.errorbar(line["lat"], line["recall"], xerr=err, fmt="-o", ms=5, lw=1.8, capsize=2,
                        color=COLORS[i % len(COLORS)], label=f"HNSW M={m}, efConstruction={efc}")
            dx, dy = offsets[i % len(offsets)]
            for r in line.itertuples():
                ax.annotate(f"{r.ef_search}", (r.lat, r.recall), textcoords="offset points",
                            xytext=(dx, dy),
                            fontsize=7, color=COLORS[i % len(COLORS)])
        exact = sub[sub["method"] == "exact_knn"]
        if not exact.empty:
            e = exact.iloc[0]
            ax.errorbar([e["lat"]], [e["recall"]], xerr=[[e["lat"] - e["lat_min"]], [e["lat_max"] - e["lat"]]],
                        fmt="*", ms=13, color="#DC2626", capsize=2, label="Exact KNN (vét cạn)")
        ax.set_xscale("log")
        ax.margins(x=0.10, y=0.09)
        ax.set_xlabel(f"Độ trễ truy vấn ({args.latency}, ms, thang log)")
        ax.set_ylabel("Recall@10")
        reps = int(sub["repeats"].min())
        n_txt = f"{n:,}".replace(",", ".")
        ax.set_title(f"{LABELS.get(ds, ds)} — {n_txt} vector (stride {args.stride}, trung vị ≥ {reps} lần)",
                     fontsize=10, fontweight="bold")
        ax.grid(True, which="both", linestyle=":", alpha=0.7)
        ax.legend(loc="lower right", fontsize=8)
    fig.text(0.01, 0.01, "Số ghi cạnh mỗi điểm HNSW là efSearch", fontsize=7, color="#475569")
    fig.tight_layout()
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, bbox_inches="tight")
    plt.close(fig)
    print(f"Đã lưu {args.output}")


def main() -> int:
    args = parse_args()
    agg = aggregate(load(args.input, args.stride), args.latency)
    few = agg[agg["repeats"] < args.min_repeats]
    if not few.empty:
        print(f"CẢNH BÁO: {len(few)} cấu hình có ít hơn {args.min_repeats} lần lặp", file=sys.stderr)
    print(markdown(agg, args.latency))
    plot(agg, args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
