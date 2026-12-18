"""Sinh tệp Báo cáo Tuần 6 Phân tích dữ liệu lớn.docx theo mẫu chuẩn CITD/UIT."""

from pathlib import Path
import docx
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = BASE_DIR / "Mẫu Báo cáo tuần Phân tích dữ liệu lớn.docx"
OUT_PATH = BASE_DIR / "Báo cáo Tuần 6 Phân tích dữ liệu lớn.docx"


def add_section_header(doc: docx.Document, number_str: str, title_text: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    r_num = p.add_run(f"{number_str}. ")
    r_num.font.name = "Times New Roman"
    r_num.font.size = Pt(13)
    r_num.bold = True

    r_title = p.add_run(title_text)
    r_title.font.name = "Times New Roman"
    r_title.font.size = Pt(13)
    r_title.bold = True
    return p


def add_bullet_point(doc: docx.Document, bold_prefix: str, text_content: str, level: int = 1):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25 * level)
    p.paragraph_format.first_line_indent = Inches(-0.15)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    r_bullet = p.add_run("• ")
    r_bullet.font.name = "Times New Roman"
    r_bullet.font.size = Pt(12)
    r_bullet.bold = True

    if bold_prefix:
        r_pre = p.add_run(bold_prefix + ": ")
        r_pre.font.name = "Times New Roman"
        r_pre.font.size = Pt(12)
        r_pre.bold = True

    r_text = p.add_run(text_content)
    r_text.font.name = "Times New Roman"
    r_text.font.size = Pt(12)
    return p


def main():
    doc = docx.Document(str(TEMPLATE_PATH))

    # Cập nhật tiêu đề tuần 6 tại P0
    p0 = doc.paragraphs[0]
    p0.text = ""
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r0 = p0.add_run("BÁO CÁO TUẦN 6 ĐỒ ÁN MÔN PHÂN TÍCH DỮ LIỆU LỚN (NHÓM 11)")
    r0.font.name = "Times New Roman"
    r0.font.size = Pt(13)
    r0.bold = True

    # Xóa nội dung cũ từ đoạn 3 trở đi (giữ nguyên tên đồ án P1, nhãn P2 và Table 0 3 cột)
    for pe in [p._p for p in doc.paragraphs[3:]]:
        pe.getparent().remove(pe)

    # --- 1. Nội dung công việc trong tuần ---
    add_section_header(doc, "1", "Nội dung công việc trong tuần (Tuần 6: 25/11 – 01/12/2026 & chuyển tiếp 03/12)")
    add_bullet_point(
        doc,
        "Hoàn thành Kỳ thi Giữa kỳ Môn học",
        "Toàn bộ 4 thành viên Nhóm 11 tham gia đầy đủ kỳ thi giữa kỳ tự luận viết tay 90 phút trên lớp TS. Hà Minh Tân (25/11/2026) về kiến trúc phân tán MapReduce/Spark, nguyên lý GIGO, OLS và tìm kiếm tương đồng LSH.",
    )
    add_bullet_point(
        doc,
        "Nghiệm thu Vectorizer & Đối chứng sơ bộ Exact KNN vs. Spark LSH vs. FAISS HNSW ([K3], [K6], PR #7)",
        "Xây dựng thành công pipeline trích xuất vector cửa sổ trượt 12 bước (60 phút) tại smoke_test_lsh_faiss.py và benchmark_knn_lsh_faiss.py; hoàn tất đợt đo sơ bộ 10.000 → 1.410.754 vector trên METR-LA và PEMS-BAY.",
    )
    add_bullet_point(
        doc,
        "Tinh chỉnh Cấu hình Spark & Giải pháp Parquet Trung gian cho Quy mô Triệu Vector ([K4], PR #7 & PR #9)",
        "Thử nghiệm quét tham số tại spark_tuning.py (Run 4f0bc93b trên 16,94M dòng PEMS-BAY), chốt cấu hình 48 shuffle partitions + AQE + Kryo (nhanh hơn 1,18×–1,33× và giảm 31–40% RAM đỉnh so với baseline 8 partitions) và thay thế toPandas() bằng Parquet trung gian cho windows_to_numpy().",
    )
    add_bullet_point(
        doc,
        "Xây dựng Khung Ứng dụng Web Dashboard Streamlit Đa trang ([D4], PR #8)",
        "Triển khai 04_hcm_dashboard/app.py gồm 3 trang tương tác: Tổng quan pipeline, GIS Hàng Xanh (20 nút, 37 cạnh) & METR-LA (207 cảm biến), và Benchmark Explorer (Pandas vs. PySpark 1M–16,94M dòng).",
    )
    add_bullet_point(
        doc,
        "Biên soạn & Tổng biên tập Toàn văn Chương 2 (> 13 trang) vào Báo cáo Word ([K5], [H9b])",
        "Hoàn thiện bản thảo toán học Spark DAG/Catalyst/Tungsten/Parquet và LSH/HNSW (draft_c2_spark_lsh_math.md), đồng bộ số liệu 20 nút Hàng Xanh (σ = 626,83 m, 343 cặp đường đi), ghép toàn văn 5 mục Chương 2 và khung Chương 3 vào Khung Báo cáo Đồ án Phân tích dữ liệu lớn.docx.",
    )

    # --- 2. Phân công thực hiện ---
    add_section_header(doc, "2", "Phân công thực hiện")
    add_bullet_point(
        doc,
        "Trần Hoàng Hôn (Trưởng nhóm — MSSV: 26410046)",
        "Chủ trì review và hợp nhất PR #7, PR #8, PR #9 lên nhánh main; rà soát thực địa đồ thị Hàng Xanh (hang_xanh_field_verification.md) và sửa đồng bộ 20 nút; tổng biên tập toàn văn Chương 2 và khung Chương 3 nạp vào file Word chính thức kèm hệ thống hình minh họa.",
    )
    add_bullet_point(
        doc,
        "Nguyễn Duy Khang (MSSV: 26410055)",
        "Hoàn thành [K3] smoke_test_lsh_faiss.py, [K4] spark_tuning.py và tài liệu Hướng dẫn tối ưu Spark và lát cắt.md (nâng cấp kịch bản 16 GB RAM ở PR #9), [K5] draft_c2_spark_lsh_math.md (Mục 2.1 & 2.4) và [K6] nhật ký đo sơ bộ knn_lsh_faiss_prelim_log.md.",
    )
    add_bullet_point(
        doc,
        "Vũ Văn Duy (MSSV: 26410031)",
        "Hoàn thành [D4] Web Dashboard Streamlit 3 trang tại 04_hcm_dashboard/ (app.py, dashboard_data.py, views/overview.py, views/gis.py, views/benchmark.py) kèm xử lý Dark Mode và cache theo thời gian sửa tệp (PR #8).",
    )
    add_bullet_point(
        doc,
        "Phạm Thành Trung (MSSV: 26410141)",
        "Phụ trách [T4], [T5] pipeline làm sạch GIGO trên PySpark, [T6] thuyết minh GIGO cho Chương 2 và [T7] thiết kế Case Study TP.HCM (đang hoàn thiện PR để nộp bổ sung đầu Tuần 7 theo Issue #5).",
    )

    # --- 3. Báo cáo quá trình thực hiện ---
    add_section_header(doc, "3", "Báo cáo quá trình thực hiện (Kết quả đạt được)")
    add_bullet_point(
        doc,
        "Kết quả Đối chứng LSH vs. FAISS HNSW Sơ bộ (Run 20261125T174133Z)",
        "Trên PEMS-BAY 1.410.754 vector (stride=12, k=10), FAISS HNSW (M=32, efSearch=64) đạt Recall@10 = 0,981 với độ trễ trung bình 0,148 ms/truy vấn (nhanh hơn 35× so với Exact KNN 5,186 ms) và chỉ tính khoảng cách trên 0,10% ứng viên. Spark BRP-LSH được lý giải bằng toán học (chỉ có khuếch đại OR trên 12 chiều) dẫn tới tỷ lệ ứng viên 82–90% và OOM ở approxSimilarityJoin mốc 1,41M vector.",
    )
    add_bullet_point(
        doc,
        "Xử lý Triệt tiêu Số học Float32 và Tối ưu Đưa Vector về Driver",
        "Phát hiện sai số bình phương khoảng cách trên float32 gây tụt recall của IndexFlatL2 xuống 0,995; khắc phục bằng ground truth float64, trừ vector trung bình và refine_fp64(4k). Chuyển windows_to_numpy() qua Parquet trung gian giảm đỉnh RAM METR-LA 6,28M vector từ 6.265 MB xuống 3.422 MB và giúp PEMS-BAY 16,92M vector chạy thông suốt trên driver 2g.",
    )
    add_bullet_point(
        doc,
        "Web Dashboard Streamlit & Kiểm chứng Đồ thị TP.HCM",
        "Dashboard 3 trang đọc trực tiếp từ CSV/HTML trong repo mà không cần cài Spark ở máy hiển thị. Rà soát đồ thị Hàng Xanh xác nhận 14/15 tiêu chí GIS PASS (0 FAIL), giải trình giữ nút biên HX_20 (1.117,4 m) và 9 cung một chiều phục vụ Case Study.",
    )
    add_bullet_point(
        doc,
        "Quyển Báo cáo Word Chính thức",
        "Nạp hoàn chỉnh Phần Mở đầu, Chương 1, Chương 2 (5 mục chuyên sâu kèm các bảng đối chiếu và Hình 1.1, 2.1) và phần dữ liệu/kết quả đã có của Chương 3 vào Khung Báo cáo Đồ án Phân tích dữ liệu lớn.docx, đồng bộ Mục lục Word tự động.",
    )

    # --- 4. Khó khăn / Thách thức và Giải pháp ---
    add_section_header(doc, "4", "Khó khăn / Thách thức và Giải pháp")
    add_bullet_point(
        doc,
        "Chậm tiến độ Hợp nhất Nhánh Làm sạch GIGO ([T4]–[T7])",
        "Nhánh code làm sạch dữ liệu GIGO (metr_la_cleaned.parquet) và bản thảo Mục 2.2 của Trung chưa kịp nộp PR trong Tuần 6 do trùng lịch thi giữa kỳ, làm kẹt phép đo chính thức trên dữ liệu sạch của Khang.",
    )
    add_bullet_point(
        doc,
        "Giải pháp Điều phối của Trưởng nhóm",
        "Chủ động sử dụng kết quả kiểm toán GIGO thô ([T3]) để hoàn chỉnh trước khung lý thuyết Mục 2.2 và 2.5 cho Chương 2; cấu hình hướng dẫn chạy song song với cờ --keep-zero và đặt hạn chót cứng cho PR GIGO vào 04/12/2026 trong Kế hoạch Tuần 7.",
    )

    # --- 5. Dự kiến công việc tuần tiếp theo ---
    add_section_header(doc, "5", "Dự kiến công việc tuần tiếp theo (Tuần 7: 02/12 – 08/12/2026)")
    add_bullet_point(
        doc,
        "Đóng dứt điểm Tồn đọng GIGO & Issue #5 (03/12 – 04/12)",
        "Trung nộp PR gigo_clean_pipeline.py, draft_c2_gigo_imputation.md và case_study_hcm_design.md; Trưởng nhóm kiểm tra Data Contract và merge vào main.",
    )
    add_bullet_point(
        doc,
        "Chạy Mẻ Thực nghiệm LSH/FAISS Chính thức Quy mô Triệu Vector (04/12 – 06/12)",
        "Khang chạy lặp ≥ 3 lần cho --stride 1 (6,28M vector METR-LA và 16,92M vector PEMS-BAY trên VM 16 GB RAM), khảo sát efConstruction ∈ {100, 200} và đối chứng trên dữ liệu sạch GIGO.",
    )
    add_bullet_point(
        doc,
        "Nâng cấp Dashboard & Hoàn thiện Toàn văn Chương 3 > 13 trang (06/12 – 08/12)",
        "Duy bổ sung tab LSH/ANN và bối cảnh thời tiết Open-Meteo lên Dashboard; cả nhóm viết hoàn chỉnh phân tích 4 kịch bản thực nghiệm Chương 3 và nạp đầy đủ vào file Word chính thức.",
    )

    doc.save(str(OUT_PATH))
    print("SUCCESS: Generated Week 6 Report at:", OUT_PATH)


if __name__ == "__main__":
    main()
