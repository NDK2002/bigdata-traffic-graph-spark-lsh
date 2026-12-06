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
        "Nội dung công việc trong tuần (Tuần 7: 02/12 – 08/12/2026; cập nhật đến 06/12)",
    )
    add_bullet_point(
        doc,
        "Mở rộng Dashboard và phân tích KB2 ([D5], [D6], PR #10)",
        "Đã hợp nhất nâng cấp Dashboard Streamlit lên 4 trang: Tổng quan, GIS/thời tiết, Benchmark Explorer và LSH/ANN Explorer; bổ sung phần phân tích KB2. PR #10 do Vũ Văn Duy thực hiện đã merge ngày 04/12/2026.",
    )
    add_bullet_point(
        doc,
        "Benchmark K7 stride=1 trên dữ liệu thô (PR #11)",
        "Đã hoàn thành và merge các phép đo Exact KNN và FAISS HNSW tại các mốc đến toàn bộ dữ liệu: METR-LA có 6.275.355 cửa sổ hợp lệ (6.275.155 vector chỉ mục); PEMS-BAY có 16.924.298 cửa sổ hợp lệ (16.924.098 vector chỉ mục). Các phép đo quy mô đầy đủ dùng 200 truy vấn và trung vị 3 lần chạy; PR do Nguyễn Duy Khang thực hiện, merge ngày 05/12/2026.",
    )
    add_bullet_point(
        doc,
        "Tích hợp pipeline tiền xử lý GIGO (PR #12)",
        "Đã merge pipeline PySpark, hướng dẫn, báo cáo JSON và quy trình ghi Parquet sạch; Issue #5 đã đóng. Dữ liệu thực nghiệm được xử lý trên WSL/Linux. Kết quả số lượng dòng và nội suy được trình bày tại Mục 3; việc loại các điểm chưa khôi phục được vẫn cần kiểm tra riêng về khoảng trống thời gian.",
    )
    add_bullet_point(
        doc,
        "Cập nhật tài liệu thuyết trình Buổi 8 (PR #13)",
        "Slide và kịch bản báo cáo tiến độ Buổi 8 đã được merge ngày 05/12/2026. Đây là tài liệu báo cáo tiến độ, chưa phải bộ slide bảo vệ hay video cuối kỳ.",
    )
    add_bullet_point(
        doc,
        "Cập nhật Chương 3 và hồ sơ tiến độ",
        "Bản thảo Chương 3 đã ghi nhận kết quả GIGO và K7 dữ liệu thô; phần kiểm tra tính liên tục thời gian sau GIGO và đối chứng raw/clean vẫn để trạng thái cần thực hiện. Tuần 7 còn đến hết ngày 08/12 nên báo cáo này là bản cập nhật giữa tuần.",
    )

    add_section_header(doc, "2", "Phân công thực hiện và ghi nhận đóng góp")
    add_bullet_point(
        doc,
        "Trần Hoàng Hôn (Trưởng nhóm — MSSV: 26410046)",
        "Điều phối và tổng hợp tiến độ theo vai trò trưởng nhóm. Các bằng chứng hiện có xác nhận PR #13 đã được merge, nhưng không đủ căn cứ trong báo cáo này để gán PR đó cho cá nhân cụ thể; việc chốt báo cáo tuần và điều phối các đầu việc còn lại tiếp tục đến hết tuần.",
    )
    add_bullet_point(
        doc,
        "Nguyễn Duy Khang (MSSV: 26410055)",
        "Thực hiện K7 stride=1 trên dữ liệu thô, gồm Exact KNN và FAISS HNSW ở các mốc đến quy mô đầy đủ; lưu CSV kết quả, cấu hình và biểu đồ Recall@10–độ trễ trong PR #11. Spark LSH không được đo ở mốc stride=1 quy mô đầy đủ.",
    )
    add_bullet_point(
        doc,
        "Phạm Thành Trung (MSSV: 26410141)",
        "Thực hiện pipeline GIGO PySpark, báo cáo kết quả và hướng dẫn chạy lại; PR #12 đã merge và đóng Issue #5. Công việc tiếp nối là kiểm tra lưới timestamp và khoảng thiếu theo cảm biến trước khi benchmark dữ liệu sạch.",
    )
    add_bullet_point(
        doc,
        "Vũ Văn Duy (MSSV: 26410031)",
        "Thực hiện nâng cấp Dashboard 4 trang và bổ sung phân tích KB2; PR #10 đã merge. Việc nghiệm thu giao diện với dữ liệu K7 mới nhất và phân biệt nguồn raw/clean vẫn cần hoàn tất.",
    )

    add_section_header(doc, "3", "Báo cáo quá trình thực hiện (Kết quả đạt được)")
    add_bullet_point(
        doc,
        "Kết quả GIGO trên METR-LA và PEMS-BAY",
        "METR-LA: 7.094.304 dòng đầu vào; 24.254 điểm được nội suy; 551.048 điểm chưa khôi phục được loại; còn 6.543.256 dòng. PEMS-BAY: 16.937.700 dòng đầu vào; 868 điểm được nội suy; 521 điểm chưa khôi phục được loại; còn 16.937.179 dòng. Báo cáo JSON ghi nhận đầu ra không còn speed null/NaN, không dương hoặc vượt 80 mph. Thời gian chạy ghi trong báo cáo lần lượt là 34,871 giây và 57,131 giây.",
    )
    add_bullet_point(
        doc,
        "Đối chứng Exact KNN và FAISS HNSW trên toàn bộ dữ liệu",
        "Ở cấu hình FAISS HNSW M=32, efConstruction=40, efSearch=64, METR-LA (6.275.155 vector) đạt Recall@10 = 0,9965, độ trễ trung bình 0,204 ms/truy vấn; PEMS-BAY (16.924.098 vector) đạt Recall@10 = 0,9740, độ trễ trung bình 0,516 ms/truy vấn. Exact KNN đạt Recall@10 = 1,0000, với độ trễ trung bình lần lượt 23,011 ms và 81,698 ms. Đây là trung vị ba lần chạy theo CSV và bản thảo Chương 3.",
    )
    add_bullet_point(
        doc,
        "Giới hạn của Spark LSH ở quy mô stride=1",
        "Mẻ K7 quy mô đầy đủ tập trung vào Exact KNN và FAISS HNSW; Spark LSH bị bỏ qua ở các mốc này do chi phí truy vấn/job Spark và giới hạn mở rộng đã quan sát trong các mẻ trước. Do đó, không kết luận Spark LSH đã được đối chứng đầy đủ tại 6,28–16,92 triệu vector.",
    )
    add_bullet_point(
        doc,
        "Tình trạng đối chứng dữ liệu thô và dữ liệu sạch",
        "Đã có baseline K7 trên dữ liệu thô và Parquet GIGO đã được tạo. Chưa có benchmark raw/clean cùng điều kiện; số cửa sổ dữ liệu thô không được dùng thay cho số vector thực tế sau làm sạch.",
    )

    add_section_header(
        doc, "4", "Khó khăn / Thách thức và hướng xử lý tiếp theo"
    )
    add_bullet_point(
        doc,
        "Khoảng thiếu sau bước loại điểm không khôi phục được",
        "GIGO loại 551.048 hàng METR-LA và 521 hàng PEMS-BAY không khôi phục được. Việc đầu ra không còn giá trị speed sai không chứng minh lưới 5 phút vẫn liên tục; nếu cửa sổ trượt băng qua khoảng thiếu thì kết quả benchmark có thể không hợp lệ.",
    )
    add_bullet_point(
        doc,
        "Chưa có đối chứng K7 trên dữ liệu sạch",
        "Cần thống kê khoảng thiếu theo cảm biến và kiểm tra điều kiện timestamp trước khi tạo vector. Chỉ sau khi xác nhận quy tắc cửa sổ mới chạy đối chứng với cùng cấu hình, tập truy vấn và cách tính Recall@10; nếu không đủ điều kiện hoặc tài nguyên, phải ghi rõ trạng thái và giới hạn.",
    )
    add_bullet_point(
        doc,
        "Chưa nghiệm thu Dashboard và hồ sơ cuối tuần",
        "Dashboard 4 trang đã merge nhưng chưa có checklist xác nhận số liệu, bộ lọc, nhãn nguồn và run_id khớp với kết quả K7 mới nhất. Báo cáo Tuần 7 cần cập nhật sau buổi sync và sau khi tuần kết thúc.",
    )

    add_section_header(
        doc,
        "5",
        "Dự kiến công việc tuần tiếp theo (Tuần 8: 09/12 – 15/12/2026)",
    )
    add_bullet_point(
        doc,
        "Kiểm tra dữ liệu GIGO và lưới thời gian",
        "Thống kê khoảng thiếu theo cảm biến, đối chiếu số hàng và timestamp; xác định rõ cách loại khoảng không liên tục trước khi sinh cửa sổ. Phụ trách đề xuất: Phạm Thành Trung; nhóm cần xác nhận.",
    )
    add_bullet_point(
        doc,
        "Chạy đối chứng K7 raw/clean có kiểm soát",
        "Sau khi dữ liệu vượt qua kiểm tra lưới thời gian, chạy Exact/FAISS HNSW trên các mốc phù hợp với cùng quy tắc cửa sổ, cấu hình, cách lấy truy vấn và phần cứng; ghi run_id, số vector và trạng thái. Phụ trách đề xuất: Nguyễn Duy Khang; không mặc định đã được phân công.",
    )
    add_bullet_point(
        doc,
        "Nghiệm thu Dashboard và tích hợp Chương 3",
        "Kiểm thử 4 trang với CSV kết quả, xác nhận nhãn raw/clean, đơn vị và bộ lọc; cập nhật Chương 3 bằng số liệu đã xác minh và ghi rõ giới hạn LSH. Phụ trách đề xuất: Vũ Văn Duy (Dashboard), Trần Hoàng Hôn (tích hợp báo cáo); chờ nhóm thống nhất.",
    )
    add_bullet_point(
        doc,
        "Chuẩn bị sản phẩm cuối kỳ cho Tuần 9",
        "Chốt phạm vi báo cáo Word/PDF trên 40 trang, slide 25–30 trang, video demo 10–15 phút và video thuyết trình 20–30 phút đủ 4 thành viên; review rubric và hạn nộp 20/12/2026. Đây là mục tiêu chuyển tiếp, chưa được xem là đã hoàn thành.",
    )

    doc.save(str(OUT_PATH))
    print(f"SUCCESS: Generated Week 7 Report at: {OUT_PATH}")


if __name__ == "__main__":
    main()
