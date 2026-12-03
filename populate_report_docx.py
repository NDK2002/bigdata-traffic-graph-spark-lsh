"""Nạp toàn văn nội dung học thuật vào Khung_Bao_Cao_Do_An_Phan_Tich_Du_Lieu_Lon.docx.

Chạy idempotent (có thể chạy lại nhiều lần sau khi bổ sung số liệu Tuần 7):
- Giữ nguyên trang bìa, cấu trúc section break (sectPr), header/footer và style CITD/UIT.
- Nạp đầy đủ: Danh mục từ viết tắt, Tóm tắt, Mở đầu, Chương 1 (20 nút Hàng Xanh + Hình 1.1),
  Toàn văn Chương 2 (> 13 trang, 5 mục + Bảng 2.1, Bảng 2.2 + Hình 2.1),
  Chương 3 (Dữ liệu/Hạ tầng + KB1 Audit + KB2 Benchmark 1M–17M + KB3 Sơ bộ + KB4 HCM/Dashboard + chỗ chờ Tuần 7),
  Kết luận & Hướng phát triển, và 15 Tài liệu tham khảo chuẩn IEEE.
- Hỗ trợ tự động cập nhật Mục lục, Danh mục hình/bảng và kiểm tra số trang thực tế qua Word COM (nếu có).
"""

from __future__ import annotations

import os
from pathlib import Path
import docx
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE_DIR = Path(__file__).resolve().parent
DOCX_PATH = BASE_DIR / "Khung_Bao_Cao_Do_An_Phan_Tich_Du_Lieu_Lon.docx"

FIG_1_1 = BASE_DIR / "05_report_slides" / "figures" / "fig_1_1_pipeline_architecture.png"
FIG_2_1 = BASE_DIR / "05_report_slides" / "figures" / "fig_2_1_hang_xanh_gaussian_graph.png"
FIG_3_1 = BASE_DIR / "05_report_slides" / "figures" / "fig_3_1_gigo_and_weather_context.png"
FIG_3_2 = BASE_DIR / "03_benchmarks_similarity" / "figures" / "benchmark_pems_bay_wall_time.png"
FIG_3_3 = BASE_DIR / "03_benchmarks_similarity" / "figures" / "benchmark_pems_bay_peak_ram.png"
FIG_3_4 = BASE_DIR / "03_benchmarks_similarity" / "figures" / "benchmark_pems_bay_speedup.png"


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
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (r_idx == 0 or c_idx > 0) else WD_ALIGN_PARAGRAPH.LEFT
                r = p.add_run(val)
                r.font.name = "Times New Roman"
                r.font.size = Pt(font_pt)
                if r_idx == 0:
                    r.bold = True
                cell.width = Inches(col_widths[c_idx])
        spacer = self.add_p("", space_before=0, space_after=4)
        return tbl


def find_idx(doc, predicate):
    for i, p in enumerate(doc.paragraphs):
        if predicate(p):
            return i
    raise RuntimeError("Không tìm thấy mốc đoạn văn mong muốn trong file Word.")


def build_report():
    doc = docx.Document(str(DOCX_PATH))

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
            ["GIGO", "Garbage In, Garbage Out", "Nguyên lý chất lượng đầu ra phụ thuộc tuyệt đối vào dữ liệu đầu vào"],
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
        "Sự bùng nổ dữ liệu cảm biến trong Hệ thống Giao thông Thông minh (ITS) đặt ra hai thách thức lớn về kỹ thuật Dữ liệu lớn: (1) xử lý làm sạch chuỗi thời gian vận tốc quy mô hàng chục triệu bản ghi bị nhiễu nặng mà không gây tràn bộ nhớ đơn máy; và (2) truy vấn nhanh các mẫu hình ùn tắc lịch sử tương đồng trên không gian vector cửa sổ trượt. Đồ án của Nhóm 11 xây dựng một pipeline xử lý phân tán khép kín sử dụng Apache Spark (PySpark 3.5) kết hợp định dạng lưu trữ cột Apache Parquet (nén Snappy, phân vùng theo tháng), quy trình kiểm toán và làm sạch GIGO, biểu diễn mạng lưới giao thông dạng đồ thị có hướng trọng số Gaussian G = (V, E, W), cùng đối chứng thực nghiệm hai tầng: hiệu năng hệ thống (Pandas vs. PySpark từ 1M đến 16,94M dòng) và thuật toán tìm kiếm tương đồng (Exact KNN vs. PySpark BucketedRandomProjectionLSH vs. FAISS HNSW)."
    )
    b_abs.add_p(
        "Kết quả thực nghiệm trên hai bộ dữ liệu chuẩn quốc tế METR-LA (7.094.304 dòng, 207 cảm biến) và PEMS-BAY (16.937.700 dòng, 325 cảm biến) cho thấy: lưu trữ Parquet chuẩn Data Contract giúp giảm 3,2× đến 7,1× dung lượng đĩa; PySpark duy trì thời gian xử lý ổn định 4,18 giây với 2.185 MB RAM ở bài toán rolling mean 16,94 triệu dòng nơi Pandas chạm ngưỡng tràn RAM (> 3.217 MB); và FAISS HNSW đạt tốc độ truy vấn 0,148 ms trên 1,41 triệu vector (nhanh hơn Exact KNN 35×) với Recall@10 = 0,981 khi chỉ duyệt 0,10% tập ứng viên. Song song đó, đồ án trích xuất thành công đồ thị thực địa cụm Ngã tư Hàng Xanh TP.HCM (20 nút, 37 cạnh, σ = 626,83 m) kết hợp dữ liệu khí tượng Open-Meteo (90 ngày, 2.160 giờ) lên Web Dashboard Streamlit/Folium, đồng thời tuân thủ nghiêm ngặt quy tắc phương pháp luận không ghép chéo hồi quy giữa thời tiết TP.HCM và dữ liệu California."
    )

    # ==========================================================================
    # C. PHẦN MỞ ĐẦU
    # ==========================================================================
    b0 = SectionBuilder(doc, anchor_intro)
    b0.add_p("1. Bối cảnh và Tính cấp thiết của Đề tài", bold=True, space_before=6)
    b0.add_p(
        "Sự bùng nổ của quá trình đô thị hóa tại các siêu đô thị trên thế giới và tại Việt Nam (đặc biệt là Thành phố Hồ Chí Minh) đã tạo ra áp lực khổng lồ lên hạ tầng giao thông đường bộ. Tình trạng ùn tắc kéo dài, tai nạn giao thông và sự lãng phí nhiên liệu đang gây ra những thiệt hại kinh tế nghiêm trọng mỗi năm. Nhằm nâng cao hiệu quả điều phối, các Hệ thống Giao thông Thông minh (Intelligent Transportation Systems — ITS) hiện đại đẩy mạnh triển khai mạng lưới cảm biến đo đếm tự động (Loop Detectors, Camera AI, thiết bị GPS hành trình) dày đặc trên các trục đường huyết mạch."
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
        "Dữ liệu cảm biến thực tế luôn lẫn nhiều giá trị rác như 0.0 (mất nguồn/mất kết nối), NaN hoặc ngoại lai vật lý. Theo nguyên lý GIGO (Garbage In, Garbage Out), nếu không kiểm toán và xử lý bằng nội suy chuẩn xác, mọi phép đo khoảng cách và phân tích sau đó đều sai lệch.",
    )
    b0.add_bullet(
        "Khoảng cách giữa nghiên cứu chuẩn quốc tế và thực tiễn tại Việt Nam",
        "Đa số công trình chỉ benchmark trên dữ liệu cao tốc Mỹ mà thiếu kiểm chứng cấu trúc đồ thị đô thị thực tế tại Việt Nam kết hợp bối cảnh thời tiết mưa ngập nhiệt đới.",
    )
    b0.add_p(
        "Xuất phát từ nhu cầu trên, đề tài “Xây dựng pipeline xử lý dữ liệu lớn mạng lưới giao thông trên cấu trúc đồ thị không–thời gian bằng Apache Spark và kỹ thuật tìm kiếm láng giềng gần đúng (LSH/ANN): Thực nghiệm đối chứng trên METR-LA/PEMS-BAY và ứng dụng phân tích tại TP.HCM kết hợp thời tiết” được triển khai."
    )

    b0.add_p("2. Mục tiêu nghiên cứu cụ thể", bold=True, space_before=6)
    b0.add_bullet("Mục tiêu 1 — Pipeline Phân tán & Lưu trữ Cột", "Xây dựng quy trình Apache Spark (PySpark) kết hợp Parquet (Snappy) phân vùng theo year_month, tối ưu dung lượng đĩa 3,2× – 7,1× và hỗ trợ predicate pushdown.")
    b0.add_bullet("Mục tiêu 2 — Kiểm toán & Tiền xử lý GIGO", "Kiểm toán tỷ lệ 0.0/NaN/ngoại lai vật lý/IQR trên 24 triệu ô dữ liệu và thiết lập nội suy tuyến tính có chặn bảo toàn lưới thời gian 5 phút.")
    b0.add_bullet("Mục tiêu 3 — Đối chứng Hiệu năng Pandas vs. PySpark (1M → 17M dòng)", "Đo đạc khách quan Wall-clock Time, Peak RAM và Speedup để định lượng điểm gãy OOM của Pandas và điểm đảo chiều quy mô của Spark.")
    b0.add_bullet("Mục tiêu 4 — Đối chứng Tìm kiếm Tương đồng (KNN vs. LSH vs. ANN FAISS)", "Phân tích đánh đổi Recall@10, Query Latency (ms), tỷ lệ ứng viên và dung lượng chỉ mục trên quy mô hàng trăm nghìn đến hàng triệu vector.")
    b0.add_bullet("Mục tiêu 5 — Case Study TP.HCM & Web Dashboard", "Trích xuất đồ thị có hướng G = (V, E, W) cụm Ngã tư Hàng Xanh (20 nút, 37 cạnh), tích hợp chuỗi thời tiết Open-Meteo (2.160 giờ) lên Web Dashboard Streamlit/Folium.")

    b0.add_p("3. Đối tượng, Phạm vi và Phương pháp Nghiên cứu", bold=True, space_before=6)
    b0.add_p(
        "Đối tượng nghiên cứu gồm chuỗi thời gian giao thông đa biến trên đồ thị không–thời gian, kiến trúc phân tán Apache Spark (RDD, DataFrame DAG, Catalyst, Tungsten), lưu trữ cột Parquet, các giải thuật LSH/HNSW/IVF-PQ, và mạng lưới đường đô thị OSMnx kết hợp dữ liệu khí tượng Open-Meteo."
    )
    b0.add_p(
        "Phạm vi thực nghiệm gồm hai tập cảm biến chuẩn quốc tế METR-LA (7.094.304 dòng, 207 cảm biến) và PEMS-BAY (16.937.700 dòng, 325 cảm biến), cùng Case Study khu vực Ngã tư Hàng Xanh (bán kính khảo sát 1.000 m, rút gọn 20 nút giao trọng điểm HX_01–HX_20 và 37 cung đường E_01–E_37 trên 6 trục chính; nút biên HX_20 ở 1.117,4 m) và 90 ngày (2.160 giờ) thời tiết từ API Open-Meteo."
    )

    # ==========================================================================
    # D. CHƯƠNG 1. TỔNG QUAN BÀI TOÁN & CÁC CÔNG NGHỆ LIÊN QUAN
    # ==========================================================================
    b1 = SectionBuilder(doc, anchor_c1)
    b1.add_heading("Bối cảnh Giao thông Thông minh & Đặc trưng 5V Big Data", level=2)
    b1.add_p(
        "Trong các đô thị thông minh, dữ liệu cảm biến giao thông hội tụ trọn vẹn 5 đặc trưng kinh điển của Dữ liệu lớn (5V Big Data):"
    )
    b1.add_bullet("Volume (Dung lượng lớn)", "METR-LA gồm 207 cảm biến × 34.272 mốc thời gian = 7.094.304 bản ghi; PEMS-BAY gồm 325 cảm biến × 52.116 mốc = 16.937.700 bản ghi. Quy mô gần 24 triệu điểm dữ liệu vượt ngưỡng thao tác thoải mái của khung dữ liệu đơn máy.")
    b1.add_bullet("Velocity (Tốc độ cập nhật & Xử lý)", "Dữ liệu phát sinh liên tục mỗi 5 phút, đòi hỏi khả năng tính toán cửa sổ trượt 60 phút và truy vấn trạng thái kẹt xe lịch sử tương đồng ở độ trễ mili-giây.")
    b1.add_bullet("Variety (Đa dạng nguồn & Cấu trúc)", "Kết hợp dữ liệu chuỗi thời gian đa biến (CSV/Parquet), dữ liệu cấu trúc đồ thị có hướng G = (V, E, W) (GraphML, ma trận kề Gaussian), và dữ liệu bán cấu trúc JSON REST API từ Open-Meteo.")
    b1.add_bullet("Veracity (Tính chân thực & GIGO)", "Kiểm toán thực tế trên METR-LA phát hiện 575.302 ô giá trị 0.0 (chiếm 8,11%), còn PEMS-BAY ghi nhận 521 ô 0.0 và 868 ngoại lai vật lý (> 80 mph). Làm sạch GIGO là điều kiện tiên quyết trước khi tính khoảng cách vector.")
    b1.add_bullet("Value (Giá trị khoa học & Thực tiễn)", "Giải phóng bài toán tràn RAM bằng PySpark/Parquet, giảm độ trễ tìm kiếm tương đồng hàng chục lần nhờ FAISS HNSW và minh họa điều phối trực quan tại nút giao Hàng Xanh, TP.HCM.")

    b1.add_figure(FIG_1_1, "Hình 1.1: Kiến trúc tổng thể Pipeline xử lý dữ liệu lớn giao thông đồ thị không–thời gian", width_in=6.1)

    b1.add_heading("Khảo sát Nghiên cứu & Công nghệ Liên quan (Trích dẫn Chuẩn IEEE/ACM)", level=2)
    b1.add_p("Đề tài khảo sát 5 công trình học thuật nền tảng đại diện cho bốn trụ cột kiến trúc của hệ thống:")
    b1.add_bullet("Chuẩn hóa dữ liệu đồ thị giao thông — Li et al. (2018) [1]", "Công trình DCRNN tại ICLR 2018 thiết lập chuẩn biểu diễn mạng đường bộ thành đồ thị có hướng G = (V, E, W) với ma trận trọng số Gaussian và công bố hai tập benchmark chuẩn METR-LA và PEMS-BAY.")
    b1.add_bullet("Điện toán phân tán trong bộ nhớ — Zaharia et al. (2016) [2]", "Bài báo kinh điển trên Communications of the ACM chứng minh mô hình RDD/DataFrame DAG và tính toán trong bộ nhớ của Apache Spark khắc phục nút thắt ghi đĩa lặp của MapReduce.")
    b1.add_bullet("Tìm kiếm láng giềng gần đúng bằng hàm băm — Indyk & Motwani (1998) [3]", "Định lý LSH (STOC 1998) đặt nền tảng lý thuyết giảm độ phức tạp truy vấn láng giềng từ tuyến tính xuống dưới tuyến tính thông qua họ hàm băm (r1, r2, p1, p2)-sensitive.")
    b1.add_bullet("Tìm kiếm tương đồng vector quy mô lớn — Johnson et al. (2021) [4]", "Công trình FAISS trên IEEE Transactions on Big Data tối ưu tìm kiếm vector quy mô tỷ phần tử qua IVF-PQ, HNSW và tập lệnh SIMD/GPU.")
    b1.add_bullet("Mô hình hóa đồ thị đô thị từ OpenStreetMap — Boeing (2017) [5]", "Thư viện OSMnx tự động trích xuất và rút gọn topo mạng đường bộ thành đồ thị có hướng có thuộc tính mét thực tế, phục vụ Case Study cụm Hàng Xanh.")

    b1.add_table(
        "Bảng 1.1: Tổng hợp so sánh các công trình nghiên cứu liên quan & Khoảng trống nghiên cứu",
        ["Tiêu chí đối chiếu", "Li et al. (2018) [1]", "Zaharia et al. (2016) [2]", "Indyk & Motwani [3]", "Johnson et al. (2021) [4]", "Boeing (2017) [5]", "Đề tài Nhóm 11 (2026)"],
        [
            ["Trọng tâm", "Dự báo DCRNN", "Hạ tầng Spark", "Lý thuyết LSH", "Chỉ mục FAISS", "Đồ thị OSMnx", "Pipeline Big Data + LSH/ANN + TP.HCM"],
            ["Quy mô", "7M – 17M dòng", "Petabytes", "Vector đa chiều", "Hàng tỷ vector", "Đồ thị đô thị", "1M → 17M dòng & 20 nút HCM"],
            ["Lưu trữ", "HDF5 / Pickle", "RDD / Parquet", "RAM thuần", "IVF-PQ / HNSW", "GraphML", "Parquet phân vùng year_month"],
            ["Phân tán", "Không", "Có (cụm Spark)", "Không", "Đơn node CPU/GPU", "Không", "PySpark đa lõi + Arrow"],
            ["Tìm kiếm", "Không", "Không", "LSH lý thuyết", "IVF-PQ, HNSW", "Không", "Đối chứng KNN vs. LSH vs. FAISS"],
            ["Thực địa VN", "Không (Mỹ)", "Không", "Không", "Không", "Không", "Case Study Ngã tư Hàng Xanh"],
        ],
        [0.95, 0.85, 0.85, 0.85, 0.90, 0.80, 1.10],
        font_pt=8.5,
    )

    b1.add_heading("Khoảng trống Nghiên cứu (Research Gap) & Mục tiêu Đề tài", level=2)
    b1.add_bullet("Khoảng trống 1 — Giới hạn mở rộng của công cụ đơn máy", "Các quy trình xử lý METR-LA/PEMS-BAY bằng Pandas thiếu tầng lưu trữ cột phân vùng và dễ sập OOM ở các phép toán cửa sổ trượt quy mô hàng chục triệu dòng. Đề tài chuẩn hóa Data Contract Parquet Snappy (giảm 7,1× cho METR-LA và 3,2× cho PEMS-BAY) kết hợp PySpark.")
    b1.add_bullet("Khoảng trống 2 — Thiếu đối chứng định lượng giữa LSH phân tán và ANN trên chuỗi thời gian", "Chưa có phép so sánh có hệ thống giữa Exact KNN, Spark BRP-LSH và FAISS HNSW trên vector cửa sổ trượt giao thông. Đề tài đánh giá đầy đủ Recall@10, Latency (ms), tỷ lệ ứng viên và dung lượng chỉ mục.")
    b1.add_bullet("Khoảng trống 3 — Thiếu liên hệ đồ thị đô thị Việt Nam đúng phương pháp luận", "Đề tài trích xuất đồ thị thực địa 20 nút / 37 cạnh tại Ngã tư Hàng Xanh kết hợp bối cảnh mưa Open-Meteo trên Dashboard, đồng thời cách ly tuyệt đối không chạy hồi quy OLS chéo với dữ liệu California.")

    b1.add_heading("Bố cục Quyển Báo cáo", level=2)
    b1.add_p("Báo cáo được tổ chức thành Phần Mở đầu, 3 Chương nội dung (Chương 1 Tổng quan, Chương 2 Phương pháp > 13 trang, Chương 3 Thực nghiệm & Đánh giá > 13 trang), Kết luận & Hướng phát triển, và Danh mục Tài liệu tham khảo chuẩn IEEE.")

    # ==========================================================================
    # E. CHƯƠNG 2. PHƯƠNG PHÁP ÁP DỤNG CHO BÀI TOÁN (> 13 TRANG)
    # ==========================================================================
    b2 = SectionBuilder(doc, anchor_c2)
    b2.add_p(
        "Chương 2 trình bày chuyên sâu cơ sở lý thuyết, kiến trúc kỹ thuật và hệ thống công thức toán học làm nền tảng cho toàn bộ pipeline của đề tài, bao gồm 5 trụ cột: (1) kiến trúc tính toán phân tán Apache Spark và lưu trữ cột Parquet; (2) nguyên lý GIGO và toán học tiền xử lý chuỗi thời gian; (3) biểu diễn mạng đường bộ dạng đồ thị có hướng trọng số Gaussian G = (V, E, W); (4) cơ sở toán học bài toán tìm kiếm láng giềng quy mô lớn (Exact KNN, LSH, FAISS IVF-PQ và HNSW); và (5) hồi quy tuyến tính đa biến OLS kèm nguyên tắc đồng bộ không–thời gian."
    )

    # --- 2.1 ---
    b2.add_heading("Kiến trúc Tính toán Phân tán Apache Spark và Lưu trữ Cột Parquet", level=2)

    b2.add_heading("Từ mô hình MapReduce đến mô hình tính toán trong bộ nhớ", level=3)
    b2.add_p(
        "Mô hình lập trình phân tán MapReduce (Dean & Ghemawat [6]) biểu diễn một tác vụ xử lý dữ liệu lớn thông qua hai hàm thuần túy do người dùng định nghĩa: map biến đổi từng bản ghi đầu vào thành danh sách cặp khóa–giá trị trung gian, và reduce tổng hợp toàn bộ giá trị có cùng khóa sau pha Shuffle & Sort qua mạng:"
    )
    b2.add_equation("map: (k₁, v₁) → list(k₂, v₂),        reduce: (k₂, list(v₂)) → list(v₃)")
    b2.add_p(
        "Hệ thống tệp phân tán đi kèm HDFS chia tệp thành các khối cố định (mặc định 128 MB), nhân bản mỗi khối 3 lần trên các DataNode và quản lý siêu dữ liệu tập trung trên NameNode nhằm hỗ trợ nguyên tắc đưa tính toán đến gần dữ liệu (data locality). Tuy nhiên, hạn chế cốt lõi của MapReduce đối với pipeline chuỗi thời gian giao thông là mọi kết quả trung gian giữa hai job liên tiếp đều phải tuần tự hóa và ghi xuống đĩa phân tán. Một chuỗi xử lý gồm đọc dữ liệu thô, xoay trục (unpivot), kiểm toán làm sạch GIGO, tính cửa sổ trượt 12 bước và băm LSH nếu chạy bằng MapReduce sẽ phát sinh hàng loạt chu kỳ đọc–ghi đĩa, khiến chi phí I/O áp đảo hoàn toàn thời gian tính toán CPU."
    )
    b2.add_p(
        "Apache Spark (Zaharia et al. [2], [7]) khắc phục triệt để nút thắt I/O này nhờ cấu trúc trừu tượng RDD (Resilient Distributed Dataset) — tập dữ liệu bất biến được phân hoạch thành nhiều partition và cho phép lưu trữ trực tiếp trong RAM giữa các bước tính toán. Thay vì nhân bản dữ liệu trung gian để chịu lỗi, RDD lưu giữ đồ thị dòng dõi (lineage) ghi nhận chuỗi biến đổi tạo nên nó; khi một partition gặp sự cố, Spark chỉ tính lại đúng phân hoạch bị mất từ dữ liệu gốc hoặc checkpoint trước đó."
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
    b2.add_equation("T_stage ≈ max_{1 ≤ p ≤ P} ( T_read^(p) + T_compute^(p) + T_write^(p) )")
    b2.add_p(
        "Biểu thức trên giải thích hai hiện tượng thực nghiệm cốt lõi của đồ án: (1) ở quy mô dữ liệu nhỏ (1M dòng), chi phí khởi tạo JVM và lập lịch tác vụ chiếm tỷ trọng lớn nên Spark chậm hơn Pandas; (2) khi số phân hoạch shuffle quá ít (ví dụ cố định 8 partition trên CPU 6 lõi ở cấu hình [K1]), các tác vụ chia thành 2 đợt mất cân bằng và mỗi tác vụ phải sắp xếp khối dữ liệu lớn. Trong bước trích xuất vector cửa sổ trượt của [K3]:"
    )
    b2.add_code_block(
        'w = Window.partitionBy("sensor_id").orderBy("timestamp").rowsBetween(-11, 0)\n'
        'df_vec = df.withColumn("window_vec", F.collect_list("speed").over(w))'
    )
    b2.add_p(
        "Hàm partitionBy(\"sensor_id\") sinh đúng một pha shuffle theo mã cảm biến; sau đó từng partition được sắp xếp cục bộ theo timestamp và trượt khung 12 bước tuần tự. Vì 207 cảm biến METR-LA (và 325 cảm biến PEMS-BAY) có số mốc bằng nhau, dữ liệu phân bố đều tuyệt đối giữa các partition và không bị lệch dữ liệu (data skew)."
    )

    b2.add_heading("Spark SQL, Bộ tối ưu hóa Catalyst, Động cơ Tungsten và Apache Arrow", level=3)
    b2.add_p(
        "Từ thế hệ Spark 2.x–3.x, giao diện DataFrame lưu giữ thông tin lược đồ (schema) chặt chẽ để bộ tối ưu hóa truy vấn Catalyst (Armbrust et al. [8]) biến đổi cây logic qua bốn pha liên tiếp: (1) Analysis (phân giải tên cột/kiểu dữ liệu từ catalog); (2) Logical Optimization (áp dụng quy tắc đẩy vị từ Predicate Pushdown, cắt tỉa cột Column Pruning, gộp hằng số); (3) Physical Planning (chọn chiến lược thực thi theo mô hình chi phí như Broadcast Hash Join vs. Sort-Merge Join); và (4) Code Generation. Khi bật Adaptive Query Execution (AQE) trên Spark 3.5, bộ lập lịch tự động đo kích thước shuffle thực tế và gộp các phân hoạch nhỏ (coalescePartitions) dựa trên ngưỡng advisoryPartitionSizeInBytes (tinh chỉnh về 16 MB trong [K4] cho phù hợp tập Parquet nén Snappy)."
    )
    b2.add_p(
        "Ở tầng thực thi vật lý, động cơ Tungsten tập trung tối đa vào hiệu suất CPU và quản trị bộ nhớ: lưu bản ghi dưới dạng nhị phân nén gọn UnsafeRow (giảm áp lực Garbage Collector của JVM), tính toán thân thiện bộ nhớ đệm CPU, đọc Parquet theo lô vector hóa (ColumnarBatch), và biên dịch chuỗi toán tử liền nhau (Scan → Filter → Project → Aggregate) thành một vòng lặp bytecode Java duy nhất nhờ kỹ thuật Whole-Stage Code Generation (Neumann [9])."
    )
    b2.add_p(
        "Tại ranh giới trao đổi dữ liệu giữa JVM và tiến trình Python, Spark sử dụng chuẩn bộ nhớ cột Apache Arrow để chuyển theo lô thay vì tuần tự hóa từng dòng bằng pickle. Cấu hình chung của nhóm ([K1], [K4]) bật Arrow đồng thời tắt cơ chế tự quay về đường chậm (spark.sql.execution.arrow.pyspark.fallback.enabled=false) để mọi lỗi tương thích kiểu lộ diện ngay lập tức. Đặc biệt, ở quy mô hàng chục triệu vector cửa sổ trượt (--stride 1), việc gọi toPandas() trên cột mảng gây tràn heap JVM trên PEMS-BAY 16,92M vector; giải pháp tối ưu của [K4] là ghi 12 cột float32 ra Parquet trung gian rồi đọc trực tiếp bằng PyArrow vào mảng NumPy cấp phát sẵn, giúp giảm đỉnh RAM cả cây từ 6.265 MB xuống 3.422 MB trên METR-LA và chạy thông suốt PEMS-BAY với driver 2 GB. Bảng 2.1 tổng hợp cấu hình tinh chỉnh đã chốt qua spark_tuning.py:"
    )
    b2.add_table(
        "Bảng 2.1: Đối chiếu cấu hình Apache Spark 3.5 chuẩn hóa của Nhóm 11 ([K1] và [K4])",
        ["Khóa cấu hình Spark", "Mặc định", "K1 Baseline", "Tuned [K4]", "Vai trò trong pipeline"],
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

    b2.add_heading("Định dạng lưu trữ cột Parquet, Nén Snappy và Data Contract", level=3)
    b2.add_p(
        "Apache Parquet là định dạng lưu trữ cột lai kế thừa mô hình Dremel (Melnik et al. [10]). Thay vì lưu tuần tự từng dòng như CSV, mỗi tệp Parquet tổ chức dữ liệu theo cấu trúc phân cấp ba tầng như sau:"
    )
    b2.add_code_block(
        "Tệp Parquet (year_month=YYYY-MM/part-*.snappy.parquet)\n"
        " ├── Row Group 1 (nhóm dòng chuẩn 128 MB)\n"
        " │    ├── Column Chunk 'timestamp' ── [Dictionary + RLE + Snappy]\n"
        " │    ├── Column Chunk 'sensor_id' ── [Dictionary 8-bit + RLE + Snappy]\n"
        " │    └── Column Chunk 'speed'     ── [Plain/Float64 + Snappy]\n"
        " └── Footer: Schema (TIMESTAMP_NTZ micros) + Thống kê (min, max, null_count)"
    )
    b2.add_p(
        "Ví dụ trực tiếp trong pipeline của đề tài, khi Spark thực thi truy vấn đọc dữ liệu một tháng: spark.read.parquet('.../metr_la_sample.parquet').where(\"year_month = '2012-05'\").select('sensor_id', 'speed'), Catalyst sinh kế hoạch vật lý với PartitionFilters: [year_month = 2012-05] (chỉ mở thư mục tháng 5) và ReadSchema chỉ gồm hai cột sensor_id, speed. Nhờ kiến trúc cột, Parquet mang lại năm lợi thế quyết định:"
    )
    b2.add_bullet("Cắt tỉa cột (Column Pruning)", "Truy vấn chỉ cần đọc p trên C cột sẽ bỏ qua hoàn toàn các cột còn lại ngay ở tầng đĩa.")
    b2.add_bullet("Bỏ qua nhóm dòng (Row-Group Skipping)", "Điều kiện lọc như speed > 60 đối chiếu với thống kê (min, max) ở footer để loại cả khối không thỏa mãn mà không giải nén.")
    b2.add_bullet("Phân vùng thư mục Hive (Partition Pruning)", "Tổ chức thư mục dạng year_month=YYYY-MM/ cho phép Catalyst bỏ qua toàn bộ thư mục các tháng không thuộc phạm vi truy vấn.")
    b2.add_bullet("Mã hóa theo cột (Dictionary & RLE)", "Do các giá trị cùng cột nằm liền kề, mã hóa từ điển (207 cảm biến METR-LA chỉ cần 8 bit/mã) và Run-Length Encoding (RLE) nén các chuỗi lặp lại hiệu quả vượt trội.")
    b2.add_bullet("Nén Snappy", "Thuật toán họ LZ77 tối ưu hóa tốc độ giải nén cực nhanh cho workload đọc phân tích nhiều lần.")
    b2.add_p(
        "Theo Data Contract [K2] tại 02_pyspark_gigo/parquet_schema_contract.md, dữ liệu long-format gồm 6 cột (timestamp, sensor_id, speed, hour, day_of_week, year_month) được sắp xếp theo khóa (timestamp, sensor_id). Nhờ mỗi mốc thời gian lặp lại thành 207 dòng liên tiếp (trên METR-LA), cột timestamp được RLE nén cực chặt, giảm dung lượng METR-LA từ 69,4 MB CSV xuống còn 9,8 MB Parquet (7,1×) và PEMS-BAY từ 81,7 MB xuống 25,4 MB (3,2×). Thử nghiệm đảo thứ tự sắp xếp thành (sensor_id, timestamp) khiến tệp METR-LA tăng lên 20,9 MB. Ngoài ra, cột timestamp bắt buộc lưu dạng TIMESTAMP(MICROS, isAdjustedToUTC=false) (TIMESTAMP_NTZ) để tương thích PySpark 3.5 và không tự dịch múi giờ địa phương."
    )

    # --- 2.2 ---
    b2.add_heading("Nguyên lý GIGO và Cơ sở Toán học Tiền xử lý Chuỗi thời gian", level=2)

    b2.add_heading("Phân loại dữ liệu rác trong cảm biến giao thông", level=3)
    b2.add_p(
        "Theo nguyên lý GIGO (Garbage In, Garbage Out), độ tin cậy của mô hình phân tích phụ thuộc trực tiếp vào tính sạch của dữ liệu đầu vào. Khi kiểm toán hai bộ dữ liệu thô METR-LA (7.094.304 ô) và PEMS-BAY (16.937.700 ô), nhóm xác định bốn nhóm bất thường cần phân biệt rạch ròi:"
    )
    b2.add_bullet("Giá trị 0.0 giả mạo (Zero Sentinel)", "Khi cảm biến mất nguồn, đứt truyền dẫn hoặc dừng đồng bộ, hệ thống ghi nhận vận tốc 0.0 mph thay vì null. Kiểm toán METR-LA ghi nhận 575.302 ô bằng 0.0 (8,1094%), trong đó có những giờ toàn bộ 207 cảm biến cùng báo 0.0 và các cảm biến lỗi nặng như 718076 lên tới 20,10%.")
    b2.add_bullet("Giá trị khuyết tường minh (NaN / ±Inf) & hở lưới thời gian", "Dù CSV nguồn không chứa NaN tường minh, hiện tượng chuyển đổi giờ mùa hè (DST) trên PEMS-BAY tạo ra khoảng trống 1 giờ trên lưới thời gian chuẩn 5 phút.")
    b2.add_bullet("Ngoại lai vật lý (Physical Outliers)", "Vận tốc âm (s < 0) hoặc vượt ngưỡng vật lý tối đa đường cao tốc (s > 80 mph). PEMS-BAY ghi nhận 868 điểm vượt ngưỡng vật lý (0,0051%), cần loại bỏ trước mọi phép thống kê.")
    b2.add_bullet("Giá trị thấp do ùn tắc thực tế", "Vận tốc dương trong khoảng (0; 43 mph) phản ánh tắc đường thực sự và phải được bảo toàn để phục vụ truy vấn mẫu hình kẹt xe.")

    b2.add_heading("Toán học nội suy tuyến tính có chặn bảo toàn lưới 5 phút", level=3)
    b2.add_p(
        "Đối với dữ liệu bảng thông thường, cách đơn giản nhất là xóa (drop) các dòng mang giá trị lỗi. Tuy nhiên, trong pipeline cửa sổ trượt 12 bước (60 phút), việc xóa dòng làm gãy tính đều đặn của lưới thời gian Δ = 5 phút: hai mốc cách nhau nhiều giờ sẽ bị ghép liền thành một vector cửa sổ trượt sai vật lý. Do đó, quy trình GIGO giữ nguyên toàn bộ khung lưới thời gian theo từng sensor_id, chuyển mọi ô 0.0 và ngoại lai vật lý sang null, rồi thực hiện nội suy tuyến tính cục bộ có chặn giới hạn cửa sổ M_max:"
    )
    b2.add_equation("ŝᵢ(t) = sᵢ(tₐ) + [(t − tₐ) / (t_b − tₐ)] · (sᵢ(t_b) − sᵢ(tₐ)),    khi  (t_b − tₐ)/Δ − 1 ≤ M_max")
    b2.add_p(
        "Với các đoạn mất tín hiệu ở hai đầu chuỗi hoặc phần dư ngắn giới hạn, sử dụng forward-fill / backward-fill có chặn chiều dài; nếu khoảng mất dữ liệu kéo dài vượt ngưỡng M_max (ví dụ sập toàn mạng nhiều giờ liền), ô dữ liệu giữ cờ khuyết có kiểm soát hoặc dùng trung vị theo cặp (sensor_id, hour) để tránh sinh đường nội suy thẳng giả tạo."
    )
    b2.add_p(
        "Quy trình tiền xử lý GIGO phân tán trên PySpark DataFrame được thiết kế gồm 4 bước tuần tự đảm bảo tính tái lập: (Bước 1) Chuẩn hóa kiểu thời gian TIMESTAMP_NTZ và sắp xếp theo (sensor_id, timestamp); (Bước 2) Đánh dấu cờ is_zero_sentinel = (speed == 0.0) và is_physical_outlier = (speed < 0) OR (speed > 80) rồi chuyển các ô vi phạm sang null; (Bước 3) Sử dụng hàm cửa sổ Window.partitionBy('sensor_id').orderBy('timestamp') với hàm last(..., ignorenulls=True) và first(..., ignorenulls=True) để lấy giá trị hợp lệ liền kề trái sᵢ(tₐ) và phải sᵢ(t_b) cùng độ dài khoảng trống, áp dụng nội suy tuyến tính khi khoảng trống ≤ M_max; và (Bước 4) Kiểm toán lại tỷ lệ 0.0 và tính cờ IQR trên phân bố sau làm sạch. Cách tiếp cận hoàn toàn dựa trên cửa sổ Spark SQL này loại bỏ nhu cầu dùng Python UDF chậm, giữ nguyên khả năng tối ưu hóa Tungsten Whole-Stage Codegen."
    )

    b2.add_heading("Lọc ngoại lai IQR và Chuẩn hóa thang đo đa biến", level=3)
    b2.add_p(
        "Sau khi tách bỏ zero sentinel và ngoại lai vật lý, phân bố vận tốc hợp lệ s ∈ (0, 80] mph được kiểm toán bằng khoảng tứ phân vị IQR = Q₃ − Q₁ với hai hàng rào:"
    )
    b2.add_equation("Fence_low = Q₁ − 1,5 · IQR,        Fence_high = Q₃ + 1,5 · IQR")
    b2.add_p(
        "Trên METR-LA, Q₁ = 57,125 mph, Q₃ = 66,500 mph và IQR = 9,375 mph cho hàng rào [43,0625; 80,5625] mph; trên PEMS-BAY, Q₁ = 62,10 mph, Q₃ = 67,50 mph và IQR = 5,40 mph cho hàng rào [54,00; 75,60] mph. Cờ IQR đóng vai trò tín hiệu kiểm toán giúp phát hiện đột biến cảm biến mà không xóa nhầm trạng thái tắc đường giờ cao điểm. Khi cần tổng hợp đa biến có đơn vị khác nhau (vận tốc mph, lượng mưa mm/h, độ ẩm %), áp dụng chuẩn hóa Min-Max và Z-score:"
    )
    b2.add_equation("x' = (x − x_min) / (x_max − x_min) ∈ [0, 1],        z = (x − μ) / σ")

    # --- 2.3 ---
    b2.add_heading("Biểu diễn Đồ thị Không–Thời gian G = (V, E, W) và Ma trận Gaussian", level=2)

    b2.add_heading("Định nghĩa không gian đồ thị có hướng và khoảng cách Dijkstra", level=3)
    b2.add_p(
        "Dữ liệu vận tốc giao thông bị ràng buộc chặt chẽ bởi topo mạng đường bộ (road network topology): đường một chiều tạo ra tính bất đối xứng giữa thượng lưu và hạ lưu, trong khi hai tuyến song song cách nhau qua kênh rạch có khoảng cách chim bay rất gần nhưng quãng đường di chuyển thực tế lại rất xa. Mạng lưới giao thông được biểu diễn hình thức dưới dạng đồ thị có hướng có trọng số:"
    )
    b2.add_equation("G = (V, E, W)")
    b2.add_p(
        "Trong đó V = {v₁, ..., v_N} là tập đỉnh (207 cảm biến METR-LA, 325 cảm biến PEMS-BAY, hoặc 20 nút giao trọng điểm HX_01–HX_20 tại cụm Hàng Xanh TP.HCM); E ⊆ V × V là tập cung có hướng biểu diễn kết nối lưu thông hợp pháp (tuyến hai chiều gồm hai cung đối ngẫu; đồ thị Hàng Xanh có |E| = 37 cung gồm 28 cung thuộc 14 cặp hai chiều và 9 cung một chiều). Khoảng cách mạng lưới dist(vᵢ, vⱼ) được tính bằng thuật toán Dijkstra nguồn đơn trên độ dài cạnh (mét) trong hệ tọa độ phẳng UTM Zone 48N (EPSG:32648):"
    )
    b2.add_equation("dist(vᵢ, vⱼ) = min_{p ∈ P(vᵢ, vⱼ)} ∑_{e ∈ p} length(e),    hoặc +∞ nếu không liên thông")

    b2.add_heading("Hàm nhân Gaussian ngưỡng cắt (κ, ε) và Ma trận Laplacian", level=3)
    b2.add_p(
        "Kế thừa chuẩn mực của DCRNN (Li et al. [1]), ma trận trọng số không gian W ∈ [0, 1]^(N×N) được xây dựng qua hàm nhân Gaussian ngưỡng cắt:"
    )
    b2.add_equation("Wᵢⱼ = 1,0 (nếu i = j);   exp( −dist(vᵢ, vⱼ)² / σ² ) (nếu dist(vᵢ, vⱼ) ≤ κ và Wᵢⱼ ≥ ε);   0,0 (ngược lại)")
    b2.add_p(
        "Băng thông σ được tính tự động bằng độ lệch chuẩn mẫu của tập tất cả các khoảng cách đường đi ngắn nhất hữu hạn khác 0 trên toàn đồ thị. Trên đồ thị Hàng Xanh, qua 343 cặp đường đi có hướng hữu hạn (trung bình μ_dist = 1.257,44 m), độ lệch chuẩn đạt σ = 626,83 m. Thiết lập bán kính cắt κ = 1.000 m và ngưỡng thưa ε = 0,1 giúp loại bỏ các liên kết giả ở khoảng cách xa, đưa W về ma trận thưa tối ưu cho tính toán phân tán và xây dựng Laplacian đồ thị chuẩn hóa L = I_N − D^(−1/2) W D^(−1/2) (với Dᵢᵢ = ∑ⱼ Wᵢⱼ)."
    )

    b2.add_heading("Trích xuất thực địa cụm Ngã tư Hàng Xanh (20 nút, 37 cạnh)", level=3)
    b2.add_p(
        "Bằng script extract_hang_xanh_graph.py sử dụng OSMnx (Boeing [5]) tại tâm Ngã tư Hàng Xanh (10.8012°N, 106.7114°E), bán kính R = 1.000 m bao phủ 6 trục đường huyết mạch: (1) Xô Viết Nghệ Tĩnh (trục xuyên tâm từ Thị Nghè qua Hàng Xanh hướng Bình Triệu/Thanh Đa); (2) Đinh Bộ Lĩnh (trục một chiều gánh tải hướng Đông Bắc đổ về trung tâm); (3) Bạch Đằng (tuyến kết nối Bình Thạnh sang Phú Nhuận và sân bay Tân Sơn Nhất); (4) Điện Biên Phủ (đại lộ 8–10 làn kết nối Cầu Sài Gòn và Xa lộ Hà Nội); (5) Nguyễn Gia Trí / D2 (khu cụm trường đại học mật độ xe cao); và (6) Ung Văn Khiêm (trục ven sông khu vực Tân Cảng), kèm các công trình đặc thù như Cầu vượt Hàng Xanh, Cầu Đinh Bộ Lĩnh, Cầu Sơn và Cầu Văn Thánh 1. Sau khi lọc cấp đường chính, gộp cụm giao lộ (tolerance = 30 m, merge_dist = 65 m) và rút gọn đoạn tách đôi, đồ thị G_HX chuẩn hóa thu được 20 nút (HX_01–HX_20) và 37 cung có hướng (E_01–E_37) như trình bày ở Bảng 2.2 và minh họa tại Hình 2.1."
    )

    b2.add_figure(FIG_2_1, "Hình 2.1: Đồ thị có hướng Ngã tư Hàng Xanh (20 nút, 37 cạnh) và Ma trận trọng số Gaussian W (σ = 626,83 m, 33,8% khác 0)", width_in=6.2)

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
        "         HX_01   HX_02   HX_03   HX_04   HX_05\n"
        "HX_01   1.0000  0.8987  0.8651  0.7212  0.6215\n"
        "HX_02   0.8742  1.0000  0.5719  0.4145  0.3276\n"
        "HX_03   0.8611  0.6010  1.0000  0.3991  0.3139\n"
        "HX_04   0.7209  0.4458  0.9018  1.0000  0.2036\n"
        "HX_05   0.6205  0.3551  0.3172  0.2032  1.0000"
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
    b2.add_equation("xᵢ,ₜ = ( sᵢ(t − 11Δ), sᵢ(t − 10Δ), ..., sᵢ(t − Δ), sᵢ(t) ) ∈ R¹²")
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
    b2.add_equation("h_{a,b}(x) = floor( (aᵀx + b) / r ),    a ~ N(0, I_d),  b ~ U[0, r)")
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
        "Đồ thị thế giới nhỏ phân cấp (HNSW — Malkov & Yashunin [14])",
        "Tổ chức các vector thành tháp đồ thị lồng nhau G₀ ⊇ G₁ ⊇ ... ⊇ G_max, trong đó tầng cao nhất của mỗi phần tử tuân theo phân phối cấp số nhân l = floor(−ln(U) / ln(M)) với U ~ U(0, 1). Truy vấn đi tham lam qua các cạnh nhảy xa từ tầng đỉnh xuống tầng đáy G₀ rồi thực hiện tìm kiếm chùm (beam search) với độ rộng ef_search ≥ k.",
    )
    b2.add_p(
        "HNSW đạt thời gian truy vấn thực nghiệm xấp xỉ O(log N) và lập chỉ mục O(N log N). Dung lượng RAM tầng 0 của IndexHNSWFlat xấp xỉ N·(4d + 8M) byte (cộng ~5% tầng trên): với d = 12, M = 32 tốn 304 byte/vector ở tầng 0 (10.000 vector đo thực tế chiếm 3,05 MiB, 1,41M vector PEMS-BAY chiếm ~430,7 MiB và 16,92M vector ước tính ~5,4 GB). Tham số M và ef_construction quyết định chất lượng đồ thị khi xây dựng, còn ef_search cho phép điều chỉnh đánh đổi độ chính xác – độ trễ ngay lúc truy vấn mà không cần lập lại chỉ mục."
    )
    b2.add_p(
        "Để đánh giá khách quan các phương pháp tìm kiếm trên tập truy vấn Q (lấy ngẫu nhiên và loại khỏi chỉ mục), đề tài áp dụng bốn chỉ số theo chuẩn ANN-Benchmarks (Aumüller et al. [15]): (1) Recall@k tính theo khoảng cách với dung sai ε = 10⁻³ để không phạt các vector đồng khoảng cách: Recall@k = (1/|Q|) ∑ |{x ∈ R_k(q) : ||x − q|| ≤ d*_k(q) + ε}| / k; (2) Độ trễ truy vấn (Query Latency ms: trung bình, p50, p95); (3) Thời gian lập chỉ mục (s) và dung lượng chỉ mục (MiB); và (4) Tỷ lệ ứng viên γ — tỷ lệ vector phải tính khoảng cách thật cho mỗi truy vấn (γ = 1 với Exact KNN), là thước đo độc lập với phần cứng."
    )

    b2.add_table(
        "Bảng 2.3: Đối chiếu lý thuyết giữa Exact KNN, Spark BRP-LSH, FAISS IVF-PQ và FAISS HNSW",
        ["Tiêu chí", "Exact KNN (vét cạn)", "Spark BRP-LSH", "FAISS IVF-PQ", "FAISS HNSW"],
        [
            ["Độ phức tạp truy vấn", "O(N · d)", "O(γ N d) + lập lịch job Spark", "O((n_list + n_probe/n_list · N) · m)", "≈ O(log N) (thực nghiệm)"],
            ["Độ phức tạp lập chỉ mục", "O(N · d)", "O(N · d · L) (song song cụm)", "O(N · n_list · iter) + mã hóa PQ", "O(N log N) (một máy)"],
            ["Bộ nhớ chỉ mục", "4Nd byte", "Vector + L giá trị băm (phân tán)", "≈ N · m byte (nén lượng tử)", "≈ N(4d + 8M) byte"],
            ["Bảo đảm chất lượng", "Tuyệt đối (Recall = 1)", "Cận xác suất (cần AND+OR)", "Không có cận; phụ thuộc PQ", "Không có cận; recall rất cao"],
            ["Vai trò trong đề tài", "Ground truth chuẩn", "Kết nối theo lô phân tán", "Tham chiếu tiết kiệm RAM", "Truy vấn trực tuyến < 0,2 ms"],
        ],
        [1.30, 1.15, 1.35, 1.30, 1.20],
        font_pt=8.5,
    )

    # --- 2.5 ---
    b2.add_heading("Hồi quy Tuyến tính Đa biến (OLS) và Nguyên tắc Đồng bộ Không–Thời gian", level=2)
    b2.add_p(
        "Để đánh giá định lượng tác động của các biến ngoại sinh (vũ lượng mưa mm/h, độ ẩm %, tốc độ gió km/h, biến giả giờ cao điểm) lên vận tốc lưu thông y, mô hình hồi quy tuyến tính bình phương tối thiểu thông thường (Ordinary Least Squares — OLS) biểu diễn quan hệ dạng y = Xβ + ε và ước lượng vector hệ số bằng cách cực tiểu hóa tổng bình phương phần dư SSE = ||y − Xβ||₂²:"
    )
    b2.add_equation("β̂ = (XᵀX)⁻¹ Xᵀy,        R² = 1 − ∑(yᵢ − ŷᵢ)² / ∑(yᵢ − ȳ)²")
    b2.add_p(
        "Tuy nhiên, theo quy chuẩn phương pháp luận nghiêm ngặt đã thống nhất với TS. Hà Minh Tân ([Biên bản 16/11]), một phép hồi quy OLS giao thông–thời tiết chỉ hợp lệ khi dữ liệu đầu vào thỏa mãn đồng thời bốn điều kiện: (1) khớp không gian địa lý (cùng khu vực hành lang đường bộ); (2) khớp kỳ quan sát ngày–giờ; (3) đồng bộ múi giờ/nhãn thời gian (Open-Meteo TP.HCM dùng UTC+7 trong khi METR-LA/PEMS-BAY dùng nhãn địa phương California TIMESTAMP_NTZ); và (4) khớp tần suất lấy mẫu (tổng hợp 5 phút sang 1 giờ). Vì METR-LA (Los Angeles 2012) và PEMS-BAY (San Francisco 2017) hoàn toàn tách biệt với khí tượng Hàng Xanh (TP.HCM 2026), đề tài tuyệt đối không ghép chéo dữ liệu thời tiết TP.HCM vào hai tập Mỹ để chạy OLS; khi chưa có chuỗi tốc độ đo thực địa tại Hàng Xanh cùng kỳ, Open-Meteo được trình bày minh bạch như bối cảnh GIS."
    )

    # ==========================================================================
    # F. CHƯƠNG 3. TRIỂN KHAI HỆ THỐNG, THỰC NGHIỆM & ĐÁNH GIÁ
    # ==========================================================================
    b3 = SectionBuilder(doc, anchor_c3)
    b3.add_p(
        "Chương 3 trình bày chi tiết dữ liệu thực nghiệm, hạ tầng tính toán và kết quả kiểm chứng bốn kịch bản cốt lõi của đề tài. Các số liệu dưới đây được tổng hợp trực tiếp từ kết quả chạy thực nghiệm đã nghiệm thu trên nhánh main (PR #1–#4, PR #6–#9); riêng hai hạng mục đối chứng sau làm sạch GIGO ([T4]/[T5]) và mẻ chạy stride=1 quy mô 6,28M–16,92M vector ([K6]) được bố trí sẵn khung bảng để hoàn tất đồng bộ trong Tuần 7."
    )

    b3.add_heading("Mô tả Dữ liệu Đa nguồn & Hạ tầng Triển khai", level=2)
    b3.add_p(
        "Hệ thống vận hành bốn nguồn dữ liệu chuẩn hóa gồm: METR-LA (7.094.304 dòng, 207 cảm biến, 03–06/2012, nén Parquet 7,1× từ 69,4 MB xuống 9,8 MB), PEMS-BAY (16.937.700 dòng, 325 cảm biến, 01–06/2017, nén Parquet 3,2× từ 81,7 MB xuống 25,4 MB), đồ thị OSMnx Ngã tư Hàng Xanh (20 nút, 37 cạnh, σ = 626,83 m) và dữ liệu khí tượng Open-Meteo (90 ngày từ 16/08 đến 13/11/2026, 2.160 bản ghi theo giờ)."
    )

    b3.add_heading("Cấu hình môi trường PySpark, FAISS và Tinh chỉnh Spark Tuning", level=3)
    b3.add_p(
        "Môi trường tính toán chuẩn (6/6 PASS qua spark_env_check.py) gồm Python 3.10–3.12, OpenJDK 17, PySpark 3.5.9, PyArrow 25.0.1–26.0.1, Pandas 2.3.x và FAISS CPU 1.16.0. Các thí nghiệm thực thi trên hai máy: (a) nút benchmark Pandas vs. PySpark (aarch64, 4 CPU logic, 3,82 GB RAM) và (b) máy ảo thí nghiệm Ubuntu 24.04 (6 vCPU, 7,75 GiB RAM cho mẻ tuning/sơ bộ; nâng cấp lên 16 GB RAM cho mẻ Tuần 7). Kết quả tinh chỉnh cấu hình Spark (spark_tuning.py, Run 4f0bc93b trên 16.937.700 dòng PEMS-BAY, Bảng 3.1) chứng minh cấu hình tuned (48 shuffle partitions = 8 × số lõi, AQE = true, advisoryPartitionSizeInBytes = 16m, Kryo) nhanh hơn cấu hình nền 8 partition từ 1,18× đến 1,33× và giảm đỉnh RAM tới 31–40%."
    )

    b3.add_table(
        "Bảng 3.1: Kết quả tinh chỉnh cấu hình Spark trên 16.937.700 dòng PEMS-BAY (Run 4f0bc93b)",
        ["Tác vụ (16,94M dòng)", "Mặc định (s / MB)", "K1 8-part (s / MB)", "Tuned 48-part (s / MB)", "Cải thiện so với K1"],
        [
            ["groupby_sensor_hour", "1,30 s / 1.478 MB", "1,32 s / 1.501 MB", "1,26 s / 1.706 MB", "1,05× nhanh hơn"],
            ["rolling_mean_60min", "7,33 s / 3.489 MB", "8,92 s / 2.970 MB", "7,58 s / 2.038 MB", "1,18× nhanh · -31% RAM"],
            ["vectorize_windows", "11,50 s / 4.045 MB", "15,00 s / 3.976 MB", "12,22 s / 2.398 MB", "1,23× nhanh · -40% RAM"],
            ["export_windows (Parquet)", "40,71 s / 4.979 MB", "47,75 s / 5.273 MB", "36,00 s / 3.504 MB", "1,33× nhanh · -34% RAM"],
        ],
        [1.45, 1.20, 1.20, 1.25, 1.20],
        font_pt=8.5,
    )

    b3.add_heading("Kịch bản 1: Kiểm toán Dữ liệu thô & Tiền xử lý GIGO trên PySpark", level=2)
    b3.add_p(
        "Kết quả kiểm toán toàn diện trên 24.032.004 ô dữ liệu thô (gigo_audit_report.md, Bảng 3.2 và Hình 3.1a) cho thấy sự khác biệt rõ rệt về độ sạch giữa hai tập chuẩn: METR-LA có tới 575.302 ô giá trị 0.0 (8,11%), phân bố cao vào khung giờ đêm–sáng (10,45% lúc 00:00, 10,06% lúc 08:00–09:00) và tập trung tại một số cảm biến lỗi nặng (như 718076 đạt 20,10%); trong khi PEMS-BAY sạch tới 99,99% nhưng xuất hiện 868 ngoại lai vật lý (> 80 mph)."
    )

    b3.add_table(
        "Bảng 3.2: Kết quả kiểm toán chất lượng GIGO trước tiền xử lý trên METR-LA và PEMS-BAY",
        ["Chỉ số kiểm toán", "METR-LA (207 cảm biến)", "PEMS-BAY (325 cảm biến)"],
        [
            ["Tổng số ô (mốc × cảm biến)", "7.094.304 (34.272 mốc)", "16.937.700 (52.116 mốc)"],
            ["Vận tốc hợp lệ (0 < speed ≤ 80 mph)", "6.519.002 (91,89%)", "16.936.311 (99,99%)"],
            ["Giá trị 0.0 (Zero Sentinel mất tín hiệu)", "575.302 (8,11%)", "521 (0,0031%)"],
            ["Giá trị NaN / ±Inf", "0 (0,00%)", "0 (0,00%)"],
            ["Ngoại lai vật lý (< 0 hoặc > 80 mph)", "0 (0,00%)", "868 (0,0051%)"],
            ["Phân vị Q1 / Median / Q3 (mph)", "57,13 / 63,22 / 66,50", "62,10 / 65,30 / 67,50"],
            ["Hàng rào IQR ([Q1−1,5·IQR; Q3+1,5·IQR])", "[43,06; 80,56] (781.075 cờ)", "[54,00; 75,60] (1.536.246 cờ)"],
        ],
        [2.40, 1.95, 1.95],
        font_pt=9.0,
    )
    b3.add_figure(FIG_3_1, "Hình 3.1: (a) Phân bố tỷ lệ 0.0 theo giờ trên METR-LA; (b) Lượng mưa ngày 90 ngày tại Hàng Xanh (Open-Meteo)", width_in=6.2)
    b3.add_p(
        "[Ghi chú Tuần 7 — Chờ hợp nhất PR GIGO [T4]/[T5]]: Khi nhánh làm sạch PySpark GIGO của thành viên Phạm Thành Trung hoàn tất merge vào main, mục này sẽ bổ sung bảng đối chiếu phân phối trước/sau nội suy (Mean, Std, tỷ lệ 0.0 giảm từ 8,11% về 0%, số cửa sổ trượt hợp lệ được phục hồi).",
        italic=True,
        color_rgb=(100, 116, 139),
    )

    b3.add_heading("Kịch bản 2: Benchmark Hiệu năng Tính toán (Pandas vs. PySpark 1M–17M Dòng)", level=2)
    b3.add_p(
        "Thực nghiệm sử dụng benchmark_scaling_pandas_vs_spark.py trên bốn lát cắt 1M, 5M, 10M và toàn bộ 16.937.700 dòng của PEMS-BAY (Run 2befd6f5, trung vị 5 lần chạy sau 1 lần khởi động). Các kết quả định lượng tại Bảng 3.3 và Hình 3.2–3.4 chứng minh rõ giới hạn bộ nhớ của công cụ đơn máy và ưu thế mở rộng của PySpark."
    )

    b3.add_table(
        "Bảng 3.3: Đối chứng Wall-clock Time, Peak RAM và Speedup giữa Pandas vs. PySpark trên PEMS-BAY",
        ["Số dòng", "Tác vụ", "Pandas (s)", "PySpark (s)", "Speedup", "Pandas RAM (MB)", "PySpark RAM (MB)"],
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
            ["16.937.700", "Rolling mean 60 phút", "mem_limit", "4,179", "—", "> 3.217", "2.185"],
        ],
        [0.85, 1.45, 0.72, 0.72, 0.68, 0.94, 0.94],
        font_pt=8.5,
    )
    b3.add_figure(FIG_3_2, "Hình 3.2: So sánh thời gian thực thi (Wall-clock Time) giữa Pandas và PySpark từ 1M đến 16,94M dòng", width_in=5.8)
    b3.add_figure(FIG_3_3, "Hình 3.3: So sánh đỉnh bộ nhớ RAM (Peak RAM) và điểm gãy mem_limit của Pandas tại 16,94M dòng", width_in=5.8)
    b3.add_figure(FIG_3_4, "Hình 3.4: Hệ số tăng tốc (Speedup = Pandas / PySpark) theo quy mô dữ liệu", width_in=5.8)
    b3.add_p(
        "Phân tích cho thấy điểm đảo chiều quy mô nằm tại mốc 10 triệu dòng: ở 1M dòng, Pandas nhanh hơn nhờ không chịu chi phí cố định khởi tạo JVM/DAG (~527 MB RAM nền); nhưng từ 10M dòng trở lên, PySpark vượt lên ở cả GroupBy (1,40× → 1,68×) và Rolling (1,03×), đồng thời tiết kiệm RAM vượt trội (đọc/quét 16,94M dòng chỉ tốn 566 MB so với 1.343 MB của Pandas). Đặc biệt, ở phép Rolling mean 60 phút toàn tập 16,94M dòng, Pandas vượt trần RAM (> 3.217 MB, mem_limit) trong khi PySpark hoàn tất ổn định sau 4,179 giây với 2.185 MB."
    )

    b3.add_heading("Kịch bản 3: Thực nghiệm Tìm kiếm Láng giềng (Exact KNN vs. LSH vs. ANN FAISS)", level=2)
    b3.add_p(
        "Lượt đo sơ bộ (Run 20261125T174133Z, stride = 12, k = 10, 200 truy vấn ngẫu nhiên, ground truth vét cạn float64) thực hiện đối chứng giữa Exact KNN, Spark BRP-LSH (bucketLength = 4, numHashTables = 8) và FAISS HNSW (M = 32, efConstruction = 40, efSearch = 64) trên quy mô từ 10.000 đến 1.410.754 vector (Bảng 3.4)."
    )
    b3.add_table(
        "Bảng 3.4: Kết quả sơ bộ đối chứng Exact KNN, Spark BRP-LSH và FAISS HNSW (stride = 12)",
        ["Tập dữ liệu", "N vector", "Phương pháp", "Recall@10", "Ứng viên", "Trễ TB (ms)", "Index (MB)"],
        [
            ["METR-LA", "10.000", "Exact KNN", "1,000", "100%", "0,117", "0,46"],
            ["METR-LA", "10.000", "Spark LSH (ann / join)", "0,953 / 0,956", "82,2%", "110,4 / 19,7", "7,25"],
            ["METR-LA", "10.000", "FAISS HNSW", "1,000", "7,19%", "0,059", "3,05"],
            ["METR-LA", "523.699", "Exact KNN", "1,000", "100%", "1,523", "24,0"],
            ["METR-LA", "523.699", "Spark LSH (ann / join)", "0,987 / 0,955", "82,0%", "281,4 / 987,5", "379,6"],
            ["METR-LA", "523.699", "FAISS HNSW", "0,998", "0,27%", "0,126", "159,9"],
            ["PEMS-BAY", "1.410.754", "Exact KNN", "1,000", "100%", "5,186", "64,6"],
            ["PEMS-BAY", "1.410.754", "Spark LSH (ann / join)", "1,000 / skipped", "90,0%", "488,2 / OOM", "1.022,6"],
            ["PEMS-BAY", "1.410.754", "FAISS HNSW", "0,981", "0,10%", "0,148", "430,7"],
        ],
        [0.80, 0.72, 1.48, 0.90, 0.68, 0.95, 0.77],
        font_pt=8.5,
    )
    b3.add_p(
        "Khi quy mô chỉ mục tăng 141× (10K → 1,41M vector), độ trễ FAISS HNSW chỉ tăng 2,7× (0,055 → 0,148 ms), nhanh hơn Exact KNN 12× trên METR-LA và 35× trên PEMS-BAY trong khi chỉ tính khoảng cách trên 0,10%–0,27% ứng viên và đạt Recall@10 ≥ 0,981. Ngược lại, Spark BRP-LSH do chỉ dùng khuếch đại OR trên 12 chiều nên tỷ lệ ứng viên vẫn ở mức 82–90% bất kể N tăng, và approxSimilarityJoin gặp OOM ở 1,41M vector trên driver 4 GB."
    )
    b3.add_p(
        "[Ghi chú Tuần 7 — Chờ mẻ đo chính thức [K6]]: Sẽ cập nhật kết quả lặp ≥ 3 lần ở quy mô triệu vector (--stride 1: 6,28M vector METR-LA và 16,92M vector PEMS-BAY) trên máy ảo 16 GB RAM, đường cong Recall@10–Latency với efConstruction ∈ {100, 200} và đối chứng trên dữ liệu sạch metr_la_cleaned.parquet.",
        italic=True,
        color_rgb=(100, 116, 139),
    )

    b3.add_heading("Kịch bản 4: Case Study TP.HCM (Hàng Xanh + Thời tiết) & Web Dashboard", level=2)

    b3.add_heading("Kiểm chứng đồ thị OSMnx Hàng Xanh & Bối cảnh khí tượng Open-Meteo", level=3)
    b3.add_p(
        "Kiểm định GIS tự động (build_gis_inspection_map.py) và rà soát thực địa (hang_xanh_field_verification.md) trên đồ thị Hàng Xanh (20 nút, 37 cạnh) đạt 14/15 tiêu chí PASS và 0 FAIL. Cảnh báo WARN duy nhất tại nút biên HX_20 (1.117,4 m trên trục Xô Viết Nghệ Tĩnh hướng Thị Nghè) được giải trình giữ lại để bảo toàn liên thông hành lang phía Nam. Hệ thống 9 cung một chiều (E_05, E_08, E_13, E_19, E_21, E_27, E_31, E_35, E_36) tái hiện chuẩn xác luồng lưu thông quanh Cầu Đinh Bộ Lĩnh, Cầu Sơn, Cầu vượt Hàng Xanh và đại lộ Điện Biên Phủ."
    )
    b3.add_p(
        "Dữ liệu thời tiết Open-Meteo tại Hàng Xanh (90 ngày, 2.160 giờ từ 16/08 đến 13/11/2026, Hình 3.1b) ghi nhận 898 giờ có mưa (41,6% số giờ) trên 88/90 ngày, cường độ giờ cực đại 10,4 mm/h và tổng ngày cao nhất 41,6 mm/ngày. Tuân thủ nguyên tắc Mục 2.5, dữ liệu này phục vụ lớp bối cảnh khí tượng GIS và không ghép hồi quy OLS chéo với METR-LA/PEMS-BAY."
    )

    b3.add_heading("Thiết kế giao diện Web Dashboard (Streamlit + Folium)", level=3)
    b3.add_p(
        "Nhóm đã triển khai ứng dụng web đa trang tại 04_hcm_dashboard/app.py gồm 3 phân hệ: (1) Tổng quan pipeline (metric quy mô dữ liệu, sơ đồ Graphviz và nguyên tắc ghép dữ liệu); (2) GIS Hàng Xanh & METR-LA (bản đồ Folium tương tác 20 nút/37 cạnh và 207 cảm biến phân tầng mức độ zero sentinel); và (3) Benchmark Explorer (khai thác tương tác toàn bộ các lần chạy từ benchmark_results.csv và biểu đồ đối chứng). Trang kết quả LSH/ANN và lớp thời tiết Open-Meteo đang được hoàn thiện tích hợp trong Tuần 7."
    )

    b3.add_heading("Đánh giá ưu nhược điểm và khả năng mở rộng của hệ thống", level=2)
    b3.add_p(
        "Ưu điểm nổi bật của hệ thống là tính tái lập cao (Data Contract chặt chẽ, đo kiểm tài nguyên bằng module psutil cô lập) và hiệu quả rõ rệt trên bài toán quy mô triệu dòng. Hạn chế chính hiện nay là cụm Spark chạy ở chế độ giả lập phân tán cục bộ (local[*]) nên chưa đo được chi phí băng thông mạng đa máy (executor shuffle/broadcast), và Case Study Hàng Xanh chưa có chuỗi đo tốc độ cảm biến thực tế 24/7 cùng kỳ để chạy OLS."
    )

    # ==========================================================================
    # G. KẾT LUẬN & HƯỚNG PHÁT TRIỂN
    # ==========================================================================
    b_concl = SectionBuilder(doc, anchor_concl)
    b_concl.add_p("1. Kết luận tổng hợp kết quả đạt được", bold=True, space_before=6)
    b_concl.add_p(
        "Đồ án đã thiết kế và kiểm chứng thực nghiệm thành công pipeline xử lý dữ liệu lớn giao thông trên cấu trúc đồ thị không–thời gian kết hợp Apache Spark (PySpark 3.5), lưu trữ cột Parquet và tìm kiếm láng giềng gần đúng LSH/ANN. Các đóng góp cốt lõi gồm: (1) Chuẩn hóa Data Contract Parquet giúp tiết kiệm 3,2×–7,1× dung lượng đĩa và kích hoạt cắt tỉa phân vùng; (2) Kiểm toán toàn diện 24 triệu ô dữ liệu thô GIGO và xây dựng cơ chế nội suy tuyến tính có chặn bảo toàn lưới 5 phút; (3) Chứng minh định lượng ngưỡng đảo chiều quy mô ở 10M dòng và điểm gãy bộ nhớ của Pandas tại 16,94M dòng trong khi PySpark duy trì thời gian 4,18 giây; (4) Chứng minh FAISS HNSW đạt tốc độ truy vấn 0,148 ms trên 1,41 triệu vector (nhanh hơn Exact KNN 35×) với Recall@10 = 0,981; và (5) Trích xuất đồ thị Hàng Xanh (20 nút, 37 cạnh) tích hợp lên Streamlit Dashboard."
    )
    b_concl.add_p("2. Hạn chế còn tồn tại và Hướng phát triển tương lai", bold=True, space_before=6)
    b_concl.add_p(
        "Hệ thống hiện vẫn chạy thử nghiệm trên một nút tính toán đa lõi (local[*]) và còn thiếu nguồn dữ liệu vận tốc thời gian thực công khai tại TP.HCM để kiểm định hồi quy OLS tác động mưa ngập tại chỗ. Trong giai đoạn phát triển tiếp theo, kiến trúc hoàn toàn có thể mở rộng theo ba hướng: (1) Kết nối luồng dữ liệu trực tuyến qua Apache Kafka + Spark Structured Streaming trên cụm Cloud đa node; (2) Tích hợp dữ liệu vận tốc từ camera AI / API giao thông đô thị tại TP.HCM để liên kết trực tiếp lên đồ thị G_HX; và (3) Kết hợp ma trận Laplacian đồ thị L với các mô hình mạng nơ-ron đồ thị không–thời gian (ST-GNN / Graph WaveNet) cho bài toán dự báo ùn tắc đa bước."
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
    ]
    for ref in refs:
        p = b_refs.add_p(ref, space_before=2, space_after=4, align=WD_ALIGN_PARAGRAPH.LEFT, font_size=12, line_spacing=1.15)
        p.paragraph_format.left_indent = Inches(0.35)
        p.paragraph_format.first_line_indent = Inches(-0.35)

    doc.save(str(DOCX_PATH))
    print("SUCCESS: Populated full academic content into", DOCX_PATH)

    # Cập nhật Mục lục, Danh mục Hình/Bảng và kiểm tra số trang thực tế qua Word COM
    try:
        import win32com.client

        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        wdoc = word.Documents.Open(str(DOCX_PATH.resolve()))
        for toc in wdoc.TablesOfContents:
            toc.Update()
        wdoc.Repaginate()

        # Thu thập số trang thực tế của tất cả Caption (Hình / Bảng) và các mục chính
        fig_entries: list[tuple[str, int]] = []
        tbl_entries: list[tuple[str, int]] = []
        chapter_pages: dict[str, int] = {}

        for i in range(1, wdoc.Paragraphs.Count + 1):
            p = wdoc.Paragraphs(i)
            style = str(p.Style.NameLocal)
            txt = p.Range.Text.strip().replace("\r", "")
            pg = int(p.Range.Information(1))
            if style == "Caption" and txt:
                if txt.startswith("Hình "):
                    fig_entries.append((txt, pg))
                elif txt.startswith("Bảng "):
                    tbl_entries.append((txt, pg))
            elif style == "Heading 1" or (style == "Title" and txt in ("MỞ ĐẦU", "KẾT LUẬN & HƯỚNG PHÁT TRIỂN", "TÀI LIỆU THAM KHẢO")):
                chapter_pages[f"{p.Range.ListFormat.ListString} {txt}".strip()] = pg

        wdoc.Save()
        wdoc.Close(False)
        word.Quit()

        # Cập nhật Danh mục Hình vẽ & Danh mục Bảng sạch sẽ bằng python-docx rồi chạy lại Word TOC
        doc2 = docx.Document(str(DOCX_PATH))
        idx_fig_title = find_idx(doc2, lambda p: p.text.strip() == "DANH MỤC HÌNH VẼ")
        idx_tbl_title = find_idx(doc2, lambda p: p.text.strip() == "DANH MỤC BẢNG")
        idx_abbr_title = find_idx(doc2, lambda p: p.text.strip() == "DANH MỤC TỪ VIẾT TẮT")

        anchor_abbr_list = clear_between(doc2, idx_tbl_title, idx_abbr_title)
        anchor_tbl_list = clear_between(doc2, idx_fig_title, idx_tbl_title)

        def add_list_rows(builder: SectionBuilder, items: list[tuple[str, int]]):
            for cap_txt, pg in items:
                p = builder.add_p("", style="Normal", space_before=2, space_after=2, align=WD_ALIGN_PARAGRAPH.LEFT, font_size=12.5, line_spacing=1.15)
                r1 = p.add_run(f"{cap_txt} ")
                r1.font.name = "Times New Roman"
                r1.font.size = Pt(12.5)
                r2 = p.add_run(f"(Trang {pg})")
                r2.font.name = "Times New Roman"
                r2.font.size = Pt(12.5)
                r2.bold = True

        add_list_rows(SectionBuilder(doc2, anchor_tbl_list), fig_entries)
        add_list_rows(SectionBuilder(doc2, anchor_abbr_list), tbl_entries)
        doc2.save(str(DOCX_PATH))

        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        wdoc = word.Documents.Open(str(DOCX_PATH.resolve()))
        for toc in wdoc.TablesOfContents:
            toc.Update()
        wdoc.Repaginate()
        total_pages = wdoc.ComputeStatistics(2)
        chapter_pages = {}
        for i in range(1, wdoc.Paragraphs.Count + 1):
            p = wdoc.Paragraphs(i)
            style = str(p.Style.NameLocal)
            txt = p.Range.Text.strip().replace("\r", "")
            pg = int(p.Range.Information(1))
            if style == "Heading 1" or (style == "Title" and txt in ("MỞ ĐẦU", "KẾT LUẬN & HƯỚNG PHÁT TRIỂN", "TÀI LIỆU THAM KHẢO")):
                chapter_pages[f"{p.Range.ListFormat.ListString} {txt}".strip()] = pg
        wdoc.Save()
        wdoc.Close(False)
        word.Quit()

        print("WORD TOC & LISTS UPDATED | Total pages:", total_pages)
        for k, v in chapter_pages.items():
            print(f"  - {k}: page {v}")
    except Exception as exc:
        print("Word COM update skipped:", exc)


if __name__ == "__main__":
    build_report()
