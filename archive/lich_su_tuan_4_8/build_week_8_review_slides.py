"""Sinh bộ Slide Báo cáo Tiến độ Buổi 8 (8 slides, chuẩn 5–10 slides theo yêu cầu TS. Hà Minh Tân).

Kế thừa Master Theme, logo, màu sắc và chân trang CITD/UIT từ:
    Khung Slide Báo cáo Phân tích dữ liệu lớn.pptx
Xuất ra:
    Slide Báo cáo Tiến độ Buổi 8 Nhóm 11.pptx
"""

from __future__ import annotations

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_PPTX = BASE_DIR / "Khung Slide Báo cáo Phân tích dữ liệu lớn.pptx"
OUT_PPTX = BASE_DIR / "Slide Báo cáo Tiến độ Buổi 8 Nhóm 11.pptx"

FIG_1_1 = BASE_DIR / "05_report_slides" / "figures" / "fig_1_1_pipeline_architecture.png"
FIG_2_1 = BASE_DIR / "05_report_slides" / "figures" / "fig_2_1_hang_xanh_gaussian_graph.png"
FIG_3_5 = BASE_DIR / "05_report_slides" / "figures" / "fig_3_5_spark_tuning_scaling.png"
FIG_K7 = BASE_DIR / "03_benchmarks_similarity" / "figures" / "knn_lsh_faiss_recall_latency.png"
BENCH_CSV = BASE_DIR / "03_benchmarks_similarity" / "benchmark_results.csv"
BENCH_RUN = "2befd6f5"
FIG_BENCH_SLIDE = BASE_DIR / "05_report_slides" / "figures" / "fig_slide8_benchmark_pandas_spark.png"

NAVY = RGBColor(15, 44, 89)
BLUE = RGBColor(37, 99, 235)
TEAL = RGBColor(13, 148, 136)
AMBER = RGBColor(180, 83, 9)
RED = RGBColor(185, 28, 28)
SLATE_900 = RGBColor(15, 23, 42)
SLATE_200 = RGBColor(226, 232, 240)
BG_LIGHT = RGBColor(248, 250, 252)
BG_BLUE = RGBColor(239, 246, 255)
BG_AMBER = RGBColor(255, 251, 235)
BG_GREEN = RGBColor(236, 253, 245)
WHITE = RGBColor(255, 255, 255)


def delete_slide(prs: Presentation, index: int) -> None:
    sldIdLst = prs.slides._sldIdLst
    sldIds = list(sldIdLst)
    rId = sldIds[index].rId
    prs.part.drop_rel(rId)
    sldIdLst.remove(sldIds[index])


def remove_shape(shape) -> None:
    sp = shape._element
    sp.getparent().remove(sp)


def setup_object_slide(prs: Presentation, title_text: str):
    slide = prs.slides.add_slide(prs.slide_layouts[2])  # Layout 'OBJECT'
    for sh in list(slide.shapes):
        if sh.is_placeholder:
            idx = sh.placeholder_format.idx
            if idx == 0:
                tf = sh.text_frame
                tf.clear()
                p = tf.paragraphs[0]
                r = p.add_run()
                r.text = title_text
                r.font.size = Pt(22)
                r.font.bold = True
                r.font.color.rgb = NAVY
            elif idx == 1:
                remove_shape(sh)
            elif idx == 11:
                tf = sh.text_frame
                tf.clear()
                p = tf.paragraphs[0]
                r = p.add_run()
                r.text = "Trường Đại học Công nghệ Thông tin, ĐHQG-HCM | Nhóm 11 – Đồ án Phân tích dữ liệu lớn"
                r.font.size = Pt(10)
    return slide


def add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    header: str,
    bullets: list[str],
    fill_rgb: RGBColor = BG_LIGHT,
    border_rgb: RGBColor = SLATE_200,
    header_rgb: RGBColor = NAVY,
    header_pt: float = 13.5,
    body_pt: float = 11.5,
):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.adjustments[0] = 0.04
    box.fill.solid()
    box.fill.fore_color.rgb = fill_rgb
    box.line.color.rgb = border_rgb
    box.line.width = Pt(1.2)

    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.14)
    tf.margin_right = Inches(0.14)
    tf.margin_top = Inches(0.10)
    tf.margin_bottom = Inches(0.08)

    p0 = tf.paragraphs[0]
    p0.space_after = Pt(4)
    r0 = p0.add_run()
    r0.text = header
    r0.font.size = Pt(header_pt)
    r0.font.bold = True
    r0.font.color.rgb = header_rgb

    for item in bullets:
        p = tf.add_paragraph()
        p.space_after = Pt(3.5)
        r = p.add_run()
        r.text = item
        r.font.size = Pt(body_pt)
        r.font.color.rgb = SLATE_900
    return box


def add_banner(slide, left: float, top: float, width: float, height: float, text: str, fill_rgb: RGBColor, border_rgb: RGBColor, text_rgb: RGBColor, font_pt: float = 12):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.adjustments[0] = 0.08
    box.fill.solid()
    box.fill.fore_color.rgb = fill_rgb
    box.line.color.rgb = border_rgb
    box.line.width = Pt(1.3)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.16)
    tf.margin_right = Inches(0.16)
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = text
    r.font.size = Pt(font_pt)
    r.font.bold = True
    r.font.color.rgb = text_rgb
    return box


def fit_picture(slide, img_path: Path, left: float, top: float, max_w: float, max_h: float):
    from PIL import Image

    with Image.open(img_path) as im:
        iw, ih = im.size
    scale = min(max_w / iw, max_h / ih)
    w = iw * scale
    h = ih * scale
    x = left + (max_w - w) / 2
    y = top + (max_h - h) / 2
    return slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def style_table_cell(cell, text: str, font_pt: float = 11.0, bold: bool = False, color: RGBColor = SLATE_900, fill: RGBColor | None = None, align=PP_ALIGN.LEFT):
    if fill is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.10)
    cell.margin_right = Inches(0.10)
    cell.margin_top = Inches(0.06)
    cell.margin_bottom = Inches(0.06)
    tf = cell.text_frame
    tf.word_wrap = True
    tf.clear()
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size = Pt(font_pt)
    r.font.bold = bold
    r.font.color.rgb = color


def build_benchmark_slide_figure() -> Path:
    """Hình gọn cho slide benchmark: speedup theo tác vụ và RAM của rolling mean, chữ đủ lớn để chiếu."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd

    df = pd.read_csv(BENCH_CSV, dtype={"run_id": str})
    run = df[df["run_id"] == BENCH_RUN]
    ok = run[run["status"] == "ok"].groupby(["engine", "task", "rows"])[["wall_s", "peak_rss_mb"]].median()
    tasks = {"read_scan": ("Đọc + quét", "#1baf7a"), "groupby_sensor_hour": ("GroupBy cảm biến × giờ", "#6250d6"),
             "rolling_mean_60min": ("Rolling mean 60 phút", "#eda100")}
    ink, ink2, grid = "#0b0b0b", "#52514e", "#e1e0d9"
    plt.rcParams.update({"font.size": 13, "axes.edgecolor": "#c3c2b7", "axes.labelcolor": ink2,
                         "xtick.color": ink2, "ytick.color": ink2})
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 3.9), dpi=200)

    for task, (label, color) in tasks.items():
        xs, ys = [], []
        for rows in sorted(run["rows"].unique()):
            try:
                ratio = ok.loc[("pandas", task, rows), "wall_s"] / ok.loc[("spark", task, rows), "wall_s"]
            except KeyError:
                continue  # Pandas bị dừng (mem_limit) → không có speedup ở mốc này
            xs.append(rows / 1e6)
            ys.append(ratio)
        if not xs:
            continue
        ax1.plot(xs, ys, color=color, linewidth=2.5, marker="o", markersize=7, markeredgecolor="white")
        if task == "rolling_mean_60min":
            ax1.annotate(label + " (17M: Pandas hết RAM)", (xs[-1], ys[-1]), xytext=(8, -17),
                         textcoords="offset points", va="center", fontsize=12, color=ink)
        else:
            ax1.annotate(label, (xs[-1], ys[-1]), xytext=(8, 0), textcoords="offset points", va="center",
                         fontsize=12, color=ink)
    ax1.axhline(1, color=ink2, linewidth=1, linestyle="--")
    ax1.text(26.8, 1.04, "ngang nhau", fontsize=11, color=ink2, ha="right")
    ax1.set_title("Speedup = thời gian Pandas / PySpark (> 1 là PySpark nhanh hơn)", fontsize=13, loc="left", color=ink)
    ax1.set_xlabel("Số dòng (triệu)")
    ax1.set_xlim(0, 27)  # chừa lề phải cho nhãn đường; dữ liệu dừng ở 16,94M
    ax1.set_xticks([0, 5, 10, 15])
    ax1.set_ylim(0, 1.9)

    roll = "rolling_mean_60min"
    for engine, label, color in (("pandas", "Pandas", "#2a78d6"), ("spark", "PySpark", "#eb6834")):
        pts = ok.xs((engine, roll), level=("engine", "task"))
        x = pts.index / 1e6
        ax2.plot(x, pts["peak_rss_mb"], color=color, linewidth=2.5, marker="o", markersize=7, markeredgecolor="white")
        ax2.annotate(label, (x[-1], pts["peak_rss_mb"].iloc[-1]), xytext=(8, -2), textcoords="offset points",
                     va="center", fontsize=12, color=ink)
    fail = run[(run["engine"] == "pandas") & (run["task"] == roll) & (run["status"] != "ok")]
    if not fail.empty:
        fx, fy = fail["rows"].iloc[0] / 1e6, fail["peak_rss_mb"].median()
        ax2.plot([fx], [fy], marker="X", markersize=12, color="#2a78d6", markeredgecolor="white")
        ax2.annotate("Pandas bị dừng", (fx, fy), xytext=(-10, 12), textcoords="offset points", ha="right",
                     fontsize=12, color=ink)
    ax2.axhline(3200, color=ink2, linewidth=1, linestyle="--")
    ax2.text(0.5, 3290, "giới hạn RAM 3.200 MiB", fontsize=11, color=ink2)
    ax2.set_title("Rolling mean 60 phút: đỉnh RAM (MiB)", fontsize=13, loc="left", color=ink)
    ax2.set_xlabel("Số dòng (triệu)")
    ax2.set_xlim(0, 21)
    ax2.set_xticks([0, 5, 10, 15])
    ax2.set_ylim(0, 3700)

    for ax in (ax1, ax2):
        ax.grid(axis="y", color=grid, linewidth=0.8)
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(w_pad=3)
    FIG_BENCH_SLIDE.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_BENCH_SLIDE, facecolor="white")
    plt.close(fig)
    return FIG_BENCH_SLIDE


def build_slides():
    prs = Presentation(str(TEMPLATE_PPTX))
    # Giữ lại Slide 1 (index 0), xóa 25 slide còn lại
    for i in range(len(prs.slides) - 1, 0, -1):
        delete_slide(prs, i)

    # =========================================================================
    # SLIDE 1: TRANG BÌA (kế thừa slide 0)
    # =========================================================================
    s1 = prs.slides[0]
    for sh in s1.shapes:
        if sh.is_placeholder:
            idx = sh.placeholder_format.idx
            if idx == 1:
                sh.text_frame.clear()
                r = sh.text_frame.paragraphs[0].add_run()
                r.text = "ĐỒ ÁN MÔN PHÂN TÍCH DỮ LIỆU LỚN"
                r.font.size = Pt(24)
                r.font.bold = True
            elif idx == 2:
                sh.text_frame.clear()
                r = sh.text_frame.paragraphs[0].add_run()
                r.text = "PIPELINE XỬ LÝ DỮ LIỆU LỚN ĐỒ THỊ GIAO THÔNG BẰNG APACHE SPARK & LSH/ANN\n(METR-LA / PEMS-BAY & CASE STUDY HÀNG XANH, TP.HCM)"
                r.font.size = Pt(18)
                r.font.bold = True
        elif sh.has_text_frame and "GVHD" in sh.text_frame.text:
            tf = sh.text_frame
            tf.clear()
            p1 = tf.paragraphs[0]
            p1.alignment = PP_ALIGN.CENTER
            r1 = p1.add_run()
            r1.text = "Giảng viên hướng dẫn: TS. Hà Minh Tân   |   Môn: Phân tích Dữ liệu lớn (Big Data Analytics)"
            r1.font.size = Pt(15)
            r1.font.bold = True
            p2 = tf.add_paragraph()
            p2.alignment = PP_ALIGN.CENTER
            p2.space_before = Pt(8)
            r2 = p2.add_run()
            r2.text = "Nhóm 11: Trần Hoàng Hôn (NT · 26410046) · Nguyễn Duy Khang (26410055) · Phạm Thành Trung (26410141) · Vũ Văn Duy (26410031)"
            r2.font.size = Pt(13.5)

    # =========================================================================
    # SLIDE 2: TỔNG QUAN ĐỀ TÀI & LÀM RÕ 4 NGUỒN DỮ LIỆU
    # =========================================================================
    s2 = setup_object_slide(prs, "1. Đề tài và 4 nguồn dữ liệu")
    tbl_shape = s2.shapes.add_table(5, 4, Inches(0.85), Inches(1.38), Inches(11.63), Inches(4.25))
    tbl = tbl_shape.table
    col_widths = [2.35, 3.05, 3.05, 3.18]
    for ci, w in enumerate(col_widths):
        tbl.columns[ci].width = Inches(w)

    headers = ["Nguồn dữ liệu", "Tải từ đâu", "Quy mô và định dạng", "Dùng để làm gì"]
    for ci, h in enumerate(headers):
        style_table_cell(tbl.cell(0, ci), h, font_pt=12.5, bold=True, color=WHITE, fill=NAVY, align=PP_ALIGN.CENTER)

    rows = [
        [
            "METR-LA\n(Los Angeles, Mỹ)",
            "Zenodo record 5146275 & GitHub DCRNN (liyaguang/DCRNN)",
            "207 cảm biến × 34.272 mốc (5p)\n7.094.304 dòng · CSV 69,4 MiB → Parquet 9,8 MiB (7,1×)",
            "Dữ liệu chính: kiểm tra GIGO (8,11% giá trị 0) và so sánh KNN / LSH / HNSW (6,28M vector)",
        ],
        [
            "PEMS-BAY\n(Vịnh San Francisco, Mỹ)",
            "Zenodo record 5146275\n(bộ chuẩn DCRNN 2018)",
            "325 cảm biến × 52.116 mốc (5p)\n16.937.700 dòng · CSV 81,7 MiB → Parquet 25,4 MiB (3,2×)",
            "Dữ liệu chính: benchmark Pandas vs. PySpark (1M → 17M dòng) và HNSW (16,92M vector)",
        ],
        [
            "Đồ thị Hàng Xanh\n(Bình Thạnh, TP.HCM)",
            "OpenStreetMap\n(trích xuất qua thư viện OSMnx)",
            "20 nút (HX_01–HX_20), 37 cạnh có hướng (12,71 km) · UTM 48N + GraphML/CSV",
            "Case study TP.HCM: ma trận kề Gaussian (σ = 626,83 m) và kiểm tra GIS",
        ],
        [
            "Khí tượng Hàng Xanh\n(Bình Thạnh, TP.HCM)",
            "Open-Meteo Historical Weather API\n(archive-api.open-meteo.com)",
            "90 ngày (16/08–13/11/2026) · 2.160 giờ\n4 biến: mưa, nhiệt độ, độ ẩm, gió (UTC+7)",
            "Bối cảnh thời tiết cho bản đồ Hàng Xanh trên Dashboard (898/2.160 giờ có mưa)",
        ],
    ]
    for ri, row in enumerate(rows, 1):
        bg = BG_LIGHT if ri % 2 == 1 else WHITE
        for ci, val in enumerate(row):
            style_table_cell(tbl.cell(ri, ci), val, font_pt=11.0, bold=(ci == 0), color=NAVY if ci == 0 else SLATE_900, fill=bg)

    add_banner(
        s2,
        0.85,
        5.82,
        11.63,
        0.92,
        "Lưu ý: dữ liệu tốc độ xe (METR-LA, PEMS-BAY) là của Mỹ. Phần TP.HCM chỉ có bản đồ đường và thời tiết, chưa có tốc độ xe. Vì vậy, theo góp ý của thầy, nhóm không ghép thời tiết TP.HCM với tốc độ xe ở California để chạy hồi quy.",
        BG_AMBER,
        AMBER,
        AMBER,
        font_pt=11.5,
    )

    # =========================================================================
    # SLIDE 3: KIẾN TRÚC PIPELINE 3 TẦNG & ĐIỂM KỸ THUẬT CỐT LÕI
    # =========================================================================
    s3 = setup_object_slide(prs, "2. Kiến trúc pipeline 3 tầng")
    fit_picture(s3, FIG_1_1, 0.78, 1.38, 7.55, 5.38)

    add_card(
        s3, 8.48, 1.40, 4.02, 1.65,
        "Tầng 1 — Lưu trữ Parquet",
        [
            "• Long-format 6 cột, phân vùng year_month, nén Snappy (giảm 3,2× – 7,1× dung lượng).",
            "• Thời gian lưu dạng TIMESTAMP_NTZ (micro giây), giữ đúng giờ gốc để không bị lệch khi đổi giờ DST.",
        ],
        fill_rgb=BG_BLUE, border_rgb=BLUE, header_rgb=NAVY, header_pt=13, body_pt=11,
    )
    add_card(
        s3, 8.48, 3.20, 4.02, 1.70,
        "Tầng 2 — Làm sạch GIGO và tinh chỉnh Spark",
        [
            "• Không xóa dòng có giá trị 0 vì sẽ làm đứt lưới 5 phút. Nội suy các khoảng mất ngắn, đánh cờ IQR thay vì xóa.",
            "• Cấu hình 48 partitions + AQE + Kryo và Parquet trung gian giúp xuất được 16,92M vector.",
        ],
        fill_rgb=BG_LIGHT, border_rgb=SLATE_200, header_rgb=NAVY, header_pt=13, body_pt=11,
    )
    add_card(
        s3, 8.48, 5.05, 4.02, 1.70,
        "Tầng 3 — So sánh và GIS",
        [
            "• Benchmark Pandas vs. PySpark (1M → 17M dòng).",
            "• So sánh Exact KNN, Spark LSH và FAISS HNSW.",
            "• Case study Hàng Xanh và Dashboard Streamlit.",
        ],
        fill_rgb=BG_GREEN, border_rgb=TEAL, header_rgb=TEAL, header_pt=13, body_pt=11,
    )

    # =========================================================================
    # SLIDE 4: KIỂM TOÁN GIGO & TỐI ƯU PHẦN CỨNG SPARK TUNING
    # =========================================================================
    s4 = setup_object_slide(prs, "3. Làm sạch GIGO và tinh chỉnh Spark")
    fit_picture(s4, FIG_3_5, 0.80, 1.42, 7.60, 4.30)

    add_banner(
        s4,
        0.80,
        5.86,
        7.60,
        0.88,
        "Giảm RAM khi xuất vector: thay toPandas() bằng Parquet trung gian (12 cột float32 + PyArrow). METR-LA 6,28M vector giảm từ 6.265 MiB xuống 3.422 MiB. PEMS-BAY 16,92M vector xuất xong trong 51,4 s, dùng 3.893 MiB (driver 2g).",
        BG_BLUE,
        BLUE,
        NAVY,
        font_pt=10.8,
    )

    add_card(
        s4, 8.55, 1.42, 3.95, 2.45,
        "Kiểm tra và làm sạch GIGO",
        [
            "• METR-LA: 575.302 ô 0.0 (8,11%) mất tín hiệu → nội suy 24.254 điểm, loại 551.048 dòng chưa khôi phục được, còn 6,54M dòng.",
            "• PEMS-BAY: sạch 99,99% → nội suy 868 điểm, loại 521 dòng, còn 16,94M dòng.",
            "• Đã kiểm tra lưới 5 phút trên cả 532 cảm biến: cửa sổ 12 mốc không nối qua khoảng thiếu hay giờ DST.",
        ],
        fill_rgb=BG_LIGHT, border_rgb=SLATE_200, header_rgb=NAVY, header_pt=12.5, body_pt=10.8,
    )
    add_card(
        s4, 8.55, 4.02, 3.95, 2.72,
        "Máy chạy thực nghiệm",
        [
            "• Máy ảo Linux 6 vCPU, 16 GB RAM (dùng được 15 GiB).",
            "• Ở 16,94M dòng, cấu hình tinh chỉnh (48 partitions + AQE + Kryo) nhanh hơn cấu hình gốc 1,18–1,33 lần và giảm 31–40% RAM.",
            "• HNSW 16,92M vector đo được đỉnh RAM 10.481 MiB, vừa máy 15 GiB.",
        ],
        fill_rgb=BG_GREEN, border_rgb=TEAL, header_rgb=TEAL, header_pt=12.5, body_pt=10.8,
    )

    # =========================================================================
    # SLIDE 5: THỰC NGHIỆM 1 — BENCHMARK PANDAS VS. PYSPARK (1M–17M DÒNG)
    # =========================================================================
    s5 = setup_object_slide(prs, "4. Benchmark Pandas vs. PySpark (1M → 16,94M dòng)")
    fit_picture(s5, build_benchmark_slide_figure(), 0.80, 1.30, 11.70, 3.70)

    add_card(
        s5, 0.85, 5.15, 3.70, 1.58,
        "Mốc nhỏ (1M – 5M dòng)",
        [
            "• Ở 1M dòng, Pandas nhanh hơn 1,8–8,5 lần (0,015 s so với 0,127 s) vì Spark tốn chi phí khởi động JVM và lập kế hoạch truy vấn.",
        ],
        fill_rgb=BG_LIGHT, border_rgb=SLATE_200, header_rgb=NAVY, header_pt=12.5, body_pt=11,
    )
    add_card(
        s5, 4.78, 5.15, 3.75, 1.58,
        "Khoảng 10M dòng",
        [
            "• Ở 10M dòng, PySpark nhanh hơn ở GroupBy (1,40×), Rolling 60p gần ngang nhau (1,03×), dùng ít RAM hơn 24–35%.",
        ],
        fill_rgb=BG_BLUE, border_rgb=BLUE, header_rgb=BLUE, header_pt=12.5, body_pt=11,
    )
    add_card(
        s5, 8.76, 5.15, 3.72, 1.58,
        "Gần 17M dòng",
        [
            "• Rolling 60 phút: Pandas vượt giới hạn RAM (> 3.217 MiB) và bị dừng. PySpark chạy xong trong 4,18 s, dùng 2.185 MiB.",
        ],
        fill_rgb=BG_AMBER, border_rgb=AMBER, header_rgb=RED, header_pt=12.5, body_pt=11,
    )

    # =========================================================================
    # SLIDE 6: THỰC NGHIỆM 2 — EXACT KNN VS. SPARK LSH VS. FAISS HNSW
    # =========================================================================
    s6 = setup_object_slide(prs, "5. So sánh Exact KNN, Spark LSH và FAISS HNSW")
    fit_picture(s6, FIG_K7, 0.78, 1.42, 7.65, 3.30)

    add_banner(
        s6,
        0.78,
        4.95,
        7.65,
        0.80,
        "Thiết lập: stride=1 (METR-LA 6,28M, PEMS-BAY 16,92M vector), k=10, 200 truy vấn, lặp 3 lần lấy trung vị. Ground truth float64 + refine_fp64 để tránh sai số float32.",
        BG_LIGHT,
        SLATE_200,
        SLATE_900,
        font_pt=10.8,
    )
    add_banner(
        s6,
        0.78,
        5.92,
        7.65,
        0.80,
        "Bộ nhớ HNSW M=32 ≈ 320 byte/vector: chỉ mục 5.167 MiB ở 16,92M vector, đỉnh RSS 10.481 MiB (≈ 11 GB), vừa VM 15 GiB.",
        BG_BLUE,
        BLUE,
        NAVY,
        font_pt=10.8,
    )

    add_card(
        s6, 8.58, 1.42, 3.92, 2.05,
        "FAISS HNSW (M=32, efC=40, efSearch=64)",
        [
            "• METR-LA 6,28M: 0,204 ms, Recall@10 0,9965 → nhanh hơn Exact KNN 113× (23,0 ms).",
            "• PEMS-BAY 16,92M: 0,516 ms, Recall@10 0,974 (0,992 với efSearch=128) → nhanh hơn 158× (81,7 ms).",
        ],
        fill_rgb=BG_BLUE, border_rgb=BLUE, header_rgb=NAVY, header_pt=12.5, body_pt=10.8,
    )
    add_card(
        s6, 8.58, 3.60, 3.92, 1.95,
        "Spark BRP-LSH sau tinh chỉnh (r, L)",
        [
            "• Không cấu hình nào vừa lọc < 50% ứng viên vừa giữ Recall@10 ≥ 0,9 (K = 1, 12 chiều).",
            "• r=0,5, L=16 ở PEMS-BAY 1,41M: Recall 0,973 nhưng 773 ms/truy vấn, chậm hơn HNSW ~5.000×.",
        ],
        fill_rgb=BG_AMBER, border_rgb=AMBER, header_rgb=AMBER, header_pt=12.5, body_pt=10.8,
    )
    add_card(
        s6, 8.58, 5.68, 3.92, 1.06,
        "Giới hạn đã ghi nhận",
        [
            "• LSH chỉ đo ở stride=12; join theo lô bỏ qua ở 1,41M (tràn đĩa / heap).",
        ],
        fill_rgb=BG_GREEN, border_rgb=TEAL, header_rgb=TEAL, header_pt=12.5, body_pt=10.8,
    )

    # =========================================================================
    # SLIDE 7: CASE STUDY HÀNG XANH (TP.HCM) & DEMO WEB DASHBOARD
    # =========================================================================
    s7 = setup_object_slide(prs, "6. Case study Hàng Xanh và Dashboard")
    fit_picture(s7, FIG_2_1, 0.78, 1.40, 7.60, 5.32)

    add_card(
        s7, 8.55, 1.40, 3.95, 1.85,
        "Kiểm tra GIS Hàng Xanh",
        [
            "• 20 nút, 37 cạnh có hướng: 14 cặp hai chiều và 9 cạnh một chiều, khớp phân luồng thực tế ở Bình Thạnh.",
            "• 19/20 tiêu chí PASS, 0 FAIL. Có 1 WARN ở nút biên HX_20 (nằm ngoài bán kính 1 km), nhóm giữ lại để không đứt trục Xô Viết Nghệ Tĩnh.",
        ],
        fill_rgb=BG_LIGHT, border_rgb=SLATE_200, header_rgb=NAVY, header_pt=12.5, body_pt=10.8,
    )
    add_card(
        s7, 8.55, 3.38, 3.95, 1.58,
        "Thời tiết Open-Meteo",
        [
            "• 90 ngày (2.160 giờ): 898 giờ mưa (41,6%), 88/90 ngày có mưa, cực đại 41,6 mm/ngày.",
            "• Mưa từ 2 mm/h trở lên tập trung khung 13:00–17:59 (57/111 giờ).",
        ],
        fill_rgb=BG_BLUE, border_rgb=BLUE, header_rgb=NAVY, header_pt=12.5, body_pt=10.8,
    )
    add_card(
        s7, 8.55, 5.10, 3.95, 1.62,
        "Dashboard Streamlit",
        [
            "• streamlit run 04_hcm_dashboard/app.py",
            "• 4 trang: Tổng quan, GIS và thời tiết, Benchmark, LSH/ANN.",
        ],
        fill_rgb=BG_GREEN, border_rgb=TEAL, header_rgb=TEAL, header_pt=12.5, body_pt=10.8,
    )

    # =========================================================================
    # SLIDE 8: TIẾN ĐỘ HIỆN TẠI, VIỆC CÒN LẠI & XIN Ý KIẾN THẦY TÂN
    # =========================================================================
    s8 = setup_object_slide(prs, "7. Kết quả chính và câu hỏi xin góp ý")

    add_card(
        s8, 0.85, 1.42, 5.65, 3.35,
        "Kết quả chính",
        [
            "• Spark không nhanh hơn Pandas ở dữ liệu nhỏ. Lợi thế là vẫn chạy được khi dữ liệu vượt RAM.",
            "• FAISS HNSW nhanh hơn Exact KNN 113–158 lần, Recall@10 ≥ 0,97 ở 6–17 triệu vector.",
            "• Spark LSH không lọc được dữ liệu 12 chiều này, nên không hợp ở quy mô triệu vector.",
            "• Phần TP.HCM chỉ dùng làm bối cảnh trên bản đồ.",
        ],
        fill_rgb=BG_GREEN, border_rgb=TEAL, header_rgb=TEAL, header_pt=17, body_pt=15,
    )
    add_card(
        s8, 0.85, 4.97, 5.65, 1.75,
        "So sánh thô / sạch",
        [
            "• HNSW (efSearch=64) trên dữ liệu sạch: METR-LA 0,998 / 0,213 ms, PEMS-BAY 0,990 / 0,490 ms. Làm sạch không đổi kết luận.",
        ],
        fill_rgb=BG_BLUE, border_rgb=BLUE, header_rgb=NAVY, header_pt=16, body_pt=13.5,
    )
    add_card(
        s8, 6.80, 1.42, 5.68, 4.45,
        "Nhóm xin thầy góp ý",
        [
            "1. Phần TP.HCM chỉ dùng đồ thị Hàng Xanh và thời tiết làm bối cảnh trên bản đồ, không ghép với dữ liệu California để chạy hồi quy. Như vậy đã đạt yêu cầu chưa ạ?",
            "",
            "2. Sau khi làm sạch vẫn còn khoảng thiếu trên lưới 5 phút. Nhóm bỏ các cửa sổ đi qua khoảng thiếu hoặc giờ DST và so thô / sạch trên cùng cấu hình HNSW. Cách này có hợp lý không ạ?",
        ],
        fill_rgb=BG_AMBER, border_rgb=AMBER, header_rgb=AMBER, header_pt=17, body_pt=16,
    )

    prs.save(str(OUT_PPTX))
    print("Saved 8-slide review deck:", OUT_PPTX, "| Total slides:", len(prs.slides))


if __name__ == "__main__":
    build_slides()
