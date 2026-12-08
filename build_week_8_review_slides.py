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
FIG_3_6 = BASE_DIR / "05_report_slides" / "figures" / "fig_3_6_knn_lsh_faiss_tradeoff.png"
FIG_WALL = BASE_DIR / "03_benchmarks_similarity" / "figures" / "benchmark_pems_bay_wall_time.png"
FIG_RAM = BASE_DIR / "03_benchmarks_similarity" / "figures" / "benchmark_pems_bay_peak_ram.png"

NAVY = RGBColor(15, 44, 89)
BLUE = RGBColor(37, 99, 235)
TEAL = RGBColor(13, 148, 136)
AMBER = RGBColor(180, 83, 9)
RED = RGBColor(185, 28, 28)
SLATE_900 = RGBColor(15, 23, 42)
SLATE_700 = RGBColor(51, 65, 85)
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
                r.text = "Trường Đại học Công nghệ Thông tin, ĐHQG-HCM | Nhóm 11 – Báo cáo Tiến độ Buổi 8"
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
                r.text = "BÁO CÁO TIẾN ĐỘ ĐỒ ÁN — BUỔI 8 (07/12/2026)"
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
    s2 = setup_object_slide(prs, "1. Tổng quan Đề tài & Làm rõ 4 Nguồn Dữ liệu Độc lập")
    tbl_shape = s2.shapes.add_table(5, 4, Inches(0.85), Inches(1.38), Inches(11.63), Inches(4.25))
    tbl = tbl_shape.table
    col_widths = [2.35, 3.05, 3.05, 3.18]
    for ci, w in enumerate(col_widths):
        tbl.columns[ci].width = Inches(w)

    headers = ["Nguồn dữ liệu", "Trang / API tải gốc", "Quy mô & Định dạng lưu trữ", "Vai trò trong Pipeline"]
    for ci, h in enumerate(headers):
        style_table_cell(tbl.cell(0, ci), h, font_pt=12.5, bold=True, color=WHITE, fill=NAVY, align=PP_ALIGN.CENTER)

    rows = [
        [
            "METR-LA\n(Los Angeles, Mỹ)",
            "Zenodo record 5146275 & GitHub DCRNN (liyaguang/DCRNN)",
            "207 cảm biến × 34.272 mốc (5p)\n7.094.304 dòng · CSV 69,4 MB → Parquet 9,8 MB (7,1×)",
            "Lõi Big Data: Kiểm toán GIGO (8,11% giá trị 0.0) & đối chứng KNN/LSH/HNSW (6,28M vector)",
        ],
        [
            "PEMS-BAY\n(Vịnh San Francisco, Mỹ)",
            "Zenodo record 5146275\n(bộ chuẩn DCRNN 2018)",
            "325 cảm biến × 52.116 mốc (5p)\n16.937.700 dòng · CSV 81,7 MB → Parquet 25,4 MB (3,2×)",
            "Lõi Big Data: Benchmark Pandas vs. PySpark (1M→17M dòng) & HNSW (16,92M vector)",
        ],
        [
            "Đồ thị Hàng Xanh\n(Bình Thạnh, TP.HCM)",
            "OpenStreetMap\n(trích xuất qua thư viện OSMnx)",
            "20 nút (HX_01–HX_20), 37 cạnh có hướng (12,71 km) · UTM 48N + GraphML/CSV",
            "Case Study TP.HCM: Ma trận kề Gaussian W (σ = 626,83 m) & kiểm chứng GIS thực địa",
        ],
        [
            "Khí tượng Hàng Xanh\n(Bình Thạnh, TP.HCM)",
            "Open-Meteo Historical Weather API\n(archive-api.open-meteo.com)",
            "90 ngày (16/08–13/11/2026) · 2.160 giờ\n4 biến: mưa, nhiệt độ, độ ẩm, gió (UTC+7)",
            "Lớp bối cảnh thời tiết GIS cho Hàng Xanh trên Dashboard (898/2.160 giờ mưa = 41,6%)",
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
        "Làm rõ theo chỉ đạo 16/11 & câu hỏi Buổi 7: DCRNN/Zenodo chỉ cung cấp METR-LA & PEMS-BAY (Mỹ). Case Study TP.HCM lấy từ OpenStreetMap (OSMnx) + Open-Meteo; do chưa có chuỗi tốc độ xe Hàng Xanh cùng kỳ, nhóm KHÔNG ghép chéo thời tiết TP.HCM với California để chạy hồi quy OLS.",
        BG_AMBER,
        AMBER,
        AMBER,
        font_pt=11.5,
    )

    # =========================================================================
    # SLIDE 3: KIẾN TRÚC PIPELINE 3 TẦNG & ĐIỂM KỸ THUẬT CỐT LÕI
    # =========================================================================
    s3 = setup_object_slide(prs, "2. Kiến trúc Pipeline 3 Tầng & Các Giải pháp Kỹ thuật Chuyên sâu")
    fit_picture(s3, FIG_1_1, 0.78, 1.38, 7.55, 5.38)

    add_card(
        s3, 8.48, 1.40, 4.02, 1.65,
        "Tầng 1 — Data Contract Parquet [K2]",
        [
            "• Long-format 6 cột, phân vùng year_month, nén Snappy (giảm 3,2× – 7,1× dung lượng).",
            "• Chuẩn TIMESTAMP_NTZ (microsecond), giữ nguyên nhãn giờ nguồn tránh lệch DST.",
        ],
        fill_rgb=BG_BLUE, border_rgb=BLUE, header_rgb=NAVY, header_pt=13, body_pt=11,
    )
    add_card(
        s3, 8.48, 3.20, 4.02, 1.70,
        "Tầng 2 — PySpark GIGO & Tuning [T3, K4]",
        [
            "• Không xóa dòng 0.0 (gãy lưới 5p); nội suy tuyến tính có chặn + tách cờ IQR ùn tắc thật.",
            "• Tuned 48 partitions + AQE + Kryo + Parquet trung gian giúp xuất 16,92M vector mượt mà.",
        ],
        fill_rgb=BG_LIGHT, border_rgb=SLATE_200, header_rgb=NAVY, header_pt=13, body_pt=11,
    )
    add_card(
        s3, 8.48, 5.05, 4.02, 1.70,
        "Tầng 3 — Đối chứng & GIS [D3, K6, H9]",
        [
            "• Benchmark cô lập Pandas vs. PySpark (1M→17M).",
            "• Đối chứng KNN vs. Spark LSH vs. FAISS HNSW.",
            "• Case Study Hàng Xanh + Streamlit Dashboard.",
        ],
        fill_rgb=BG_GREEN, border_rgb=TEAL, header_rgb=TEAL, header_pt=13, body_pt=11,
    )

    # =========================================================================
    # SLIDE 4: KIỂM TOÁN GIGO & TỐI ƯU PHẦN CỨNG SPARK TUNING
    # =========================================================================
    s4 = setup_object_slide(prs, "3. Kiểm toán GIGO (24M ô) & Tối ưu Phần cứng Spark Tuning [K4]")
    fit_picture(s4, FIG_3_5, 0.80, 1.42, 7.60, 4.30)

    add_banner(
        s4,
        0.80,
        5.86,
        7.60,
        0.88,
        "Đột phá RAM windows_to_numpy() (--stride 1): Chuyển từ toPandas() sang Parquet trung gian (12 cột float32 + PyArrow) giúp METR-LA (6,28M) giảm 6.265 MB → 3.422 MB và xuất trọn PEMS-BAY (16,92M) trong 51,4s / 3.893 MB (driver=2g).",
        BG_BLUE,
        BLUE,
        NAVY,
        font_pt=10.8,
    )

    add_card(
        s4, 8.55, 1.42, 3.95, 2.45,
        "Kiểm toán GIGO thô ([T3] — 24,03M ô)",
        [
            "• METR-LA (7,09M ô): 575.302 ô 0.0 (8,11%) mất tín hiệu; đỉnh lúc 00:00 (10,45%), top cảm biến 718076 (20,10%); loại 0.0 làm mất 11,4% cửa sổ.",
            "• PEMS-BAY (16,94M ô): sạch 99,99%; phát hiện 868 ngoại lai > 80 mph và 1 giờ khuyết DST (12/03/2017).",
            "• Giữ cờ IQR (11,98% / 9,07%) để bảo toàn mẫu kẹt xe.",
        ],
        fill_rgb=BG_LIGHT, border_rgb=SLATE_200, header_rgb=NAVY, header_pt=12.5, body_pt=10.8,
    )
    add_card(
        s4, 8.55, 4.02, 3.95, 2.72,
        "Đánh giá Phần cứng Chạy Thực tế",
        [
            "• Lab VM Linux (6 vCPU): Đã nâng từ 7,75 GiB → 16 GB RAM (15 GiB khả dụng).",
            "• Mốc 16,94M dòng: Tuned (48 part. + AQE + Kryo) nhanh hơn K1 1,18×–1,33× và giảm 31–40% RAM.",
            "• Dự toán 16,92M vector HNSW M=32: ~10,5–11,5 GB RSS → chạy ổn trong VM 16 GB (--skip-lsh).",
        ],
        fill_rgb=BG_GREEN, border_rgb=TEAL, header_rgb=TEAL, header_pt=12.5, body_pt=10.8,
    )

    # =========================================================================
    # SLIDE 5: THỰC NGHIỆM 1 — BENCHMARK PANDAS VS. PYSPARK (1M–17M DÒNG)
    # =========================================================================
    s5 = setup_object_slide(prs, "4. Thực nghiệm 1: Benchmark Pandas vs. PySpark (1M → 16,94M Dòng)")
    fit_picture(s5, FIG_WALL, 0.80, 1.38, 5.75, 3.60)
    fit_picture(s5, FIG_RAM, 6.75, 1.38, 5.75, 3.60)

    add_card(
        s5, 0.85, 5.15, 3.70, 1.58,
        "Mốc nhỏ (1M – 5M dòng)",
        [
            "• Ở mốc 1M, Pandas nhanh hơn 1,8×–8,5× (0,015s vs 0,127s) do Spark chịu chi phí cố định DAG/JVM (~527 MB nền).",
        ],
        fill_rgb=BG_LIGHT, border_rgb=SLATE_200, header_rgb=NAVY, header_pt=12.5, body_pt=11,
    )
    add_card(
        s5, 4.78, 5.15, 3.75, 1.58,
        "Điểm đảo chiều (10M dòng)",
        [
            "• Từ 10M dòng, PySpark vượt Pandas ở cả GroupBy (1,40×) & Rolling 60p (1,03×), tiết kiệm 24–35% RAM.",
        ],
        fill_rgb=BG_BLUE, border_rgb=BLUE, header_rgb=BLUE, header_pt=12.5, body_pt=11,
    )
    add_card(
        s5, 8.76, 5.15, 3.72, 1.58,
        "Điểm gãy (16,94M dòng)",
        [
            "• Rolling 60p: Pandas chạm trần RAM mem_limit (> 3.217 MB), PySpark ổn định 4,18s / 2.185 MB; Quét Parquet chỉ 566 MB.",
        ],
        fill_rgb=BG_AMBER, border_rgb=AMBER, header_rgb=RED, header_pt=12.5, body_pt=11,
    )

    # =========================================================================
    # SLIDE 6: THỰC NGHIỆM 2 — EXACT KNN VS. SPARK LSH VS. FAISS HNSW
    # =========================================================================
    s6 = setup_object_slide(prs, "5. Thực nghiệm 2: Đối chứng Exact KNN vs. Spark LSH vs. FAISS HNSW")
    fit_picture(s6, FIG_3_6, 0.78, 1.42, 7.65, 4.45)

    add_banner(
        s6,
        0.78,
        5.96,
        7.65,
        0.78,
        "Khắc phục sai số dấu phẩy động float32: Khai triển ||x−q||² gây triệt tiêu số học ~10⁻³ mph (chặn recall IndexFlatL2 ở 0,995) → sửa bằng ground truth float64, trừ tâm μ và refine_fp64(4k).",
        BG_LIGHT,
        SLATE_200,
        SLATE_900,
        font_pt=10.5,
    )

    add_card(
        s6, 8.58, 1.42, 3.92, 1.75,
        "Kết quả sơ bộ (10K–1,41M): FAISS HNSW",
        [
            "• PEMS-BAY (1,41M vector): trễ 0,148 ms (nhanh 35× so với Exact KNN 5,19 ms).",
            "• Recall@10 = 0,981 khi chỉ tính 0,10% ứng viên (METR-LA: 0,126 ms, Recall = 0,998).",
        ],
        fill_rgb=BG_BLUE, border_rgb=BLUE, header_rgb=NAVY, header_pt=12.5, body_pt=10.8,
    )
    add_card(
        s6, 8.58, 3.30, 3.92, 1.85,
        "Lý giải giới hạn Spark BRP-LSH",
        [
            "• Spark MLlib chỉ dùng khuếch đại OR (K=1) trên 12 chiều → ứng viên giữ mức 82–90% bất kể N tăng.",
            "• Truy vấn đơn mất 281–488 ms (mỗi truy vấn = 1 Spark job); approxSimilarityJoin OOM ở 1,41M.",
        ],
        fill_rgb=BG_AMBER, border_rgb=AMBER, header_rgb=AMBER, header_pt=12.5, body_pt=10.8,
    )
    add_card(
        s6, 8.58, 5.28, 3.92, 1.46,
        "Độ nhạy M & Bước tiếp theo [K7]",
        [
            "• M=16 kẹt recall 0,948 trên 1,41M → chốt M=32.",
            "• Mẻ --stride 1 (6,28M & 16,92M raw) đã chạy 3 lần lặp (PR #11); tiếp theo: kiểm tra lưới và đối chứng bản sạch GIGO.",
        ],
        fill_rgb=BG_GREEN, border_rgb=TEAL, header_rgb=TEAL, header_pt=12.5, body_pt=10.8,
    )

    # =========================================================================
    # SLIDE 7: CASE STUDY HÀNG XANH (TP.HCM) & DEMO WEB DASHBOARD
    # =========================================================================
    s7 = setup_object_slide(prs, "6. Case Study Hàng Xanh (TP.HCM) & Demo Web Dashboard Trực tiếp")
    fit_picture(s7, FIG_2_1, 0.78, 1.40, 7.60, 5.32)

    add_card(
        s7, 8.55, 1.40, 3.95, 1.85,
        "Kiểm chứng GIS Hàng Xanh ([D2], [H9])",
        [
            "• 20 nút (HX_01–HX_20), 37 cung (14 cặp 2 chiều + 9 cung 1 chiều khớp phân luồng Bình Thạnh).",
            "• Đạt 19/20 tiêu chí PASS, 0 FAIL; 1 WARN nút biên HX_20 (1.117,4 m) giữ lại bảo toàn trục XVNT.",
        ],
        fill_rgb=BG_LIGHT, border_rgb=SLATE_200, header_rgb=NAVY, header_pt=12.5, body_pt=10.8,
    )
    add_card(
        s7, 8.55, 3.38, 3.95, 1.58,
        "Bối cảnh Khí tượng Open-Meteo",
        [
            "• 90 ngày (2.160 giờ): 898 giờ mưa (41,6%), 88/90 ngày có mưa, cực đại 41,6 mm/ngày.",
            "• Mưa vừa–lớn (≥ 2 mm/h) tập trung khung 13h–17h.",
        ],
        fill_rgb=BG_BLUE, border_rgb=BLUE, header_rgb=NAVY, header_pt=12.5, body_pt=10.8,
    )
    add_card(
        s7, 8.55, 5.10, 3.95, 1.62,
        "Demo Chạy Trực tiếp Trên Lớp [D4, D6]",
        [
            "• streamlit run 04_hcm_dashboard/app.py",
            "• 4 trang: Tổng quan; GIS + thời tiết; Benchmark Explorer; LSH/ANN Explorer (PR #10).",
        ],
        fill_rgb=BG_GREEN, border_rgb=TEAL, header_rgb=TEAL, header_pt=12.5, body_pt=10.8,
    )

    # =========================================================================
    # SLIDE 8: TIẾN ĐỘ HIỆN TẠI, VIỆC CÒN LẠI & XIN Ý KIẾN THẦY TÂN
    # =========================================================================
    s8 = setup_object_slide(prs, "7. Tổng hợp Tiến độ, Kế hoạch Tuần 7–9 & Xin ý kiến Thầy Tân")

    add_card(
        s8, 0.85, 1.42, 5.65, 5.30,
        "ĐÃ HOÀN THÀNH / ĐANG THỰC HIỆN (~80%, ước lượng nội bộ)",
        [
            "1. Hạ tầng & Dữ liệu (PR #1–#4, #12): Nạp METR-LA (7,09M) & PEMS-BAY (16,94M), Data Contract Parquet Snappy, Audit thô & pipeline GIGO PySpark (Issue #5).",
            "2. Thực nghiệm & Phân tích (PR #6–#11): Benchmark Pandas vs. PySpark (1M–16,94M) [D5], Spark Tuning 48p + Parquet trung gian, & K7 stride=1 raw (6,28M/16,92M).",
            "3. Sản phẩm Trực quan: Bản đồ GIS kiểm chứng 0 FAIL & Web Dashboard Streamlit 4 trang (thêm LSH/ANN Explorer & tab Open-Meteo, PR #10).",
            "4. Hồ sơ Học thuật: Báo cáo Word đạt 52 trang (Mở đầu, Ch.1–3, Kết luận, 15 TLTK IEEE) & khung 26 Slide.",
        ],
        fill_rgb=BG_GREEN, border_rgb=TEAL, header_rgb=TEAL, header_pt=13.5, body_pt=11.5,
    )
    add_card(
        s8, 6.80, 1.42, 5.68, 2.72,
        "KẾ HOẠCH CHỐT TUẦN 8–9 (Hạn chót 20/12/2026)",
        [
            "• Tuần 8 (09–15/12): Audit tính liên tục lưới 5 phút sau GIGO, chạy đối chứng raw vs. cleaned [K7], kiểm thử Dashboard 4 trang & khóa số liệu Chương 3.",
            "• Tuần 9 (16–20/12): Xuất Word + PDF đồng nhất, hoàn thiện 26 Slide & quay 2 Video (Demo 10–15p + Thuyết trình đủ 4 thành viên 20–30p).",
        ],
        fill_rgb=BG_BLUE, border_rgb=BLUE, header_rgb=NAVY, header_pt=13.5, body_pt=11.0,
    )
    add_card(
        s8, 6.80, 4.30, 5.68, 2.42,
        "2 NỘI DUNG XIN Ý KIẾN GÓP Ý CỦA THẦY TÂN",
        [
            "1. Về Case Study TP.HCM: Nhóm giữ đúng nguyên tắc không ghép chéo OLS California và trình bày đồ thị Hàng Xanh (20 nút) + thời tiết Open-Meteo làm bối cảnh GIS trên Dashboard như hiện tại có đạt yêu cầu chưa ạ?",
            "2. Về mẻ đo 16,92M vector (stride=1): Sau khi chứng minh Spark BRP-LSH không lọc hiệu quả ở quy mô trung bình và OOM khi join 1,41M, việc chốt Exact KNN vs. FAISS HNSW (--skip-lsh) làm đối chứng chính thức có hợp lý không ạ?",
        ],
        fill_rgb=BG_AMBER, border_rgb=AMBER, header_rgb=AMBER, header_pt=13.5, body_pt=11.0,
    )

    prs.save(str(OUT_PPTX))
    print("Saved 8-slide review deck:", OUT_PPTX, "| Total slides:", len(prs.slides))


if __name__ == "__main__":
    build_slides()
