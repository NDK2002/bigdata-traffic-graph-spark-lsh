"""Sinh bản nháp Báo cáo Tuần 8 theo mẫu CITD/UIT của Nhóm 11.

Cập nhật Tuần 8 (mốc 13/12/2026 — sau khi hợp nhất PR #15 hoàn thành Cổng B và PR #16 hoàn thành Cổng A);
sẽ cập nhật bản cuối (15/12) sau khi Duy nghiệm thu Dashboard và cả nhóm review chéo.
"""

from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt


BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = BASE_DIR / "Mẫu Báo cáo tuần Phân tích dữ liệu lớn.docx"
OUT_PATH = BASE_DIR / "Báo cáo Tuần 8 Phân tích dữ liệu lớn.docx"


def add_section_header(doc: docx.Document, number_str: str, title_text: str):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(8)
    paragraph.paragraph_format.space_after = Pt(3)
    paragraph.paragraph_format.line_spacing = 1.15

    number_run = paragraph.add_run(f"{number_str}. ")
    number_run.font.name = "Times New Roman"
    number_run.font.size = Pt(13)
    number_run.bold = True

    title_run = paragraph.add_run(title_text)
    title_run.font.name = "Times New Roman"
    title_run.font.size = Pt(13)
    title_run.bold = True
    return paragraph


def add_bullet_point(
    doc: docx.Document, bold_prefix: str, text_content: str, level: int = 1
):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Inches(0.25 * level)
    paragraph.paragraph_format.first_line_indent = Inches(-0.15)
    paragraph.paragraph_format.space_before = Pt(2)
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.paragraph_format.line_spacing = 1.15
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    bullet_run = paragraph.add_run("• ")
    bullet_run.font.name = "Times New Roman"
    bullet_run.font.size = Pt(12)
    bullet_run.bold = True

    if bold_prefix:
        prefix_run = paragraph.add_run(bold_prefix + ": ")
        prefix_run.font.name = "Times New Roman"
        prefix_run.font.size = Pt(12)
        prefix_run.bold = True

    content_run = paragraph.add_run(text_content)
    content_run.font.name = "Times New Roman"
    content_run.font.size = Pt(12)
    return paragraph


def main():
    if not TEMPLATE_PATH.is_file():
        raise FileNotFoundError(f"Không tìm thấy mẫu báo cáo: {TEMPLATE_PATH}")

    doc = docx.Document(str(TEMPLATE_PATH))

    title = doc.paragraphs[0]
    title.text = ""
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title.add_run(
        "BÁO CÁO TIẾN ĐỘ TUẦN 8 ĐỒ ÁN MÔN PHÂN TÍCH DỮ LIỆU LỚN (NHÓM 11)"
    )
    title_run.font.name = "Times New Roman"
    title_run.font.size = Pt(13)
    title_run.bold = True

    for paragraph_element in [p._p for p in doc.paragraphs[3:]]:
        paragraph_element.getparent().remove(paragraph_element)

    add_section_header(
        doc,
        "1",
        "Nội dung công việc trong tuần (Tuần 8: 09/12 – 15/12/2026; cập nhật ngày 13/12 sau PR #15, PR #16 & hậu kiểm)",
    )
    add_bullet_point(
        doc,
        "Gia cố mã nguồn, chuẩn hóa lọc biểu đồ và mở rộng kiểm thử tự động (48f5357, hậu PR #15–#16, 10–12/12)",
        "Đã chuẩn hóa xử lý đường dẫn/URI Parquet Unicode trong csv_to_partitioned_parquet.py, siết chuẩn hóa sensor_id & kiểm soát non-finite trong gap_origin_audit.py, sửa cơ chế gom trung vị & lọc expander theo dataset đang chọn trong Dashboard (dashboard_data.py, views/similarity.py), bổ sung lọc --datasets và bố cục 2×2 có chừa lề cho plot_recall_latency.py (bảo vệ Hình 3.7), tách lọc cấu hình trong build_ch3_figures.py, vá tương thích Python 3.10+/biên DST/kiểm chứng đủ 6 cột Data Contract cho verify_gate_a.py; sau bổ sung AppTest đa trang ngày 13/12 đạt 28/28 unit test PASS.",
    )
    add_bullet_point(
        doc,
        "Hoàn thành Cổng A — Hợp nhất PR #16 kiểm chứng độc lập GIGO, lưới 5 phút & cửa sổ K7 (11/12)",
        "Phạm Thành Trung chạy kiểm chứng độc lập trên toàn bộ 24,03 triệu hàng / 532 cảm biến (verify_gate_a.py), lưu bảng từng cảm biến và SHA-256 tại 02_pyspark_gigo/evidence_gate_a/. Kết quả khớp 100% với báo cáo GIGO và kiểm toán cửa sổ: METR-LA 7.094.304 → 6.543.256 (11.016 gap, 549.235 mốc thiếu nội bộ + 1.813 ngoài biên, cửa sổ +150.886); PEMS-BAY 16.937.700 → 16.937.179 (nội suy 521 số 0 + 347 điểm >80 mph, loại 521 điểm >80 mph, 393 gap / 4.421 mốc thiếu gồm 3.900 DST + 521 loại, cửa sổ +5.006); quy tắc 12 mốc trong 55 phút khớp từng bước 5 phút trên toàn bộ dữ liệu và không nối qua gap/DST.",
    )
    add_bullet_point(
        doc,
        "Hoàn thành Cổng B — Hợp nhất PR #15 đối chứng K7 stride=1 trên 2 bộ Parquet sạch GIGO (10–11/12)",
        "Nguyễn Duy Khang hoàn tất chạy lại Exact KNN và FAISS HNSW (M=32, efC=40, efS ∈ {16,32,64,128}, k=10, 200 truy vấn, lặp 3 lần) trên metr_la_cleaned.parquet và pems_bay_cleaned.parquet (+75 dòng status=ok, 6 run_id ngày 09/12). Ở mốc all, HNSW efS=64 đạt Recall@10 = 0,998 / 0,213 ms (6,43M METR-LA sạch) và 0,990 / 0,490 ms (16,93M PEMS-BAY sạch), xác nhận làm sạch không làm đổi bức tranh đánh đổi của HNSW.",
    )
    add_bullet_point(
        doc,
        "Kiểm tra tự động Dashboard 4 trang & đồng bộ Quyển Báo cáo Word, Slide 26 trang, Kịch bản 2 Video (10–11/12)",
        "Đã chạy Streamlit AppTest trên cả 4 trang Dashboard (kể cả chế độ gộp/tắt gộp trên METR-LA sạch và PEMS-BAY sạch từ PR #15) với 0 ngoại lệ; mở Issue #14 điều phối nhóm; đồng bộ đầy đủ kết quả Cổng A (PR #16) và Cổng B (PR #15) vào Chương 3 + Quyển Báo cáo Word (55 trang, cập nhật TOC), đồng bộ 18/26 slide trong Khung Slide Báo cáo Phân tích dữ liệu lớn.pptx kèm 5 biểu đồ (update_final_slides.py) và biên soạn kịch bản 2 Video Tuần 9.",
    )
    add_bullet_point(
        doc,
        "Các hạng mục còn chờ chốt trong nửa cuối Tuần 8 (12–15/12)",
        "Chờ Duy chạy checklist nghiệm thu giao diện + chụp ảnh 4 trang Dashboard (12–13/12) để chèn vào Slide 21 và Chương 3; sau đó khóa Chương 3 (14/12) và review chéo cả nhóm (15/12).",
    )

    add_section_header(doc, "2", "Phân công thực hiện và ghi nhận đóng góp (đến 11/12/2026)")
    add_bullet_point(
        doc,
        "Trần Hoàng Hôn (Trưởng nhóm — MSSV: 26410046)",
        "Hoàn tất bản vá hardening 48f5357; mở Issue #14; review, kiểm chứng độc lập, hợp nhất PR #15 (Cổng B) và PR #16 (Cổng A); vá hậu-merge plot_recall_latency.py (--datasets), verify_gate_a.py (Python 3.10+, biên DST, Data Contract 6 cột); bổ sung test AppTest đa trang, nâng tổng lên 28/28 unit test PASS ngày 13/12; rà soát đồng bộ Slide 16/Bảng 3.13/kịch bản Video; đồng bộ Quyển Báo cáo Word, Slide 26 trang, kịch bản 2 Video Tuần 9 và hồ sơ tiến độ.",
    )
    add_bullet_point(
        doc,
        "Nguyễn Duy Khang (MSSV: 26410055) — [Đã hoàn thành Cổng B — PR #15]",
        "Hoàn tất chạy benchmark [K7] stride=1 trên metr_la_cleaned.parquet và pems_bay_cleaned.parquet (75 dòng status=ok, 6 run_id), viết phân tích đối chứng raw/clean và các giới hạn khoa học trong Chương 3 §3.4.2(d), đồng bộ nhánh main mới nhất và gửi PR #15 (đã nghiệm thu và hợp nhất).",
    )
    add_bullet_point(
        doc,
        "Phạm Thành Trung (MSSV: 26410141) — [Đã hoàn thành Cổng A — PR #16]",
        "Hoàn tất kiểm chứng độc lập toàn bộ Parquet nguồn/sạch và 532 cảm biến bằng verify_gate_a.py, lưu bảng CSV từng cảm biến + SHA-256 (02_pyspark_gigo/evidence_gate_a/), xác nhận quy tắc cửa sổ 55 phút không nối qua gap/DST và cập nhật GIGO.md, Chương 3 qua PR #16 (đã nghiệm thu và hợp nhất).",
    )
    add_bullet_point(
        doc,
        "Vũ Văn Duy (MSSV: 26410031) — [Lịch kiểm thử 12–13/12]",
        "Phụ trách chạy checklist nghiệm thu 4 trang Dashboard với đầy đủ dữ liệu raw và sạch (sau 48f5357 + PR #15–#16), chụp ảnh minh họa sạch để cập nhật Slide 21 và §3.5.3 Chương 3.",
    )

    add_section_header(doc, "3", "Báo cáo quá trình thực hiện (Kết quả đạt được đến 11/12)")
    add_bullet_point(
        doc,
        "Hoàn tất đồng thời Cổng A (PR #16) & Cổng B (PR #15), kiểm chứng tự động 28/28 unit test",
        "Toàn bộ 28/28 bài kiểm thử đơn vị (15 test ở 02_pyspark_gigo gồm 9 test verify_gate_a.py, 8 test ở 03_benchmarks_similarity, 4 test ở 04_hcm_dashboard gồm AppTest chuyển qua đủ 4 view, 1 test ở 05_report_slides) đều PASS trong lượt chạy ngày 13/12. Cả 4 trang Dashboard không phát sinh ngoại lệ; mọi số liệu bảng đối chứng raw→sạch trong Chương 3 §3.4.2(d) đã đối khớp 100% trên toàn bộ 24,03 triệu hàng.",
    )
    add_bullet_point(
        doc,
        "Đồng bộ Quyển Báo cáo Word (55 trang), Slide cuối kỳ 26 trang và Kịch bản 2 Video",
        "Đã tích hợp kết quả Cổng A (PR #16) và Bảng 3.13 Cổng B (PR #15) vào Quyển Báo cáo Word kèm cập nhật TOC và Danh mục Bảng; cập nhật 18/26 slide trong Khung Slide Báo cáo Phân tích dữ liệu lớn.pptx (nhúng 5 biểu đồ độ phân giải cao, cập nhật Slide 17, 19, 22); hoàn thiện kịch bản chi tiết cho Video Demo (~13 phút) và Video Thuyết trình 4 thành viên (~25 phút) tại 05_report_slides/Kich_Ban_2_Video_Tuan_9.md.",
    )

    add_section_header(
        doc, "4", "Khó khăn / Thách thức và hướng xử lý tiếp theo"
    )
    add_bullet_point(
        doc,
        "Cả hai nút thắt kỹ thuật Cổng A & Cổng B đã được gỡ; trọng tâm còn lại là nghiệm thu giao diện Dashboard",
        "Rủi ro tài nguyên chạy K7 sạch (đỉnh RSS trung vị 5.722 MiB / tối đa 5.758 MiB trên METR-LA và trung vị 10.412 MiB / tối đa 10.511 MiB trên PEMS-BAY, 0 OOM) và xác nhận chéo lưới 5 phút/DST đã hoàn tất 100% qua PR #15 và PR #16. Đầu việc còn lại trong 12–13/12 là checklist nghiệm thu giao diện + ảnh chụp 4 trang Dashboard thực tế từ Duy.",
    )
    add_bullet_point(
        doc,
        "Ranh giới khoa học khi so sánh mẫu truy vấn raw và sạch",
        "Vì 200 truy vấn trong mẻ [K7] được rút ngẫu nhiên độc lập trên tập raw và sạch (cùng seed=11), nhóm ghi minh bạch trong Báo cáo và Slide rằng phép so sánh cùng truy vấn vẫn là đối chứng ghép cặp 10K cục bộ (06/12), còn mẻ [K7] sạch xác nhận tính ổn định của đường cong đánh đổi HNSW ở quy mô 6,43M – 16,93M vector.",
    )

    add_section_header(
        doc,
        "5",
        "Kế hoạch hoàn tất Tuần 8 (12–15/12) và bàn giao Tuần 9 (16–20/12/2026)",
    )
    add_bullet_point(
        doc,
        "12–13/12 — Nghiệm thu Dashboard & chèn ảnh thật vào Slide 21 / Chương 3 (đã xong Cổng A & B)",
        "Duy chạy checklist nghiệm thu 4 trang (có sẵn dữ liệu METR-LA sạch và PEMS-BAY sạch từ PR #15), ghi nhận PASS/FAIL và chụp ảnh màn hình rõ nét để cập nhật Slide 21 và §3.5.3.",
    )
    add_bullet_point(
        doc,
        "14–15/12 — Khóa Chương 3, chốt Báo cáo Tuần 8 bản cuối & review chéo cả nhóm",
        "Hôn tích hợp ảnh Dashboard vào Quyển Báo cáo Word + TOC & Slide 21, rà Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md và chốt bản cuối Báo cáo Tuần 8 cùng 4 thành viên.",
    )
    add_bullet_point(
        doc,
        "16–20/12 (Tuần 9) — Xuất PDF đồng nhất, quay 2 Video và nộp sản phẩm",
        "Xuất PDF đồng nhất 100% với Word (> 40 trang), chốt Slide 26 trang, quay và dựng 2 Video theo kịch bản đã chuẩn bị, rà soát rubric Final_Project.xlsx và nộp Drive lớp trước hạn 20/12/2026.",
    )

    doc.save(str(OUT_PATH))
    print("SUCCESS: Generated Week 8 Draft Report at: " + str(OUT_PATH).encode("ascii", "backslashreplace").decode("ascii"))


if __name__ == "__main__":
    main()
