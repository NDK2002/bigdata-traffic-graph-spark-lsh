"""Sinh 2 biểu đồ thực nghiệm Chương 3 từ các tệp CSV đã nghiệm thu trên nhánh main:
- fig_3_5_spark_tuning_scaling.png: Đối chiếu Spark Tuning (spark_default vs k1_baseline vs tuned) từ 1M -> 16.94M dòng.
- fig_3_6_knn_lsh_faiss_tradeoff.png: Đánh đổi Recall@10 vs Query Latency (ms) & Tỷ lệ ứng viên/Index RAM của KNN vs LSH vs HNSW.
"""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
OUT_DIR = Path(__file__).resolve().parent / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.9,
    "grid.color": "#CBD5E1",
    "grid.linestyle": ":",
    "grid.alpha": 0.75,
})


def build_fig_3_5(run_id: str = "4f0bc93b"):
    df = pd.read_csv(BASE_DIR / "02_pyspark_gigo" / "spark_tuning_results.csv")
    df = df[(df["run_id"] == run_id) & (df["status"] == "ok")]
    if df.empty:
        raise ValueError(f"Không tìm thấy dữ liệu hợp lệ cho run_id={run_id} trong spark_tuning_results.csv")
    med = df.groupby(["rows", "profile", "task"], as_index=False)[["wall_s", "peak_rss_mb"]].median()
    exp = med[med["task"] == "export_windows"].copy()
    exp["rows_m"] = exp["rows"] / 1e6

    profiles = [
        ("spark_default", "Mặc định Spark (200 part.)", "#64748B", "--", "s"),
        ("k1_baseline", "K1 Baseline (8 part.)", "#EA580C", "-.", "^"),
        ("tuned", "Tuned [K4] (48 part. + AQE + Kryo)", "#2563EB", "-", "o"),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.6), dpi=220)

    for key, label, color, ls, marker in profiles:
        sub = exp[exp["profile"] == key].sort_values("rows_m")
        ax1.plot(sub["rows_m"], sub["wall_s"], linestyle=ls, marker=marker, color=color, linewidth=2.1, markersize=6, label=label)
        ax2.plot(sub["rows_m"], sub["peak_rss_mb"], linestyle=ls, marker=marker, color=color, linewidth=2.1, markersize=6, label=label)

    # Annotate 16.94M points
    sub_k1 = exp[(exp["profile"] == "k1_baseline") & (exp["rows"] == 16937700)].iloc[0]
    sub_tu = exp[(exp["profile"] == "tuned") & (exp["rows"] == 16937700)].iloc[0]
    ax1.annotate(
        f"47,75 s",
        xy=(sub_k1["rows_m"], sub_k1["wall_s"]),
        xytext=(13.6, 46.5),
        fontsize=9,
        color="#EA580C",
        fontweight="bold",
    )
    ax1.annotate(
        f"36,00 s (-25% / 1,33×)",
        xy=(sub_tu["rows_m"], sub_tu["wall_s"]),
        xytext=(11.5, 18.0),
        fontsize=9,
        color="#1D4ED8",
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85),
        arrowprops=dict(arrowstyle="->", color="#2563EB", lw=1.0),
    )

    ax2.annotate(
        f"5.273 MB",
        xy=(sub_k1["rows_m"], sub_k1["peak_rss_mb"]),
        xytext=(13.2, 5350),
        fontsize=9,
        color="#EA580C",
        fontweight="bold",
    )
    ax2.annotate(
        f"3.504 MB (-34% RAM)",
        xy=(sub_tu["rows_m"], sub_tu["peak_rss_mb"]),
        xytext=(10.5, 2500),
        fontsize=9,
        color="#2563EB",
        fontweight="bold",
        arrowprops=dict(arrowstyle="->", color="#2563EB", lw=1.0),
    )

    for ax in (ax1, ax2):
        ax.set_xlabel("Số dòng lát cắt PEMS-BAY (triệu dòng)")
        ax.set_xticks([1, 5, 10, 16.94])
        ax.set_xticklabels(["1M", "5M", "10M", "16,94M"])
        ax.grid(True, axis="y")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    ax1.set_title("(a) Thời gian thực thi tác vụ export_windows (giây)", fontweight="bold", pad=10)
    ax1.set_ylabel("Thời gian median (s)")
    ax1.set_ylim(0, 54)
    ax1.legend(loc="upper left", frameon=True, fontsize=8.5)

    ax2.set_title("(b) Đỉnh bộ nhớ RAM toàn cây tiến trình (MB)", fontweight="bold", pad=10)
    ax2.set_ylabel("Peak RSS median (MB)")
    ax2.set_ylim(1000, 5900)
    ax2.legend(loc="upper left", frameon=True, fontsize=8.5)

    fig.tight_layout(w_pad=2.5)
    out = OUT_DIR / "fig_3_5_spark_tuning_scaling.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out)


def build_fig_3_6(run_id: str = "20261125T174133Z"):
    df = pd.read_csv(BASE_DIR / "03_benchmarks_similarity" / "knn_lsh_faiss_results.csv")
    pb = df[
        (df["run_id"] == run_id)
        & (df["dataset"] == "pems_bay_sample.parquet")
        & (df["n_base"] == 1410754)
        & (df["status"] == "ok")
    ].copy()
    if pb.empty:
        raise ValueError(f"Không tìm thấy dữ liệu PEMS-BAY 1,41M hợp lệ cho run_id={run_id}")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 4.8), dpi=220)

    # Panel (a): Recall@10 vs Mean Latency (log x) on PEMS-BAY 1.41M
    hnsw_m16 = pb[(pb["method"] == "faiss_hnsw") & (pb["params"].str.contains("M=16"))].copy()
    hnsw_m32 = pb[(pb["method"] == "faiss_hnsw") & (pb["params"].str.contains("M=32"))].copy()
    for sub in (hnsw_m16, hnsw_m32):
        sub["ef"] = sub["params"].str.extract(r"efSearch=(\d+)").astype(int)
    hnsw_m16 = hnsw_m16.sort_values("ef")
    hnsw_m32 = hnsw_m32.sort_values("ef")

    exact = pb[pb["method"] == "exact_knn"].iloc[0]
    lsh = pb[pb["method"] == "spark_lsh"].copy()

    ax1.plot(hnsw_m32["lat_mean_ms"], hnsw_m32["recall_at_k"], "-o", color="#2563EB", lw=2.2, ms=6.5, label="FAISS HNSW (M=32, efSearch=16..128)")
    ax1.plot(hnsw_m16["lat_mean_ms"], hnsw_m16["recall_at_k"], "--^", color="#0D9488", lw=1.9, ms=6.0, label="FAISS HNSW (M=16, efSearch=16..128)")
    ax1.scatter([exact["lat_mean_ms"]], [exact["recall_at_k"]], marker="*", s=170, color="#DC2626", zorder=5, label="Exact KNN (vét cạn float64)")
    ax1.scatter(lsh["lat_mean_ms"], lsh["recall_at_k"], marker="s", s=65, color="#D97706", zorder=5, label="Spark BRP-LSH (r=2,4,8; ann)")

    for _, row in hnsw_m32.iterrows():
        ef = int(row["ef"])
        if ef == 16:
            dx, dy = (-38, 3)
        elif ef == 32:
            dx, dy = (6, -11)
        elif ef == 64:
            dx, dy = (7, -8)
        else:  # 128
            dx, dy = (-16, 7)
        ax1.annotate(f"ef={ef}", (row["lat_mean_ms"], row["recall_at_k"]),
                     textcoords="offset points", xytext=(dx, dy), fontsize=8, color="#1E40AF", fontweight="bold")

    ax1.annotate(f"5,19 ms\n(35× chậm hơn)", (exact["lat_mean_ms"], exact["recall_at_k"]),
                 textcoords="offset points", xytext=(-18, -28), fontsize=8.5, color="#B91C1C", ha="center", fontweight="bold")
    ax1.annotate("485–493 ms\n(ứng viên 82–97%)", (488, 0.996),
                 textcoords="offset points", xytext=(-58, -30), fontsize=8.5, color="#B45309", ha="center", fontweight="bold")

    ax1.set_xscale("log")
    ax1.set_xlim(0.035, 1100)
    ax1.set_ylim(0.80, 1.015)
    ax1.set_xlabel("Độ trễ truy vấn trung bình (ms, thang log₁₀)")
    ax1.set_ylabel("Recall@10 (chuẩn khoảng cách float64)")
    ax1.set_title("(a) Đánh đổi Recall@10 – Độ trễ trên PEMS-BAY (1,41M vector)", fontweight="bold", pad=10)
    ax1.grid(True, which="both", axis="both")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="lower right", fontsize=8, frameon=True)

    # Panel (b): Candidate fraction (%) & Index Memory (MB) on PEMS-BAY 1.41M (representative)
    methods_labels = ["Exact KNN\n(vét cạn)", "Spark BRP-LSH\n(r=4, L=8)", "FAISS HNSW\n(M=32, ef=64)"]
    cand_pcts = [
        float(exact["candidate_frac"]) * 100.0,
        float(pb[(pb["method"] == "spark_lsh") & (pb["params"].str.contains("bucketLength=4"))].iloc[0]["candidate_frac"]) * 100.0,
        float(hnsw_m32[hnsw_m32["ef"] == 64].iloc[0]["candidate_frac"]) * 100.0,
    ]
    index_mbs = [
        float(exact["index_mb"]),
        float(pb[(pb["method"] == "spark_lsh") & (pb["params"].str.contains("bucketLength=4"))].iloc[0]["index_mb"]),
        float(hnsw_m32[hnsw_m32["ef"] == 64].iloc[0]["index_mb"]),
    ]

    x = np.arange(len(methods_labels))
    w = 0.36
    bars1 = ax2.bar(x - w / 2, cand_pcts, width=w, color="#3B82F6", label="Tỷ lệ ứng viên cần tính (%)")
    ax2_r = ax2.twinx()
    bars2 = ax2_r.bar(x + w / 2, index_mbs, width=w, color="#10B981", alpha=0.88, label="Dung lượng chỉ mục (MiB)")

    for b, val in zip(bars1, cand_pcts):
        txt = f"{val:.2f}%" if val < 1 else f"{val:.1f}%"
        ax2.text(b.get_x() + b.get_width() / 2, val + 2.2, txt, ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#1D4ED8")
    for b, val in zip(bars2, index_mbs):
        ax2_r.text(b.get_x() + b.get_width() / 2, val + 25, f"{val:,.0f}\nMiB".replace(",", "."), ha="center", va="bottom", fontsize=8.2, fontweight="bold", color="#047857")

    ax2.set_xticks(x)
    ax2.set_xticklabels(methods_labels)
    ax2.set_ylim(0, 128)
    ax2_r.set_ylim(0, 1320)
    ax2.set_ylabel("Tỷ lệ ứng viên mỗi truy vấn (%)", color="#1D4ED8")
    ax2_r.set_ylabel("Dung lượng chỉ mục (MiB)", color="#047857")
    ax2.set_title("(b) Tỷ lệ ứng viên & Bộ nhớ chỉ mục (PEMS-BAY 1,41M)", fontweight="bold", pad=10)
    ax2.grid(True, axis="y")
    ax2.spines["top"].set_visible(False)
    ax2_r.spines["top"].set_visible(False)

    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2_r.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper right", fontsize=8, frameon=True)

    fig.tight_layout(w_pad=2.5)
    out = OUT_DIR / "fig_3_6_knn_lsh_faiss_tradeoff.png"
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out)


if __name__ == "__main__":
    build_fig_3_5()
    build_fig_3_6()
