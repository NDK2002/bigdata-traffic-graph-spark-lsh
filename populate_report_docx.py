"""Nạp toàn văn nội dung báo cáo vào Khung Báo cáo Đồ án Phân tích dữ liệu lớn.docx.

Chạy lặp lại an toàn (idempotent):
- Giữ nguyên trang bìa, cấu trúc section break (sectPr), header/footer và style UIT.
- Nạp đầy đủ: Danh mục từ viết tắt, Tóm tắt, Mở đầu, Chương 1, Chương 2, Chương 3,
  Kết luận & Hướng phát triển và 20 Tài liệu tham khảo chuẩn IEEE.
- Cập nhật Mục lục, Danh mục hình/bảng, kiểm chứng 0 lỗi bookmark và xuất PDF qua Word COM.
"""

from __future__ import annotations

import os
import re
import zipfile
from pathlib import Path
import docx
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE_DIR = Path(__file__).resolve().parent
DOCX_PATH = BASE_DIR / "Khung Báo cáo Đồ án Phân tích dữ liệu lớn.docx"
PDF_PATH = BASE_DIR / "Khung Báo cáo Đồ án Phân tích dữ liệu lớn.pdf"

FIG_1_1 = BASE_DIR / "05_report_slides" / "figures" / "fig_1_1_pipeline_architecture.png"
FIG_2_1 = BASE_DIR / "05_report_slides" / "figures" / "fig_2_1_hang_xanh_gaussian_graph.png"
FIG_3_1 = BASE_DIR / "05_report_slides" / "figures" / "fig_3_1_gigo_and_weather_context.png"
FIG_3_2 = BASE_DIR / "03_benchmarks_similarity" / "figures" / "benchmark_pems_bay_wall_time.png"
FIG_3_3 = BASE_DIR / "03_benchmarks_similarity" / "figures" / "benchmark_pems_bay_peak_ram.png"
FIG_3_4 = BASE_DIR / "03_benchmarks_similarity" / "figures" / "benchmark_pems_bay_speedup.png"
FIG_3_5 = BASE_DIR / "05_report_slides" / "figures" / "fig_3_5_spark_tuning_scaling.png"
FIG_3_6 = BASE_DIR / "05_report_slides" / "figures" / "fig_3_6_knn_lsh_faiss_tradeoff.png"
FIG_3_7 = BASE_DIR / "03_benchmarks_similarity" / "figures" / "knn_lsh_faiss_recall_latency.png"
DASHBOARD_FIGURES = [
    (
        "01_tong_quan.png",
        "Hình 3.8: Dashboard: tổng quan pipeline và thông số bốn nguồn dữ liệu",
        "Trang Tổng quan trình bày sơ đồ luồng xử lý bốn tầng từ nguồn dữ liệu gốc (METR-LA, PEMS-BAY, OSMnx Hàng Xanh, Open-Meteo) tới phân tích Benchmark và LSH/ANN. Các thẻ chỉ số và bảng tóm tắt nạp trực tiếp từ tệp kiểm toán GIGO, hiển thị đồng nhất quy mô 7.094.304 dòng METR-LA (8,109% giá trị 0.0), 16.937.700 dòng PEMS-BAY (0,003% giá trị 0.0) và 20 nút / 37 cung đồ thị Hàng Xanh, đồng thời giữ ranh giới tách biệt giữa hai miền địa lý California và TP.HCM.",
    ),
    (
        "02a_gis_hang_xanh.png",
        "Hình 3.9: Dashboard: đồ thị Ngã tư Hàng Xanh trên nền bản đồ OpenStreetMap",
        "Bản đồ Folium hiển thị đầy đủ 20 nút giao (HX_01–HX_20) và 37 cung đường có hướng trên lớp nền đường phố OpenStreetMap quanh tâm Ngã tư Hàng Xanh (bán kính 1.000 m). Các cung một chiều được vẽ bằng nét đứt có mũi tên hướng lưu thông, khớp với tổ chức phân luồng thực địa trên các trục Đinh Bộ Lĩnh, Xô Viết Nghệ Tĩnh và Điện Biên Phủ; bảng kiểm định phía dưới xác nhận 14 PASS, 1 WARN duy nhất tại nút biên HX_20 và 0 FAIL.",
    ),
    (
        "02b_gis_metr_la.png",
        "Hình 3.10: Dashboard: phân bố không gian 207 cảm biến METR-LA trên nền OpenStreetMap",
        "Bản đồ khu vực Los Angeles hiển thị vị trí 207 cảm biến vòng từ dọc theo các tuyến cao tốc trọng điểm trên lớp nền OpenStreetMap, được tô màu theo bốn ngưỡng tỷ lệ giá trị 0.0. Biểu đồ trực quan giúp nhận diện nhanh 8 cảm biến lỗi nặng (≥ 15% giá trị 0.0, chấm đỏ) phân bố rải rác trên mạng lưới, trong khi bảng kiểm chứng xác nhận 5/5 tiêu chí PASS về tính duy nhất, phạm vi tọa độ và đối khớp mã cảm biến.",
    ),
    (
        "02c_gis_thoi_tiet.png",
        "Hình 3.11: Dashboard: bối cảnh thời tiết Open-Meteo (90 ngày) và vị trí ô lưới khí tượng",
        "Tab bối cảnh thời tiết tổng hợp chuỗi 2.160 giờ quan trắc từ Open-Meteo (16/08–13/11/2026) với 898 giờ mưa (41,6%), tổng vũ lượng 696,5 mm và 111 giờ mưa vừa–lớn (≥ 2,0 mm/h) tập trung đậm vào khung giờ cao điểm chiều 13:00–17:00. Bản đồ nền OpenStreetMap phía dưới đối chiếu vị trí ô lưới mô hình khí tượng (10,7909; 106,7109) cách tâm Hàng Xanh 1.151 m, đi kèm thông báo phương pháp luận không ghép chéo hồi quy OLS với dữ liệu tốc độ California.",
    ),
    (
        "03_benchmark.png",
        "Hình 3.12: Dashboard: Benchmark Explorer (Pandas vs. PySpark, lượt chạy 2befd6f5)",
        "Trang Benchmark Explorer hiển thị mặc định lượt chạy chuẩn 2befd6f5 (aarch64, 4 CPU, 3,82 GB RAM, 5 lần lặp) khớp tuyệt đối 12 dòng của Bảng 3.8. Ba biểu đồ song song cho thấy điểm đảo chiều quy mô tại 10 triệu dòng và đánh dấu trực quan sự kiện mem_limit (dấu × đỏ, RSS vượt 3.217 MiB) của Pandas ở tác vụ Rolling mean 16,94 triệu dòng, nơi PySpark vẫn hoàn tất ổn định sau 4,179 giây với 2.185 MiB RAM.",
    ),
    (
        "04_lsh_ann_stride1_metr_la_tho.png",
        "Hình 3.13: Dashboard: LSH/ANN Explorer, METR-LA thô (stride = 1, 6.275.155 vector)",
        "Trang LSH/ANN Explorer gộp trung vị các lần lặp chính thức ở stride = 1 trên 6.275.155 vector chỉ mục METR-LA thô, minh họa rõ ba đường cong Recall@10 – Độ trễ theo efConstruction ∈ {40, 100, 200}. Biểu đồ quy mô xác nhận FAISS HNSW duy trì độ trễ quanh 0,14–0,20 ms khi số vector tăng hơn 6× (nhanh hơn Exact KNN 113×), trong khi bảng chi tiết giữ đủ 4 chữ số thập phân cho tỷ lệ ứng viên dưới 1%.",
    ),
    (
        "05_lsh_ann_stride1_pems_bay_sach.png",
        "Hình 3.14: Dashboard: LSH/ANN Explorer, PEMS-BAY sạch GIGO (stride = 1, 16.929.104 vector)",
        "Giao diện đối chứng trên tập PEMS-BAY đã làm sạch GIGO ở quy mô lớn nhất 16.929.104 vector chỉ mục (tăng ròng +5.006 cửa sổ so với bản thô nhờ nội suy 521 điểm 0.0 tách rời). FAISS HNSW (M = 32, efSearch = 64) đạt Recall@10 = 0,990 ở độ trễ 0,490 ms khi chỉ kiểm tra 0,0097% tập chỉ mục, khẳng định làm sạch GIGO không làm suy giảm hiệu năng lập chỉ mục và truy vấn ANN.",
    ),
    (
        "06_lsh_ann_stride12_pems_bay_tho.png",
        "Hình 3.15: Dashboard: LSH/ANN Explorer, tinh chỉnh Spark BRP-LSH trên PEMS-BAY thô (stride = 12)",
        "Màn hình mẻ đo stride = 12 trên 1.410.754 vector PEMS-BAY thô đặt trực tiếp các cấu hình Spark BRP-LSH (r ∈ {0,25; 0,5; 1}, L ∈ {16, 32}) cạnh Exact KNN và FAISS HNSW. Biểu đồ và bảng riêng cho các cấu hình bị bỏ qua (status = skipped) minh họa trực quan giới hạn khuếch đại OR thuần của Spark LSH (trễ 773–1.452 ms, bảng băm tới 3.347,7 MiB và nổ cặp khi join theo lô).",
    ),
    (
        "07_lsh_ann_stride12_pems_bay_graph24d.png",
        "Hình 3.16: Dashboard: LSH/ANN mở rộng 6 phương pháp trên PEMS-BAY sạch + đồ thị 24D (stride = 12)",
        "Mẻ đo mở rộng trên PEMS-BAY sạch kết hợp đặc trưng đồ thị 24 chiều (1.241.754 vector theo phân chia thời gian) hiển thị đồng thời cả 6 phương pháp: Exact KNN, Spark LSH (đơn & join), FAISS HNSW, FAISS IVF-Flat và FAISS IVF-PQ. Biểu đồ đánh đổi cho thấy IVF-Flat (nprobe = 16) bám sát HNSW về Recall@10 (0,997) với chỉ mục gọn hơn 3,5×, trong khi IVF-PQ nén xuống còn 14,3 MiB nhưng bị giới hạn độ chính xác quanh 0,379 khi đánh giá bằng khoảng cách thật float64.",
    ),
]


def set_cell_borders(cell, color="94A3B8", sz="4"):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), sz)
        b.set(qn("w:space"), "0")
        b.set(qn("w:color"), color)
        tcBorders.append(b)
    tcPr.append(tcBorders)


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def clear_paragraph_runs(p):
    for child in list(p._p):
        if child.tag != qn("w:pPr"):
            p._p.remove(child)


def format_cover_pages(doc):
    section_count = 0
    title_counts = {"vi": 0, "en": 0}
    for paragraph in doc.paragraphs:
        if section_count == 2:
            break
        text = paragraph.text.strip()
        if not text and not paragraph._p.xpath(".//w:drawing|.//w:pict|.//w:br|.//w:sectPr"):
            paragraph.paragraph_format.line_spacing = Pt(5)
            paragraph.paragraph_format.space_before = Pt(0)
            paragraph.paragraph_format.space_after = Pt(0)
        if text.startswith("XÂY DỰNG PIPELINE"):
            title_counts["vi"] += 1
            for run in paragraph.runs:
                run.font.size = Pt(15)
            paragraph.paragraph_format.line_spacing = 1.05
        elif text.startswith("Building a Distributed"):
            title_counts["en"] += 1
            for run in paragraph.runs:
                run.font.size = Pt(12)
            paragraph.paragraph_format.line_spacing = 1.05
        elif "TP. HỒ CHÍ MINH,  2026" in text:
            for idx_r in range(len(paragraph.runs)):
                if "  2026" in paragraph.runs[idx_r].text:
                    paragraph.runs[idx_r].text = paragraph.runs[idx_r].text.replace("  2026", " 2026")
                elif idx_r + 1 < len(paragraph.runs) and paragraph.runs[idx_r].text.endswith(" ") and paragraph.runs[idx_r + 1].text.startswith(" "):
                    paragraph.runs[idx_r + 1].text = paragraph.runs[idx_r + 1].text.lstrip(" ")
        if paragraph._p.xpath("./w:pPr/w:sectPr"):
            section_count += 1
    if section_count != 2 or title_counts != {"vi": 2, "en": 2}:
        raise RuntimeError(f"Không xác định được hai trang bìa: {section_count=}, {title_counts=}")


def clear_between(doc, start_idx: int, end_idx: int):
    """Xóa các đoạn/bảng giữa start_idx và end_idx nhưng GIỮ LẠI mọi đoạn mang <w:sectPr>."""
    body = doc.element.body
    start_el = doc.paragraphs[start_idx]._p
    end_el = doc.paragraphs[end_idx]._p
    children = list(body)
    s_pos = children.index(start_el)
    e_pos = children.index(end_el)

    anchor_sect = None
    for el in children[s_pos + 1 : e_pos]:
        tag = el.tag.split("}")[-1]
        if tag == "p" and "sectPr" in el.xml:
            # Giữ nguyên đoạn chứa sectPr, xóa nội dung text nếu có
            for c in list(el):
                if c.tag != qn("w:pPr"):
                    el.remove(c)
            anchor_sect = el
        else:
            body.remove(el)
    return anchor_sect if anchor_sect is not None else end_el


def clear_after(doc, start_idx: int):
    """Xóa mọi phần tử sau start_idx (trừ sectPr cuối tài liệu)."""
    body = doc.element.body
    start_el = doc.paragraphs[start_idx]._p
    children = list(body)
    s_pos = children.index(start_el)
    for el in children[s_pos + 1 :]:
        tag = el.tag.split("}")[-1]
        if tag == "sectPr":
            continue
        body.remove(el)


class SectionBuilder:
    def __init__(self, doc: docx.Document, anchor_el=None):
        self.doc = doc
        self.anchor_el = anchor_el

    def _place(self, el):
        if self.anchor_el is not None:
            self.anchor_el.addprevious(el)

    def add_p(
        self,
        text: str = "",
        style: str = "Normal",
        space_before: float = 3,
        space_after: float = 4,
        bold: bool = False,
        italic: bool = False,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
        font_size: int = 13,
        color_rgb: tuple[int, int, int] | None = None,
        line_spacing: float = 1.2,
    ):
        p = self.doc.add_paragraph(style=style)
        self._place(p._p)
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.line_spacing = line_spacing
        if align is not None:
            p.alignment = align
        if text:
            r = p.add_run(text)
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            r.bold = bold
            r.italic = italic
            if color_rgb is not None:
                r.font.color.rgb = RGBColor(*color_rgb)
        return p

    def add_heading(self, text: str, level: int):
        p = self.doc.add_paragraph(style=f"Heading {level}")
        self._place(p._p)
        p.paragraph_format.space_before = Pt(10 if level == 2 else 6)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(14 if level == 2 else 13)
        r.bold = True
        return p

    def add_bullet(self, prefix: str, text: str, indent_level: int = 1):
        p = self.doc.add_paragraph(style="Normal")
        self._place(p._p)
        p.paragraph_format.left_indent = Inches(0.28 * indent_level)
        p.paragraph_format.first_line_indent = Inches(-0.16)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.18
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

        rb = p.add_run("• ")
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(13)
        rb.bold = True

        if prefix:
            rp = p.add_run(prefix + ": ")
            rp.font.name = "Times New Roman"
            rp.font.size = Pt(13)
            rp.bold = True

        rt = p.add_run(text)
        rt.font.name = "Times New Roman"
        rt.font.size = Pt(13)
        return p

    def add_equation(self, eq_text: str):
        p = self.doc.add_paragraph(style="Normal")
        self._place(p._p)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(5)
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.15
        r = p.add_run(eq_text)
        r.font.name = "Cambria Math"
        r.font.size = Pt(12.5)
        r.italic = True
        return p

    def add_code_block(self, code_text: str):
        p = self.doc.add_paragraph(style="Normal")
        self._place(p._p)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.08
        r = p.add_run(code_text)
        r.font.name = "Consolas"
        r.font.size = Pt(10)
        return p

    def add_figure(self, img_path: Path, caption_text: str, width_in: float = 6.0):
        if img_path.exists():
            p_img = self.doc.add_paragraph(style="Normal")
            self._place(p_img._p)
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(6)
            p_img.paragraph_format.space_after = Pt(2)
            run = p_img.add_run()
            run.add_picture(str(img_path), width=Inches(width_in))
        p_cap = self.doc.add_paragraph(style="Caption")
        self._place(p_cap._p)
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(2)
        p_cap.paragraph_format.space_after = Pt(6)
        r = p_cap.add_run(caption_text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(11.5)
        r.bold = True
        r.italic = True
        return p_cap

    def add_table(self, caption_text: str, headers: list[str], rows: list[list[str]], col_widths: list[float], font_pt: float = 9.5):
        p_cap = self.doc.add_paragraph(style="Caption")
        self._place(p_cap._p)
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(6)
        p_cap.paragraph_format.space_after = Pt(3)
        rc = p_cap.add_run(caption_text)
        rc.font.name = "Times New Roman"
        rc.font.size = Pt(11.5)
        rc.bold = True
        rc.italic = True

        tbl = self.doc.add_table(rows=len(rows) + 1, cols=len(headers))
        self._place(tbl._tbl)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

        all_rows = [headers] + rows
        for r_idx, row_vals in enumerate(all_rows):
            row = tbl.rows[r_idx]
            for c_idx, val in enumerate(row_vals):
                cell = row.cells[c_idx]
                cell.text = ""
                set_cell_borders(cell)
                if r_idx == 0:
                    set_cell_shading(cell, "E2E8F0")
                elif r_idx % 2 == 0:
                    set_cell_shading(cell, "F8FAFC")
                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.line_spacing = 1.05
                p.paragraph_format.first_line_indent = Pt(0)
                p.paragraph_format.left_indent = Pt(0)
                p.paragraph_format.right_indent = Pt(0)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (r_idx == 0 or c_idx > 0) else WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(val)
                r.font.name = "Times New Roman"
                r.font.size = Pt(font_pt)
                if r_idx == 0:
                    r.bold = True
                cell.width = Inches(col_widths[c_idx])
        spacer = self.add_p("", space_before=0, space_after=4)
        return tbl


def verify_docx_toc_integrity(docx_path: Path) -> dict[str, int]:
    """Kiểm chứng XML của file DOCX không còn lỗi bookmark/trường tham chiếu trong Mục lục."""
    with zipfile.ZipFile(docx_path, "r") as zf:
        xml_data = zf.read("word/document.xml").decode("utf-8", errors="replace")

    bookmark_errors = xml_data.count("Error! Bookmark not defined")
    ref_errors = xml_data.count("Reference source not found")
    defined_toc = set(re.findall(r'w:name="(_Toc\d+)"', xml_data))
    referenced_toc = set(re.findall(r"PAGEREF\s+(_Toc\d+)", xml_data))
    missing_toc = referenced_toc - defined_toc

    stats = {
        "bookmark_errors": bookmark_errors,
        "ref_errors": ref_errors,
        "defined_toc_bookmarks": len(defined_toc),
        "referenced_toc_bookmarks": len(referenced_toc),
        "missing_toc_bookmarks": len(missing_toc),
    }
    if bookmark_errors > 0 or ref_errors > 0 or len(missing_toc) > 0:
        raise RuntimeError(
            f"Phát hiện lỗi Mục lục/Bookmark trong {docx_path.name}: {stats}"
        )
    return stats


def find_idx(doc, predicate):
    for i, p in enumerate(doc.paragraphs):
        if predicate(p):
            return i
    raise RuntimeError("Không tìm thấy mốc đoạn văn mong muốn trong file Word.")


def build_report():
    doc = docx.Document(str(DOCX_PATH))
    doc.core_properties.author = "Nhóm 11"
    doc.core_properties.last_modified_by = "Nhóm 11"
    format_cover_pages(doc)

    # Xác định các mốc cấu trúc chính của file mẫu
    idx_abbr = find_idx(doc, lambda p: p.text.strip() == "DANH MỤC TỪ VIẾT TẮT")
    idx_abs = find_idx(doc, lambda p: p.text.strip() == "TÓM TẮT ĐỒ ÁN")
    idx_intro = find_idx(doc, lambda p: p.text.strip() == "MỞ ĐẦU")
    idx_h1_list = [i for i, p in enumerate(doc.paragraphs) if p.style.name == "Heading 1"]
    if len(idx_h1_list) < 3:
        raise RuntimeError(f"Kỳ vọng 3 Heading 1 cho 3 chương, nhưng thấy {len(idx_h1_list)}")
    idx_c1, idx_c2, idx_c3 = idx_h1_list[0], idx_h1_list[1], idx_h1_list[2]
    idx_concl = find_idx(doc, lambda p: "KẾT LUẬN" in p.text.upper() and p.style.name == "Title")
    idx_refs = find_idx(doc, lambda p: "TÀI LIỆU THAM KHẢO" in p.text.upper() and p.style.name == "Title")

    # Chuẩn hóa tiêu đề 3 chương (bỏ tiền tố trùng lặp và bỏ nhãn template)
    def set_h1_title(idx: int, title: str):
        p = doc.paragraphs[idx]
        clear_paragraph_runs(p)
        r = p.add_run(title)
        r.font.name = "Times New Roman"
        r.font.size = Pt(14)
        r.bold = True

    set_h1_title(idx_c1, "TỔNG QUAN BÀI TOÁN & CÁC CÔNG NGHỆ LIÊN QUAN")
    set_h1_title(idx_c2, "PHƯƠNG PHÁP ÁP DỤNG CHO BÀI TOÁN")
    set_h1_title(idx_c3, "TRIỂN KHAI HỆ THỐNG, THỰC NGHIỆM & ĐÁNH GIÁ")

    # Xóa sạch nội dung cũ ở từng vùng và lấy anchor chèn mới (giữ nguyên sectPr)
    # Lưu ý xóa từ cuối lên đầu để index không bị dịch khi đọc
    clear_after(doc, idx_refs)
    anchor_concl = clear_between(doc, idx_concl, idx_refs)
    anchor_c3 = clear_between(doc, idx_c3, idx_concl)
    anchor_c2 = clear_between(doc, idx_c2, idx_c3)
    anchor_c1 = clear_between(doc, idx_c1, idx_c2)
    anchor_intro = clear_between(doc, idx_intro, idx_c1)
    anchor_abs = clear_between(doc, idx_abs, idx_intro)
    anchor_abbr = clear_between(doc, idx_abbr, idx_abs)

    # ==========================================================================
    # A. DANH MỤC TỪ VIẾT TẮT
    # ==========================================================================
    b_abbr = SectionBuilder(doc, anchor_abbr)
    b_abbr.add_table(
        "Bảng 0.1: Danh mục các thuật ngữ và từ viết tắt sử dụng trong báo cáo",
        ["Từ viết tắt", "Thuật ngữ tiếng Anh đầy đủ", "Giải thích ngắn gọn trong đồ án"],
        [
            ["ANN", "Approximate Nearest Neighbor", "Tìm kiếm láng giềng gần đúng trên không gian nhiều chiều"],
            ["AQE", "Adaptive Query Execution", "Cơ chế tối ưu hóa kế hoạch thực thi động trong Spark 3.x"],
            ["DAG", "Directed Acyclic Graph", "Đồ thị có hướng không chu trình biểu diễn chuỗi tác vụ Spark"],
            ["FAISS", "Facebook AI Similarity Search", "Thư viện lập chỉ mục và tìm kiếm tương đồng vector hiệu năng cao"],
            ["GIGO", "Garbage In, Garbage Out", "Nguyên lý chất lượng đầu ra phụ thuộc trực tiếp vào chất lượng dữ liệu đầu vào"],
            ["HDFS", "Hadoop Distributed File System", "Hệ thống tệp phân tán lưu trữ theo khối kích thước lớn"],
            ["HNSW", "Hierarchical Navigable Small World", "Cấu trúc đồ thị thế giới nhỏ phân cấp cho truy vấn ANN"],
            ["IQR", "Interquartile Range", "Khoảng tứ phân vị (Q3 − Q1) dùng phát hiện ngoại lai phân bố"],
            ["ITS", "Intelligent Transportation Systems", "Hệ thống Giao thông Thông minh"],
            ["IVF-PQ", "Inverted File with Product Quantization", "Chỉ mục tệp đảo kết hợp nén lượng tử hóa tích tiết kiệm RAM"],
            ["KNN", "K-Nearest Neighbors", "Thuật toán tìm k láng giềng gần nhất"],
            ["LSH", "Locality-Sensitive Hashing", "Băm nhạy cảm vị trí gom các điểm gần nhau vào cùng thùng băm"],
            ["NTZ", "Timestamp Without Time Zone", "Kiểu dấu thời gian không gắn múi giờ (TIMESTAMP_NTZ)"],
            ["OLS", "Ordinary Least Squares", "Phương pháp bình phương tối thiểu thông thường cho hồi quy tuyến tính"],
            ["OSMnx", "OpenStreetMap + NetworkX", "Thư viện trích xuất và phân tích đồ thị đường bộ từ OpenStreetMap"],
            ["RDD", "Resilient Distributed Dataset", "Tập dữ liệu phân tán có khả năng phục hồi trong bộ nhớ của Spark"],
            ["RSS", "Resident Set Size", "Bộ nhớ RAM vật lý thực tế tiến trình đang chiếm dụng"],
        ],
        [1.1, 2.5, 2.7],
        font_pt=10,
    )

    # ==========================================================================
    # B. TÓM TẮT ĐỒ ÁN
    # ==========================================================================
    b_abs = SectionBuilder(doc, anchor_abs)
    b_abs.add_p(
        "Sự gia tăng nhanh của dữ liệu cảm biến trong Hệ thống Giao thông Thông minh (ITS) đặt ra hai bài toán kỹ thuật chính về Dữ liệu lớn: (1) xử lý làm sạch chuỗi thời gian vận tốc quy mô hàng chục triệu bản ghi bị nhiễu nặng mà không gây tràn bộ nhớ đơn máy; và (2) truy vấn nhanh các mẫu hình ùn tắc lịch sử tương đồng trên không gian vector cửa sổ trượt. Đồ án của Nhóm 11 xây dựng một pipeline xử lý phân tán khép kín sử dụng Apache Spark (PySpark 3.5) kết hợp định dạng lưu trữ cột Apache Parquet (nén Snappy, phân vùng theo tháng), quy trình kiểm tra chất lượng và làm sạch GIGO, biểu diễn mạng lưới giao thông dạng đồ thị có hướng trọng số Gaussian G = (V, E, W), cùng đối chứng thực nghiệm hai tầng: hiệu năng hệ thống (Pandas vs. PySpark từ 1M đến 16,94M dòng) và thuật toán tìm kiếm tương đồng (Exact KNN vs. PySpark BucketedRandomProjectionLSH vs. FAISS HNSW)."
    )
    b_abs.add_p(
        "Kết quả thực nghiệm trên hai bộ dữ liệu chuẩn quốc tế METR-LA (7.094.304 dòng, 207 cảm biến) và PEMS-BAY (16.937.700 dòng, 325 cảm biến) cho thấy: lưu trữ Parquet chuẩn hóa lược đồ giúp giảm 3,2× đến 7,1× dung lượng đĩa; pipeline làm sạch GIGO trên PySpark khôi phục 24.254 điểm trên METR-LA và 868 điểm trên PEMS-BAY (loại 551.048 và 521 dòng không thể khôi phục, sạch 100% giá trị speed lỗi); PySpark duy trì thời gian xử lý ổn định 4,18 giây với 2.185 MiB RAM ở bài toán rolling mean 16,94 triệu dòng nơi Pandas chạm ngưỡng tràn RAM (> 3.217 MiB); và FAISS HNSW (M=32, efSearch=64) đạt tốc độ truy vấn 0,204 ms trên 6,28 triệu vector METR-LA (Recall@10 = 0,9965, nhanh hơn Exact KNN 113×) và 0,516 ms trên 16,92 triệu vector PEMS-BAY (Recall@10 = 0,9740, nhanh hơn Exact KNN 158×). Song song đó, đồ án trích xuất thành công đồ thị thực địa cụm Ngã tư Hàng Xanh TP.HCM (20 nút, 37 cung, σ = 626,83 m) kết hợp dữ liệu khí tượng Open-Meteo (90 ngày, 2.160 giờ) lên Web Dashboard Streamlit/Folium, đồng thời tuân thủ quy tắc phương pháp luận không ghép chéo hồi quy giữa thời tiết TP.HCM và dữ liệu California."
    )

    # ==========================================================================
    # C. PHẦN MỞ ĐẦU
    # ==========================================================================
    b0 = SectionBuilder(doc, anchor_intro)
    b0.add_p("1. Bối cảnh và Tính cấp thiết của Đề tài", bold=True, space_before=6)
    b0.add_p(
        "Quá trình đô thị hóa nhanh tại các đô thị lớn trên thế giới và tại Việt Nam, đặc biệt là Thành phố Hồ Chí Minh, đang tạo áp lực ngày càng lớn lên hạ tầng giao thông đường bộ. Tình trạng ùn tắc kéo dài, tai nạn giao thông và sự lãng phí nhiên liệu đang gây ra những thiệt hại kinh tế nghiêm trọng mỗi năm. Nhằm nâng cao hiệu quả điều phối, các Hệ thống Giao thông Thông minh (Intelligent Transportation Systems - ITS) hiện đại đẩy mạnh triển khai mạng lưới cảm biến đo đếm tự động (Loop Detectors, Camera AI, thiết bị GPS hành trình) dày đặc trên các trục đường huyết mạch."
    )
    b0.add_p(
        "Các cảm biến liên tục ghi nhận vận tốc và lưu lượng dòng xe theo chu kỳ 5 phút/lần, sinh ra khối lượng dữ liệu khổng lồ, cập nhật liên tục và biến thiên phức tạp trên cấu trúc đồ thị mạng đường. Tuy nhiên, việc khai thác khối dữ liệu này đối mặt với bốn thách thức kỹ thuật lớn:"
    )
    b0.add_bullet(
        "Nút thắt cổ chai về tài nguyên bộ nhớ",
        "Các công cụ phân tích đơn máy như Python Pandas hay NumPy phụ thuộc hoàn toàn vào RAM vật lý một trạm. Khi dữ liệu tăng lên hàng chục triệu bản ghi (METR-LA: 7,09 triệu dòng; PEMS-BAY: 16,94 triệu dòng), các phép toán xoay trục, nhóm và cửa sổ trượt nhanh chóng gây tràn bộ nhớ (Out-of-Memory).",
    )
    b0.add_bullet(
        "Nghẽn tính toán trong tìm kiếm trạng thái tương đồng",
        "Thuật toán tìm kiếm láng giềng chính xác (Exact KNN) có độ phức tạp O(N · d) cho mỗi truy vấn. Khi N đạt quy mô triệu vector cửa sổ trượt không–thời gian, độ trễ vét cạn tăng tuyến tính và không đáp ứng được yêu cầu phản hồi dưới mili-giây trong ITS.",
    )
    b0.add_bullet(
        "Nhiễu loạn cảm biến và nguyên lý GIGO",
        "Dữ liệu cảm biến thực tế luôn lẫn nhiều giá trị rác như 0.0 (mất nguồn/mất kết nối), NaN hoặc ngoại lai vật lý. Theo nguyên lý GIGO (Garbage In, Garbage Out), nếu không kiểm tra và xử lý bằng nội suy chuẩn xác, mọi phép đo khoảng cách và phân tích sau đó đều sai lệch.",
    )
    b0.add_bullet(
        "Khoảng cách giữa nghiên cứu chuẩn quốc tế và thực tiễn tại Việt Nam",
        "Đa số công trình chỉ benchmark trên dữ liệu cao tốc Mỹ mà thiếu kiểm chứng cấu trúc đồ thị đô thị thực tế tại Việt Nam kết hợp bối cảnh thời tiết mưa ngập nhiệt đới.",
    )
    b0.add_p(
        "Xuất phát từ nhu cầu trên, đề tài “Xây dựng pipeline xử lý dữ liệu lớn mạng lưới giao thông trên cấu trúc đồ thị không–thời gian bằng Apache Spark và kỹ thuật tìm kiếm láng giềng gần đúng (LSH/ANN): Thực nghiệm đối chứng trên METR-LA/PEMS-BAY và ứng dụng phân tích tại TP.HCM kết hợp thời tiết” được triển khai."
    )

    b0.add_p("2. Mục tiêu nghiên cứu cụ thể", bold=True, space_before=6)
    b0.add_bullet("Mục tiêu 1 - Pipeline Phân tán & Lưu trữ Cột", "Xây dựng quy trình Apache Spark (PySpark) kết hợp Parquet (Snappy) phân vùng theo year_month, tối ưu dung lượng đĩa 3,2× – 7,1× và hỗ trợ predicate pushdown.")
    b0.add_bullet("Mục tiêu 2 - Kiểm tra chất lượng & Tiền xử lý GIGO", "Đánh giá tỷ lệ 0.0/NaN/ngoại lai vật lý/IQR trên 24 triệu ô dữ liệu và thiết lập nội suy tuyến tính có chặn và kiểm soát khoảng thiếu trên lưới 5 phút.")
    b0.add_bullet("Mục tiêu 3 - Đối chứng Hiệu năng Pandas vs. PySpark (từ 1M đến 17M dòng)", "Đo đạc khách quan Wall-clock Time, Peak RAM và Speedup để định lượng điểm gãy OOM của Pandas và điểm đảo chiều quy mô của Spark.")
    b0.add_bullet("Mục tiêu 4 - Đối chứng Tìm kiếm Tương đồng (KNN vs. LSH vs. ANN FAISS)", "Phân tích đánh đổi Recall@10, Query Latency (ms), tỷ lệ ứng viên và dung lượng chỉ mục trên quy mô hàng trăm nghìn đến hàng triệu vector.")
    b0.add_bullet("Mục tiêu 5 - Case Study TP.HCM & Web Dashboard", "Trích xuất đồ thị có hướng G = (V, E, W) cụm Ngã tư Hàng Xanh (20 nút, 37 cung), tích hợp chuỗi thời tiết Open-Meteo (2.160 giờ) lên Web Dashboard Streamlit/Folium.")

    b0.add_p("3. Đối tượng, Phạm vi và Phương pháp Nghiên cứu", bold=True, space_before=6)
    b0.add_p(
        "Đối tượng nghiên cứu gồm chuỗi thời gian giao thông đa biến trên đồ thị không–thời gian, kiến trúc phân tán Apache Spark (RDD, DataFrame DAG, Catalyst, Tungsten), lưu trữ cột Parquet, các giải thuật LSH/HNSW/IVF-PQ, và mạng lưới đường đô thị OSMnx kết hợp dữ liệu khí tượng Open-Meteo."
    )
    b0.add_p(
        "Phạm vi thực nghiệm gồm hai tập cảm biến chuẩn quốc tế METR-LA (7.094.304 dòng, 207 cảm biến) và PEMS-BAY (16.937.700 dòng, 325 cảm biến) [16], cùng Case Study khu vực Ngã tư Hàng Xanh (bán kính khảo sát 1.000 m trích xuất từ OpenStreetMap [18], rút gọn 20 nút giao trọng điểm HX_01–HX_20 và 37 cung đường E_01–E_37 trên 6 trục chính; nút biên HX_20 ở 1.117,4 m) và 90 ngày (2.160 giờ) thời tiết từ API Open-Meteo [17]. Về ranh giới phương pháp, đề tài tập trung xây dựng pipeline xử lý dữ liệu lớn phân tán trên Apache Spark/Parquet [19], [20] và thực nghiệm tìm kiếm tương đồng quy mô lớn (Exact KNN/LSH/ANN FAISS), không huấn luyện mô hình học sâu dự báo lưu lượng/tốc độ (ST-GNN/LSTM) theo đúng định hướng đã thống nhất với Giảng viên hướng dẫn tại Buổi 8; thay vào đó, dữ liệu sạch chuẩn lược đồ và ma trận trọng số đồ thị Gaussian được bàn giao làm đầu vào sẵn sàng cho các nghiên cứu dự báo tiếp theo."
    )

    # ==========================================================================
    # D. CHƯƠNG 1. TỔNG QUAN BÀI TOÁN & CÁC CÔNG NGHỆ LIÊN QUAN
    # ==========================================================================
    b1 = SectionBuilder(doc, anchor_c1)
    b1.add_p(
        "Chương 1 trình bày tổng quan về bài toán xử lý dữ liệu lớn trong Hệ thống Giao thông Thông minh (ITS), phân tích bản chất 5 đặc trưng Big Data của chuỗi thời gian giao thông gắn trên cấu trúc đồ thị không–thời gian, mô tả kiến trúc hệ thống đề xuất, khảo sát 5 công trình nghiên cứu và công nghệ liên quan, đồng thời xác định 3 khoảng trống nghiên cứu (Research Gap) làm cơ sở triển khai đề tài."
    )

    b1.add_heading("Bối cảnh Giao thông Thông minh & Đặc trưng 5V Big Data", level=2)
    b1.add_p(
        "Tại các đô thị lớn hiện nay, quản lý hạ tầng giao thông đường bộ gắn chặt với bài toán thu thập và phân tích dữ liệu vận hành theo thời gian thực. Mạng lưới cảm biến vòng từ (inductive loop detectors), camera nhận dạng và thiết bị định vị GPS hành trình thu nhận liên tục vận tốc trung bình, lưu lượng và mật độ dòng xe tại hàng trăm nút giao theo chu kỳ 5 phút/lần. Khối dữ liệu này hội tụ đầy đủ 5 đặc trưng cơ bản của Dữ liệu lớn (5V Big Data):"
    )
    b1.add_bullet(
        "Volume (Dung lượng lớn)",
        "Hai tập benchmark chuẩn quốc tế trong đồ án gồm METR-LA (207 cảm biến × 34.272 mốc thời gian = 7.094.304 bản ghi trong 4 tháng) và PEMS-BAY (325 cảm biến × 52.116 mốc = 16.937.700 bản ghi trong 6 tháng). Tổng khối lượng 24.032.004 bản ghi ở dạng bảng dài vượt quá vùng thao tác an toàn của các công cụ đơn máy khi thực hiện xoay trục, nhóm đa chiều và tính cửa sổ trượt.",
    )
    b1.add_bullet(
        "Velocity (Tốc độ cập nhật & Yêu cầu trễ thấp)",
        "Dữ liệu được sinh ra đều đặn mỗi 5 phút (12 bước/giờ). Hệ thống điều phối ITS đòi hỏi vừa xử lý được các lô dữ liệu tích lũy hàng chục triệu dòng, vừa truy vấn tìm kiếm trạng thái kẹt xe lịch sử tương đồng trên cửa sổ trượt 60 phút trong thời gian dưới 1 mili-giây.",
    )
    b1.add_bullet(
        "Variety (Đa dạng nguồn & Cấu trúc dữ liệu)",
        "Đồ án dung hợp 4 dạng dữ liệu khác nhau: (i) bảng chuỗi thời gian vận tốc đa biến (từ CSV dạng rộng sang Parquet dạng dài phân vùng); (ii) cấu trúc đồ thị có hướng G = (V, E, W) (GraphML, danh sách nút/cạnh OSMnx, ma trận trọng số Gaussian); (iii) dữ liệu bán cấu trúc JSON REST API khí tượng (Open-Meteo); và (iv) chỉ mục vector dày đặc trong không gian R¹².",
    )
    b1.add_bullet(
        "Veracity (Tính chân thực & Nguyên lý GIGO)",
        "Dữ liệu cảm biến thực địa chịu ảnh hưởng nặng bởi lỗi mất nguồn, đứt truyền dẫn hoặc sai số thiết bị. Kết quả kiểm tra sơ bộ cho thấy METR-LA chứa tới 575.302 ô giá trị 0.0 (8,11% tổng số ô), vốn là tín hiệu mất kết nối chứ không phải vận tốc thật, trong khi PEMS-BAY ghi nhận 521 ô 0.0 và 868 ngoại lai vật lý (> 80 mph). Theo nguyên lý GIGO, nếu bỏ qua bước kiểm tra và nội suy đúng quy cách, toàn bộ vector cửa sổ trượt và khoảng cách Euclid sẽ bị bóp méo.",
    )
    b1.add_bullet(
        "Value (Giá trị khoa học & Thực tiễn)",
        "Thông qua kết hợp PySpark/Parquet, tìm kiếm láng giềng gần đúng (LSH/ANN) và trực quan hóa đồ thị thực địa Ngã tư Hàng Xanh (TP.HCM), hệ thống giúp định lượng ngưỡng đảo chiều quy mô từ đơn máy sang phân tán, rút ngắn độ trễ tìm kiếm hàng chục lần và cung cấp công cụ GIS trực quan cho quản lý đô thị.",
    )

    b1.add_table(
        "Bảng 1.1: Tổng hợp đặc trưng 5V và thông số kỹ thuật 4 nguồn dữ liệu thực nghiệm",
        ["Nguồn dữ liệu", "Vai trò trong 5V", "Quy mô & Tần suất", "Đặc điểm cấu trúc / Chất lượng"],
        [
            ["METR-LA (Zenodo 5146275 [16])", "Volume, Velocity, Veracity", "207 nút · 34.272 mốc (5 phút) · 7.094.304 dòng", "CSV 69,4 MiB → Parquet 9,8 MiB (7,1×); 8,11% giá trị 0.0 (mất tín hiệu)"],
            ["PEMS-BAY (Zenodo 5146275 [16])", "Volume, Velocity, Veracity", "325 nút · 52.116 mốc (5 phút) · 16.937.700 dòng", "CSV 81,8 MiB → Parquet 25,4 MiB (3,2×); sạch 99,99%, 868 ngoại lai > 80 mph, 1 giờ khuyết DST"],
            ["Đồ thị Hàng Xanh (OSMnx / OSM [18])", "Variety, Value", "20 nút (HX_01–HX_20) · 37 cung đường (12,71 km)", "Đồ thị có hướng UTM 48N, 9 cung một chiều, σ = 626,83 m, ma trận Gaussian 33,8% khác 0"],
            ["Khí tượng Open-Meteo [17]", "Variety, Velocity, Value", "90 ngày (16/08–13/11/2026) · 2.160 giờ", "JSON REST API 4 biến mưa/nhiệt độ/ẩm/gió; 898 giờ có mưa (41,6%), bối cảnh GIS TP.HCM"],
        ],
        [1.45, 1.15, 1.65, 2.05],
        font_pt=8.5,
    )

    b1.add_heading("Kiến trúc Tổng thể Pipeline Dữ liệu Lớn", level=2)
    b1.add_p(
        "Để đáp ứng yêu cầu vừa xử lý hàng chục triệu bản ghi phân tán vừa hỗ trợ tìm kiếm vector độ trễ thấp và trực quan hóa đô thị TP.HCM, Nhóm 11 thiết kế kiến trúc hệ thống gồm 3 tầng xử lý như minh họa ở Hình 1.1:"
    )
    b1.add_bullet(
        "Tầng 1 - Thu thập và Chuẩn hóa Đa nguồn (Data Ingestion)",
        "Tách biệt rõ nguồn benchmark quy mô lớn (METR-LA, PEMS-BAY từ Zenodo) và nguồn Case Study TP.HCM (OSMnx trích xuất bán kính 1.000 m quanh Ngã tư Hàng Xanh; Open-Meteo lấy chuỗi thời tiết 90 ngày theo múi giờ Asia/Ho_Chi_Minh). Dữ liệu giao thông được chuyển đổi sang Parquet không nén partition để kiểm thử cục bộ và Parquet long-format phân vùng theo year_month nén Snappy theo lược đồ chuẩn 6 cột.",
    )
    b1.add_bullet(
        "Tầng 2 - Tiền xử lý Phân tán GIGO & Vector hóa trên Apache Spark",
        "Thực thi hoàn toàn bằng Spark SQL DataFrame API và Window Functions: kiểm tra tỷ lệ zero sentinel/NaN/ngoại lai vật lý/IQR, làm sạch GIGO bằng nội suy tuyến tính có chặn và kiểm soát khoảng thiếu trên lưới 5 phút, sau đó tạo vector cửa sổ trượt 12 mốc cách nhau 5 phút (span 55 phút, R¹²) và xuất qua Parquet trung gian tránh quá tải heap JVM.",
    )
    b1.add_bullet(
        "Tầng 3 - Hai nhánh Thực nghiệm Đối chứng & Trực quan hóa (3A & 3B)",
        "Nhánh 3A đo kiểm tài nguyên cô lập (Wall-clock Time, Peak RAM, Speedup) giữa Pandas vs. PySpark qua các mốc quy mô từ 1M đến 17M dòng và đối chứng thuật toán tìm kiếm tương đồng Exact KNN vs. Spark BRP-LSH vs. FAISS HNSW. Nhánh 3B kiểm chứng GIS 15 tiêu chí đồ thị Hàng Xanh, đối chiếu thực địa 9 cung một chiều, tích hợp bối cảnh khí tượng Open-Meteo và hiển thị toàn bộ trên Web Dashboard Streamlit/Folium và không ghép hồi quy OLS chéo khu vực địa lý.",
    )

    b1.add_figure(FIG_1_1, "Hình 1.1: Kiến trúc tổng thể Pipeline xử lý dữ liệu lớn giao thông đồ thị không–thời gian", width_in=6.1)

    b1.add_table(
        "Bảng 1.2: Ánh xạ các phân hệ kiến trúc trên kho lưu trữ mã nguồn Nhóm 11",
        ["Thư mục", "Thành phần & Kịch bản chính", "Vai trò trong Pipeline", "Thành viên phụ trách chính"],
        [
            ["01_data_ingestion/", "Tải Zenodo, trích xuất đồ thị Hàng Xanh, API Open-Meteo, kiểm tra chất lượng GIGO", "Tầng 1 - Data Ingestion & Audit", "Phạm Thành Trung & Trần Hoàng Hôn"],
            ["02_pyspark_gigo/", "spark_env_check.py, chuẩn hóa lược đồ Parquet, spark_tuning.py, GIGO", "Tầng 2 - Spark Storage & Preprocessing", "Nguyễn Duy Khang & Phạm Thành Trung"],
            ["03_benchmarks_similarity/", "benchmark_profiler.py, Pandas vs. Spark 1M–17M, KNN vs. LSH vs. FAISS", "Tầng 3A - Benchmarking & ANN Search", "Vũ Văn Duy & Nguyễn Duy Khang"],
            ["04_hcm_dashboard/", "build_gis_inspection_map.py, kiểm chứng thực địa, Streamlit Multi-page App", "Tầng 3B - GIS TP.HCM & Web Dashboard", "Vũ Văn Duy & Trần Hoàng Hôn"],
            ["01 Quyển/ & 02 Trình bày/", "Quyển báo cáo (Chương 1–3), tài liệu tham khảo và slide trình bày", "Báo cáo & Trình bày", "Trần Hoàng Hôn (+ cả nhóm)"],
        ],
        [1.35, 2.25, 1.45, 1.25],
        font_pt=8.3,
    )

    b1.add_heading("Khảo sát Nghiên cứu & Công nghệ Liên quan", level=2)
    b1.add_p(
        "Để làm rõ cơ sở lý thuyết và vị trí đóng góp của đề tài, mục này khảo sát 5 công trình nghiên cứu và công nghệ tiêu biểu tương ứng với bốn thành phần kiến trúc của hệ thống:"
    )
    b1.add_bullet(
        "1. Chuẩn hóa dữ liệu đồ thị giao thông không–thời gian - Li et al. (ICLR 2018) [1]",
        "Trong công trình Diffusion Convolutional Recurrent Neural Network: Data-Driven Traffic Forecasting, Li và cộng sự đặt nền móng biểu diễn mạng lưới đường bộ thành đồ thị có hướng G = (V, E, W), trong đó trọng số liên thông được xác định qua hàm nhân Gaussian trên khoảng cách ngắn nhất mạng lưới. Nhóm tác giả cũng công bố hai bộ benchmark chuẩn quốc tế METR-LA (207 cảm biến) và PEMS-BAY (325 cảm biến). Tuy nhiên, công trình lưu dữ liệu ở định dạng nhị phân HDF5/Pickle phục vụ huấn luyện GPU đơn máy, thiếu cơ chế phân vùng lưu trữ cột cho xử lý phân tán và chưa đánh giá bài toán tìm kiếm láng giềng trạng thái ùn tắc ở quy mô hàng chục triệu vector.",
    )
    b1.add_bullet(
        "2. Điện toán phân tán trong bộ nhớ - Zaharia et al. (Communications of the ACM, 2016) [2]",
        "Công trình nền tảng Apache Spark: A Unified Engine for Big Data Processing chứng minh hiệu quả cao hơn rõ rệt của trừu tượng RDD (Resilient Distributed Datasets), đồ thị thực thi DAG, đánh giá lười (lazy evaluation) so với mô hình Hadoop MapReduce ghi đĩa cứng liên tục sau mỗi pha Map/Reduce. Công trình cung cấp nền tảng hạ tầng giúp Nhóm 11 thiết kế pipeline PySpark 3.5 kết hợp bộ tối ưu hóa Catalyst, động cơ Tungsten và Apache Parquet nén Snappy (thuộc Spark SQL, Armbrust et al. [8]), khắc phục tình trạng tràn RAM trên máy đơn trên các phép toán cửa sổ trượt 1M–17M dòng.",
    )
    b1.add_bullet(
        "3. Lý thuyết băm nhạy cảm vị trí - Indyk & Motwani (ACM STOC 1998) [3]",
        "Indyk và Motwani đề xuất họ hàm băm (r₁, r₂, p₁, p₂)-sensitive để phá vỡ 'lời nguyền số chiều' trong bài toán tìm kiếm láng giềng gần nhất gần đúng. Bằng cơ chế khuếch đại AND/OR trên các bảng băm độc lập, LSH giúp giảm độ phức tạp truy vấn từ tuyến tính O(N·d) xuống dưới tuyến tính O(d·N^ρ) với cận xác suất đảm bảo. Đề tài kế thừa nền tảng này để kiểm chứng giới hạn thực tế của cài đặt BucketedRandomProjectionLSH (chỉ có khuếch đại OR) trong thư viện Spark MLlib trên không gian cửa sổ trượt 12 chiều.",
    )
    b1.add_bullet(
        "4. Tìm kiếm tương đồng vector hiệu năng cao - Johnson, Douze & Jégou (IEEE TBD 2021) [4]",
        "Công trình Billion-Scale Similarity Search with GPUs giới thiệu thư viện FAISS với thuật toán k-selection WarpSelect, tìm kiếm chính xác bằng phép nhân ma trận trên GPU và chỉ mục Inverted File kết hợp Product Quantization (IVF-PQ) tối ưu bộ nhớ trên GPU. Đồ thị thế giới nhỏ phân cấp (HNSW) do Malkov & Yashunin [14] đề xuất và được tích hợp vào FAISS ở các phiên bản sau. Trong đồ án, FAISS vừa đóng vai trò chuẩn đối chứng vàng (sau khi khắc phục sai số triệt tiêu float32 bằng tinh lọc float64), vừa cung cấp động cơ HNSW (theo [14]) đạt độ trễ thực nghiệm dưới 0,2 ms trên quy mô hàng triệu vector.",
    )
    b1.add_bullet(
        "5. Mô hình hóa đồ thị đường bộ đô thị - Boeing (Elsevier CEUS 2017) [5]",
        "Thư viện OSMnx của Geoff Boeing cho phép tải tự động mạng lưới đường bộ từ OpenStreetMap dưới dạng MultiDiGraph của NetworkX, bảo toàn hình học phẳng (hệ chiếu UTM), thuộc tính chiều dài, cấp đường và chiều lưu thông một chiều/hai chiều, đồng thời hỗ trợ đơn giản hóa topo giao lộ. Tuy nhiên, đồ thị OSMnx là cấu trúc tĩnh; Nhóm 11 mở rộng bằng cách kết hợp đồ thị thực địa cụm Ngã tư Hàng Xanh (20 nút, 37 cung) với chuỗi thời tiết động từ Open-Meteo trên Dashboard GIS tương tác.",
    )

    b1.add_table(
        "Bảng 1.3: Tổng hợp so sánh các công trình nghiên cứu liên quan & Khoảng trống nghiên cứu",
        ["Tiêu chí đối chiếu", "Li et al. (2018) [1]", "Zaharia et al. (2016) [2]", "Indyk & Motwani [3]", "Johnson et al. (2021) [4]", "Boeing (2017) [5]", "Đề tài Nhóm 11 (2026)"],
        [
            ["Trọng tâm", "Dự báo DCRNN", "Hạ tầng Spark", "Lý thuyết LSH", "Chỉ mục FAISS", "Đồ thị OSMnx", "Pipeline Big Data + LSH/ANN + TP.HCM"],
            ["Quy mô", "7M – 17M dòng", "Petabytes", "Vector đa chiều", "Hàng tỷ vector", "Đồ thị đô thị", "từ 1M đến 17M dòng & 20 nút HCM"],
            ["Lưu trữ", "HDF5 / Pickle", "RDD [2]; Parquet [8]", "RAM thuần", "IVF-PQ (GPU)", "GraphML", "Parquet phân vùng year_month"],
            ["Phân tán", "Không", "Có (cụm Spark)", "Không", "Đơn node CPU/GPU", "Không", "PySpark đa lõi + Arrow"],
            ["Tìm kiếm", "Không", "Không", "LSH lý thuyết", "IVF-PQ (GPU)", "Không", "Đối chứng KNN vs. LSH vs. FAISS"],
            ["Thực địa VN", "Không (Mỹ)", "Không", "Không", "Không", "Không", "Case Study Ngã tư Hàng Xanh"],
        ],
        [0.95, 0.85, 0.85, 0.85, 0.90, 0.80, 1.10],
        font_pt=8.4,
    )

    b1.add_heading("Khoảng trống Nghiên cứu (Research Gap) & Mục tiêu Đề tài", level=2)
    b1.add_p(
        "Đối chiếu ma trận khảo sát ở Bảng 1.3 cho thấy ba khoảng trống thực tiễn và học thuật rõ rệt mà đề tài tập trung giải quyết:"
    )
    b1.add_bullet(
        "Khoảng trống 1 - Thiếu chuẩn hóa tầng dữ liệu lớn và kiểm chứng điểm gãy OOM đơn máy",
        "Đa số bài toán khai phá METR-LA/PEMS-BAY hiện nay nạp trực tiếp CSV/HDF5 vào Pandas hoặc NumPy, bỏ qua bước phân vùng cột Parquet và thiếu phép đo định lượng chính xác ngưỡng tràn bộ nhớ ở quy mô chục triệu bản ghi. Đề tài chuẩn hóa lược đồ Parquet 6 cột (TIMESTAMP_NTZ), nén Snappy giảm 3,2×–7,1× dung lượng và xây dựng module benchmark_profiler.py đo cô lập điểm đảo chiều quy mô.",
    )
    b1.add_bullet(
        "Khoảng trống 2 - Thiếu đối chứng thực nghiệm LSH phân tán vs. ANN đồ thị trên chuỗi thời gian giao thông",
        "Chưa có đối chiếu có hệ thống giải thích vì sao Spark BucketedRandomProjectionLSH bộc lộ giới hạn trên vector 12 chiều (chỉ dùng khuếch đại OR, chi phí job theo từng truy vấn) khi đặt cạnh FAISS HNSW và Exact KNN. Đề tài đo đầy đủ bộ ba Recall@10, Query Latency (mean/p50/p95), tỷ lệ ứng viên và Index RAM, đồng thời xử lý triệt tiêu số học float32.",
    )
    b1.add_bullet(
        "Khoảng trống 3 - Thiếu chuyển giao bài toán đồ thị giao thông gắn bối cảnh TP.HCM đúng phương pháp luận",
        "Nhiều đề tài minh họa tại Việt Nam mắc lỗi ghép chéo dữ liệu thời tiết địa phương với chuỗi tốc độ cảm biến ở nước ngoài để chạy hồi quy OLS. Nhóm 11 trích xuất thực địa đồ thị Hàng Xanh (20 nút, 37 cung) kết hợp 90 ngày mưa Open-Meteo lên Web Dashboard GIS, nhưng tuân thủ nguyên tắc đồng bộ không–thời gian và không chạy OLS chéo vùng.",
    )

    b1.add_table(
        "Bảng 1.4: Ma trận ánh xạ Khoảng trống nghiên cứu, Giải pháp kỹ thuật và Chỉ tiêu nghiệm thu",
        ["Khoảng trống (Gap)", "Giải pháp kỹ thuật trong Đề tài", "Chỉ tiêu định lượng / Sản phẩm kiểm chứng"],
        [
            ["Gap 1: Tràn RAM đơn máy & nhiễu GIGO", "Parquet phân vùng year_month + PySpark Window GIGO + Parquet trung gian", "Nén đĩa 3,2×–7,1×; PySpark ổn định tại 16,94M dòng khi Pandas mem_limit"],
            ["Gap 2: Nghẽn tìm kiếm Exact KNN O(N·d)", "Đối chứng Exact KNN (Flat fp32 + refine fp64) vs. Spark BRP-LSH vs. FAISS HNSW/IVF (M=32)", "FAISS HNSW đạt 0,148 ms (35×) ở 1,41M; đạt 0,204 ms (113×) trên 6,28M & 0,516 ms (158×) trên 16,92M (Recall@10 = 0,974–0,997)"],
            ["Gap 3: Thiếu kiểm chứng TP.HCM & chuẩn OLS", "Đồ thị OSMnx Hàng Xanh + Open-Meteo + Web Dashboard Streamlit/Folium", "19/20 tiêu chí GIS PASS (14/15 Hàng Xanh + 5/5 METR-LA, 0 FAIL), 9 cung một chiều khớp thực địa, cách ly OLS"],
        ],
        [1.75, 2.25, 2.30],
        font_pt=8.4,
    )
    b1.add_p(
        "Tuyên bố ranh giới phạm vi thực hiện: Bám sát mục tiêu cốt lõi của học phần Phân tích dữ liệu lớn và thống nhất với Giảng viên hướng dẫn tại Buổi 8, phạm vi đề tài là xây dựng pipeline xử lý dữ liệu lớn phân tán trên Apache Spark/Parquet [19], [20], kiểm chứng GIGO và thực nghiệm đối chứng tìm kiếm tương đồng quy mô lớn (LSH/ANN), không huấn luyện mô hình học sâu dự báo lưu lượng/tốc độ (ST-GNN/LSTM). Toàn bộ sản phẩm dữ liệu sạch Parquet và đồ thị trọng số Gaussian được chuẩn hóa để sẵn sàng tích hợp vào các mô hình dự báo ở giai đoạn mở rộng."
    )

    b1.add_heading("Bố cục Quyển Báo cáo", level=2)
    b1.add_p(
        "Quyển báo cáo gồm Phần Mở đầu, 3 Chương nội dung chính, Phần Kết luận và Danh mục Tài liệu tham khảo. Chương 1 trình bày bối cảnh bài toán giao thông trên dữ liệu lớn, đặc trưng 5V, kiến trúc pipeline 3 tầng, khảo sát các công trình liên quan và xác định khoảng trống nghiên cứu. Chương 2 trình bày cơ sở lý thuyết về Apache Spark, lưu trữ cột Parquet, tiền xử lý GIGO, mô hình đồ thị không–thời gian G = (V, E, W), các thuật toán tìm kiếm láng giềng (Exact KNN, LSH, IVF-PQ, HNSW) và nguyên tắc đồng bộ cho hồi quy OLS. Chương 3 mô tả dữ liệu, cấu hình hạ tầng, tinh chỉnh Spark và phân tích kết quả 4 kịch bản thực nghiệm cùng Web Dashboard. Cuối cùng là phần Kết luận, đánh giá hạn chế và hướng phát triển."
    )

    # ==========================================================================
    # E. CHƯƠNG 2. PHƯƠNG PHÁP ÁP DỤNG CHO BÀI TOÁN (> 13 TRANG)
    # ==========================================================================
    b2 = SectionBuilder(doc, anchor_c2)
    b2.add_p(
        "Chương 2 trình bày chuyên sâu cơ sở lý thuyết, kiến trúc kỹ thuật và hệ thống công thức toán học làm nền tảng cho toàn bộ pipeline của đề tài, gồm 5 nội dung chính: (1) kiến trúc tính toán phân tán Apache Spark và lưu trữ cột Parquet; (2) nguyên lý GIGO và toán học tiền xử lý chuỗi thời gian; (3) biểu diễn mạng đường bộ dạng đồ thị có hướng trọng số Gaussian G = (V, E, W); (4) cơ sở toán học bài toán tìm kiếm láng giềng quy mô lớn (Exact KNN, LSH, FAISS IVF-PQ và HNSW); và (5) hồi quy tuyến tính đa biến OLS kèm nguyên tắc đồng bộ không–thời gian."
    )

    # --- 2.1 ---
    b2.add_heading("Kiến trúc Tính toán Phân tán Apache Spark và Lưu trữ Cột Parquet", level=2)

    b2.add_heading("Từ mô hình MapReduce đến mô hình tính toán trong bộ nhớ", level=3)
    b2.add_p(
        "Mô hình lập trình phân tán MapReduce (Dean & Ghemawat [6]) biểu diễn một tác vụ xử lý dữ liệu lớn thông qua hai hàm thuần túy do người dùng định nghĩa: map biến đổi từng bản ghi đầu vào thành danh sách cặp khóa–giá trị trung gian, và reduce tổng hợp toàn bộ giá trị có cùng khóa sau pha Shuffle & Sort qua mạng:"
    )
    b2.add_equation("map: (k₁, v₁) → list(k₂, v₂), reduce: (k₂, list(v₂)) → list(v₂)")
    b2.add_p(
        "Công trình [6] sử dụng hệ thống tệp Google File System (GFS) với khối cố định 64 MB; dạng reduce tổng quát list(v₃) là cách Apache Hadoop mở rộng kiểu giá trị đầu ra. Hệ thống tệp phân tán đi kèm Hadoop là HDFS, chia tệp thành các khối cố định (mặc định 128 MB), nhân bản mỗi khối 3 lần trên các DataNode và quản lý siêu dữ liệu tập trung trên NameNode nhằm hỗ trợ nguyên tắc đưa tính toán đến gần dữ liệu (data locality). Tuy nhiên, hạn chế chính của MapReduce đối với pipeline chuỗi thời gian giao thông là mọi kết quả trung gian giữa hai job liên tiếp đều phải tuần tự hóa và ghi xuống đĩa phân tán. Một chuỗi xử lý gồm đọc dữ liệu thô, xoay trục (unpivot), kiểm tra và làm sạch GIGO, tính cửa sổ trượt 12 bước và băm LSH nếu chạy bằng MapReduce sẽ phát sinh hàng loạt chu kỳ đọc–ghi đĩa, khiến chi phí I/O áp đảo hoàn toàn thời gian tính toán CPU."
    )
    b2.add_p(
        "Apache Spark (Zaharia et al. [2], [7]) giảm đáng kể nút thắt I/O này nhờ cấu trúc trừu tượng RDD (Resilient Distributed Dataset), tức tập dữ liệu bất biến được phân hoạch thành nhiều partition và cho phép lưu trữ trực tiếp trong RAM giữa các bước tính toán. Thay vì nhân bản dữ liệu trung gian để chịu lỗi, RDD lưu giữ đồ thị dòng dõi (lineage) ghi nhận chuỗi biến đổi tạo nên nó; khi một partition gặp sự cố, Spark chỉ tính lại đúng phân hoạch bị mất từ dữ liệu gốc hoặc checkpoint trước đó."
    )

    b2.add_heading("Đồ thị thực thi DAG, phụ thuộc hẹp/rộng và ranh giới Stage", level=3)
    b2.add_p(
        "Các phép toán trên RDD và DataFrame của Spark được phân chia rõ rệt thành hai nhóm dựa trên cơ chế đánh giá lười (Lazy Evaluation):"
    )
    b2.add_bullet("Biến đổi (Transformations)", "Các phép như select, filter, withColumn, map, partitionBy chỉ ghi nhận nút phép toán vào kế hoạch logic mà chưa thực thi ngay.")
    b2.add_bullet("Hành động (Actions)", "Các phép như count, collect, write.parquet mới kích hoạt bộ lập lịch DAGScheduler biên dịch toàn bộ chuỗi biến đổi thành đồ thị có hướng không chu trình (DAG) và gửi tác vụ xuống Executor.")
    b2.add_p(
        "Dựa vào mối quan hệ dữ liệu giữa các partition, DAGScheduler phân loại cạnh phụ thuộc để chia DAG thành các Stage tại mỗi ranh giới trao đổi mạng:"
    )
    b2.add_bullet("Phụ thuộc hẹp (Narrow Dependency)", "Mỗi partition cha chỉ cung cấp dữ liệu cho tối đa một partition con (ví dụ lọc điều kiện, nhân hệ số chuẩn hóa). Các phép này được gộp ống (pipelining) trong cùng một tác vụ trên RAM mà không cần truyền qua mạng.")
    b2.add_bullet("Phụ thuộc rộng (Wide Dependency)", "Một partition con phụ thuộc vào nhiều partition cha (ví dụ groupBy, join không đồng phân hoạch, Window.partitionBy). Tại đây bắt buộc phải thực hiện pha Shuffle qua mạng và đánh dấu ranh giới kết thúc một Stage.")
    b2.add_p("Bỏ qua chi phí lập lịch, thời gian hoàn thành của một Stage gồm P tác vụ song song bị chặn bởi tác vụ chậm nhất (straggler):")
    b2.add_equation("T_stage ≈ max_{1 ≤ p ≤ P} (T_read^(p) + T_compute^(p) + T_write^(p))")
    b2.add_p(
        "Biểu thức trên giải thích hai hiện tượng thực nghiệm chính của đồ án: (1) ở quy mô dữ liệu nhỏ (1M dòng), chi phí khởi tạo JVM và lập lịch tác vụ chiếm tỷ trọng lớn nên Spark chậm hơn Pandas; (2) khi số phân hoạch shuffle quá ít (ví dụ cố định 8 partition trên CPU 6 lõi ở cấu hình mặc định ban đầu), các tác vụ chia thành 2 đợt mất cân bằng và mỗi tác vụ phải sắp xếp khối dữ liệu lớn. Trong bước trích xuất vector cửa sổ trượt:"
    )
    b2.add_code_block(
        'w = Window.partitionBy("sensor_id").orderBy("timestamp").rowsBetween(-11, 0)\n'
        'df_vec = df.withColumn("window_vec", F.collect_list("speed").over(w))'
    )
    b2.add_p(
        "Hàm partitionBy(\"sensor_id\") sinh đúng một pha shuffle theo mã cảm biến; sau đó từng partition được sắp xếp cục bộ theo timestamp và trượt khung 12 bước tuần tự. Vì 207 cảm biến METR-LA (và 325 cảm biến PEMS-BAY) có số mốc bằng nhau, dữ liệu phân bố đều giữa các partition và không bị lệch dữ liệu (data skew)."
    )

    b2.add_heading("Spark SQL, Bộ tối ưu hóa Catalyst, Động cơ Tungsten và Apache Arrow", level=3)
    b2.add_p(
        "Từ thế hệ Spark 2.x–3.x, giao diện DataFrame lưu giữ thông tin lược đồ (schema) chặt chẽ để bộ tối ưu hóa truy vấn Catalyst (Armbrust et al. [8]) biến đổi cây logic qua bốn pha liên tiếp: (1) Analysis (phân giải tên cột/kiểu dữ liệu từ catalog); (2) Logical Optimization (áp dụng quy tắc đẩy vị từ Predicate Pushdown, cắt tỉa cột Column Pruning, gộp hằng số); (3) Physical Planning (chọn chiến lược thực thi theo mô hình chi phí như Broadcast Hash Join vs. Sort-Merge Join); và (4) Code Generation. Khi bật Adaptive Query Execution (AQE) trên Spark 3.5, bộ lập lịch tự động đo kích thước shuffle thực tế và gộp các phân hoạch nhỏ (coalescePartitions) dựa trên ngưỡng advisoryPartitionSizeInBytes (tinh chỉnh về 16 MB cho phù hợp tập Parquet nén Snappy)."
    )
    b2.add_p(
        "Ở tầng thực thi vật lý, động cơ Tungsten tập trung tối đa vào hiệu suất CPU và quản trị bộ nhớ: lưu bản ghi dưới dạng nhị phân nén gọn UnsafeRow (giảm áp lực Garbage Collector của JVM), tính toán thân thiện bộ nhớ đệm CPU, đọc Parquet theo lô vector hóa (ColumnarBatch), và biên dịch chuỗi toán tử liền nhau (Scan - Filter - Project - Aggregate) thành một vòng lặp bytecode Java duy nhất nhờ kỹ thuật Whole-Stage Code Generation, kế thừa mô hình produce/consume của Neumann [9] (vốn sinh mã máy qua LLVM trong hệ thống HyPer)."
    )
    b2.add_p(
        "Tại ranh giới trao đổi dữ liệu giữa JVM và tiến trình Python, Spark sử dụng chuẩn bộ nhớ cột Apache Arrow để chuyển theo lô thay vì tuần tự hóa từng dòng bằng pickle. Cấu hình chung của nhóm bật Arrow đồng thời tắt cơ chế tự chuyển về tuần tự hóa mặc định (spark.sql.execution.arrow.pyspark.fallback.enabled=false) để mọi lỗi tương thích kiểu lộ diện ngay lập tức. Đặc biệt, ở quy mô hàng chục triệu vector cửa sổ trượt (--stride 1), việc gọi toPandas() trên cột mảng gây tràn heap JVM trên PEMS-BAY 16,92M vector; giải pháp được chọn là ghi 12 cột float32 ra Parquet trung gian rồi đọc trực tiếp bằng PyArrow vào mảng NumPy cấp phát sẵn, giúp giảm đỉnh RAM cả cây từ 6.265 MiB xuống 3.422 MiB trên METR-LA và chạy thông suốt PEMS-BAY với driver 2 GB. Bảng 2.1 tổng hợp cấu hình tinh chỉnh đã chốt qua spark_tuning.py:"
    )
    b2.add_table(
        "Bảng 2.1: Đối chiếu cấu hình Apache Spark 3.5 chuẩn hóa của Nhóm 11",
        ["Khóa cấu hình Spark", "Mặc định", "Cơ sở (8p)", "Tuned", "Vai trò trong pipeline"],
        [
            ["spark.driver.memory", "1g", "4g", "4g (2g với FAISS)", "4g cho xử lý Spark thuần; 2g để nhường RAM cho FAISS HNSW"],
            ["spark.sql.execution.arrow.pyspark.enabled", "false", "true", "true", "Truyền lô cột Arrow giữa JVM và Python"],
            ["spark.sql.execution.arrow.pyspark.fallback.enabled", "true", "false", "false", "Phát hiện sớm lỗi Arrow thay vì rơi âm thầm về pickle"],
            ["spark.sql.shuffle.partitions", "200", "8", "8 × số lõi (48)", "Cân bằng độ song song khi shuffle theo sensor_id"],
            ["spark.sql.adaptive.enabled / coalescePartitions", "true", "true", "true (tường minh)", "AQE gộp partition nhỏ sau shuffle theo kích thước thật"],
            ["spark.sql.adaptive.advisoryPartitionSizeInBytes", "64m", "64m", "16m", "Phù hợp kích thước đĩa nhỏ gọn của Parquet Snappy"],
            ["spark.serializer", "Java", "Java", "KryoSerializer", "Tuần tự hóa nhanh và gọn hơn cho RDD của Spark LSH"],
            ["spark.driver.maxResultSize", "1g", "1g", "1g", "Chặn collect lớn về driver; buộc qua Parquet trung gian"],
        ],
        [1.95, 0.65, 0.85, 1.05, 1.80],
        font_pt=8.2,
    )

    b2.add_heading("Định dạng lưu trữ cột Parquet, Nén Snappy và Quy ước Lược đồ", level=3)
    b2.add_p(
        "Apache Parquet là định dạng lưu trữ cột lai kế thừa mô hình Dremel (Melnik et al. [10]). Thay vì lưu tuần tự từng dòng như CSV, mỗi tệp Parquet tổ chức dữ liệu theo cấu trúc phân cấp ba tầng như sau:"
    )
    b2.add_code_block(
        "Tệp Parquet (year_month=YYYY-MM/part-*.snappy.parquet)\n   - Row Group 1 (nhóm dòng chuẩn 128 MB)\n │   - Column Chunk 'timestamp': [Dictionary + RLE + Snappy]\n │   - Column Chunk 'sensor_id': [Dictionary 8-bit + RLE + Snappy]\n       + Column Chunk 'speed': [Plain/Float64 + Snappy]\n   - Footer: Schema (TIMESTAMP_NTZ micros) + Thống kê (min, max, null_count)"
    )
    b2.add_p(
        "Ví dụ trực tiếp trong pipeline của đề tài, khi Spark thực thi truy vấn đọc dữ liệu một tháng: spark.read.parquet('.../metr_la_sample.parquet').where(\"year_month = '2012-05'\").select('sensor_id', 'speed'), Catalyst sinh kế hoạch vật lý với PartitionFilters: [year_month = 2012-05] (chỉ mở thư mục tháng 5) và ReadSchema chỉ gồm hai cột sensor_id, speed. Nhờ kiến trúc cột, Parquet mang lại năm ưu điểm chính:"
    )
    b2.add_bullet("Cắt tỉa cột (Column Pruning)", "Truy vấn chỉ cần đọc p trên C cột sẽ bỏ qua hoàn toàn các cột còn lại ngay ở tầng đĩa.")
    b2.add_bullet("Bỏ qua nhóm dòng (Row-Group Skipping)", "Điều kiện lọc như speed > 60 đối chiếu với thống kê (min, max) ở footer để loại cả khối không thỏa mãn mà không giải nén.")
    b2.add_bullet("Phân vùng thư mục Hive (Partition Pruning)", "Tổ chức thư mục dạng year_month=YYYY-MM/ cho phép Catalyst bỏ qua toàn bộ thư mục các tháng không thuộc phạm vi truy vấn.")
    b2.add_bullet("Mã hóa theo cột (Dictionary & RLE)", "Do các giá trị cùng cột nằm liền kề, mã hóa từ điển (207 cảm biến METR-LA chỉ cần 8 bit/mã) và Run-Length Encoding (RLE) nén các chuỗi lặp lại hiệu quả cao.")
    b2.add_bullet("Nén Snappy", "Thuật toán họ LZ77 tối ưu hóa tốc độ giải nén cực nhanh cho workload đọc phân tích nhiều lần.")
    b2.add_p(
        "Theo quy ước lược đồ dữ liệu (Data Contract) tại 02_pyspark_gigo/parquet_schema_contract.md và chuẩn Apache Parquet [19], dữ liệu long-format gồm 6 cột (timestamp, sensor_id, speed, hour, day_of_week, year_month) được sắp xếp theo khóa (timestamp, sensor_id). Nhờ mỗi mốc thời gian lặp lại thành 207 dòng liên tiếp (trên METR-LA), cột timestamp được RLE nén cực chặt, giảm dung lượng METR-LA từ 69,4 MiB CSV xuống còn 9,8 MiB Parquet (7,1×) và PEMS-BAY từ 81,8 MiB (giá trị chính xác 81,75 MiB) xuống 25,4 MiB (3,2×). Thử nghiệm đảo thứ tự sắp xếp thành (sensor_id, timestamp) khiến tệp METR-LA tăng lên 20,9 MiB. Ngoài ra, cột timestamp bắt buộc lưu dạng TIMESTAMP(MICROS, isAdjustedToUTC=false) (TIMESTAMP_NTZ) để tương thích PySpark 3.5 [20] và không tự dịch múi giờ địa phương."
    )

    # --- 2.2 ---
    b2.add_heading("Nguyên lý GIGO và Cơ sở Toán học Tiền xử lý Chuỗi thời gian", level=2)

    b2.add_heading("Phân loại dữ liệu rác trong cảm biến giao thông", level=3)
    b2.add_p(
        "Theo nguyên lý GIGO (Garbage In, Garbage Out), độ tin cậy của mô hình phân tích phụ thuộc trực tiếp vào tính sạch của dữ liệu đầu vào. Khi kiểm tra hai bộ dữ liệu thô METR-LA (7.094.304 ô) và PEMS-BAY (16.937.700 ô), nhóm xác định bốn nhóm bất thường cần phân loại rõ:"
    )
    b2.add_bullet("Giá trị 0.0 giả mạo (Zero Sentinel)", "Khi cảm biến mất nguồn, đứt truyền dẫn hoặc dừng đồng bộ, hệ thống ghi nhận vận tốc 0.0 mph thay vì null. Kết quả kiểm tra METR-LA ghi nhận 575.302 ô bằng 0.0 (8,1094%), trong đó có những giờ toàn bộ 207 cảm biến cùng báo 0.0 và các cảm biến lỗi nặng như 718076 lên tới 20,10%.")
    b2.add_bullet("Giá trị khuyết tường minh (NaN / ±Inf) & hở lưới thời gian", "Dù CSV nguồn không chứa NaN tường minh, hiện tượng chuyển đổi giờ mùa hè (DST) trên PEMS-BAY tạo ra khoảng trống 1 giờ trên lưới thời gian chuẩn 5 phút.")
    b2.add_bullet("Ngoại lai vật lý (Physical Outliers)", "Vận tốc âm (s < 0) hoặc vượt ngưỡng vật lý tối đa đường cao tốc (s > 80 mph). PEMS-BAY ghi nhận 868 điểm vượt ngưỡng vật lý (0,0051%), được chuyển thành thiếu trước nội suy; hàng chưa khôi phục được mới bị loại.")
    b2.add_bullet("Giá trị thấp do ùn tắc thực tế", "Vận tốc dương trong khoảng (0; 43 mph) phản ánh tắc đường thực sự và phải được bảo toàn để phục vụ truy vấn mẫu hình kẹt xe.")

    b2.add_heading("Nội suy tuyến tính có chặn và kiểm soát khoảng thiếu trên lưới 5 phút", level=3)
    b2.add_p(
        "Trong pipeline GIGO, zero sentinel, null/NaN và tốc độ ngoài (0, 80] mph được chuyển thành giá trị thiếu để xét nội suy theo từng sensor_id. Chỉ nội suy tuyến tính khi có đủ hai mốc neo hợp lệ trên lưới bước Δ = 5 phút và hai mốc neo cách nhau tối đa 20 phút, tương ứng tối đa M_max = 3 điểm thiếu. Nhãn timestamp nguồn được giữ nguyên; bản sạch có thể còn khoảng hở sau khi loại hàng không khôi phục được. Vì vậy, cửa sổ 12 mốc phải có end_ts − start_ts = 55 phút và đầu vào phải duy nhất, đúng lưới 5 phút:"
    )
    b2.add_equation("ŝᵢ(t) = sᵢ(tₐ) + [(t − tₐ) / (t_b − tₐ)] · (sᵢ(t_b) − sᵢ(tₐ)), khi (t_b − tₐ)/Δ − 1 ≤ M_max")
    b2.add_p(
        "Điểm thiếu ở đầu/cuối chuỗi, khoảng quá dài hoặc đi qua bước nhảy DST 65 phút không đủ điều kiện nội suy sẽ bị loại khỏi bản sạch và được tính vào unresolved_count. Pipeline đã bàn giao không điền tiến/lùi, không điền trung vị và không tự tạo thêm timestamp. Bộ sinh cửa sổ loại các cửa sổ bắc qua gap; bản sạch hết giá trị lỗi không đồng nghĩa mọi timestamp còn liên tục."
    )
    b2.add_p(
        "Quy trình GIGO dùng PySpark DataFrame và Spark SQL Window: (1) xác nhận TIMESTAMP_NTZ và giữ nhãn thời gian nguồn theo từng cảm biến; (2) chuyển zero sentinel, null/NaN và giá trị ngoài (0, 80] mph thành thiếu, tính ứng viên IQR riêng theo cảm biến trên vận tốc quan sát hợp lệ; (3) tìm hai mốc neo bằng last(..., ignorenulls=True) khi quét xuôi và ngược thời gian, nội suy khi khoảng neo không quá 20 phút; (4) loại hàng chưa khôi phục, thêm các cột thời gian theo lược đồ chuẩn, kiểm chứng đầu ra và ghi Parquet cùng báo cáo JSON. IQR mặc định chỉ được thống kê, không dùng để xóa hoặc nội suy; đơn vị mph được giữ nguyên."
    )

    b2.add_heading("Lọc ngoại lai IQR và Chuẩn hóa thang đo đa biến", level=3)
    b2.add_p(
        "Sau khi tách bỏ zero sentinel và ngoại lai vật lý, phân bố vận tốc hợp lệ s ∈ (0, 80] mph được đánh giá bằng khoảng tứ phân vị IQR = Q₃ − Q₁ với hai hàng rào:"
    )
    b2.add_equation("Fence_low = Q₁ − 1,5 · IQR, Fence_high = Q₃ + 1,5 · IQR")
    b2.add_p(
        "Thống kê mô tả tính IQR gộp toàn tập: METR-LA có Q₁ = 57,125 mph, Q₃ = 66,500 mph, hàng rào [43,0625; 80,5625] mph; PEMS-BAY có Q₁ = 62,10 mph, Q₃ = 67,50 mph, hàng rào [54,00; 75,60] mph. Pipeline GIGO tính IQR riêng từng cảm biến trước nội suy, nên số ứng viên khác cách tính gộp toàn tập: 595.110 trên METR-LA và 1.632.911 trên PEMS-BAY, theo báo cáo JSON đã kiểm chứng. Mặc định giữ các ứng viên này vì tốc độ thấp có thể là ùn tắc thật. Bản Parquet sạch giữ đơn vị mph; các công thức Min-Max và Z-score sau là cơ sở lý thuyết cho hướng mở rộng đa biến, chưa áp dụng cho đầu vào thực nghiệm tìm kiếm tương đồng:"
    )
    b2.add_equation("x' = (x − x_min) / (x_max − x_min) ∈ [0, 1], z = (x − μ) / σ")

    # --- 2.3 ---
    b2.add_heading("Biểu diễn Đồ thị Không–Thời gian G = (V, E, W) và Ma trận Gaussian", level=2)

    b2.add_heading("Định nghĩa không gian đồ thị có hướng và khoảng cách Dijkstra", level=3)
    b2.add_p(
        "Dữ liệu vận tốc giao thông bị ràng buộc chặt chẽ bởi topo mạng đường bộ (road network topology): đường một chiều tạo ra tính bất đối xứng giữa thượng lưu và hạ lưu, trong khi hai tuyến song song cách nhau qua kênh rạch có khoảng cách chim bay rất gần nhưng quãng đường di chuyển thực tế lại rất xa. Mạng lưới giao thông được biểu diễn hình thức dưới dạng đồ thị có hướng có trọng số:"
    )
    b2.add_equation("G = (V, E, W)")
    b2.add_p(
        "Trong đó V = {v₁,..., v_N} là tập đỉnh (207 cảm biến METR-LA, 325 cảm biến PEMS-BAY, hoặc 20 nút giao trọng điểm HX_01–HX_20 tại cụm Hàng Xanh TP.HCM); E ⊆ V × V là tập cung có hướng biểu diễn kết nối lưu thông hợp pháp (tuyến hai chiều gồm hai cung đối ngẫu; đồ thị Hàng Xanh có |E| = 37 cung gồm 28 cung thuộc 14 cặp hai chiều và 9 cung một chiều). Khoảng cách mạng lưới dist(vᵢ, vⱼ) được tính bằng thuật toán Dijkstra nguồn đơn trên độ dài cạnh (mét) trong hệ tọa độ phẳng UTM Zone 48N (EPSG:32648):"
    )
    b2.add_equation("dist(vᵢ, vⱼ) = min_{p ∈ P(vᵢ, vⱼ)} ∑_{e ∈ p} length(e), hoặc +∞ nếu không liên thông")

    b2.add_heading("Hàm nhân Gaussian ngưỡng cắt (κ, ε) và Ma trận Laplacian", level=3)
    b2.add_p(
        "Kế thừa chuẩn mực của DCRNN (Li et al. [1]), ma trận trọng số không gian W ∈ [0, 1]^(N×N) được xây dựng qua hàm nhân Gaussian ngưỡng cắt:"
    )
    b2.add_equation("Wᵢⱼ = 1,0 (nếu i = j); exp(−dist(vᵢ, vⱼ)² / σ²) (nếu dist(vᵢ, vⱼ) ≤ κ và Wᵢⱼ ≥ ε); 0,0 (ngược lại)")
    b2.add_p(
        "Băng thông σ được tính tự động bằng độ lệch chuẩn tổng thể (ddof = 0) của tập tất cả các khoảng cách đường đi ngắn nhất hữu hạn khác 0 trên toàn đồ thị. Trên đồ thị Hàng Xanh, qua 343 cặp đường đi có hướng hữu hạn (trung bình μ_dist = 1.257,44 m), độ lệch chuẩn đạt σ = 626,83 m. Theo Li et al. [1], trọng số chỉ được giữ khi khoảng cách không vượt ngưỡng κ; ngưỡng thưa ε = 0,1 và W_ii = 1 lấy theo cài đặt chính thức của DCRNN, và nhóm kết hợp cả hai. Thiết lập ngưỡng thưa ε = 0,1 (với σ = 626,83 m tương đương tự động chặn tại d ≤ 951,17 m, chặt hơn bán kính cắt κ = 1.000 m; tham số κ được hỗ trợ tùy chọn trong mã nguồn) giúp loại bỏ các liên kết giả ở khoảng cách xa, đưa W về ma trận thưa tối ưu cho tính toán phân tán và xây dựng Laplacian đồ thị chuẩn hóa L = I_N − D^(−1/2) W D^(−1/2) (với Dᵢᵢ = ∑ⱼ Wᵢⱼ). Dạng L này áp dụng cho GCN phổ trên đồ thị vô hướng; với đồ thị có hướng như DCRNN cần hai ma trận chuyển bước ngẫu nhiên D_O⁻¹W và D_I⁻¹Wᵀ [1]."
    )

    b2.add_heading("Trích xuất thực địa cụm Ngã tư Hàng Xanh (20 nút, 37 cung)", level=3)
    b2.add_p(
        "Bằng script extract_hang_xanh_graph.py sử dụng OSMnx (Boeing [5]) tại tâm Ngã tư Hàng Xanh (10.8012°N, 106.7114°E), bán kính R = 1.000 m bao phủ 6 trục đường huyết mạch: (1) Xô Viết Nghệ Tĩnh (trục xuyên tâm từ Thị Nghè qua Hàng Xanh hướng Bình Triệu/Thanh Đa); (2) Đinh Bộ Lĩnh (trục một chiều gánh tải hướng Đông Bắc đổ về trung tâm); (3) Bạch Đằng (tuyến kết nối Bình Thạnh sang Phú Nhuận và sân bay Tân Sơn Nhất); (4) Điện Biên Phủ (đại lộ 8–10 làn kết nối Cầu Sài Gòn và Xa lộ Hà Nội); (5) Nguyễn Gia Trí / D2 (khu cụm trường đại học mật độ xe cao); và (6) Ung Văn Khiêm (trục ven sông khu vực Tân Cảng), kèm các công trình đặc thù như Cầu vượt Hàng Xanh, Cầu Đinh Bộ Lĩnh, Cầu Sơn và Cầu Văn Thánh 1. Sau khi lọc cấp đường chính, gộp cụm giao lộ (tolerance = 30 m, merge_dist = 65 m) và rút gọn đoạn tách đôi, đồ thị G_HX chuẩn hóa thu được 20 nút (HX_01–HX_20) và 37 cung có hướng (E_01–E_37) như trình bày ở Bảng 2.2 và minh họa tại Hình 2.1."
    )

    b2.add_figure(FIG_2_1, "Hình 2.1: Đồ thị có hướng Ngã tư Hàng Xanh (20 nút, 37 cung) và Ma trận trọng số Gaussian W (σ = 626,83 m, 33,8% khác 0)", width_in=6.2)

    b2.add_table(
        "Bảng 2.2: Danh mục 20 nút giao trọng điểm cụm Ngã tư Hàng Xanh trích xuất từ OpenStreetMap",
        ["Mã nút", "Tọa độ (Lat, Lon)", "Các trục đường giao cắt chính", "Bậc (Vào/Ra)", "Cách tâm (m)"],
        [
            ["HX_01", "10.801603, 106.711366", "Điện Biên Phủ | Bạch Đằng | XVNT | Cầu Sơn", "4 / 5", "44,7"],
            ["HX_02", "10.801380, 106.713300", "Cầu vượt Hàng Xanh | Điện Biên Phủ", "3 / 3", "208,8"],
            ["HX_03", "10.801059, 106.709259", "Đinh Bộ Lĩnh | Điện Biên Phủ | Cầu vượt Hàng Xanh", "4 / 3", "234,7"],
            ["HX_04", "10.802984, 106.709374", "Đinh Bộ Lĩnh / Cầu Đinh Bộ Lĩnh | Bạch Đằng", "3 / 3", "296,7"],
            ["HX_05", "10.797919, 106.710895", "Xô Viết Nghệ Tĩnh", "2 / 2", "367,1"],
            ["HX_06", "10.803061, 106.708427", "Bạch Đằng", "2 / 2", "384,8"],
            ["HX_07", "10.801015, 106.715132", "Nguyễn Gia Trí | Điện Biên Phủ", "2 / 2", "408,7"],
            ["HX_08", "10.800665, 106.715680", "Điện Biên Phủ | Cầu Văn Thánh 1", "2 / 2", "471,8"],
            ["HX_09", "10.800225, 106.716685", "Điện Biên Phủ | Cầu Văn Thánh 1", "2 / 2", "588,0"],
            ["HX_10", "10.804326, 106.715886", "Nguyễn Gia Trí", "2 / 2", "600,2"],
            ["HX_11", "10.806824, 106.711564", "Cầu Sơn / Xô Viết Nghệ Tĩnh", "1 / 1", "622,4"],
            ["HX_12", "10.795451, 106.709931", "Xô Viết Nghệ Tĩnh", "2 / 2", "655,9"],
            ["HX_13", "10.803327, 106.704822", "Bạch Đằng", "1 / 1", "756,9"],
            ["HX_14", "10.808347, 106.709284", "Đinh Bộ Lĩnh / Cầu Đinh Bộ Lĩnh (cửa ngõ đi vào)", "0 / 1", "823,8"],
            ["HX_15", "10.807596, 106.716359", "Nguyễn Gia Trí | Ung Văn Khiêm", "2 / 1", "891,5"],
            ["HX_16", "10.797312, 106.704242", "Điện Biên Phủ", "1 / 1", "893,1"],
            ["HX_17", "10.793405, 106.708020", "Xô Viết Nghệ Tĩnh", "1 / 2", "938,2"],
            ["HX_18", "10.809741, 106.712401", "Xô Viết Nghệ Tĩnh | Ung Văn Khiêm", "1 / 1", "951,1"],
            ["HX_19", "10.798529, 106.719770", "Điện Biên Phủ", "1 / 1", "961,9"],
            ["HX_20", "10.792216, 106.706729", "Xô Viết Nghệ Tĩnh (nút biên hướng Thị Nghè)", "1 / 0", "1.117,4"],
        ],
        [0.72, 1.50, 2.50, 0.80, 0.78],
        font_pt=8.5,
    )

    b2.add_p(
        "Ma trận trọng số W kích thước 20 × 20 tại 01_data_ingestion/hang_xanh_adjacency_gaussian.csv có 135/400 ô khác 0 (mật độ 33,8%, độ thưa 66,2%) và thể hiện rõ tính bất đối xứng thực địa (ví dụ W[HX_01, HX_02] = 0,8987 khác W[HX_02, HX_01] = 0,8742 do độ dài cạnh đi và về giữa tâm Hàng Xanh với chân cầu vượt chênh lệch nhau). Nút biên HX_20 ở khoảng cách 1.117,4 m được giữ nguyên để bảo toàn liên thông hành lang Xô Viết Nghệ Tĩnh hướng về Thị Nghè. Khối trích xuất 5 nút trung tâm đầu tiên của ma trận W:"
    )
    b2.add_code_block(
        " HX_01 HX_02 HX_03 HX_04 HX_05\nHX_01 1.0000 0.8987 0.8651 0.7212 0.6215\nHX_02 0.8742 1.0000 0.5719 0.4145 0.3276\nHX_03 0.8611 0.6010 1.0000 0.3991 0.3139\nHX_04 0.7209 0.4458 0.9018 1.0000 0.2036\nHX_05 0.6205 0.3551 0.3172 0.2032 1.0000"
    )
    b2.add_p(
        "Trong kiến trúc chung của đề tài, ma trận trọng số Gaussian W đảm nhiệm ba vai trò: (1) Ràng buộc không gian cho tìm kiếm tương đồng (chỉ so khớp giữa các nút liên thông có Wᵢⱼ ≥ ε, tránh gán nhầm hành lang độc lập); (2) Chuẩn bị ma trận Laplacian chuẩn hóa L phục vụ nghiên cứu ST-GNN mở rộng; và (3) Cách ly khoa học Case Study TP.HCM khỏi tập dữ liệu Mỹ."
    )

    # --- 2.4 ---
    b2.add_heading("Cơ sở Toán học Tìm kiếm Láng giềng Quy mô lớn (KNN, LSH và ANN FAISS)", level=2)

    b2.add_heading("Phát biểu bài toán trên vector cửa sổ trượt và Exact KNN vét cạn", level=3)
    b2.add_p(
        "Gọi sᵢ(t) là vận tốc trung bình 5 phút (mph) của cảm biến vᵢ tại mốc t với bước lưới Δ = 5 phút. Vector cửa sổ trượt độ dài w = 12 bước (60 phút quan sát, không gian R^12) kết thúc tại t được định nghĩa:"
    )
    b2.add_equation("xᵢ,ₜ = (sᵢ(t − 11Δ), sᵢ(t − 10Δ),..., sᵢ(t − Δ), sᵢ(t)) ∈ R¹²")
    b2.add_p(
        "Một cửa sổ hợp lệ phải chứa đủ 12 giá trị không rỗng, trải đúng 55 phút (loại trừ cửa sổ bắc qua khoảng hở giờ DST trên PEMS-BAY) và trên dữ liệu chưa làm sạch không chứa 0.0. Với stride = 12 (không chồng lấn), METR-LA tạo 523.899 vector và PEMS-BAY tạo 1.410.954 vector; với stride = 1, quy mô đạt 6.275.355 vector (METR-LA) và 16.924.298 vector (PEMS-BAY). Đề tài dùng khoảng cách Euclid trên vận tốc thô ||x − q||₂ thay vì Cosine vì cường độ vận tốc tuyệt đối (kẹt xe 20 mph so với thông thoáng 65 mph) mang ý nghĩa phân biệt trạng thái giao thông."
    )
    b2.add_p(
        "Thuật toán Exact KNN vét cạn quét toàn bộ N vector trong tập chỉ mục D cho mỗi truy vấn q, cho độ chính xác tuyệt đối (Recall = 1,0) nhưng tốn chi phí tuyến tính T_exact = O(N·d + N log k) mỗi truy vấn (và O(N²·d) nếu đối chiếu toàn cặp). Về mặt số học, các thư viện như FAISS (IndexFlatL2) tính đồng thời nhiều khoảng cách bằng phép nhân ma trận BLAS qua khai triển ||x − q||² = ||x||² + ||q||² − 2xᵀq trong chuẩn dấu phẩy động 32 bit. Khai triển này gây triệt tiêu số học (catastrophic cancellation): sai số tuyệt đối trên bình phương khoảng cách xấp xỉ δ ≈ ε_fp32 · ||x||² (với ε_fp32 ≈ 6×10⁻⁸). Đối với vector vận tốc trung bình ~58 mph × 12 chiều, ||x||² ≈ 4×10⁴ nên δ ≈ 2,4×10⁻³ mph²; sau khi lấy căn bậc hai, sai số khoảng cách cỡ δ/(2D) ~ 10⁻³ mph (và có thể lên tới √δ ≈ 0,05 mph với các cặp láng giềng rất sát nhau D → 0), đủ làm đảo thứ tự láng giềng (trên PEMS-BAY 1,41M, riêng IndexFlatL2 chỉ đạt Recall@10 = 0,995). Đề tài khắc phục bằng ba biện pháp đồng bộ: (i) tính ground truth bằng vét cạn float64; (ii) tịnh tiến trừ vector trung bình μ trước khi lập chỉ mục FAISS (giảm ||x||² mà không đổi khoảng cách Euclid); và (iii) tinh lọc 4k ứng viên từ IndexFlatL2 bằng float64 (refine_fp64)."
    )

    b2.add_heading("Băm nhạy cảm vị trí (LSH) và đặc tả Spark BucketedRandomProjectionLSH", level=3)
    b2.add_p(
        "Theo Indyk & Motwani [3], họ hàm băm H = {h: R^d → U} được gọi là (r₁, r₂, p₁, p₂)-nhạy cảm (với r₁ < r₂ và p₁ > p₂) nếu mọi cặp x, y thỏa ||x − y|| ≤ r₁ có xác suất đụng độ Pr[h(x) = h(y)] ≥ p₁ và mọi cặp ||x − y|| ≥ r₂ có xác suất đụng độ ≤ p₂. Để khuếch đại khoảng cách phân biệt giữa điểm gần và điểm xa, LSH ghép K hàm băm độc lập thành một khóa (khuếch đại AND, xác suất p^K) và duy trì L bảng băm độc lập (khuếch đại OR, Gionis et al. [11]):"
    )
    b2.add_equation("P_cand(p) = 1 − (1 − p^K)^L")
    b2.add_p(
        "Đặt ρ = ln(1/p₁) / ln(1/p₂) < 1, K = log_{1/p₂}(N) và L = N^ρ, bài toán tìm láng giềng gần đúng (c, r) đạt độ phức tạp truy vấn dưới tuyến tính O(d · N^ρ · log_{1/p₂}(N)) đối với họ chiếu ngẫu nhiên p-ổn định cho khoảng cách Euclid (Datar et al. [12]):"
    )
    b2.add_equation("h_{a,b}(x) = floor((aᵀx + b) / r), a ~ N(0, I_d), b ~ U[0, r)")
    b2.add_p(
        "Do phân phối chuẩn là 2-ổn định, hiệu hình chiếu aᵀx − aᵀy ~ D·Z với D = ||x − y|| và Z ~ N(0, 1). Xác suất đụng độ p(D) giảm đơn điệu theo khoảng cách D theo công thức tích phân:"
    )
    b2.add_equation("p(D) = 1 − 2·Φ(−r/D) − [ 2 / (√(2π)·(r/D)) ] · (1 − exp(−(r/D)² / 2))")
    b2.add_p(
        "Trong khi đó, SimHash của Charikar [13] dùng siêu phẳng ngẫu nhiên h_a(x) = sign(aᵀx) cho xác suất đụng độ 1 − θ(x, y)/π phục vụ độ đo Cosine (có thể quy về LSH Euclid trên vector chuẩn hóa độ dài đơn vị nhờ đẳng thức ||x̂ − q̂||₂² = 2 − 2cosθ). Khi hiện thực trên Apache Spark, lớp pyspark.ml.feature.BucketedRandomProjectionLSH (BRP) cài đặt biến thể của họ Datar với hai khác biệt kỹ thuật quan trọng: (1) vector chiếu được chuẩn hóa về độ dài đơn vị vⱼ = gⱼ / ||gⱼ|| và bỏ độ lệch b, nên phương sai hiệu hình chiếu bằng D²/d thay vì D² (tức tham số bucketLength r của Spark tương ứng r√d trong Datar); (2) Spark BRP chỉ dùng khuếch đại OR (K = 1) trên L bảng (numHashTables). Không có khuếch đại AND, ở không gian số chiều thấp (d = 12), P_cand(D) = 1 − (1−p(D))^L tăng nhanh cho cả điểm gần lẫn điểm xa; đồng thời approxNearestNeighbors khởi tạo một Spark job quét bảng cho từng truy vấn đơn lẻ (độ trễ chục đến trăm ms), nên Spark LSH thích hợp cho phép kết nối theo lô (approxSimilarityJoin) hơn là truy vấn trực tuyến. Kiểm chứng sơ bộ trên 10.000 vector METR-LA (r = 4, L = 8) minh họa rõ: Spark LSH đạt Recall@10 ≈ 0,96 nhưng tỷ lệ ứng viên tới ~82% (~117 ms/truy vấn đơn hoặc ~26 ms khấu hao khi join), trong khi FAISS HNSW (M=32, ef_search=64) đạt Recall@10 = 1,000 chỉ với ~0,06 ms và duyệt ~7% ứng viên."
    )

    b2.add_heading("Kiến trúc ANN FAISS: Phân vùng Voronoi (IVF-PQ) và Đồ thị HNSW", level=3)
    b2.add_p(
        "Thư viện FAISS (Johnson et al. [4]) giải quyết bài toán truy vấn vector quy mô triệu đến tỷ phần tử trên một nút tính toán hiệu năng cao thông qua hai cơ chế chính:"
    )
    b2.add_bullet(
        "Inverted File với Product Quantization (IVF-PQ)",
        "Bước IVF dùng k-means chia không gian R^d thành n_list ô Voronoi quanh các tâm cụm; khi truy vấn chỉ quét n_probe ≪ n_list ô lân cận. Bước PQ chia mỗi vector d chiều thành m đoạn con d/m chiều và lượng tử hóa từng đoạn theo từ điển 2^b tâm (b = 8 bit), nén từ 4d byte xuống còn m byte/vector và tính khoảng cách xấp xỉ siêu nhanh bằng bảng tra đối xứng/bất đối xứng (ADC).",
    )
    b2.add_bullet(
        "Đồ thị thế giới nhỏ phân cấp (HNSW, Malkov & Yashunin [14])",
        "Tổ chức các vector thành tháp đồ thị lồng nhau G₀ ⊇ G₁ ⊇... ⊇ G_max, trong đó tầng cao nhất của mỗi phần tử tuân theo phân phối cấp số nhân l = floor(−ln(U) / ln(M)) với U ~ U(0, 1). Truy vấn đi tham lam qua các cạnh nhảy xa từ tầng đỉnh xuống tầng đáy G₀ rồi thực hiện tìm kiếm chùm (beam search) với độ rộng ef_search ≥ k.",
    )
    b2.add_p(
        "HNSW đạt thời gian truy vấn thực nghiệm xấp xỉ O(log N) và lập chỉ mục O(N log N). Dung lượng RAM tầng 0 của IndexHNSWFlat xấp xỉ N·(4d + 8M) byte (cộng ~5% tầng trên): với d = 12, M = 32 tốn 304 byte/vector ở tầng 0 (10.000 vector đo thực tế chiếm 3,05 MiB, 1,41M vector PEMS-BAY chiếm ~430,7 MiB và 16,92M vector ước tính ~5,4 GB). Tham số M và ef_construction quyết định chất lượng đồ thị khi xây dựng, còn ef_search cho phép điều chỉnh đánh đổi độ chính xác – độ trễ ngay lúc truy vấn mà không cần lập lại chỉ mục."
    )
    b2.add_p(
        "Để đánh giá khách quan các phương pháp tìm kiếm trên tập truy vấn Q (lấy ngẫu nhiên và loại khỏi chỉ mục), đề tài áp dụng bốn chỉ số theo chuẩn ANN-Benchmarks (Aumüller et al. [15]): (1) Recall@k tính theo khoảng cách, không phạt các vector đồng khoảng cách (dist(x, q) ≤ d*_k(q) theo [15]), cộng thêm dung sai dấu phẩy động ε = 10⁻³ như cài đặt ann-benchmarks: Recall@k = (1/|Q|) ∑ |{x ∈ R_k(q): ||x − q|| ≤ d*_k(q) + ε}| / k; (2) Độ trễ truy vấn (Query Latency ms: trung bình, p50, p95); (3) Thời gian lập chỉ mục (s) và dung lượng chỉ mục (MiB); và (4) Tỷ lệ ứng viên γ, tức tỷ lệ vector phải tính khoảng cách thật cho mỗi truy vấn (γ = 1 với Exact KNN), là thước đo độc lập với phần cứng."
    )

    b2.add_table(
        "Bảng 2.3: Đối chiếu lý thuyết giữa Exact KNN, Spark BRP-LSH, FAISS IVF-PQ và FAISS HNSW",
        ["Tiêu chí", "Exact KNN (vét cạn)", "Spark BRP-LSH", "FAISS IVF-PQ", "FAISS HNSW"],
        [
            ["Độ phức tạp truy vấn", "O(N · d)", "O(γ N d) + lập lịch job Spark", "O((n_list + n_probe/n_list · N) · m)", "≈ O(log N) (thực nghiệm)"],
            ["Độ phức tạp lập chỉ mục", "O(N · d)", "O(N · d · L) (song song cụm)", "O(N · n_list · iter) + mã hóa PQ", "O(N log N) (một máy)"],
            ["Bộ nhớ chỉ mục", "4Nd byte (lưu fp32, tinh lọc fp64)", "Vector + L giá trị băm (phân tán)", "≈ N(m + 8) byte (mã PQ + 8 byte ID)", "≈ N(4d + 8M) byte"],
            ["Bảo đảm chất lượng", "Tuyệt đối (Recall = 1)", "Cận xác suất (cần AND+OR)", "Không có cận; phụ thuộc PQ", "Không có cận; recall rất cao"],
            ["Vai trò trong đề tài", "Ground truth chuẩn", "Kết nối theo lô phân tán", "Tham chiếu tiết kiệm RAM", "Truy vấn trực tuyến < 0,2 ms"],
        ],
        [1.30, 1.15, 1.35, 1.30, 1.20],
        font_pt=8.5,
    )

    # --- 2.5 ---
    b2.add_heading("Hồi quy Tuyến tính Đa biến (OLS) và Nguyên tắc Đồng bộ Không–Thời gian", level=2)
    b2.add_p(
        "Để đánh giá định lượng tác động của các biến ngoại sinh (vũ lượng mưa mm/h, độ ẩm %, tốc độ gió km/h, biến giả giờ cao điểm) lên vận tốc lưu thông y, mô hình hồi quy tuyến tính bình phương tối thiểu thông thường (Ordinary Least Squares - OLS) biểu diễn quan hệ dạng y = Xβ + ε và ước lượng vector hệ số bằng cách cực tiểu hóa tổng bình phương phần dư SSE = ||y − Xβ||₂²:"
    )
    b2.add_equation("β̂ = (XᵀX)⁻¹ Xᵀy, R² = 1 − ∑(yᵢ − ŷᵢ)² / ∑(yᵢ − ȳ)²")
    b2.add_p(
        "Tuy nhiên, theo nguyên tắc phương pháp luận đã thống nhất với Giảng viên hướng dẫn, một phép hồi quy OLS giao thông–thời tiết chỉ hợp lệ khi dữ liệu đầu vào thỏa mãn đồng thời bốn điều kiện: (1) khớp không gian địa lý (cùng khu vực hành lang đường bộ); (2) khớp kỳ quan sát ngày–giờ; (3) đồng bộ múi giờ/nhãn thời gian (Open-Meteo TP.HCM dùng UTC+7 trong khi METR-LA/PEMS-BAY giữ nhãn thời gian nguồn dưới dạng TIMESTAMP_NTZ, không tự gán múi giờ; PEMS-BAY có khoảng hở DST); và (4) khớp tần suất lấy mẫu (tổng hợp 5 phút sang 1 giờ). Vì METR-LA (Los Angeles 2012) và PEMS-BAY (San Francisco 2017) hoàn toàn tách biệt với khí tượng Hàng Xanh (TP.HCM 2026), đề tài không ghép chéo dữ liệu thời tiết TP.HCM vào hai tập Mỹ để chạy OLS; khi chưa có chuỗi tốc độ đo thực địa tại Hàng Xanh cùng kỳ, Open-Meteo được trình bày minh bạch như bối cảnh GIS."
    )

    # ==========================================================================
    # F. CHƯƠNG 3. TRIỂN KHAI HỆ THỐNG, THỰC NGHIỆM & ĐÁNH GIÁ (> 13 TRANG)
    # ==========================================================================
    b3 = SectionBuilder(doc, anchor_c3)
    b3.add_p(
        "Chương 3 trình bày quy mô các bộ dữ liệu, cấu hình môi trường thực thi, quá trình tinh chỉnh Apache Spark và kết quả đánh giá bốn kịch bản thực nghiệm chính của đề tài. Toàn bộ số liệu dưới đây được tổng hợp trực tiếp từ các tệp kết quả CSV, báo cáo JSON và nhật ký đo đạc thực nghiệm, bao gồm đối chứng ghép cặp 10.000 vector cục bộ, thực nghiệm quy mô đầy đủ trên dữ liệu thô và dữ liệu đã làm sạch GIGO, cùng kết quả kiểm tra giao diện Web Dashboard. Phạm vi và điều kiện đo của từng kịch bản được nêu cụ thể tại các tiểu mục tương ứng."
    )

    # --- 3.1 ---
    b3.add_heading("Mô tả Dữ liệu Đa nguồn & Hạ tầng Triển khai", level=2)

    b3.add_heading("Tổng hợp quy mô và chuẩn hóa lưu trữ 4 nguồn dữ liệu", level=3)
    b3.add_p(
        "Hệ thống vận hành đồng bộ bốn nguồn dữ liệu (chi tiết quy ước tái tạo tại 01_data_ingestion/data_sources.md và quy ước lược đồ Parquet). Bảng 3.1 tổng hợp quy mô, dung lượng lưu trữ trước/sau chuyển đổi sang Apache Parquet phân vùng theo tháng (year_month) nén Snappy và vai trò của từng nguồn trong bốn kịch bản thực nghiệm:"
    )
    b3.add_table(
        "Bảng 3.1: Thống kê quy mô, cấu trúc lưu trữ và vai trò 4 nguồn dữ liệu thực nghiệm",
        ["Nguồn dữ liệu", "Số lượng & Mốc thời gian", "Dung lượng CSV → Parquet", "Đặc tả kỹ thuật & Vai trò thực nghiệm"],
        [
            ["METR-LA (Los Angeles)", "207 cảm biến × 34.272 mốc (03–06/2012) = 7.094.304 dòng", "69,4 MiB → 9,8 MiB (giảm 7,1×, 4 partitions)", "Lưới 5 phút liên tục; TIMESTAMP_NTZ; có 575.302 ô 0.0 (8,11%) phục vụ KB1 & KB3 (6,28M vector stride=1)"],
            ["PEMS-BAY (San Francisco Bay)", "325 cảm biến × 52.116 mốc (01–06/2017) = 16.937.700 dòng", "81,8 MiB → 25,4 MiB (giảm 3,2×, 6 partitions)", "Lưới 5 phút (khuyết 1 giờ DST 12/03/2017); phục vụ KB1, KB2 (1M–17M dòng) & KB3 (16,92M vector stride=1)"],
            ["Đồ thị Hàng Xanh (OSMnx)", "20 nút (HX_01–HX_20), 37 cung đường (12,707 km có hướng)", "CSV/GraphML (400 ô ma trận W)", "Hệ chiếu UTM 48N; 14 cặp 2 chiều + 9 cung 1 chiều; σ = 626,83 m; phục vụ KB4 & Web Dashboard"],
            ["Khí tượng Open-Meteo (TP.HCM)", "90 ngày (16/08–13/11/2026) × 24h = 2.160 bản ghi", "CSV 2.160 dòng (4 biến khí tượng)", "Múi giờ Asia/Ho_Chi_Minh; 898 giờ có mưa; làm lớp bối cảnh GIS KB4 (không ghép chéo OLS)"],
        ],
        [1.20, 1.65, 1.35, 2.10],
        font_pt=8.3,
    )

    b3.add_heading("Kiểm định môi trường và Tinh chỉnh cấu hình Spark Tuning", level=3)
    b3.add_p(
        "Môi trường thực thi được kiểm định đạt 6/6 tiêu chí PASS qua 02_pyspark_gigo/spark_env_check.py: Python 3.10–3.12, OpenJDK 17.0.21, PySpark 3.5.9, PyArrow 25.0.1–26.0.1, Pandas 2.3.3 và FAISS CPU 1.16.0. Để đảm bảo minh bạch phần cứng, các thí nghiệm ghi nhận rõ thông số máy chạy theo từng kịch bản: (a) máy chạy đối chứng Pandas và PySpark dùng kiến trúc aarch64, 4 CPU logic, 3,82 GB RAM (kèm --mem-limit-mb); và (b) máy ảo thí nghiệm Ubuntu 24.04 x86_64, 6 vCPU, 7,75 GiB RAM cho loạt đo tinh chỉnh Spark và thử nghiệm sơ bộ LSH/FAISS (đã nâng cấp lên 16 GB RAM cho đợt đo chính thức quy mô đầy đủ)."
    )
    b3.add_p(
        "Qua thực nghiệm trên 02_pyspark_gigo/spark_tuning.py (thực nghiệm trên bốn mốc quy mô từ 1M đến 16,94M dòng PEMS-BAY, mỗi ô là trung vị 3 lần đo sau 1 lần khởi động, Bảng 3.2 và Hình 3.1), cấu hình tuned (48 shuffle partitions = 8 × số lõi, AQE bật với advisoryPartitionSizeInBytes = 16m, KryoSerializer, Arrow bật + tắt fallback) giải quyết điểm nghẽn 8 partition cố định của cấu hình cơ sở:"
    )
    b3.add_table(
        "Bảng 3.2: Kết quả quét toàn diện Spark Tuning qua 4 mốc quy mô dữ liệu PEMS-BAY",
        ["Mốc dữ liệu", "Tác vụ", "Spark Default (s / MiB)", "Cơ sở (8p) (s / MiB)", "Tuned (48 partitions) (s / MiB)", "Tốc độ & RAM so với cơ sở"],
        [
            ["1.000.000", "groupby_sensor_hour", "0,67 s / 592 MiB", "0,63 s / 597 MiB", "0,66 s / 615 MiB", "0,95× · +3% RAM"],
            ["1.000.000", "rolling_mean_60min", "1,25 s / 1.440 MiB", "1,12 s / 1.169 MiB", "1,14 s / 1.292 MiB", "0,99× · +11% RAM"],
            ["1.000.000", "vectorize_windows", "1,56 s / 1.508 MiB", "1,61 s / 1.480 MiB", "1,56 s / 1.334 MiB", "1,03× · -10% RAM"],
            ["1.000.000", "export_windows", "3,23 s / 1.966 MiB", "3,45 s / 1.726 MiB", "3,24 s / 1.716 MiB", "1,06× · -1% RAM"],
            ["5.000.000", "groupby_sensor_hour", "1,00 s / 889 MiB", "0,86 s / 978 MiB", "0,94 s / 813 MiB", "0,92× · -17% RAM"],
            ["5.000.000", "rolling_mean_60min", "2,97 s / 2.056 MiB", "3,47 s / 1.596 MiB", "2,95 s / 1.997 MiB", "1,18× nhanh hơn"],
            ["5.000.000", "vectorize_windows", "5,05 s / 2.345 MiB", "5,48 s / 2.429 MiB", "5,04 s / 2.193 MiB", "1,09× · -10% RAM"],
            ["5.000.000", "export_windows", "13,04 s / 3.353 MiB", "14,31 s / 3.121 MiB", "13,23 s / 2.816 MiB", "1,08× · -10% RAM"],
            ["10.000.000", "groupby_sensor_hour", "0,98 s / 1.285 MiB", "0,96 s / 1.239 MiB", "1,05 s / 1.343 MiB", "0,92× · +8% RAM"],
            ["10.000.000", "rolling_mean_60min", "4,96 s / 2.972 MiB", "5,38 s / 2.326 MiB", "5,84 s / 2.092 MiB", "0,92× · -10% RAM"],
            ["10.000.000", "vectorize_windows", "7,30 s / 3.668 MiB", "9,24 s / 3.040 MiB", "8,38 s / 2.788 MiB", "1,10× · -8% RAM"],
            ["10.000.000", "export_windows", "22,84 s / 5.350 MiB", "27,60 s / 4.088 MiB", "22,69 s / 3.389 MiB", "1,22× · -17% RAM"],
            ["16.937.700", "groupby_sensor_hour", "1,30 s / 1.478 MiB", "1,32 s / 1.501 MiB", "1,26 s / 1.706 MiB", "1,05× · +14% RAM"],
            ["16.937.700", "rolling_mean_60min", "7,33 s / 3.489 MiB", "8,92 s / 2.970 MiB", "7,58 s / 2.038 MiB", "1,18× · -31% RAM"],
            ["16.937.700", "vectorize_windows", "11,50 s / 4.045 MiB", "15,00 s / 3.976 MiB", "12,22 s / 2.398 MiB", "1,23× · -40% RAM"],
            ["16.937.700", "export_windows", "40,71 s / 4.979 MiB", "47,75 s / 5.273 MiB", "36,00 s / 3.504 MiB", "1,33× · -34% RAM"],
        ],
        [0.82, 1.25, 1.05, 1.05, 1.08, 1.05],
        font_pt=8.0,
    )
    b3.add_figure(FIG_3_5, "Hình 3.1: So sánh thời gian thực thi (a) và đỉnh bộ nhớ RAM (b) tác vụ export_windows theo cấu hình Spark Tuning", width_in=6.1)

    b3.add_p(
        "Để chọn tham số spark.sql.shuffle.partitions tối ưu trên máy 6 vCPU, nhóm thực hiện quét 4 mức 24, 48, 96 và 200 trên toàn bộ 16,94M dòng (spark_tuning_sweep.csv, Bảng 3.3). Mức 48 (8 × số lõi) cho tốc độ nhanh nhất ở hai tác vụ nặng của nhánh LSH/FAISS là vectorize_windows (10,21 s) và export_windows (34,15 s) với đỉnh RAM thấp nhất (3.728 MiB ở bước export)."
    )
    b3.add_table(
        "Bảng 3.3: Kết quả quét số lượng shuffle partitions trên 16.937.700 dòng PEMS-BAY (median 3 lần)",
        ["Shuffle partitions", "rolling_mean_60min (s / MiB)", "vectorize_windows (s / MiB)", "export_windows (s / MiB)", "Đánh giá lựa chọn"],
        [
            ["24 (4 × số lõi)", "7,53 s / 2.113 MiB", "12,16 s / 2.706 MiB", "36,74 s / 3.901 MiB", "Mỗi task còn lớn khi trộn 325 cảm biến"],
            ["48 (8 × số lõi) [Chốt]", "7,87 s / 2.045 MiB", "10,21 s / 2.643 MiB", "34,15 s / 3.728 MiB", "Tối ưu cho vectorize & export (nhanh & ít RAM nhất)"],
            ["96 (16 × số lõi)", "8,01 s / 2.095 MiB", "10,51 s / 2.574 MiB", "35,68 s / 3.812 MiB", "Tăng chi phí lập lịch task nhẹ"],
            ["200 (Mặc định Spark)", "7,59 s / 2.274 MiB", "12,29 s / 3.042 MiB", "35,58 s / 4.244 MiB", "Tốn RAM cao nhất (+516 MiB khi export)"],
        ],
        [1.20, 1.35, 1.35, 1.35, 1.05],
        font_pt=8.2,
    )

    b3.add_p(
        "Cải tiến kỹ thuật có tác động rõ rệt nhất nằm ở cơ chế đưa ma trận vector cửa sổ trượt về Python Driver (windows_to_numpy(), Bảng 3.4). Với --stride 1, cách gọi toPandas() trên cột mảng gây phình bộ nhớ 6.265 MiB cho 6,28M vector METR-LA và sập OutOfMemoryError (Java heap space) trên 16,92M vector PEMS-BAY. Việc chuyển sang ghi 12 cột float32 ra Parquet tạm rồi đọc trực tiếp bằng PyArrow giúp tách hoàn toàn bộ nhớ khỏi heap JVM, giảm đỉnh RAM xuống 3.422 MiB (METR-LA) và xuất trọn vẹn 16,92M vector PEMS-BAY trong 51,4 s với chỉ 3.893 MiB RAM (driver=2g)."
    )
    b3.add_table(
        "Bảng 3.4: Đối chiếu các phương án chuyển vector cửa sổ trượt (--stride 1) từ Spark về Python Driver",
        ["Tập dữ liệu (Số vector)", "Phương pháp chuyển driver", "Driver RAM", "Thời gian (s)", "RAM đỉnh cây (MiB)", "RAM JVM (MiB)"],
        [
            ["METR-LA (6.275.355)", "toPandas() cột mảng (bản cũ)", "4g", "53,0 s", "6.265 MiB", "4.249 MiB"],
            ["METR-LA (6.275.355)", "Arrow _collect_as_arrow() cột mảng", "4g", "24,0 s", "5.921 MiB", "4.468 MiB"],
            ["METR-LA (6.275.355)", "toPandas() trên 12 cột float", "4g", "20,5 s", "4.914 MiB", "3.650 MiB"],
            ["METR-LA (6.275.355)", "Parquet trung gian + PyArrow (chọn)", "4g", "22,8 s", "3.422 MiB", "2.751 MiB"],
            ["PEMS-BAY (16.924.298)", "toPandas() cột mảng (bản cũ)", "4g", "OOM Heap", "-", "-"],
            ["PEMS-BAY (16.924.298)", "Arrow _collect_as_arrow() cột mảng", "4g", "Py4J Error", "-", "-"],
            ["PEMS-BAY (16.924.298)", "Parquet trung gian + PyArrow", "4g", "50,2 s", "4.836 MiB", "4.607 MiB"],
            ["PEMS-BAY (16.924.298)", "Parquet trung gian + PyArrow (chọn)", "2g", "51,4 s", "3.893 MiB", "2.517 MiB"],
        ],
        [1.30, 1.70, 0.70, 0.85, 0.90, 0.85],
        font_pt=8.2,
    )

    # --- 3.2 ---
    b3.add_heading("Kịch bản 1: Kiểm tra Dữ liệu thô & Tiền xử lý GIGO trên PySpark", level=2)

    b3.add_heading("Kết quả kiểm tra dữ liệu thô theo cảm biến và khung giờ", level=3)
    b3.add_p(
        "Quá trình kiểm tra tự động bằng 01_data_ingestion/gigo_data_audit.py trên toàn bộ 24.032.004 ô dữ liệu giao thông thô (Bảng 3.5 và Hình 3.2a) cho thấy sự chênh lệch rõ rệt giữa hai bộ dữ liệu chuẩn. Trong khi PEMS-BAY đạt tỷ lệ quan sát hợp lệ 99,9918% (chỉ có 521 ô 0.0 và 868 ngoại lai vật lý > 80 mph, tập trung cao nhất lúc 05:00 sáng với 281 ô và 14:00 với 141 ô), thì METR-LA chứa tới 575.302 ô giá trị 0.0 (chiếm 8,1094% tổng tập dữ liệu)."
    )
    b3.add_table(
        "Bảng 3.5: Kết quả kiểm tra chất lượng GIGO trước tiền xử lý trên METR-LA và PEMS-BAY",
        ["Chỉ số kiểm tra", "METR-LA (207 cảm biến)", "PEMS-BAY (325 cảm biến)"],
        [
            ["Tổng số ô (mốc × cảm biến)", "7.094.304 (34.272 mốc)", "16.937.700 (52.116 mốc)"],
            ["Vận tốc hợp lệ (0 < speed ≤ 80 mph)", "6.519.002 (91,8906%)", "16.936.311 (99,9918%)"],
            ["Giá trị 0.0 (Zero Sentinel mất tín hiệu)", "575.302 (8,1094%)", "521 (0,0031%)"],
            ["Giá trị NaN / ±Inf tường minh", "0 (0,0000%)", "0 (0,0000%)"],
            ["Ngoại lai vật lý (< 0 hoặc > 80 mph)", "0 (0,0000%)", "868 (0,0051%)"],
            ["Miền vận tốc hợp lệ (Min / Median / Max)", "0,33 / 63,22 / 70,00 mph", "3,00 / 65,30 / 80,00 mph"],
            ["Phân vị Q1 / Q3 / IQR (mph)", "57,125 / 66,500 / 9,375", "62,100 / 67,500 / 5,400"],
            ["Hàng rào IQR ([Q1−1,5·IQR; Q3+1,5·IQR])", "[43,0625; 80,5625] (781.075 cờ = 11,98%)", "[54,0000; 75,6000] (1.536.246 cờ = 9,07%)"],
        ],
        [2.30, 2.00, 2.00],
        font_pt=8.8,
    )
    b3.add_figure(FIG_3_1, "Hình 3.2: (a) Phân bố tỷ lệ 0.0 theo giờ trên METR-LA; (b) Lượng mưa ngày 90 ngày tại Hàng Xanh (Open-Meteo)", width_in=6.2)

    b3.add_p(
        "Phân tích sâu bảng thống kê từng cảm biến (metr-la_sensor_audit.csv, pems-bay_sensor_audit.csv) và theo khung giờ (metr-la_hourly_audit.csv) phát hiện ba đặc trưng quan trọng của lỗi cảm biến trên METR-LA: (1) mọi cảm biến trong 207 cảm biến đều có tối thiểu 6,27% giá trị 0.0 (trung vị 6,97%), chứng tỏ có các giai đoạn mất kết nối đồng loạt toàn hệ thống; (2) tỷ lệ lỗi đạt đỉnh vào ban đêm–sáng sớm (10,45% lúc 00:00, duy trì 9,81–10,06% từ 06:00–10:00) và giảm thấp nhất vào 20:00 (3,96%); và (3) có 34 cảm biến mất tín hiệu ≥ 10% và 8 cảm biến mất tín hiệu ≥ 15% (Bảng 3.6). Ngoài ra, kiểm tra lưới thời gian PEMS-BAY ghi nhận khoảng nhảy 1 giờ bị thiếu từ 01:55 đến 03:00 ngày 12/03/2017 do chuyển đổi giờ mùa hè (DST), đòi hỏi bước vectorize cửa sổ trượt phải kiểm tra span = 55 phút."
    )
    b3.add_table(
        "Bảng 3.6: Top 5 cảm biến có tỷ lệ Zero Sentinel cao nhất trên METR-LA và PEMS-BAY",
        ["Tập dữ liệu", "Mã cảm biến (sensor_id)", "Số ô giá trị 0.0", "Tỷ lệ 0.0 (%)", "Nhận xét kỹ thuật"],
        [
            ["METR-LA", "718076", "6.890 / 34.272", "20,10%", "Lỗi phần cứng nặng nhất toàn mạng"],
            ["METR-LA", "716939", "6.464 / 34.272", "18,86%", "Mất tín hiệu kéo dài (~22,4 ngày tương đương)"],
            ["METR-LA", "760987", "5.532 / 34.272", "16,14%", "Nhóm 8 cảm biến lỗi ≥ 15%"],
            ["METR-LA", "716955", "5.374 / 34.272", "15,68%", "Nhóm 8 cảm biến lỗi ≥ 15%"],
            ["METR-LA", "769418", "5.349 / 34.272", "15,61%", "Nhóm 8 cảm biến lỗi ≥ 15%"],
            ["PEMS-BAY", "404370 / 404444 / 404461", "4 / 52.116", "0,0077%", "Mỗi cảm biến tối đa chỉ 4 ô 0.0, không cần lo ngại nhiễu cục bộ"],
        ],
        [0.90, 1.45, 1.15, 0.85, 1.95],
        font_pt=8.4,
    )

    b3.add_heading("Tác động của nhiễu 0.0 lên cửa sổ trượt và kết quả làm sạch GIGO", level=3)
    b3.add_p(
        "Trên dữ liệu thô chưa làm sạch của METR-LA, việc loại bỏ các cửa sổ 60 phút có chứa ít nhất một giá trị 0.0 khiến tổng số vector trượt hợp lệ ở stride = 12 sụt từ 591.192 xuống còn 523.899 vector (mất 11,38% mẫu quan sát), và ở stride = 1 chỉ giữ lại 6.275.355 trên tổng số tối đa ~7,09M cửa sổ. Pipeline làm sạch GIGO phân tán trên PySpark (02_pyspark_gigo/gigo_cleaning.py) chuyển đổi các giá trị 0.0 và ngoại lai vật lý (> 80 mph) sang null, sau đó nội suy tuyến tính có chặn tối đa 3 bước thiếu liên tiếp (≤ 15 phút) trên lưới 5 phút chuẩn và loại bỏ các hàng không thể khôi phục ở đầu/cuối hoặc vùng mất tín hiệu dài (Bảng 3.7)."
    )
    b3.add_table(
        "Bảng 3.7: Kết quả pipeline làm sạch GIGO trên PySpark và kiểm tra lưới 5 phút",
        ["Chỉ số kiểm tra & làm sạch", "METR-LA (207 cảm biến)", "PEMS-BAY (325 cảm biến)", "Ghi chú kỹ thuật"],
        [
            ["Số dòng đầu vào / Đầu ra sạch", "7.094.304 → 6.543.256", "16.937.700 → 16.937.179", "Đầu ra 0 null/NaN, 0 giá trị ≤ 0 hoặc > 80 mph"],
            ["Số điểm nội suy được (≤ 3 bước)", "24.254", "868", "PEMS-BAY gồm 521 zero + 347 ngoại lai > 80 mph"],
            ["Số dòng chưa khôi phục bị loại", "551.048 (toàn bộ speed = 0)", "521 (toàn bộ speed > 80 mph)", "Mất tín hiệu dài hoặc ở đầu/cuối chuỗi"],
            ["Thời gian chạy GIGO PySpark", "34,871 s", "57,131 s", "Xuất Parquet phân vùng year_month nén Snappy"],
            ["Kiểm tra tính toàn vẹn lưới 5 phút", "0 trùng · 0 lệch lưới · 11.016 gap", "0 trùng · 0 lệch lưới · 393 gap", "METR-LA: 549.235 mốc thiếu nội bộ + 1.813 ngoài khoảng"],
            ["Nguồn gốc mốc thiếu nội bộ", "549.235 do hàng 0.0 bị loại", "3.900 DST + 521 ngoại lai bị loại", "DST 12/03/2017 PEMS-BAY = 12 mốc × 325 cảm biến"],
        ],
        [1.55, 1.45, 1.50, 1.80],
        font_pt=8.1,
    )
    b3.add_p(
        "Kết quả kiểm tra bổ sung (02_pyspark_gigo/gap_origin_audit.py) và bước kiểm chứng độc lập trên toàn bộ 532 cảm biến (02_pyspark_gigo/verify_gate_a.py, đối chiếu mã băm SHA-256) chứng minh nhận định phương pháp luận quan trọng: dù dữ liệu sạch không còn bất kỳ giá trị speed lỗi nào, việc loại bỏ 551.048 hàng METR-LA và 521 hàng PEMS-BAY tạo ra 11.016 khoảng gián đoạn (METR-LA) và 393 khoảng gián đoạn (PEMS-BAY, bao gồm bước nhảy 1 giờ DST ngày 12/03/2017 02:00–02:55). Vì vậy, lưới 5 phút sau làm sạch không còn liên tục hoàn toàn và bước sinh cửa sổ trượt 12 bước bắt buộc kiểm tra điều kiện khoảng cách thời gian end_ts − start_ts = 55 phút (đã đối khớp 100% với kiểm tra từng bước 5 phút trên toàn bộ dữ liệu), tránh nối nhầm qua khoảng thiếu hoặc mốc DST."
    )

    # --- 3.3 ---
    b3.add_heading("Kịch bản 2: Benchmark Hiệu năng Tính toán (Pandas vs. PySpark 1M–17M Dòng)", level=2)
    b3.add_p(
        "Kịch bản 2 sử dụng 03_benchmarks_similarity/benchmark_scaling_pandas_vs_spark.py kết hợp module đo độc lập benchmark_profiler.py trên bốn mốc quy mô tăng dần theo thời gian của PEMS-BAY: 1M, 5M, 10M và toàn bộ 16.937.700 dòng (trung vị 5 lần đo sau 1 lần khởi động trên máy aarch64, 4 CPU logic, 3,82 GB RAM; Spark local[*], driver 2g). Thời gian khởi động SparkSession (median 3,08 s) được tách riêng khỏi thời gian tác vụ; chỉ số Peak RAM đo đỉnh RSS của toàn cây tiến trình (Python + JVM). Bảng 3.8 và các Hình 3.3–3.5 ghi nhận kết quả định lượng:"
    )

    b3.add_table(
        "Bảng 3.8: Đối chứng Wall-clock Time, Peak RAM và Speedup giữa Pandas vs. PySpark trên PEMS-BAY",
        ["Số dòng", "Tác vụ", "Pandas (s)", "PySpark (s)", "Speedup", "Pandas RAM (MiB)", "PySpark RAM (MiB)"],
        [
            ["1.000.000", "Đọc + quét", "0,015", "0,127", "0,12×", "228", "527"],
            ["1.000.000", "GroupBy cảm biến × giờ", "0,049", "0,192", "0,26×", "292", "655"],
            ["1.000.000", "Rolling mean 60 phút", "0,206", "0,374", "0,55×", "386", "827"],
            ["5.000.000", "Đọc + quét", "0,065", "0,123", "0,53×", "576", "527"],
            ["5.000.000", "GroupBy cảm biến × giờ", "0,210", "0,269", "0,78×", "773", "893"],
            ["5.000.000", "Rolling mean 60 phút", "1,134", "1,450", "0,78×", "1.123", "1.161"],
            ["10.000.000", "Đọc + quét", "0,124", "0,126", "0,99×", "839", "549"],
            ["10.000.000", "GroupBy cảm biến × giờ", "0,417", "0,298", "1,40×", "1.371", "993"],
            ["10.000.000", "Rolling mean 60 phút", "2,506", "2,435", "1,03×", "2.154", "1.638"],
            ["16.937.700", "Đọc + quét", "0,199", "0,155", "1,29×", "1.343", "566"],
            ["16.937.700", "GroupBy cảm biến × giờ", "0,837", "0,498", "1,68×", "2.450", "1.153"],
            ["16.937.700", "Rolling mean 60 phút", "mem_limit", "4,179", "-", "> 3.217", "2.185"],
        ],
        [0.85, 1.45, 0.72, 0.72, 0.68, 0.94, 0.94],
        font_pt=8.5,
    )
    b3.add_figure(FIG_3_2, "Hình 3.3: So sánh thời gian thực thi (Wall-clock Time) giữa Pandas và PySpark từ 1M đến 16,94M dòng", width_in=5.8)
    b3.add_figure(FIG_3_3, "Hình 3.4: So sánh đỉnh bộ nhớ RAM (Peak RAM) và điểm gãy mem_limit của Pandas tại 16,94M dòng", width_in=5.8)
    b3.add_figure(FIG_3_4, "Hình 3.5: Hệ số tăng tốc (Speedup = Pandas / PySpark) theo quy mô dữ liệu", width_in=5.8)

    b3.add_p(
        "Từ đường cong mở rộng ở Hình 3.3–3.5 và thực nghiệm rút ra bốn nhận xét kỹ thuật chính:"
    )
    b3.add_bullet(
        "Pha 1 (1M–5M dòng)",
        "Chi phí cố định DAG/JVM của Spark: Ở mốc 1 triệu dòng, Pandas nhanh hơn PySpark từ 1,8× (Rolling) đến 8,2× (Đọc+quét: 0,015 s vs. 0,127 s) và tiêu thụ ít RAM hơn (228–386 MiB so với 527–827 MiB). Nguyên nhân là Spark chịu chi phí cố định lập lịch DAG, sinh mã Catalyst và vùng nhớ nền JVM (~420–440 MiB sau khởi động, ~120 ms mỗi lệnh). Đến mốc 5M dòng, khoảng cách thu hẹp mạnh (Speedup đạt 0,53×–0,78×).",
    )
    b3.add_bullet(
        "Pha 2 (10M dòng)",
        "Điểm đảo chiều quy mô (Scale Crossover): Tại ngưỡng 10 triệu bản ghi, PySpark chính thức vượt Pandas cả về tốc độ lẫn bộ nhớ: GroupBy nhanh hơn 1,40× (0,298 s vs. 0,417 s) với RAM chỉ 993 MiB so với 1.371 MiB; Rolling mean nhanh hơn 1,03× (2,435 s vs. 2,506 s) với RAM tiết kiệm 516 MiB.",
    )
    b3.add_bullet(
        "Pha 3 (16,94M dòng)",
        "Điểm gãy bộ nhớ (mem_limit) của Pandas và cắt tỉa cột Parquet: Ở tác vụ Rolling mean 60 phút, RAM Pandas tăng khá tuyến tính khoảng 200 MiB cho mỗi triệu dòng (tăng từ 386 lên 1.123 và 2.154 MiB) nên chạm trần mem_limit (> 3.217 MiB) ở 16,94M dòng (tương đồng với lần chạy không đặt giới hạn 53585bbd bị hệ điều hành dừng ở khoảng 3,1 GiB), trong khi PySpark vẫn hoàn tất sau 4,179 giây với 2.185 MiB. Cần nhấn mạnh khách quan rằng ngưỡng gãy OOM/mem_limit tuyệt đối phụ thuộc trực tiếp vào dung lượng RAM vật lý của máy đơn và cấu hình phần cứng: trên máy có RAM lớn hơn (ví dụ 16–32 GB), Pandas có thể xử lý vượt mốc 16,94M dòng trước khi gặp OOM, nhưng quy luật tăng trưởng RAM tuyến tính ~200 MiB/1M dòng của Pandas và lợi thế xử lý theo phân hoạch của PySpark vẫn không đổi. Ở phép Đọc+quét trong lượt đo 2befd6f5, PySpark chỉ dùng 566 MiB nhờ cắt tỉa cột Parquet (bản nguồn benchmark sau đó cũng đã bổ sung tùy chọn đọc chọn lọc columns=['speed'] trong smoke_test_pandas_vs_spark.py để kiểm chứng công bằng ở quy mô nhỏ).",
    )
    b3.add_bullet(
        "Độ tin cậy số đo, checksum và độ nhạy tinh chỉnh Spark",
        "Số dòng/nhóm đầu ra khớp tuyệt đối giữa hai công cụ và tổng giá trị checksum chỉ lệch ở chữ số thứ 13 (≤ 1,3×10⁻¹³). Với các tác vụ dưới 0,5 s, thời gian PySpark giữa 5 lần lặp dao động tới 57%, nhưng ổn định còn ~15% (PySpark) và ~5% (Pandas) từ 10M dòng; qua thử nghiệm cấu hình, cấu hình tuned chỉ làm thời gian GroupBy/Rolling thay đổi 0,92–1,18× nên không làm đổi các kết luận trên.",
    )

    # --- 3.4 ---
    b3.add_heading("Kịch bản 3: Thực nghiệm Tìm kiếm Láng giềng (Exact KNN vs. LSH vs. ANN FAISS)", level=2)

    b3.add_heading("Thiết lập thực nghiệm và khắc phục sai số triệt tiêu float32", level=3)
    b3.add_p(
        "Thực nghiệm đối chứng sử dụng 03_benchmarks_similarity/benchmark_knn_lsh_faiss.py (w = 12 bước = 60 phút, stride = 12 không chồng lấn, k = 10, 200 truy vấn ngẫu nhiên seed=11 loại khỏi chỉ mục). Mức độ chính xác được đo bằng Recall@10 theo chuẩn khoảng cách với dung sai ε = 10⁻³ để không phạt các vector đồng khoảng cách; riêng Spark LSH (approxNearestNeighbors) đo trên 30 truy vấn đầu do mỗi truy vấn khởi chạy một Spark job riêng, còn spark_lsh_join đo cả lô 200 truy vấn qua approxSimilarityJoin với ngưỡng phân vị 0,95 (lưu ý: ngưỡng này được hiệu chỉnh trực tiếp từ ground truth true_kth của tập truy vấn như cận trên oracle nhằm khảo sát trần năng lực join; mã nguồn đồng thời cung cấp cờ --calib-queries để tách tập hiệu chỉnh độc lập tránh rò rỉ dữ liệu đánh giá)."
    )
    b3.add_p(
        "Một phát hiện kỹ thuật quan trọng trong quá trình triển khai là sai số triệt tiêu số học (catastrophic cancellation) của FAISS IndexFlatL2 ở chuẩn float32: ban đầu Recall@10 của HNSW bị chặn giả tạo ở ~0,97 (10K vector) và ngay cả IndexFlatL2 cũng chỉ đạt 0,995 trên PEMS-BAY 1,41M vector do sai số ~10⁻³ mph khi khai triển ||x − q||² = ||x||² + ||q||² − 2xᵀq với vận tốc ~58 mph. Nhóm xử lý vấn đề này bằng ba biện pháp đồng bộ: (i) chuẩn hóa ground truth bằng vét cạn NumPy float64; (ii) trừ vector trung bình μ trước khi lập chỉ mục FAISS (center()); và (iii) lọc lại 4k ứng viên của Exact KNN bằng float64 (refine_fp64)."
    )

    b3.add_heading("Kết quả đối chứng đại diện trên quy mô từ 10.000 đến 1.410.754 vector", level=3)
    b3.add_p(
        "Bảng 3.9 và Hình 3.6 tổng hợp kết quả đại diện từ 90 dòng đo sơ bộ lượt 20261125T174133Z (trong tổng số 810 dòng thực nghiệm đầy đủ thuộc 36 lượt chạy tại 03_benchmarks_similarity/knn_lsh_faiss_results.csv) với Spark BRP-LSH (bucketLength = 4, numHashTables = 8) và FAISS HNSW (M = 32, efConstruction = 40, efSearch = 64):"
    )
    b3.add_table(
        "Bảng 3.9: Kết quả sơ bộ đối chứng Exact KNN, Spark BRP-LSH và FAISS HNSW (stride = 12)",
        ["Tập dữ liệu", "N vector", "Phương pháp", "Recall@10", "Ứng viên", "Trễ TB / p95 (ms)", "Build (s)", "Index (MiB)"],
        [
            ["METR-LA", "10.000", "Exact KNN (Flat fp32 + refine fp64)", "1,000", "100%", "0,117 / 0,130", "0,000", "0,46"],
            ["METR-LA", "10.000", "Spark LSH (ann)", "0,953", "82,2%", "110,4 / 137,5", "0,25", "7,25"],
            ["METR-LA", "10.000", "Spark LSH (join lô)", "0,956", "82,2%", "19,7 / -", "0,25", "7,25"],
            ["METR-LA", "10.000", "FAISS HNSW", "1,000", "7,19%", "0,059 / 0,071", "0,13", "3,05"],
            ["METR-LA", "100.000", "Exact KNN (Flat fp32 + refine fp64)", "1,000", "100%", "0,381 / 0,375", "0,002", "4,58"],
            ["METR-LA", "100.000", "Spark LSH (ann)", "0,977", "82,0%", "282,5 / 307,8", "0,58", "72,5"],
            ["METR-LA", "100.000", "Spark LSH (join lô)", "0,957", "82,0%", "186,8 / -", "0,58", "72,5"],
            ["METR-LA", "100.000", "FAISS HNSW", "1,000", "1,13%", "0,082 / 0,098", "1,22", "30,5"],
            ["METR-LA", "523.699", "Exact KNN (Flat fp32 + refine fp64)", "1,000", "100%", "1,523 / 1,688", "0,008", "24,0"],
            ["METR-LA", "523.699", "Spark LSH (ann)", "0,987", "82,0%", "281,4 / 421,7", "6,83", "379,6"],
            ["METR-LA", "523.699", "Spark LSH (join lô)", "0,955", "82,0%", "987,5 / -", "6,83", "379,6"],
            ["METR-LA", "523.699", "FAISS HNSW", "0,998", "0,27%", "0,126 / 0,153", "8,08", "159,9"],
            ["PEMS-BAY", "10.000", "Exact KNN (Flat fp32 + refine fp64)", "1,000", "100%", "0,425 / 0,120", "0,002", "0,46"],
            ["PEMS-BAY", "10.000", "Spark LSH (ann)", "1,000", "89,8%", "82,2 / 105,4", "0,15", "7,25"],
            ["PEMS-BAY", "10.000", "FAISS HNSW", "1,000", "5,70%", "0,055 / 0,068", "0,12", "3,05"],
            ["PEMS-BAY", "1.410.754", "Exact KNN (Flat fp32 + refine fp64)", "1,000", "100%", "5,186 / 5,418", "0,089", "64,6"],
            ["PEMS-BAY", "1.410.754", "Spark LSH (ann)", "1,000", "90,0%", "488,2 / 534,7", "2,02", "1.022,6"],
            ["PEMS-BAY", "1.410.754", "Spark LSH (join lô)", "OOM / skipped", "90,0%", "OOM (> 4g)", "2,02", "1.022,6"],
            ["PEMS-BAY", "1.410.754", "FAISS HNSW", "0,981", "0,10%", "0,148 / 0,186", "28,63", "430,7"],
        ],
        [0.72, 0.65, 1.25, 0.72, 0.60, 0.98, 0.58, 0.80],
        font_pt=8.0,
    )
    b3.add_figure(FIG_3_6, "Hình 3.6: Đường cong đánh đổi Recall@10 – Độ trễ (a) và tỷ lệ ứng viên/bộ nhớ chỉ mục (b) trên PEMS-BAY 1,41M vector", width_in=6.2)

    b3.add_heading("Phân tích độ nhạy siêu tham số HNSW và giới hạn thực nghiệm của Spark BRP-LSH", level=3)
    b3.add_p(
        "Số liệu đầy đủ tại knn_lsh_faiss_results.csv cho thấy hai đặc điểm quan trọng khi thực nghiệm:"
    )
    b3.add_bullet(
        "Khẳng định lý thuyết Spark BRP-LSH (Mục 2.4.2)",
        "Do Spark BRP-LSH chỉ dùng khuếch đại OR (K = 1) trên vector 12 chiều, tỷ lệ ứng viên gần như bất biến khi quy mô N tăng 141×: với r = 2 là 65% (METR-LA) và 81,5% (PEMS-BAY); với r = 4 là 82% và 90%; với r = 8 là 93,3% và 97,3%. Để đạt Recall@10 ≥ 0,95, Spark LSH buộc phải tính lại khoảng cách trên ≥ 81% dữ liệu, độ trễ từng truy vấn bị chi phối bởi chi phí lập lịch Spark job (281–488 ms), còn approxSimilarityJoin theo lô gặp nổ cặp ứng viên (~200 × 1,15M cặp) gây tràn heap JVM trên driver 4 GB tại 1,41M vector. Ngoài ra, bảng băm DenseVector của Spark chiếm tới 1.022,6 MiB (gấp 2,4× HNSW và 15,8× Exact Flat).",
    )
    b3.add_bullet(
        "Độ nhạy siêu tham số HNSW (M và efSearch) trên dữ liệu dày (Bảng 3.10)",
        "Trên tập thưa hơn hoặc kích thước nhỏ (METR-LA 524K), M = 16 vẫn đạt Recall@10 = 0,993 khi tăng efSearch = 128. Tuy nhiên, khi dữ liệu dày đặc ở PEMS-BAY 1,41M vector, đồ thị thưa M = 16 chạm trần chất lượng tại Recall@10 = 0,948 dù tăng efSearch lên 128 (0,148 ms). Nâng bậc kết nối lên M = 32 khắc phục hạn chế này: đạt Recall@10 = 0,981 ở efSearch = 64 (0,148 ms, 6.760 truy vấn/giây, nhanh hơn Exact KNN 35× khi chỉ duyệt 0,10% dữ liệu) và đạt 0,992 ở efSearch = 128 (0,252 ms). Dung lượng đo thực tế của HNSW M = 32 là 430,7 MiB khớp sát công thức lý thuyết N·(4d + 8M) = 304 byte/vector tầng 0 (409 MiB) cộng ~5,3% các tầng trên.",
    )
    b3.add_table(
        "Bảng 3.10: Phân tích độ nhạy siêu tham số FAISS HNSW (M, efSearch) trên METR-LA (524K) và PEMS-BAY (1,41M)",
        ["Tập dữ liệu (N)", "Cấu hình HNSW", "efSearch = 16", "efSearch = 32", "efSearch = 64", "efSearch = 128", "Build / Index"],
        [
            ["METR-LA (523.699)", "M=16, efC=40", "0,889 (0,048 ms)", "0,952 (0,058 ms)", "0,984 (0,086 ms)", "0,993 (0,154 ms)", "6,00 s / 96,0 MiB"],
            ["METR-LA (523.699)", "M=32, efC=40", "0,973 (0,060 ms)", "0,993 (0,079 ms)", "0,998 (0,126 ms)", "0,999 (0,215 ms)", "8,08 s / 159,9 MiB"],
            ["PEMS-BAY (1.410.754)", "M=16, efC=40", "0,814 (0,053 ms)", "0,891 (0,059 ms)", "0,937 (0,089 ms)", "0,948 (0,148 ms)", "16,58 s / 258,7 MiB"],
            ["PEMS-BAY (1.410.754)", "M=32, efC=40", "0,954 (0,079 ms)", "0,975 (0,103 ms)", "0,981 (0,148 ms)", "0,992 (0,252 ms)", "28,63 s / 430,7 MiB"],
        ],
        [1.15, 0.90, 0.85, 0.85, 0.85, 0.88, 0.82],
        font_pt=8.0,
    )

    b3.add_heading("Thực nghiệm chính thức ở quy mô từ 6,28M đến 16,92M vector (stride = 1)", level=3)
    b3.add_p(
        "Đợt thực nghiệm chính thức thực thi trên máy ảo Ubuntu 24.04 x86_64 (6 vCPU, 15 GiB RAM khả dụng) với cấu hình Spark đã tinh chỉnh (48 shuffle partitions, AQE, Kryo, driver 2g) và --stride 1: sinh 6.275.355 cửa sổ hợp lệ (6.275.155 vector chỉ mục) trên METR-LA và 16.924.298 cửa sổ hợp lệ (16.924.098 vector chỉ mục) trên PEMS-BAY, sử dụng 200 truy vấn ngẫu nhiên (seed = 11), k = 10 và lặp 3 lần độc lập để lấy trung vị (riêng Exact KNN tại mốc all tổng hợp trung vị 9 lần lặp qua 3 mẻ efConstruction). Ở quy mô triệu vector, Spark LSH bị bỏ qua (--skip-lsh) do mỗi truy vấn đơn tạo một Spark job và tỷ lệ ứng viên bất biến theo N; thay vào đó Spark BRP-LSH được tinh chỉnh riêng ở stride = 12. Bảng 3.11 và Hình 3.7 tổng hợp kết quả định lượng:"
    )
    b3.add_table(
        "Bảng 3.11: Kết quả chính thức Exact KNN vs. FAISS HNSW (M=32, efC=40, efS=64, stride = 1)",
        ["Tập dữ liệu", "N vector", "Phương pháp", "Recall@10", "Ứng viên", "Trễ TB / p95 (ms)", "Build (s)", "Index (MiB)"],
        [
            ["METR-LA", "1.000.000", "Exact KNN (Flat fp32 + refine fp64)", "1,0000", "100%", "3,389 / 3,739", "0,06", "45,8"],
            ["METR-LA", "1.000.000", "FAISS HNSW (efS=64)", "0,9990", "0,15%", "0,142 / 0,169", "20,0", "305,3"],
            ["METR-LA", "6.275.155", "Exact KNN (Flat fp32 + refine fp64)", "1,0000", "100%", "23,002 / 24,906", "0,39", "287,3"],
            ["METR-LA", "6.275.155", "FAISS HNSW (efS=64)", "0,9965", "0,028%", "0,204 / 0,235", "183,7", "1.915,9"],
            ["PEMS-BAY", "1.000.000", "Exact KNN (Flat fp32 + refine fp64)", "1,0000", "100%", "3,427 / 3,722", "0,06", "45,8"],
            ["PEMS-BAY", "1.000.000", "FAISS HNSW (efS=64)", "0,9975", "0,14%", "0,137 / 0,170", "19,4", "305,3"],
            ["PEMS-BAY", "5.000.000", "Exact KNN (Flat fp32 + refine fp64)", "1,0000", "100%", "18,325 / 20,268", "0,31", "228,9"],
            ["PEMS-BAY", "5.000.000", "FAISS HNSW (efS=64)", "0,9985", "0,031%", "0,181 / 0,220", "135,0", "1.526,6"],
            ["PEMS-BAY", "16.924.098", "Exact KNN (Flat fp32 + refine fp64)", "1,0000", "100%", "81,670 / 83,330", "1,06", "774,7"],
            ["PEMS-BAY", "16.924.098", "FAISS HNSW (efS=64)", "0,9740", "0,0097%", "0,516 / 0,628", "770,1", "5.166,9"],
        ],
        [0.72, 0.72, 1.25, 0.65, 0.60, 0.96, 0.58, 0.82],
        font_pt=8.0,
    )
    b3.add_figure(FIG_3_7, "Hình 3.7: Đường cong đánh đổi Recall@10 – Độ trễ theo efConstruction ∈ {40, 100, 200} trên METR-LA (6,28M) và PEMS-BAY (16,92M)", width_in=6.2)
    b3.add_p(
        "Kết quả quy mô đầy đủ khẳng định khả năng mở rộng tốt của FAISS HNSW: từ 1M lên 16,92M vector PEMS-BAY (tăng 16,9×), độ trễ Exact KNN tăng 23,8× (tăng từ 3,43 lên 81,67 ms), trong khi HNSW (efSearch=64) chỉ tăng 3,8× (tăng từ 0,137 lên 0,516 ms), nhanh hơn Exact KNN 113× trên METR-LA (0,028% ứng viên) và 158× trên PEMS-BAY (0,0097% ứng viên). Đỉnh RSS cả cây tiến trình (Python + JVM driver 2g) đạt 5.674 MiB (METR-LA) và 10.481 MiB (PEMS-BAY 16,92M, chỉ mục 5.166,9 MiB = đúng 320 byte/vector), nằm trong giới hạn 15 GiB RAM của máy ảo (đo trực tiếp kích thước chỉ mục trong bộ nhớ, không tạo bản sao tuần tự hóa). Khi tăng efSearch lên 128 (efC=40), HNSW trên 16,92M đạt Recall@10 = 0,9920 ở 0,914 ms (vẫn nhanh hơn Exact KNN 89×). Khảo sát efConstruction ∈ {40, 100, 200} (Bảng 3.12) cho thấy trên METR-LA 6,28M, efC=200 giúp đạt Recall@10 = 0,9995 ở 0,173 ms (nhanh gấp đôi efC=40 tại cùng mức recall > 0,999); ngược lại trên PEMS-BAY 16,92M, ba đường cong gần như trùng nhau nên efC=40 là cấu hình cân bằng nhất do dựng chỉ mục nhanh nhất (770 s so với 2.514 s của efC=200)."
    )
    b3.add_p(
        "Ở nhánh tinh chỉnh Spark BRP-LSH (stride = 12, quét bucketLength r ∈ {0,25; 0,5; 1} và L ∈ {16, 32}, driver 8g, lặp 3 lần, Bảng 3.12), bốn cấu hình lọc được dưới 50% ứng viên (26,5–44,1%) chỉ đạt Recall@10 từ 0,683–0,887; muốn đạt Recall@10 ≥ 0,90 bắt buộc phải giữ ≥ 57% ứng viên (và bộ nhớ cache bảng băm đạt 3.347,7 MiB ở 1,41M với L=32, gấp 7,8× HNSW M=32). Phép nối theo lô approxSimilarityJoin trên PEMS-BAY 1,41M tràn đĩa shuffle (27 GB) và hết heap driver 8g ở cấu hình L=32 nên các lần lặp chính thức bỏ qua (status = skipped)."
    )
    b3.add_table(
        "Bảng 3.12: Khảo sát efConstruction (stride=1) và tinh chỉnh Spark BRP-LSH (stride=12) tại quy mô toàn tập",
        ["Tập dữ liệu (N)", "Phương pháp & Tham số", "Recall@10 (ann / join)", "Ứng viên", "Trễ TB (ms)", "Build / Index"],
        [
            ["METR-LA (6,28M)", "HNSW M=32, efC=40, efS=64", "0,9965", "0,028%", "0,204", "183,7 s / 1.915,9 MiB"],
            ["METR-LA (6,28M)", "HNSW M=32, efC=100, efS=64", "0,9965", "0,021%", "0,158", "283,9 s / 1.915,9 MiB"],
            ["METR-LA (6,28M)", "HNSW M=32, efC=200, efS=64", "0,9995", "0,024%", "0,173", "533,6 s / 1.915,9 MiB"],
            ["PEMS-BAY (16,92M)", "HNSW M=32, efC=40, efS=64", "0,9740", "0,0097%", "0,516", "770,1 s / 5.166,9 MiB"],
            ["PEMS-BAY (16,92M)", "HNSW M=32, efC=100, efS=64", "0,9620", "0,0073%", "0,366", "1.253,2 s / 5.166,9 MiB"],
            ["PEMS-BAY (16,92M)", "HNSW M=32, efC=200, efS=64", "0,9685", "0,0081%", "0,406", "2.513,7 s / 5.166,9 MiB"],
            ["METR-LA (524K, s=12)", "Spark LSH r=0,25, L=16", "0,683 / 0,700", "26,5%", "341 / 424", "667,3 MiB"],
            ["METR-LA (524K, s=12)", "Spark LSH r=0,5, L=16", "0,843 / 0,848", "43,7%", "316 / 673", "667,3 MiB"],
            ["METR-LA (524K, s=12)", "Spark LSH r=1,0, L=32", "0,987 / 0,957", "75,6%", "565 / 2.272", "1.242,7 MiB"],
            ["PEMS-BAY (1,41M, s=12)", "Spark LSH r=0,25, L=16", "0,887 / skipped", "44,1%", "773 / -", "1.797,6 MiB"],
            ["PEMS-BAY (1,41M, s=12)", "Spark LSH r=0,5, L=16", "0,973 / skipped", "63,6%", "773 / -", "1.797,6 MiB"],
            ["PEMS-BAY (1,41M, s=12)", "Spark LSH r=1,0, L=32", "1,000 / skipped", "87,2%", "1.452 / -", "3.347,7 MiB"],
        ],
        [1.15, 1.40, 0.90, 0.68, 0.85, 1.32],
        font_pt=8.0,
    )
    b3.add_p(
        "Đối với đối chứng trước và sau làm sạch GIGO: (1) ở phép kiểm chứng ghép cặp 10.000 chỉ mục + 50 truy vấn chung khóa (sensor_id, start_ts, end_ts) trên METR-LA (stride = 12), nếu loại cửa sổ raw chứa 0.0 theo quy tắc lọc mặc định thì 0/10.050 vector đổi (100% trùng top-10), còn khi thăm dò giữ 0.0 ở raw có 247/10.050 vector chỉ mục đổi và 10/50 truy vấn đổi tập top-10 (trùng TB 97,8%); đây là phép so sánh duy nhất dùng chung cùng tập truy vấn; (2) ở thí nghiệm đối chứng quy mô đầy đủ trên hai bộ Parquet sạch GIGO (cùng cấu hình stride = 1, efC = 40, M = 32, k = 10, 200 truy vấn, seed = 11, trung vị 3 lần lặp, Bảng 3.13), làm sạch GIGO không làm thay đổi xu hướng đánh đổi giữa độ chính xác và độ trễ của FAISS HNSW."
    )
    b3.add_table(
        "Bảng 3.13: Đối chứng trung vị 3 lần lặp (stride=1, efC=40, mốc all) giữa dữ liệu thô và dữ liệu sạch GIGO",
        ["Tập dữ liệu", "Cửa sổ hợp lệ (raw → sạch)", "Phương pháp", "Recall@10 (raw → sạch)", "Trễ TB, ms (raw → sạch)"],
        [
            ["METR-LA", "6.275.355 → 6.426.241 (+150.886)", "Exact KNN (Flat fp32 + refine fp64)", "1,000 → 1,000", "23,011 → 24,192"],
            ["METR-LA", "6.275.355 → 6.426.241", "HNSW efSearch=16", "0,963 → 0,968", "0,089 → 0,090"],
            ["METR-LA", "6.275.355 → 6.426.241", "HNSW efSearch=32", "0,993 → 0,991", "0,115 → 0,130"],
            ["METR-LA", "6.275.355 → 6.426.241", "HNSW efSearch=64", "0,997 → 0,998", "0,204 → 0,213"],
            ["METR-LA", "6.275.355 → 6.426.241", "HNSW efSearch=128", "1,000 → 1,000", "0,350 → 0,368"],
            ["PEMS-BAY", "16.924.298 → 16.929.304 (+5.006)", "Exact KNN (Flat fp32 + refine fp64)", "1,000 → 1,000", "81,698 → 84,452"],
            ["PEMS-BAY", "16.924.298 → 16.929.304", "HNSW efSearch=16", "0,929 → 0,942", "0,207 → 0,178"],
            ["PEMS-BAY", "16.924.298 → 16.929.304", "HNSW efSearch=32", "0,962 → 0,974", "0,286 → 0,277"],
            ["PEMS-BAY", "16.924.298 → 16.929.304", "HNSW efSearch=64", "0,974 → 0,990", "0,516 → 0,490"],
            ["PEMS-BAY", "16.924.298 → 16.929.304", "HNSW efSearch=128", "0,992 → 0,991", "0,914 → 0,873"],
        ],
        [0.85, 1.75, 1.25, 1.20, 1.25],
        font_pt=8.0,
    )
    b3.add_p(
        "Phân tích Bảng 3.13 (cột dữ liệu thô lấy trung vị 3 lần lặp tại efC = 40; trung vị 9 lần lặp Exact KNN là 23,002 và 81,670 ms; toàn bảng thống nhất làm tròn nửa lên 3 chữ số thập phân): (i) xét cả 3 mốc 1M, 5M và all, Recall@10 chỉ dao động từ −1,3 đến +1,6 điểm % và độ trễ từ −14,0% đến +14,1% theo cả hai chiều, thời gian dựng và dung lượng chỉ mục tăng tuyến tính theo N (từ 183,7 lên 200,9 s và từ 1.915,9 lên 1.961,9 MiB trên METR-LA; từ 770,1 lên 791,6 s và từ 5.166,9 lên 5.168,4 MiB trên PEMS-BAY; đỉnh RSS trung vị 5.722 MiB / tối đa 5.758 MiB trên METR-LA và trung vị 10.412 MiB / tối đa 10.511 MiB trên PEMS-BAY); (ii) kiểm chứng độc lập trên toàn bộ 4 bộ Parquet (02_pyspark_gigo/verify_gate_a.py) xác nhận sai số bằng 0 cho quy tắc span = 55 phút và lý do tập sạch có nhiều cửa sổ hợp lệ hơn tập raw: trên METR-LA, nội suy 24.254 ô 0.0 ngắn khôi phục 816.672 − 665.786 = +150.886 cửa sổ; trên PEMS-BAY, GIGO nội suy toàn bộ 521 ô 0.0 tách rời (phục hồi đúng 521 × 12 = +6.252 cửa sổ) và chỉ xóa 521 dòng > 80 mph theo cụm dài (mất 1.246 cửa sổ) nên hiệu ròng đạt +6.252 − 1.246 = +5.006 cửa sổ; (iii) cần lưu ý hai giới hạn thực nghiệm: tập 200 truy vấn được bốc ngẫu nhiên riêng trên raw và sạch nên chênh lệch Recall phản ánh chủ yếu khác biệt mẫu truy vấn (phép so sánh cùng truy vấn là đối chứng ghép cặp 10K cục bộ), hai mẻ đo thực hiện ở hai phiên độc lập trên cùng máy ảo nên không diễn giải chênh lệch độ trễ vài phần trăm; và (iv) ở chế độ stride = 1 với chia ngẫu nhiên, các cửa sổ liền kề cùng cảm biến chồng lấn 11/12 bước (55/60 phút), do đó kết quả 6,28M–16,92M vector phản ánh bài kiểm tra chịu tải (stress-test) chỉ mục ANN ở mật độ cao chứ không phải bài toán truy hồi/dự báo tách thời gian tuyệt đối."
    )

    b3.add_heading("Thí nghiệm đối chứng mở rộng: FAISS IVF-Flat, IVF-PQ, đặc trưng đồ thị 24D và hiệu chỉnh không rò rỉ (stride = 12)", level=3)
    b3.add_p(
        "Để bổ sung góc nhìn tiết kiệm bộ nhớ RAM của họ chỉ mục Voronoi (IVF-Flat, IVF-PQ), kiểm chứng biểu diễn đặc trưng không–thời gian có tích hợp đồ thị lân cận (+graph 24D) và loại bỏ hoàn toàn rò rỉ ngưỡng oracle ở Spark LSH join, nhóm thực hiện 3 lượt thí nghiệm mở rộng riêng biệt (run_id: 20261219T045737Z, 20261219T051549Z và 20261219T052335Z trong knn_lsh_faiss_results.csv) trên dữ liệu sạch GIGO ở stride = 12 trên máy x86_64/AMD64 (16 CPU logic, 15,69 GB RAM). Khác với bảng chính stride = 1 ở Mục 3.4.4 (chịu tải 6,28M–16,92M vector chia ngẫu nhiên), loạt thí nghiệm mở rộng này áp dụng: (i) phân chia theo thời gian thực (split_mode = temporal) chọn 200 truy vấn đánh giá và 50 truy vấn hiệu chỉnh độc lập (--calib-queries 50) từ vùng holdout cuối chuỗi cách tập chỉ mục bằng vùng đệm an toàn (nên N_base đạt 473.368 trên 537.217 cửa sổ METR-LA và 1.241.754 trên 1.411.398 cửa sổ PEMS-BAY); (ii) đánh giá Recall@10 của FAISS IVF-PQ bằng khoảng cách Euclid thật float64 giữa truy vấn và vector gốc base[ids] thay vì khoảng cách lượng tử ADC; và (iii) ghép thêm 12 chiều vận tốc trung bình có trọng số của các cảm biến lân cận từ ma trận kề Gaussian (adj_mx.pkl và adj_mx_bay.pkl) để tạo vector không–thời gian 24 chiều (+graph 24D)."
    )
    b3.add_table(
        "Bảng 3.14: Đối chứng mở rộng 6 phương pháp trên dữ liệu sạch 12D (stride = 12, split temporal, máy x86_64 16 CPU)",
        ["Tập dữ liệu (N_base)", "Phương pháp & Cấu hình", "Recall@10", "Ứng viên", "Trễ TB / p95 (ms)", "Build (s)", "Index (MiB)"],
        [
            ["METR-LA sạch (473.368)", "Exact KNN (Flat fp32 + refine fp64)", "1,0000", "100%", "4,043 / 4,769", "0,01", "21,67"],
            ["METR-LA sạch (473.368)", "Spark LSH ann (r=4, L=8)", "1,0000", "82,09%", "240,55 / 271,24", "0,92", "343,13"],
            ["METR-LA sạch (473.368)", "Spark LSH join (r=4, L=8, calib)", "0,9230", "80,45%", "758,34 / -", "0,92", "343,13"],
            ["METR-LA sạch (473.368)", "FAISS HNSW (M=32, efS=64)", "0,9985", "0,291%", "0,155 / 0,194", "8,97", "144,51"],
            ["METR-LA sạch (473.368)", "FAISS IVF-Flat (nlist=688, np=16)", "0,9935", "3,142%", "0,121 / 0,155", "4,04", "25,32"],
            ["METR-LA sạch (473.368)", "FAISS IVF-PQ (nlist=688, M=4, np=16)", "0,6135", "3,142%", "0,138 / 0,173", "4,92", "5,47"],
            ["PEMS-BAY sạch (1.241.754)", "Exact KNN (Flat fp32 + refine fp64)", "1,0000", "100%", "7,263 / 8,585", "0,02", "56,84"],
            ["PEMS-BAY sạch (1.241.754)", "Spark LSH ann (r=4, L=8)", "1,0000", "87,30%", "525,60 / 567,95", "2,02", "900,10"],
            ["PEMS-BAY sạch (1.241.754)", "Spark LSH join (n_base > 600K)", "skipped", "89,46%", "-", "2,02", "900,10"],
            ["PEMS-BAY sạch (1.241.754)", "FAISS HNSW (M=32, efS=64)", "0,9855", "0,112%", "0,116 / 0,148", "25,91", "379,13"],
            ["PEMS-BAY sạch (1.241.754)", "FAISS IVF-Flat (nlist=1114, np=16)", "0,9970", "2,407%", "0,268 / 0,424", "9,23", "66,38"],
            ["PEMS-BAY sạch (1.241.754)", "FAISS IVF-PQ (nlist=1114, M=4, np=16)", "0,5950", "2,407%", "0,292 / 0,444", "15,67", "14,28"],
        ],
        [1.15, 1.50, 0.65, 0.62, 0.96, 0.58, 0.84],
        font_pt=7.9,
    )
    b3.add_table(
        "Bảng 3.15: Đối chứng vector không–thời gian tích hợp đồ thị +graph 24D (stride = 12, split temporal)",
        ["Tập dữ liệu +graph (N_base)", "Phương pháp & Cấu hình", "Recall@10", "Ứng viên", "Trễ TB / p95 (ms)", "Build (s)", "Index (MiB)"],
        [
            ["METR-LA 24D (473.368)", "Exact KNN (Flat fp32 + refine fp64)", "1,0000", "100%", "3,061 / 3,648", "0,01", "43,34"],
            ["METR-LA 24D (473.368)", "Spark LSH join (r=4, L=8, calib)", "0,8820", "84,22%", "1.357,19 / -", "0,88", "386,48"],
            ["METR-LA 24D (473.368)", "FAISS HNSW (M=32, efS=64)", "0,9925", "0,314%", "0,110 / 0,136", "7,93", "166,18"],
            ["METR-LA 24D (473.368)", "FAISS IVF-Flat (nlist=688, np=16)", "0,9925", "3,094%", "0,152 / 0,199", "3,39", "47,02"],
            ["METR-LA 24D (473.368)", "FAISS IVF-PQ (nlist=688, M=4, np=16)", "0,3815", "3,094%", "0,113 / 0,144", "4,85", "5,51"],
            ["PEMS-BAY 24D (1.241.754)", "Exact KNN (Flat fp32 + refine fp64)", "1,0000", "100%", "8,888 / 10,368", "0,03", "113,69"],
            ["PEMS-BAY 24D (1.241.754)", "Spark LSH ann (r=4, L=8)", "1,0000", "93,24%", "543,52 / 603,94", "1,97", "1.013,80"],
            ["PEMS-BAY 24D (1.241.754)", "FAISS HNSW (M=32, efS=64)", "0,9950", "0,116%", "0,130 / 0,173", "26,55", "435,98"],
            ["PEMS-BAY 24D (1.241.754)", "FAISS IVF-Flat (nlist=1114, np=16)", "0,9970", "2,093%", "0,273 / 0,358", "8,94", "123,27"],
            ["PEMS-BAY 24D (1.241.754)", "FAISS IVF-PQ (nlist=1114, M=4, np=16)", "0,3750", "2,093%", "0,215 / 0,279", "11,41", "14,35"],
        ],
        [1.15, 1.50, 0.65, 0.62, 0.96, 0.58, 0.84],
        font_pt=7.9,
    )
    b3.add_p(
        "Bốn kết luận kỹ thuật rút ra từ Bảng 3.14 và Bảng 3.15: (1) FAISS IVF-Flat là phương án cân bằng bộ nhớ–độ chính xác vượt trội khi RAM hạn chế: trên PEMS-BAY 12D (1,24M vector), IVF-Flat (nprobe = 16) đạt Recall@10 = 0,9970 ở 0,268 ms (nhanh hơn Exact KNN 27×) nhưng chỉ tốn 66,38 MiB RAM (gọn hơn HNSW 5,7× và dựng nhanh hơn 2,8×); (2) FAISS IVF-PQ (M = 4 đoạn con, 8 bit) nén chỉ mục mạnh nhất — chỉ 5,47 MiB (METR-LA) và 14,28 MiB (PEMS-BAY, nhỏ hơn HNSW 26,5×) — nhưng khi tính đúng Recall@10 trên khoảng cách Euclid thật float64, sai số lượng tử hóa tạo trần Recall@10 quanh 0,595–0,614 ở 12D và tụt xuống 0,375–0,382 ở 24D (dù tăng nprobe lên 64), cho thấy muốn dùng IVF-PQ cho bài toán tốc độ giao thông cần tăng số đoạn con M hoặc gắn tầng tinh lọc (IndexRefineFlat); (3) mở rộng sang đặc trưng không–thời gian +graph 24D làm dung lượng Exact KNN tăng gấp đôi (56,84 → 113,69 MiB trên PEMS-BAY), nhưng HNSW M = 32 chỉ tăng ~15% bộ nhớ (379,13 → 435,98 MiB) và vẫn đạt Recall@10 = 0,9950 ở 0,130 ms (nhanh hơn Exact KNN 68,5×); và (4) khi tách 50 truy vấn hiệu chỉnh độc lập (calib = True) để loại bỏ rò rỉ oracle, Recall@10 của spark_lsh_join trên METR-LA 473K giảm thực tế từ cận trên oracle (~0,955) xuống 0,9230 (12D) và 0,8820 (24D), phản ánh trung thực độ lệch phân phối ngưỡng khoảng cách trên tập kiểm tra tách thời gian."
    )

    # --- 3.5 ---
    b3.add_heading("Kịch bản 4: Case Study TP.HCM (Hàng Xanh + Thời tiết) & Web Dashboard", level=2)

    b3.add_heading("Kiểm chứng tự động 15 tiêu chí GIS và rà soát thực địa đồ thị Hàng Xanh", level=3)
    b3.add_p(
        "Đồ thị mạng lưới đường bộ quanh tâm Ngã tư Hàng Xanh (10.8012, 106.7114) được kiểm định tự động qua 04_hcm_dashboard/build_gis_inspection_map.py và rà soát thực địa tại 04_hcm_dashboard/gis_inspection_notes.md. Trên tổng số 15 tiêu chí kiểm tra cấu trúc đồ thị Hàng Xanh và 5 tiêu chí kiểm tra bản đồ 207 cảm biến METR-LA (Bảng 3.16), hệ thống đạt 19 PASS, 0 FAIL và chỉ có 1 cảnh báo WARN duy nhất tại nút biên HX_20."
    )
    b3.add_table(
        "Bảng 3.16: Tổng hợp kết quả kiểm chứng GIS tự động đồ thị Hàng Xanh và cảm biến METR-LA",
        ["Đối tượng kiểm tra", "Nhóm tiêu chí kiểm định", "Trạng thái", "Kết quả đo thực tế"],
        [
            ["Đồ thị Hàng Xanh", "Số lượng nút (15–25) & tính duy nhất mã", "PASS", "20 nút (HX_01–HX_20), không trùng node_id/node_code"],
            ["Đồ thị Hàng Xanh", "Khớp tọa độ UTM 48N vs. Haversine (≤ 25 m)", "PASS", "Đầy đủ utm_x/utm_y; sai lệch khoảng cách tâm tối đa 4,9 m"],
            ["Đồ thị Hàng Xanh", "Nằm trong bán kính trích xuất 1.000 m", "WARN", "Nút biên HX_20 ở 1.117,4 m (1.122 m Haversine) trên trục XVNT"],
            ["Đồ thị Hàng Xanh", "Toàn vẹn cạnh (đầu mút, không self-loop/trùng)", "PASS", "37 cung hợp lệ, 0 self-loop, 0 cạnh trùng, độ dài/chim bay ≥ 0,932"],
            ["Đồ thị Hàng Xanh", "Bậc vào/ra, cô lập, cờ một chiều/hai chiều", "PASS", "0 nút cô lập; HX_14 chỉ ra (0/1), HX_20 chỉ vào (1/0); 14 cặp 2 chiều khớp oneway"],
            ["Cảm biến METR-LA", "Đủ 207 cảm biến, duy nhất, thuộc vùng LA", "PASS (5/5)", "207/207 khớp sensor_audit.csv; lat 34.0430–34.2216, lon -118.5368–-118.1829"],
        ],
        [1.15, 2.05, 0.85, 2.25],
        font_pt=8.2,
    )
    b3.add_p(
        "Qua đối chiếu bản đồ thực tế (hang_xanh_gis_check.html), nút biên HX_20 được giữ lại vì cung E_35 (từ HX_17 đến HX_20, dài 200,51 m) kéo dài từ nút HX_17 bên trong vùng 1.000 m ra hướng Cầu Thị Nghè để bảo toàn liên thông hành lang Xô Viết Nghệ Tĩnh phía Nam và ổn định ma trận W kích thước 20 × 20. Đồng thời, toàn bộ 9 cung một chiều (Bảng 3.17) phản ánh chính xác tổ chức phân luồng giao thông thực tế khu vực Bình Thạnh (như đường Đinh Bộ Lĩnh một chiều từ Cầu Đinh Bộ Lĩnh vào Hàng Xanh, đường Xô Viết Nghệ Tĩnh một chiều đi Cầu Sơn – Ung Văn Khiêm và hai dải phân cách cứng đại lộ Điện Biên Phủ qua nút Nguyễn Gia Trí)."
    )
    b3.add_table(
        "Bảng 3.17: Kiểm chứng thực địa 9 cung đường một chiều trên đồ thị Hàng Xanh (20 nút, 37 cung)",
        ["Mã cạnh", "Chiều lưu thông", "Tuyến đường (OSM)", "Độ dài (m) / Cấp đường", "Diễn giải phân luồng thực tế"],
        [
            ["E_05", "HX_01 → HX_11", "Cầu Sơn / Xô Viết Nghệ Tĩnh", "577,99 m · primary (3 làn)", "Luồng một chiều trên XVNT từ Hàng Xanh đi Cầu Sơn"],
            ["E_27", "HX_11 → HX_18", "Xô Viết Nghệ Tĩnh", "314,10 m · primary (3 làn)", "Nối tiếp luồng một chiều hướng ngã năm Đài Liệt Sĩ / Ung Văn Khiêm"],
            ["E_31", "HX_14 → HX_04", "Đinh Bộ Lĩnh / Cầu Đinh Bộ Lĩnh", "594,79 m · primary (4 làn)", "Cửa ngõ một chiều từ Cầu Đinh Bộ Lĩnh đổ vào Hàng Xanh (HX_14: in=0, out=1)"],
            ["E_13", "HX_04 → HX_03", "Đinh Bộ Lĩnh", "201,51 m · primary (4 làn)", "Tiếp nối dòng Đinh Bộ Lĩnh từ Bạch Đằng về giao lộ Điện Biên Phủ"],
            ["E_36", "HX_18 → HX_15", "Ung Văn Khiêm", "491,21 m · secondary (2 làn)", "Nhánh kết nối trục Ung Văn Khiêm rẽ sang Nguyễn Gia Trí (D2)"],
            ["E_08", "HX_02 → HX_08", "Điện Biên Phủ", "312,33 m · trunk (4 làn)", "Chiều ra Cầu Văn Thánh 1 dọc dải phân cách đại lộ Điện Biên Phủ"],
            ["E_19", "HX_07 → HX_02", "Điện Biên Phủ", "214,70 m · trunk (4 làn)", "Chiều ngược hướng Tây từ nút Nguyễn Gia Trí về chân Cầu vượt Hàng Xanh"],
            ["E_21", "HX_08 → HX_07", "Điện Biên Phủ", "81,64 m · trunk (4 làn)", "Đoạn nối quay đầu dọc dải phân cách cứng tại nút Nguyễn Gia Trí"],
            ["E_35", "từ HX_17 đến HX_20", "Xô Viết Nghệ Tĩnh", "200,51 m · primary (2 làn)", "Nhánh một chiều hướng về Thị Nghè (giữ HX_20 để bảo toàn biên Nam)"],
        ],
        [0.58, 1.00, 1.45, 1.32, 1.95],
        font_pt=8.0,
    )

    b3.add_heading("Phân tích bối cảnh khí tượng Open-Meteo và nguyên tắc đồng bộ OLS", level=3)
    b3.add_p(
        "Chuỗi khí tượng 90 ngày mùa mưa (16/08 – 13/11/2026, 2.160 giờ liên tục theo Asia/Ho_Chi_Minh) trích xuất từ API Open-Meteo [17] tại lưới gần nhất (10.791, 106.711) của Hàng Xanh (Bảng 3.18 và Hình 3.2b) cho thấy đặc thù mưa nhiệt đới rõ rệt: có tới 88/90 ngày ghi nhận mưa (tổng vũ lượng tích lũy 696,5 mm) và 898/2.160 giờ có mưa (41,6%). Trong 111 giờ có cường độ mưa vừa đến lớn (≥ 2,0 mm/h), tần suất tập trung chủ yếu vào khung giờ chiều 13:00–17:00 (cao nhất lúc 16:00 với 18 giờ và 17:00 với 11 giờ), trùng với khung giờ cao điểm tan tầm tại nút giao Hàng Xanh. Tuân thủ nguyên tắc Mục 2.5, dữ liệu này phục vụ lớp bối cảnh khí tượng GIS và không chạy hồi quy OLS chéo vùng với METR-LA/PEMS-BAY."
    )
    b3.add_table(
        "Bảng 3.18: Thống kê mô tả 90 ngày dữ liệu khí tượng Open-Meteo khu vực Hàng Xanh (N = 2.160 giờ)",
        ["Biến khí tượng", "Trung bình", "Độ lệch chuẩn", "Min / Q2 (Median) / Max", "Chỉ số đặc trưng mùa mưa"],
        [
            ["Lượng mưa (precipitation, mm/h)", "0,322", "0,865", "0,0 / 0,0 / 10,4 mm/h", "898 giờ mưa (41,6%); 88/90 ngày mưa; đỉnh ngày 41,6 mm (22/09/2026)"],
            ["Nhiệt độ 2m (temperature_2m, °C)", "27,81", "2,27", "24,2 / 27,1 / 34,7 °C", "Biên độ ngày–đêm dịu hơn khi mưa chiều kéo dài"],
            ["Độ ẩm tương đối (relative_humidity_2m, %)", "82,51", "12,66", "42,0 / 86,0 / 100,0 %", "75% số giờ có độ ẩm ≥ 74%"],
            ["Tốc độ gió 10m (wind_speed_10m, km/h)", "7,37", "4,00", "0,0 / 6,7 / 22,3 km/h", "Gió nhẹ đến trung bình, cực đại 22,3 km/h khi giông"],
        ],
        [1.75, 0.72, 0.78, 1.35, 1.70],
        font_pt=8.2,
    )

    b3.add_heading("Triển khai Web Dashboard tương tác (Streamlit + Folium)", level=3)
    b3.add_p(
        "Ứng dụng Web Dashboard xây dựng bằng Streamlit (04_hcm_dashboard/app.py) nạp trực tiếp các tệp kết quả CSV và tổ chức thành bốn trang chức năng: Tổng quan pipeline, Bản đồ GIS Hàng Xanh / METR-LA và thời tiết, Benchmark Explorer, và LSH/ANN Explorer. Hệ thống đã được kiểm thử tự động trên cả 4 trang và rà soát hiển thị trực quan để đảm bảo thống nhất số liệu với kết quả thực nghiệm (bao gồm lượt benchmark chuẩn 2befd6f5 và cả 6 phương pháp tìm kiếm cùng vector đồ thị 24D). Đối với Exact KNN trên dữ liệu thô, giao diện Dashboard hiển thị trung vị của 9 lần đo gộp qua ba cấu hình efConstruction, trong khi Bảng 3.13 tổng hợp 3 lần đo cùng cấu hình efConstruction = 40 nên độ trễ chênh lệch nhẹ theo phạm vi lấy mẫu. Chín ảnh chụp giao diện ở Hình 3.8 đến Hình 3.16 được ghi nhận trực tiếp trong môi trường có kết nối Internet với đầy đủ lớp nền bản đồ OpenStreetMap [18] cùng phần phân tích chi tiết đi kèm dưới mỗi hình."
    )
    for filename, caption, analysis in DASHBOARD_FIGURES:
        image_path = BASE_DIR / "04_hcm_dashboard" / "nghiem_thu_anh" / filename
        if not image_path.is_file():
            raise FileNotFoundError(f"Thiếu ảnh nghiệm thu Dashboard: {image_path}")
        b3.add_figure(image_path, caption, width_in=4.3)
        b3.add_p(analysis, space_before=2, space_after=6)

    # --- 3.6 ---
    b3.add_heading("Đánh giá ưu nhược điểm và khả năng mở rộng của hệ thống", level=2)
    b3.add_bullet(
        "Ưu điểm",
        "Tính tái lập và kiểm soát chất lượng cao nhờ lược đồ Parquet chuẩn 6 cột (TIMESTAMP_NTZ), module đo kiểm tài nguyên độc lập psutil cho toàn cây tiến trình Python+JVM, khắc phục triệt tiêu số học float32 bằng refine_fp64, giải pháp Parquet trung gian cho windows_to_numpy(), và tính minh bạch phương pháp luận (tách biệt dữ liệu Mỹ với bối cảnh TP.HCM).",
    )
    b3.add_bullet(
        "Hạn chế thực nghiệm hiện tại",
        "(1) Cụm Spark chạy ở chế độ cục bộ đa lõi local[*] trên một máy nên chưa đo được độ trễ mạng đa máy (executor shuffle/broadcast) trong cụm YARN/Kubernetes; (2) Spark BRP-LSH thiếu khuếch đại AND nên tỷ lệ ứng viên còn cao (82–90%) trên không gian 12 chiều; và (3) Case Study Hàng Xanh chưa có chuỗi vận tốc cảm biến 24/7 cùng kỳ với Open-Meteo (08–11/2026) để kiểm định hệ số hồi quy OLS tại chỗ.",
    )
    b3.add_bullet(
        "Khả năng mở rộng kiến trúc",
        "Định dạng Parquet phân vùng year_month và cấu hình AQE của Spark cho phép chuyển thẳng sang cụm Spark nhiều máy hoặc Databricks/EMR mà không đổi logic xử lý; đồ thị 20 nút Hàng Xanh và ma trận Laplacian W đã chuẩn hóa sẵn sàng gắn luồng tốc độ từ Camera AI hoặc API giao thông đô thị khi được cấp quyền truy cập.",
    )

    # ==========================================================================
    # G. KẾT LUẬN & HƯỚNG PHÁT TRIỂN (~2 TRANG)
    # ==========================================================================
    b_concl = SectionBuilder(doc, anchor_concl)
    b_concl.add_p("1. Kết luận tổng hợp và đối chiếu mức độ đạt mục tiêu đề tài", bold=True, space_before=6)
    b_concl.add_p(
        "Đồ án của Nhóm 11 đã xây dựng và đánh giá trọn vẹn pipeline xử lý dữ liệu lớn giao thông đồ thị không-thời gian, kết hợp định dạng lưu trữ cột Apache Parquet, tính toán phân tán PySpark, quy trình kiểm tra chất lượng và làm sạch GIGO, cùng các thuật toán tìm kiếm láng giềng gần đúng quy mô lớn. Toàn bộ kết quả kiểm chứng lưới thời gian trên 532 cảm biến, thực nghiệm benchmark trước và sau làm sạch GIGO, kiểm định bản đồ GIS và ứng dụng Web Dashboard 4 trang đều được đối chiếu nhất quán với dữ liệu thực nghiệm (Bảng 4.1)."
    )
    b_concl.add_table(
        "Bảng 4.1: Đối chiếu mức độ hoàn thành 5 mục tiêu đề tài với kết quả thực nghiệm đã kiểm chứng",
        ["Mục tiêu đề ra", "Sản phẩm & Giải pháp triển khai", "Kết quả định lượng đạt được"],
        [
            ["Mục tiêu 1: Pipeline phân tán & Lưu trữ cột Parquet", "Lược đồ Parquet chuẩn 6 cột (TIMESTAMP_NTZ), phân vùng year_month, nén Snappy, Spark Tuning 48p + Parquet trung gian", "Giảm 7,1× dung lượng METR-LA (9,8 MiB) và 3,2× PEMS-BAY (25,4 MiB); Spark tuned giảm 34% RAM export (31–40% ở các tác vụ nặng) và xuất được 16,92M vector"],
            ["Mục tiêu 2: Kiểm tra chất lượng & Tiền xử lý GIGO", "Script gigo_data_audit.py, pipeline gigo_cleaning.py, gap_origin_audit.py & verify_gate_a.py", "Kiểm tra 24.032.004 ô; GIGO nội suy 24.254 điểm METR-LA và 868 điểm PEMS-BAY (0 null/0/ngoại lai đầu ra); kiểm chứng khớp 100% trên 532 cảm biến (11.016 gap METR-LA, 393 gap / 3.900 DST PEMS-BAY)"],
            ["Mục tiêu 3: Đối chứng Pandas vs. PySpark (1M–17M)", "Module benchmark_profiler.py đo cô lập Wall-clock Time và Peak RSS trên 4 mốc quy mô PEMS-BAY", "Xác định điểm đảo chiều quy mô ở 10M dòng (GroupBy 1,40×) và điểm gãy mem_limit của Pandas tại 16,94M dòng (> 3.217 MiB), trong khi PySpark xong trong 4,18 s (2.185 MiB)"],
            ["Mục tiêu 4: Đối chứng KNN vs. LSH vs. ANN FAISS", "Khắc phục triệt tiêu float32 bằng refine_fp64; đối chứng stride=12 (10K–1,41M) & chính thức ở stride = 1 trên dữ liệu thô và sạch", "HNSW (M=32, ef=64) đạt Recall@10 = 0,9965 / 0,204 ms trên 6,28M METR-LA raw (113×) và 0,9740 / 0,516 ms trên 16,92M PEMS-BAY raw (158×); trên Parquet sạch giữ ổn định 0,998 / 0,213 ms (6,43M) và 0,990 / 0,490 ms (16,93M); giải thích giới hạn BRP-LSH"],
            ["Mục tiêu 5: Case Study TP.HCM & Web Dashboard", "Đồ thị OSMnx Hàng Xanh, chuỗi khí tượng Open-Meteo 90 ngày, kiểm chứng GIS & Dashboard Streamlit 4 trang", "19/20 tiêu chí GIS PASS, 1 WARN, 0 FAIL; Dashboard đã kiểm thử tự động 4/4 trang và đối chiếu thống nhất toàn bộ số liệu hiển thị"],
        ],
        [1.45, 2.25, 2.60],
        font_pt=8.2,
    )

    b_concl.add_p("2. Hạn chế còn tồn tại", bold=True, space_before=6)
    b_concl.add_bullet(
        "Môi trường chạy phân tán một máy (local[*])",
        "Các phép đo Spark Tuning và Benchmark được thực thi trên máy ảo đơn lẻ đa lõi (4–6 vCPU), do đó chưa phản ánh độ trễ truyền thông mạng giữa các Worker Node, cơ chế phân phối dữ liệu HDFS nhiều rack và tối ưu Broadcast Hash Join trên cụm vật lý phân tán thực thụ.",
    )
    b_concl.add_bullet(
        "Chưa hoàn tất dữ liệu tốc độ thực địa tại TP.HCM để chạy OLS cùng kỳ",
        "Dữ liệu Open-Meteo giai đoạn 08–11/2026 tại Hàng Xanh chỉ dừng ở vai trò lớp bối cảnh khí tượng trên Dashboard GIS; do chưa có nguồn tốc độ xe 5 phút công khai đồng địa điểm và đồng thời gian, đề tài không đưa ra kết luận hồi quy mưa–tốc độ cho TP.HCM.",
    )
    b_concl.add_bullet(
        "Hạn chế thuật toán Spark BRP-LSH ở số chiều thấp",
        "Cài đặt gốc của Spark MLlib chỉ sử dụng khuếch đại OR (K = 1) và không hỗ trợ cấu trúc đồ thị lân cận, dẫn đến tỷ lệ ứng viên cao (82–90%) và quá tải khi join lô 1,41M vector.",
    )

    b_concl.add_p("3. Hướng phát triển tương lai", bold=True, space_before=6)
    b_concl.add_bullet(
        "Mở rộng xử lý luồng thời gian thực (Streaming Pipeline)",
        "Tích hợp Apache Kafka làm tầng thu nhận sự kiện vận tốc 5 phút kết hợp Spark Structured Streaming và bộ chỉ mục FAISS cập nhật gia tăng (incremental indexing) trên cụm Kubernetes/YARN nhiều node để phục vụ cảnh báo ùn tắc trực tuyến.",
    )
    b_concl.add_bullet(
        "Kết nối dữ liệu vận tốc thực địa tại TP.HCM lên đồ thị G_HX",
        "Thu thập hoặc đồng bộ dữ liệu tốc độ giao thông theo cung đường từ Camera AI / API giao thông đô thị TP.HCM để ánh xạ trực tiếp lên 37 cung của đồ thị Hàng Xanh, từ đó chạy kiểm định hồi quy OLS tác động mưa ngập theo đúng 4 điều kiện đồng bộ không–thời gian.",
    )
    b_concl.add_bullet(
        "Tích hợp mô hình học sâu đồ thị không–thời gian (ST-GNN)",
        "Sử dụng tập dữ liệu sạch Parquet từ pipeline GIGO và ma trận trọng số W làm đầu vào cho các kiến trúc dự báo đa bước như DCRNN hoặc Graph WaveNet (đồ thị có hướng, dùng hai ma trận chuyển bước ngẫu nhiên D_O⁻¹W và D_I⁻¹Wᵀ; Laplacian chuẩn hóa chỉ dùng cho GCN phổ trên đồ thị vô hướng), kết hợp kết quả truy vấn mẫu kẹt xe tương đồng từ FAISS HNSW làm đặc trưng tham chiếu lịch sử.",
    )

    # ==========================================================================
    # H. TÀI LIỆU THAM KHẢO (CHUẨN IEEE)
    # ==========================================================================
    b_refs = SectionBuilder(doc, None)
    refs = [
        "[1] Y. Li, R. Yu, C. Shahabi, and Y. Liu, \"Diffusion convolutional recurrent neural network: Data-driven traffic forecasting,\" in Proc. Int. Conf. Learning Representations (ICLR), Vancouver, BC, Canada, 2018.",
        "[2] M. Zaharia, R. S. Xin, P. Wendell, T. Das, M. Armbrust, A. Dave, X. Meng, J. Rosen, S. Venkataraman, M. J. Franklin, A. Ghodsi, J. Gonzalez, S. Shenker, and I. Stoica, \"Apache Spark: A unified engine for big data processing,\" Communications of the ACM, vol. 59, no. 11, pp. 56–65, Nov. 2016. DOI: 10.1145/2934664.",
        "[3] P. Indyk and R. Motwani, \"Approximate nearest neighbors: Towards removing the curse of dimensionality,\" in Proc. 30th Annu. ACM Symp. Theory of Computing (STOC), Dallas, TX, USA, 1998, pp. 604–613. DOI: 10.1145/276698.276876.",
        "[4] J. Johnson, M. Douze, and H. Jégou, \"Billion-scale similarity search with GPUs,\" IEEE Transactions on Big Data, vol. 7, no. 3, pp. 535–547, Jul.–Sep. 2021. DOI: 10.1109/TBDATA.2019.2921572.",
        "[5] G. Boeing, \"OSMnx: New methods for acquiring, constructing, analyzing, and visualizing complex street networks,\" Computers, Environment and Urban Systems, vol. 65, pp. 126–139, Sep. 2017. DOI: 10.1016/j.compenvurbsys.2017.05.004.",
        "[6] J. Dean and S. Ghemawat, \"MapReduce: Simplified data processing on large clusters,\" Communications of the ACM, vol. 51, no. 1, pp. 107–113, Jan. 2008. DOI: 10.1145/1327452.1327492.",
        "[7] M. Zaharia, M. Chowdhury, T. Das, A. Dave, J. Ma, M. McCauley, M. J. Franklin, S. Shenker, and I. Stoica, \"Resilient distributed datasets: A fault-tolerant abstraction for in-memory cluster computing,\" in Proc. 9th USENIX Symp. Networked Systems Design and Implementation (NSDI), San Jose, CA, USA, 2012, pp. 15–28.",
        "[8] M. Armbrust, R. S. Xin, C. Lian, Y. Huai, D. Liu, J. K. Bradley, X. Meng, T. Kaftan, M. J. Franklin, A. Ghodsi, and M. Zaharia, \"Spark SQL: Relational data processing in Spark,\" in Proc. ACM SIGMOD Int. Conf. Management of Data, Melbourne, Australia, 2015, pp. 1383–1394. DOI: 10.1145/2723372.2742797.",
        "[9] T. Neumann, \"Efficiently compiling efficient query plans for modern hardware,\" Proc. VLDB Endowment, vol. 4, no. 9, pp. 539–550, 2011. DOI: 10.14778/2002938.2002940.",
        "[10] S. Melnik, A. Gubarev, J. J. Long, G. Romer, S. Shivakumar, M. Tolton, and T. Vassilakis, \"Dremel: Interactive analysis of web-scale datasets,\" Proc. VLDB Endowment, vol. 3, no. 1–2, pp. 330–339, 2010. DOI: 10.14778/1920841.1920886.",
        "[11] A. Gionis, P. Indyk, and R. Motwani, \"Similarity search in high dimensions via hashing,\" in Proc. 25th Int. Conf. Very Large Data Bases (VLDB), Edinburgh, Scotland, 1999, pp. 518–529.",
        "[12] M. Datar, N. Immorlica, P. Indyk, and V. S. Mirrokni, \"Locality-sensitive hashing scheme based on p-stable distributions,\" in Proc. 20th Annu. Symp. Computational Geometry (SoCG), Brooklyn, NY, USA, 2004, pp. 253–262. DOI: 10.1145/997817.997857.",
        "[13] M. S. Charikar, \"Similarity estimation techniques from rounding algorithms,\" in Proc. 34th Annu. ACM Symp. Theory of Computing (STOC), Montréal, Canada, 2002, pp. 380–388. DOI: 10.1145/509907.509965.",
        "[14] Y. A. Malkov and D. A. Yashunin, \"Efficient and robust approximate nearest neighbor search using hierarchical navigable small world graphs,\" IEEE Transactions on Pattern Analysis and Machine Intelligence, vol. 42, no. 4, pp. 824–836, Apr. 2020. DOI: 10.1109/TPAMI.2018.2889473.",
        "[15] M. Aumüller, E. Bernhardsson, and A. Faithfull, \"ANN-Benchmarks: A benchmarking tool for approximate nearest neighbor algorithms,\" Information Systems, vol. 87, Art. no. 101374, Jan. 2020. DOI: 10.1016/j.is.2019.02.006.",
        "[16] Y. Li, R. Yu, C. Shahabi, and Y. Liu, \"METR-LA and PEMS-BAY traffic speed datasets,\" Zenodo, Record 5146275, Jul. 2021. DOI: 10.5281/zenodo.5146275. [Online]. Available: https://zenodo.org/records/5146275",
        "[17] P. Zippenfenig, \"Open-Meteo.com Weather API (Historical Weather API),\" Zenodo, 2023. DOI: 10.5281/zenodo.7970649. [Online]. Available: https://open-meteo.com/en/docs/historical-weather-api",
        "[18] OpenStreetMap Contributors, \"OpenStreetMap road network dataset (Ho Chi Minh City & Los Angeles),\" 2026. [Online]. Available: https://www.openstreetmap.org",
        "[19] Apache Software Foundation, \"Apache Parquet Format and Documentation,\" 2026. [Online]. Available: https://parquet.apache.org/docs/",
        "[20] Apache Software Foundation, \"Apache Spark 3.5 Documentation (Spark SQL, DataFrames, Datasets, and MLlib),\" 2026. [Online]. Available: https://spark.apache.org/docs/3.5.9/",
    ]
    for ref in refs:
        p = b_refs.add_p(ref, space_before=2, space_after=4, align=WD_ALIGN_PARAGRAPH.LEFT, font_size=12, line_spacing=1.15)
        p.paragraph_format.left_indent = Inches(0.35)
        p.paragraph_format.first_line_indent = Inches(-0.35)

    doc.save(str(DOCX_PATH))
    print("SUCCESS: Populated full academic content into", DOCX_PATH)

    # Cập nhật Mục lục, Danh mục Hình/Bảng và kiểm tra số trang thực tế qua Word COM
    def _update_lists_with_pages(fig_entries: list[tuple[str, int]], tbl_entries: list[tuple[str, int]]):
        doc2 = docx.Document(str(DOCX_PATH))
        idx_fig_title = find_idx(doc2, lambda p: p.text.strip() == "DANH MỤC HÌNH VẼ")
        idx_tbl_title = find_idx(doc2, lambda p: p.text.strip() == "DANH MỤC BẢNG")
        idx_abbr_title = find_idx(doc2, lambda p: p.text.strip() == "DANH MỤC TỪ VIẾT TẮT")

        anchor_abbr_list = clear_between(doc2, idx_tbl_title, idx_abbr_title)
        anchor_tbl_list = clear_between(doc2, idx_fig_title, idx_tbl_title)

        def add_list_rows(builder: SectionBuilder, items: list[tuple[str, int]]):
            for cap_txt, pg in items:
                p = builder.add_p("", style="Normal", space_before=2, space_after=2, align=WD_ALIGN_PARAGRAPH.LEFT, font_size=12.5, line_spacing=1.15)
                p.paragraph_format.tab_stops.add_tab_stop(Inches(6.0), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
                r1 = p.add_run(cap_txt)
                r1.font.name = "Times New Roman"
                r1.font.size = Pt(12.5)
                r2 = p.add_run(f"\t{pg}")
                r2.font.name = "Times New Roman"
                r2.font.size = Pt(12.5)

        add_list_rows(SectionBuilder(doc2, anchor_tbl_list), fig_entries)
        add_list_rows(SectionBuilder(doc2, anchor_abbr_list), tbl_entries)
        doc2.save(str(DOCX_PATH))

    def _run_word_com_ps(collect_captions: bool, export_pdf_path: Path | None = None) -> dict:
        import json
        import subprocess
        import tempfile

        ps_body = r"""
param(
    [Parameter(Mandatory=$true)][string]$DocxPath,
    [Parameter(Mandatory=$true)][string]$OutJson,
    [int]$CollectCaptions = 1,
    [string]$ExportPdfPath = ""
)
$ErrorActionPreference = "Stop"
$word = $null
$wdoc = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $wdoc = $word.Documents.Open($DocxPath)
    $wdoc.Repaginate()
    foreach ($toc in $wdoc.TablesOfContents) {
        $toc.Update()
    }
    $wdoc.Fields.Update() | Out-Null
    $wdoc.Repaginate()
    foreach ($toc in $wdoc.TablesOfContents) {
        $toc.UpdatePageNumbers()
    }
    $wdoc.Repaginate()

    $figs = New-Object System.Collections.ArrayList
    $tbls = New-Object System.Collections.ArrayList
    if ($CollectCaptions -eq 1) {
        $rng = $wdoc.Content
        $rng.Find.ClearFormatting()
        $rng.Find.Style = $wdoc.Styles.Item("Caption")
        $rng.Find.Text = ""
        $rng.Find.Forward = $true
        $rng.Find.Wrap = 0
        while ($rng.Find.Execute()) {
            $txt = $rng.Text.Trim().Replace("`r", "")
            $pg = [int]$rng.Information(1)
            if ($txt.StartsWith("Hình ")) {
                [void]$figs.Add(@{ text = $txt; page = $pg })
            } elseif ($txt.StartsWith("Bảng ")) {
                [void]$tbls.Add(@{ text = $txt; page = $pg })
            }
            if ($rng.Start -eq $rng.End) { break }
            $rng.Collapse(0)
        }
    }

    $chapters = New-Object System.Collections.ArrayList
    foreach ($styleName in @("Title", "Heading 1")) {
        $rng = $wdoc.Content
        $rng.Find.ClearFormatting()
        $rng.Find.Style = $wdoc.Styles.Item($styleName)
        $rng.Find.Text = ""
        $rng.Find.Forward = $true
        $rng.Find.Wrap = 0
        while ($rng.Find.Execute()) {
            $txt = $rng.Text.Trim().Replace("`r", "")
            $pg = [int]$rng.Information(1)
            $num = $rng.ListFormat.ListString
            $label = if ($num) { "$num $txt" } else { $txt }
            if ($styleName -eq "Heading 1" -or $txt -in @("MỞ ĐẦU", "KẾT LUẬN & HƯỚNG PHÁT TRIỂN", "TÀI LIỆU THAM KHẢO")) {
                [void]$chapters.Add(@{ label = $label.Trim(); page = $pg })
            }
            if ($rng.Start -eq $rng.End) { break }
            $rng.Collapse(0)
        }
    }

    $lastPg = [int]$wdoc.Paragraphs.Item($wdoc.Paragraphs.Count).Range.Information(1)
    $endPg = [int]$wdoc.Content.Information(3)
    $totalPages = [Math]::Max($lastPg, $endPg)
    $wdoc.Save()

    if ($ExportPdfPath -ne "") {
        # 17 = wdExportFormatPDF
        $wdoc.ExportAsFixedFormat($ExportPdfPath, 17)
    }

    @{
        total_pages = $totalPages
        figs = $figs
        tbls = $tbls
        chapters = $chapters
    } | ConvertTo-Json -Depth 4 | Set-Content -Path $OutJson -Encoding UTF8
} finally {
    if ($wdoc -ne $null) { $wdoc.Close($false) }
    if ($word -ne $null) { $word.Quit() }
}
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            ps_path = tmp / "update_word.ps1"
            json_path = tmp / "word_meta.json"
            ps_path.write_text(ps_body, encoding="utf-8-sig")
            cmd = [
                "powershell",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(ps_path),
                "-DocxPath",
                str(DOCX_PATH.resolve()),
                "-OutJson",
                str(json_path),
                "-CollectCaptions",
                "1" if collect_captions else "0",
            ]
            if export_pdf_path is not None:
                cmd.extend(["-ExportPdfPath", str(export_pdf_path.resolve())])
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=180,
            )
            if proc.returncode != 0 or not json_path.exists():
                raise RuntimeError(proc.stderr.strip() or proc.stdout.strip() or "PowerShell Word COM failed")
            return json.loads(json_path.read_text(encoding="utf-8-sig"))

    def _run_word_com_pywin(collect_captions: bool, export_pdf_path: Path | None = None) -> dict:
        import win32com.client

        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        word.DisplayAlerts = 0
        wdoc = None
        try:
            wdoc = word.Documents.Open(str(DOCX_PATH.resolve()))
            wdoc.Repaginate()
            for toc in wdoc.TablesOfContents:
                toc.Update()
            wdoc.Fields.Update()
            wdoc.Repaginate()
            for toc in wdoc.TablesOfContents:
                toc.UpdatePageNumbers()
            wdoc.Repaginate()

            figs: list[dict[str, object]] = []
            tbls: list[dict[str, object]] = []
            chapters: list[dict[str, object]] = []
            for i in range(1, wdoc.Paragraphs.Count + 1):
                p = wdoc.Paragraphs(i)
                style = str(p.Style.NameLocal)
                txt = p.Range.Text.strip().replace("\r", "")
                pg = int(p.Range.Information(1))
                if collect_captions and style == "Caption" and txt:
                    if txt.startswith("Hình "):
                        figs.append({"text": txt, "page": pg})
                    elif txt.startswith("Bảng "):
                        tbls.append({"text": txt, "page": pg})
                if style == "Heading 1" or (style == "Title" and txt in ("MỞ ĐẦU", "KẾT LUẬN & HƯỚNG PHÁT TRIỂN", "TÀI LIỆU THAM KHẢO")):
                    chapters.append({"label": f"{p.Range.ListFormat.ListString} {txt}".strip(), "page": pg})

            total_pages = max(
                int(wdoc.Paragraphs(wdoc.Paragraphs.Count).Range.Information(1)),
                int(wdoc.Content.Information(3)),
            )
            wdoc.Save()
            if export_pdf_path is not None:
                wdoc.ExportAsFixedFormat(str(export_pdf_path.resolve()), 17)
            return {"total_pages": total_pages, "figs": figs, "tbls": tbls, "chapters": chapters}
        finally:
            if wdoc is not None:
                wdoc.Close(False)
            word.Quit()

    def _sync_word_com(runner, label: str):
        prev_entries: tuple[list[tuple[str, int]], list[tuple[str, int]]] | None = None
        for _ in range(3):
            meta = runner(collect_captions=True, export_pdf_path=None)
            fig_entries = [(item["text"], int(item["page"])) for item in meta.get("figs", [])]
            tbl_entries = [(item["text"], int(item["page"])) for item in meta.get("tbls", [])]
            cur_entries = (fig_entries, tbl_entries)
            _update_lists_with_pages(fig_entries, tbl_entries)
            if cur_entries == prev_entries:
                break
            prev_entries = cur_entries

        final_meta = runner(collect_captions=False, export_pdf_path=PDF_PATH)
        toc_stats = verify_docx_toc_integrity(DOCX_PATH)
        print(
            f"WORD TOC, LISTS & PDF UPDATED ({label}) | Total pages: {final_meta['total_pages']} "
            f"| Figures: {len(fig_entries)}, Tables: {len(tbl_entries)} "
            f"| TOC bookmarks: {toc_stats['defined_toc_bookmarks']} (0 errors)"
        )
        print("EXPORTED PDF:", PDF_PATH)
        for ch in final_meta.get("chapters", []):
            print(f"  - {ch['label']}: page {ch['page']}")

    try:
        import win32com.client  # noqa: F401
        _sync_word_com(_run_word_com_pywin, "win32com")
    except Exception as exc_pywin:
        if os.name == "nt":
            try:
                _sync_word_com(_run_word_com_ps, "PowerShell COM")
                return
            except Exception as exc_ps:
                print(f"Word COM update skipped ({exc_pywin}; {exc_ps})")
        else:
            print("Word COM update skipped:", exc_pywin)

        doc2 = docx.Document(str(DOCX_PATH))
        fig_caps = [
            p.text.strip()
            for p in doc2.paragraphs
            if p.style and p.style.name == "Caption" and p.text.strip().startswith("Hình ")
        ]
        tbl_caps = [
            p.text.strip()
            for p in doc2.paragraphs
            if p.style and p.style.name == "Caption" and p.text.strip().startswith("Bảng ")
        ]
        idx_fig_title = find_idx(doc2, lambda p: p.text.strip() == "DANH MỤC HÌNH VẼ")
        idx_tbl_title = find_idx(doc2, lambda p: p.text.strip() == "DANH MỤC BẢNG")
        idx_abbr_title = find_idx(doc2, lambda p: p.text.strip() == "DANH MỤC TỪ VIẾT TẮT")

        anchor_abbr_list = clear_between(doc2, idx_tbl_title, idx_abbr_title)
        anchor_tbl_list = clear_between(doc2, idx_fig_title, idx_tbl_title)

        def add_fallback_rows(builder: SectionBuilder, captions: list[str]):
            for cap_txt in captions:
                p = builder.add_p("", style="Normal", space_before=2, space_after=2, align=WD_ALIGN_PARAGRAPH.LEFT, font_size=12.5, line_spacing=1.15)
                r1 = p.add_run(f"{cap_txt} ")
                r1.font.name = "Times New Roman"
                r1.font.size = Pt(12.5)
                r2 = p.add_run("(Cập nhật số trang trong Word)")
                r2.font.name = "Times New Roman"
                r2.font.size = Pt(12.5)
                r2.italic = True

        add_fallback_rows(SectionBuilder(doc2, anchor_tbl_list), fig_caps)
        add_fallback_rows(SectionBuilder(doc2, anchor_abbr_list), tbl_caps)
        doc2.save(str(DOCX_PATH))
        print(f"FALLBACK LISTS SYNCED | Figures: {len(fig_caps)}, Tables: {len(tbl_caps)}")


if __name__ == "__main__":
    build_report()
