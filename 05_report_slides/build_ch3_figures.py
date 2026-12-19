"""Sinh các biểu đồ và sơ đồ báo cáo/slide từ các tệp CSV đã nghiệm thu:
- fig_1_1_pipeline_architecture.png: Sơ đồ kiến trúc Pipeline 3 tầng (Nhánh Mỹ 3A & TP.HCM 3B).
- fig_2_1_hang_xanh_gaussian_graph.png: Đồ thị có hướng Hàng Xanh (20 nút, 37 cung) & Ma trận Gaussian W.
- fig_3_5_spark_tuning_scaling.png: Đối chiếu Spark Tuning (spark_default vs k1_baseline vs tuned) từ 1M -> 16,94M dòng (MiB).
- fig_3_6_knn_lsh_faiss_tradeoff.png: Đánh đổi Recall@10 vs Query Latency (ms) & Tỷ lệ ứng viên/Index RAM (MiB).
- fig_3_8_graph24d_comparison.png: Đối chứng các phương pháp tìm kiếm trên PEMS-BAY +graph 24D (1,24M vector).
"""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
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


def build_fig_1_1():
    """Sơ đồ kiến trúc 3 tầng phong cách học thuật tối giản, đồng bộ 4 trang Dashboard & 19/20 PASS."""
    fig, ax = plt.subplots(figsize=(13.4, 5.2), dpi=220)
    ax.set_xlim(0, 13.4)
    ax.set_ylim(0, 5.2)
    ax.axis("off")
    fig.patch.set_facecolor("white")

    navy = "#1B365D"
    teal = "#0F766E"
    slate = "#334155"
    muted = "#64748B"

    ax.text(
        6.7, 4.92,
        "KIẾN TRÚC PIPELINE XỬ LÝ DỮ LIỆU LỚN GIAO THÔNG ĐỒ THỊ KHÔNG–THỜI GIAN",
        ha="center", va="center", fontsize=12.5, fontweight="bold", color=navy,
    )

    def draw_box(x, y, w, h, title, lines, edge_color, header_bg):
        rect = FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.04,rounding_size=0.10",
            facecolor="white", edgecolor=edge_color, linewidth=1.6, zorder=2,
        )
        ax.add_patch(rect)
        hdr_h = 0.42
        hdr = FancyBboxPatch(
            (x, y + h - hdr_h), w, hdr_h,
            boxstyle="round,pad=0.04,rounding_size=0.08",
            facecolor=header_bg, edgecolor=edge_color, linewidth=1.2, zorder=3,
        )
        ax.add_patch(hdr)
        ax.text(
            x + w / 2, y + h - hdr_h / 2, title,
            ha="center", va="center", fontsize=9.8, fontweight="bold", color="white", zorder=4,
        )
        body = "\n".join(lines)
        ax.text(
            x + 0.14, y + h - hdr_h - 0.14, body,
            ha="left", va="top", fontsize=8.3, color="#1E293B", linespacing=1.42, zorder=4,
        )

    # Tầng 1: Nguồn dữ liệu
    draw_box(
        0.20, 2.72, 3.85, 1.82,
        "1A. DỮ LIỆU LỚN (MỸ)",
        [
            "• METR-LA: 7.094.304 dòng (207 nút)",
            "• PEMS-BAY: 16.937.700 dòng (325 nút)",
            "• Chuỗi vận tốc 5 phút (CSV / Zenodo)",
        ],
        navy, navy,
    )
    draw_box(
        0.20, 0.56, 3.85, 1.76,
        "1B. CASE STUDY TP.HCM",
        [
            "• Đồ thị Hàng Xanh: 20 nút, 37 cung",
            "• Ma trận Gaussian W (σ = 626,83 m)",
            "• Open-Meteo: 2.160 giờ (90 ngày, UTC+7)",
        ],
        teal, teal,
    )

    # Tầng 2: Xử lý phân tán
    draw_box(
        4.70, 2.02, 4.00, 2.52,
        "2. APACHE SPARK & PARQUET",
        [
            "• Lược đồ 6 cột (TIMESTAMP_NTZ)",
            "• Phân vùng year_month + nén Snappy",
            "  (giảm 3,22× – 7,11× dung lượng đĩa)",
            "• Làm sạch GIGO: lọc 0.0, nội suy ≤ 3 bước",
            "• Tinh chỉnh: 48 partitions + AQE + Kryo",
            "• Xuất vector 12D & 24D qua PyArrow",
        ],
        slate, slate,
    )

    # Tầng 3: Ứng dụng & Đánh giá
    draw_box(
        9.35, 2.72, 3.85, 1.82,
        "3A. ĐÁNH GIÁ & TÌM KIẾM",
        [
            "• Pandas vs. PySpark (1M – 16,94M dòng)",
            "• Exact KNN (Flat fp32 + refine fp64)",
            "• Spark BRP-LSH vs. FAISS (HNSW, IVF)",
        ],
        navy, navy,
    )
    draw_box(
        9.35, 0.56, 3.85, 1.76,
        "3B. TRỰC QUAN HÓA & GIS",
        [
            "• Kiểm định GIS Folium (19/20 PASS)",
            "• Web Dashboard Streamlit (4 trang)",
            "• Bối cảnh thời tiết (không ghép OLS Mỹ)",
        ],
        teal, teal,
    )

    def arrow(p1, p2, color, ls="-"):
        arr = FancyArrowPatch(
            p1, p2,
            arrowstyle="-|>,head_length=6.5,head_width=3.8",
            color=color, linewidth=1.6, linestyle=ls, zorder=5,
        )
        ax.add_patch(arr)

    arrow((4.10, 3.55), (4.65, 3.45), navy)
    arrow((8.75, 3.55), (9.30, 3.55), navy)
    arrow((4.10, 1.40), (9.30, 1.40), teal)
    # Luồng tổng hợp kết quả benchmark từ Spark sang Dashboard (nét đứt vuông góc)
    ax.plot([6.70, 6.70], [1.98, 1.66], color=muted, linewidth=1.4, linestyle="--", zorder=1)
    arrow((6.70, 1.66), (9.30, 1.66), muted, ls="--")
    ax.text(8.00, 1.75, "Kết quả CSV → Dashboard", ha="center", va="bottom", fontsize=7.8, color=muted, style="italic")

    ax.text(
        6.7, 0.16,
        "Hai nhánh dữ liệu Mỹ (đo hiệu năng Big Data & LSH/ANN) và TP.HCM (GIS & bối cảnh thời tiết) được tách độc lập, không ghép chéo OLS.",
        ha="center", va="center", fontsize=8.4, color=muted, style="italic",
    )

    out = OUT_DIR / "fig_1_1_pipeline_architecture.png"
    fig.savefig(out, bbox_inches="tight", dpi=220, facecolor="white")
    plt.close(fig)
    print("Saved:", out)


def build_fig_2_1():
    """Đồ thị có hướng Hàng Xanh (20 nút, 37 cung) & Ma trận Gaussian W không chồng nhãn."""
    ing_dir = BASE_DIR / "01_data_ingestion"
    nodes = pd.read_csv(ing_dir / "hang_xanh_nodes.csv")
    edges = pd.read_csv(ing_dir / "hang_xanh_edges.csv")
    w_df = pd.read_csv(ing_dir / "hang_xanh_adjacency_gaussian.csv", index_col=0)

    pos = {row["node_code"]: (row["lon"], row["lat"]) for _, row in nodes.iterrows()}
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 5.4), dpi=220, gridspec_kw={"width_ratios": [1.08, 1.0]})
    fig.patch.set_facecolor("white")

    # Vẽ cung có hướng
    for _, e in edges.iterrows():
        u, v = e["u_code"], e["v_code"]
        x1, y1 = pos[u]
        x2, y2 = pos[v]
        is_bidir = bool(e["bidirectional_pair"])
        color = "#2563EB" if is_bidir else "#DC2626"
        ls = "-" if is_bidir else "--"
        rad = 0.14 if is_bidir else 0.05
        arr = FancyArrowPatch(
            (x1, y1), (x2, y2),
            connectionstyle=f"arc3,rad={rad}",
            arrowstyle="-|>,head_length=5,head_width=2.8",
            color=color, linestyle=ls, linewidth=1.25, alpha=0.88,
            shrinkA=7, shrinkB=7, zorder=2,
        )
        ax1.add_patch(arr)

    # Vẽ nút
    for _, row in nodes.iterrows():
        code = row["node_code"]
        x, y = row["lon"], row["lat"]
        if code == "HX_01":
            c, s = "#F59E0B", 90
        elif code == "HX_14":
            c, s = "#059669", 72
        elif code == "HX_20":
            c, s = "#DC2626", 72
        else:
            c, s = "#1E293B", 46
        ax1.scatter([x], [y], color=c, s=s, zorder=4, edgecolors="white", linewidths=0.8)

    # Offset nhãn thủ công cho cả 20 nút để không bao giờ đè lên mũi tên hay nhau
    label_offsets = {
        "HX_01": (6, 9),
        "HX_02": (4, 8),
        "HX_03": (-36, -12),
        "HX_04": (7, 5),
        "HX_05": (7, -4),
        "HX_06": (-12, 9),
        "HX_07": (-8, -15),
        "HX_08": (8, 8),
        "HX_09": (7, 6),
        "HX_10": (7, -2),
        "HX_11": (7, -2),
        "HX_12": (7, -5),
        "HX_13": (-4, -14),
        "HX_14": (7, 3),
        "HX_15": (7, -2),
        "HX_16": (5, 7),
        "HX_17": (7, -6),
        "HX_18": (7, -3),
        "HX_19": (-4, -14),
        "HX_20": (8, -5),
    }
    for code, (x, y) in pos.items():
        dx, dy = label_offsets.get(code, (6, 4))
        ax1.annotate(
            code, (x, y),
            xytext=(dx, dy), textcoords="offset points",
            fontsize=7.8, fontweight="bold", color="#0F172A",
            bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.78),
            zorder=5,
        )

    # Legend chuẩn thuật ngữ "cung"
    from matplotlib.lines import Line2D
    handles = [
        Line2D([0], [0], color="#2563EB", lw=1.6, label="Cung 2 chiều (28 cung / 14 cặp)"),
        Line2D([0], [0], color="#DC2626", lw=1.6, ls="--", label="Cung 1 chiều (9 cung)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#F59E0B", ms=8, label="HX_01 (Tâm Hàng Xanh)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#059669", ms=7, label="HX_14 (Nút nguồn Đinh Bộ Lĩnh)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#DC2626", ms=7, label="HX_20 (Nút biên 1.117,4 m)"),
    ]
    ax1.legend(handles=handles, loc="lower right", fontsize=7.8, frameon=True, framealpha=0.92)
    ax1.set_title("(a) Đồ thị có hướng Hàng Xanh (20 nút, 37 cung)", fontweight="bold", fontsize=10.5, pad=8)
    ax1.set_xlabel("Kinh độ (Longitude)")
    ax1.set_ylabel("Vĩ độ (Latitude)")
    ax1.set_xlim(106.7032, 106.7212)
    ax1.set_ylim(10.7912, 10.8110)
    ax1.ticklabel_format(useOffset=False, style="plain")
    ax1.set_xticks([106.704, 106.708, 106.712, 106.716, 106.720])
    ax1.grid(True)

    # Panel (b): Ma trận Gaussian W
    mat = w_df.to_numpy(dtype=float)
    nz = int((mat > 0).sum())
    pct = nz / mat.size * 100.0
    im = ax2.imshow(mat, cmap="YlGnBu", vmin=0.0, vmax=1.0, aspect="equal")
    codes = list(w_df.index)
    ax2.set_xticks(range(len(codes)))
    ax2.set_yticks(range(len(codes)))
    ax2.set_xticklabels(codes, rotation=55, ha="right", fontsize=7.5)
    ax2.set_yticklabels(codes, fontsize=7.5)
    ax2.set_title(
        f"(b) Ma trận trọng số Gaussian W (σ = 626,83 m, ε = 0,1)\n{nz}/{mat.size} ô khác 0 ({pct:.1f}%)".replace(".", ","),
        fontweight="bold", fontsize=10.5, pad=8,
    )
    cbar = fig.colorbar(im, ax=ax2, fraction=0.046, pad=0.04)
    cbar.set_label("Trọng số W_ij", fontsize=9)

    fig.tight_layout(w_pad=2.2)
    out = OUT_DIR / "fig_2_1_hang_xanh_gaussian_graph.png"
    fig.savefig(out, bbox_inches="tight", dpi=220, facecolor="white")
    plt.close(fig)
    print("Saved:", out)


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
        ("k1_baseline", "Cơ sở 8 partitions", "#EA580C", "-.", "^"),
        ("tuned", "Tinh chỉnh (48 part. + AQE + Kryo)", "#2563EB", "-", "o"),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.6), dpi=220)

    for key, label, color, ls, marker in profiles:
        sub = exp[exp["profile"] == key].sort_values("rows_m")
        ax1.plot(sub["rows_m"], sub["wall_s"], linestyle=ls, marker=marker, color=color, linewidth=2.1, markersize=6, label=label)
        ax2.plot(sub["rows_m"], sub["peak_rss_mb"], linestyle=ls, marker=marker, color=color, linewidth=2.1, markersize=6, label=label)

    # Annotate 16.94M points (đơn vị chuẩn MiB vì benchmark_profiler chia 1024^2)
    sub_k1 = exp[(exp["profile"] == "k1_baseline") & (exp["rows"] == 16937700)].iloc[0]
    sub_tu = exp[(exp["profile"] == "tuned") & (exp["rows"] == 16937700)].iloc[0]
    ax1.annotate(
        "47,75 s",
        xy=(sub_k1["rows_m"], sub_k1["wall_s"]),
        xytext=(13.6, 46.5),
        fontsize=9,
        color="#EA580C",
        fontweight="bold",
    )
    ax1.annotate(
        "36,00 s (-25% / 1,33×)",
        xy=(sub_tu["rows_m"], sub_tu["wall_s"]),
        xytext=(11.3, 18.0),
        fontsize=9,
        color="#1D4ED8",
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85),
        arrowprops=dict(arrowstyle="->", color="#2563EB", lw=1.0),
    )

    ax2.annotate(
        "5.273 MiB",
        xy=(sub_k1["rows_m"], sub_k1["peak_rss_mb"]),
        xytext=(13.0, 5360),
        fontsize=9,
        color="#EA580C",
        fontweight="bold",
    )
    ax2.annotate(
        "3.504 MiB (-34% RAM)",
        xy=(sub_tu["rows_m"], sub_tu["peak_rss_mb"]),
        xytext=(10.2, 2450),
        fontsize=9,
        color="#2563EB",
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.85),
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

    ax2.set_title("(b) Đỉnh bộ nhớ RAM toàn cây tiến trình (MiB)", fontweight="bold", pad=10)
    ax2.set_ylabel("Peak RSS median (MiB)")
    ax2.set_ylim(1000, 5950)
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
    ax1.scatter([exact["lat_mean_ms"]], [exact["recall_at_k"]], marker="*", s=170, color="#DC2626", zorder=5, label="Exact KNN (Flat fp32 + refine fp64)")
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

    ax1.annotate("5,19 ms\n(35× chậm hơn)", (exact["lat_mean_ms"], exact["recall_at_k"]),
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

    # Panel (b): Candidate fraction (%) & Index Memory (MiB) on PEMS-BAY 1.41M (representative)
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


def build_fig_3_8_graph24d(run_id: str = "20261219T052335Z"):
    """Biểu đồ rõ nét (thay ảnh chụp thu nhỏ khó đọc) cho PEMS-BAY +graph 24D (1,24M vector)."""
    df = pd.read_csv(BASE_DIR / "03_benchmarks_similarity" / "knn_lsh_faiss_results.csv")
    sub = df[
        (df["run_id"] == run_id)
        & (df["dataset"] == "pems_bay_cleaned.parquet+graph")
        & (df["n_base"] == 1241754)
        & (df["status"] == "ok")
    ].copy()
    if sub.empty:
        raise ValueError(f"Không tìm thấy dữ liệu PEMS-BAY +graph 24D 1,24M cho run_id={run_id}")

    fig, ax = plt.subplots(figsize=(5.4, 4.7), dpi=220)
    fig.patch.set_facecolor("white")

    hnsw = sub[sub["method"] == "faiss_hnsw"].copy()
    hnsw["ef"] = hnsw["params"].str.extract(r"efSearch=(\d+)").astype(int)
    hnsw = hnsw.sort_values("ef")

    ivf = sub[sub["method"] == "faiss_ivf_flat"].copy()
    ivf["np"] = ivf["params"].str.extract(r"nprobe=(\d+)").astype(int)
    ivf = ivf.sort_values("np")

    pq = sub[sub["method"] == "faiss_ivf_pq"].copy()
    pq["np"] = pq["params"].str.extract(r"nprobe=(\d+)").astype(int)
    pq = pq.sort_values("np")

    exact = sub[sub["method"] == "exact_knn"].iloc[0]
    lsh = sub[sub["method"] == "spark_lsh"].iloc[0]

    ax.plot(hnsw["lat_mean_ms"], hnsw["recall_at_k"], "-o", color="#0F766E", lw=2.1, ms=6, label="FAISS HNSW (436 MiB)")
    ax.plot(ivf["lat_mean_ms"], ivf["recall_at_k"], "-D", color="#2563EB", lw=2.1, ms=5.5, label="FAISS IVF-Flat (123 MiB)")
    ax.plot(pq["lat_mean_ms"], pq["recall_at_k"], "--v", color="#DB2777", lw=1.8, ms=6, label="FAISS IVF-PQ (14,4 MiB)")
    ax.scatter([exact["lat_mean_ms"]], [exact["recall_at_k"]], marker="*", s=160, color="#DC2626", zorder=5, label="Exact KNN (114 MiB)")
    ax.scatter([lsh["lat_mean_ms"]], [lsh["recall_at_k"]], marker="s", s=65, color="#D97706", zorder=5, label="Spark LSH ann (1.014 MiB)")

    # Chú thích các điểm đại diện (tách biệt rõ ràng, không đè chữ)
    r_h64 = hnsw[hnsw["ef"] == 64].iloc[0]
    ax.annotate("HNSW ef=64\n0,130 ms · 0,995", (r_h64["lat_mean_ms"], r_h64["recall_at_k"]),
                xytext=(-26, -64), textcoords="offset points", fontsize=8.0, fontweight="bold", color="#0F766E",
                bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.88),
                arrowprops=dict(arrowstyle="->", color="#0F766E", lw=0.9))

    r_i16 = ivf[ivf["np"] == 16].iloc[0]
    ax.annotate("IVF-Flat np=16\n0,273 ms · 0,997", (r_i16["lat_mean_ms"], r_i16["recall_at_k"]),
                xytext=(24, -40), textcoords="offset points", fontsize=8.0, fontweight="bold", color="#1D4ED8",
                bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.88),
                arrowprops=dict(arrowstyle="->", color="#2563EB", lw=0.9))

    r_p16 = pq[pq["np"] == 16].iloc[0]
    ax.annotate("IVF-PQ (trần 0,375)", (r_p16["lat_mean_ms"], r_p16["recall_at_k"]),
                xytext=(10, 12), textcoords="offset points", fontsize=8.0, fontweight="bold", color="#BE185D")

    ax.annotate("8,89 ms", (exact["lat_mean_ms"], exact["recall_at_k"]),
                xytext=(0, -18), textcoords="offset points", ha="center", fontsize=8.0, fontweight="bold", color="#B91C1C")
    ax.annotate("543,5 ms", (lsh["lat_mean_ms"], lsh["recall_at_k"]),
                xytext=(-24, -18), textcoords="offset points", ha="center", fontsize=8.0, fontweight="bold", color="#B45309")

    ax.set_xscale("log")
    ax.set_xlim(0.03, 1200)
    ax.set_ylim(0.30, 1.05)
    ax.set_xlabel("Độ trễ truy vấn trung bình (ms, thang log₁₀)", fontsize=9.5)
    ax.set_ylabel("Recall@10 (khoảng cách thật float64)", fontsize=9.5)
    ax.set_title("PEMS-BAY +graph 24D (1,24M vector, temporal)", fontweight="bold", fontsize=10.5, pad=8)
    ax.grid(True, which="both", axis="both")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="center right", fontsize=8.0, frameon=True, framealpha=0.94)

    fig.tight_layout()
    out = OUT_DIR / "fig_3_8_graph24d_comparison.png"
    fig.savefig(out, bbox_inches="tight", dpi=220, facecolor="white")
    plt.close(fig)
    print("Saved:", out)


if __name__ == "__main__":
    build_fig_1_1()
    build_fig_2_1()
    build_fig_3_5()
    build_fig_3_6()
    build_fig_3_8_graph24d()
