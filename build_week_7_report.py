"""Sinh Báo cáo Tuần 7 theo mẫu CITD/UIT của Nhóm 11."""

from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt


BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = BASE_DIR / "Mẫu Báo cáo tuần Phân tích dữ liệu lớn.docx"
OUT_PATH = BASE_DIR / "Báo cáo Tuần 7 Phân tích dữ liệu lớn.docx"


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
        "BÁO CÁO TIẾN ĐỘ TUẦN 7 ĐỒ ÁN MÔN PHÂN TÍCH DỮ LIỆU LỚN (NHÓM 11)"
    )
    title_run.font.name = "Times New Roman"
    title_run.font.size = Pt(13)
    title_run.bold = True

    for paragraph_element in [p._p for p in doc.paragraphs[3:]]:
        paragraph_element.getparent().remove(paragraph_element)

    add_section_header(
        doc,
        "1",
        "Nội dung công việc trong tuần (Tuần 7: 02/12 – 08/12/2026; chốt đến 08/12)",
    )
    add_bullet_point(
        doc,
        "Mở rộng Dashboard và phân tích KB2 ([D5], [D6], PR #10)",
        "Đã hợp nhất nâng cấp Dashboard Streamlit lên 4 trang: Tổng quan, GIS/thời tiết, Benchmark Explorer và LSH/ANN Explorer; bổ sung phần phân tích KB2. PR #10 do Vũ Văn Duy thực hiện đã merge ngày 04/12/2026.",
    )
    add_bullet_point(
        doc,
        "Benchmark K7 stride=1 trên dữ liệu thô & tinh chỉnh Spark LSH (PR #11)",
        "Đã hoàn thành và merge các phép đo Exact KNN và FAISS HNSW tại các mốc đến toàn bộ dữ liệu: METR-LA có 6.275.355 cửa sổ hợp lệ (6.275.155 vector chỉ mục); PEMS-BAY có 16.924.298 cửa sổ hợp lệ (16.924.098 vector chỉ mục), dùng 200 truy vấn và trung vị 3 lần chạy (riêng Exact KNN mốc all tổng hợp trung vị 9 lần lặp qua 3 mẻ efConstruction). Kèm kết quả quét Spark BRP-LSH stride=12; PR do Nguyễn Duy Khang thực hiện, merge ngày 05/12/2026.",
    )
    add_bullet_point(
        doc,
        "Tích hợp pipeline tiền xử lý GIGO (PR #12)",
        "Đã merge pipeline PySpark, hướng dẫn, báo cáo JSON và 2 bộ Parquet sạch; Issue #5 đã đóng ngày 05/12/2026 (Phạm Thành Trung thực hiện trên WSL/Linux).",
    )
    add_bullet_point(
        doc,
        "Cập nhật tài liệu thuyết trình Buổi 8 (PR #13 & bổ sung 07/12)",
        "Slide 8 trang và kịch bản báo cáo tiến độ Buổi 8 đã merge ngày 05/12/2026. Tại local ngày 07/12 bổ sung bộ 9 câu hỏi đáp chuyên sâu và bản kịch bản rút gọn 3–4 phút.",
    )
    add_bullet_point(
        doc,
        "Kiểm chứng lưới thời gian & đối chứng ghép cặp 10K (06/12)",
        "Đã bổ sung script gap_origin_audit.py đối chiếu từng khóa (sensor_id, timestamp) giữa raw và clean, chạy đối chứng ghép cặp 10.000 chỉ mục + 50 truy vấn (paired_raw_clean_audit.py), sửa đường dẫn Unicode Windows trong smoke_test_lsh_faiss.py và kiểm thử Dashboard 4 trang tại localhost:8501 (các tệp trung gian lưu trong data/interim/audit_week4/ theo .gitignore).",
    )
    add_bullet_point(
        doc,
        "Hợp nhất bản vá hậu PR #10–#13 từ nhánh fix/post-merge-review-pr10-13 (08/12)",
        "Đã hợp nhất vào nhánh main 4 commit sửa lỗi/đồng bộ: siết kiểm tra đường dẫn/TIMESTAMP_NTZ GIGO (eb5f564), gom trung vị K7 và thêm LSH fallback cho Dashboard (b5215d2), đo dung lượng FAISS qua PyCallbackIOWriter và sửa nhãn biểu đồ (c6a24b6), cùng đồng bộ trung vị Exact KNN và Slide Buổi 8/Chương 3 (17d6efd).",
    )
    add_bullet_point(
        doc,
        "Đồng bộ Chương 3 và Báo cáo Word chính (08/12)",
        "Đã cập nhật bản thảo Chương 3 và đồng bộ số liệu PR #11, PR #12 cùng kết quả audit 06/12 vào populate_report_docx.py để xuất lại Khung Báo cáo Đồ án Phân tích dữ liệu lớn.docx (> 40 trang).",
    )

    add_section_header(doc, "2", "Phân công thực hiện và ghi nhận đóng góp")
    add_bullet_point(
        doc,
        "Trần Hoàng Hôn (Trưởng nhóm — MSSV: 26410046)",
        "Điều phối tiến độ, xuất bản Báo cáo Tuần 7, lập kế hoạch Tuần 8 chi tiết theo từng thành viên, đồng bộ Chương 3 và cập nhật quyển Báo cáo Word chính (> 40 trang).",
    )
    add_bullet_point(
        doc,
        "Nguyễn Duy Khang (MSSV: 26410055)",
        "Thực hiện K7 stride=1 trên dữ liệu thô (Exact KNN và FAISS HNSW) cùng quét Spark BRP-LSH stride=12 và biểu đồ Recall@10–độ trễ trong PR #11.",
    )
    add_bullet_point(
        doc,
        "Phạm Thành Trung (MSSV: 26410141)",
        "Thực hiện pipeline GIGO PySpark, báo cáo JSON và 2 bộ Parquet sạch trong PR #12, đóng Issue #5.",
    )
    add_bullet_point(
        doc,
        "Vũ Văn Duy (MSSV: 26410031)",
        "Thực hiện nâng cấp Dashboard 4 trang và phân tích KB2 trong PR #10; cần tiếp tục nghiệm thu Dashboard sau bản vá gom trung vị K7 của nhánh review.",
    )

    add_section_header(doc, "3", "Báo cáo quá trình thực hiện (Kết quả đạt được)")
    add_bullet_point(
        doc,
        "Kết quả GIGO và kiểm toán lưới 5 phút trên METR-LA và PEMS-BAY",
        "METR-LA: 7.094.304 dòng đầu vào; 24.254 điểm nội suy; 551.048 điểm chưa khôi phục bị loại; còn 6.543.256 dòng (34,871 s). Kiểm toán bổ sung 06/12 cho thấy 0 trùng, 0 lệch lưới 5 phút nhưng có 11.016 khoảng gián đoạn (549.235 mốc thiếu nội bộ + 1.813 mốc ngoài khoảng clean), 100% bắt nguồn từ hàng 0.0 bị loại. PEMS-BAY: 16.937.700 dòng đầu vào; 868 điểm nội suy (521 zero + 347 ngoại lai > 80 mph); 521 điểm bị loại; còn 16.937.179 dòng (57,131 s). Audit bổ sung xác nhận 393 gap với 4.421 mốc thiếu nội bộ, gồm 3.900 mốc thiếu sẵn từ chuyển giờ DST ngày 12/03/2017 và 521 hàng > 80 mph bị loại.",
    )
    add_bullet_point(
        doc,
        "Đối chứng Exact KNN và FAISS HNSW trên toàn bộ dữ liệu thô (PR #11 & cập nhật 08/12)",
        "Ở cấu hình FAISS HNSW M=32, efConstruction=40, efSearch=64, METR-LA (6.275.155 vector) đạt Recall@10 = 0,9965, độ trễ TB 0,204 ms/truy vấn; PEMS-BAY (16.924.098 vector) đạt Recall@10 = 0,9740, độ trễ TB 0,516 ms/truy vấn. Exact KNN đạt Recall@10 = 1,0000 với độ trễ trung vị 9 lần lặp lần lượt 23,002 ms và 81,670 ms (tức HNSW nhanh hơn 113× và 158×).",
    )
    add_bullet_point(
        doc,
        "Giới hạn Spark BRP-LSH và đối chứng ghép cặp raw/clean mẫu 10K",
        "Spark BRP-LSH không chạy ở mốc stride=1 quy mô đầy đủ; quét stride=12 (r ∈ {0,25; 0,5; 1}, L ∈ {16, 32}) cho thấy không cấu hình nào vừa lọc < 50% ứng viên vừa giữ Recall@10 ≥ 0,9, còn join ở 1,41M sập OOM driver 8g với L=32. Trên mẫu ghép cặp 10.000 chỉ mục + 50 truy vấn (06/12), khi loại cửa sổ chứa zero như K3 mặc định thì 0/10.050 vector đổi (100% trùng top-10); khi thăm dò giữ zero ở raw có 247/10.050 vector đổi và 10/50 truy vấn đổi tập top-10 (trùng TB 97,8%).",
    )
    add_bullet_point(
        doc,
        "Sửa lỗi Dashboard, FAISS memory profiling và đồng bộ hồ sơ",
        "Đã hợp nhất vào main các bản vá gom trung vị K7 trên Dashboard, đếm byte FAISS không tạo bản sao RAM, siết guard đường dẫn GIGO và đồng bộ Slide Buổi 8. Khung Báo cáo Word chính đã nạp số liệu PR #11–#12 và audit 06/12.",
    )

    add_section_header(
        doc, "4", "Khó khăn / Thách thức và hướng xử lý tiếp theo"
    )
    add_bullet_point(
        doc,
        "Phân mảnh lưới 5 phút sau làm sạch & chưa có benchmark K7 quy mô lớn trên tập sạch",
        "Audit 06/12 chứng minh tập sạch METR-LA còn 11.016 khoảng gián đoạn nên bước tạo cửa sổ phải kiểm tra chặt chênh lệch timestamp, không nối bắc qua gap. Hiện mới có đối chứng ghép cặp 10K; cần quyết định chạy đối chứng quy mô lớn trên dữ liệu sạch trong Tuần 8 hoặc ghi nhận rõ giới hạn tài nguyên/gap.",
    )
    add_bullet_point(
        doc,
        "Nghiệm thu cuối Dashboard sau bản vá & hoàn thiện sản phẩm cuối kỳ trước 20/12",
        "Cần nghiệm thu Dashboard trên bản main mới nhất sau bản vá gom trung vị K7, xuất báo cáo Word + PDF đồng nhất (> 40 trang) trên máy có MS Word, điền đủ số liệu/biểu đồ vào 26 slide cuối kỳ và quay 2 video theo rubric.",
    )

    add_section_header(
        doc,
        "5",
        "Dự kiến công việc tuần tiếp theo (Tuần 8: 09/12 – 15/12/2026)",
    )
    add_bullet_point(
        doc,
        "Chốt phân công Tuần 8 & quy tắc cửa sổ sạch tại buổi sync (09/12)",
        "Xác nhận phân công 4 thành viên, quy tắc tạo cửa sổ không bắc qua khoảng thiếu GIGO và phạm vi thí nghiệm đối chứng quy mô lớn trên tập sạch.",
    )
    add_bullet_point(
        doc,
        "Đối chứng K7 raw/clean có kiểm soát theo Cổng A/B (10–12/12)",
        "Trung và Khang chốt điều kiện cửa sổ không bắc qua gap, chạy Exact KNN/FAISS HNSW trên các mốc so sánh phù hợp tài nguyên và ghi đầy đủ run_id, số vector thực tế, cấu hình và trạng thái vào CSV.",
    )
    add_bullet_point(
        doc,
        "Nghiệm thu Dashboard sau bản vá & khóa Chương 3 (12–14/12)",
        "Duy kiểm thử 4 trang Dashboard (nhất là phân biệt raw/clean và skipped) và chụp ảnh minh chứng; Hôn tích hợp kết quả đối chứng cuối vào Chương 3 và rà soát đối chiếu từng số liệu với CSV/JSON nguồn.",
    )
    add_bullet_point(
        doc,
        "Review chéo & chuẩn bị chốt Tuần 9 (15/12)",
        "Cả nhóm rà soát bộ 26 slide cuối kỳ, thống nhất kịch bản Demo (10–15 phút) và Thuyết trình đủ 4 thành viên (20–30 phút) để xuất Word/PDF đồng nhất và quay video trong Tuần 9 trước hạn 20/12/2026.",
    )

    doc.save(str(OUT_PATH))
    print(f"SUCCESS: Generated Week 7 Report at: {OUT_PATH}")


if __name__ == "__main__":
    main()
