# PHÂN CÔNG — PHẠM THÀNH TRUNG (`26410141`)

## Vai trò
- Kỹ sư dữ liệu, phụ trách GIGO, kiểm chứng lưới thời gian và tính hợp lệ cửa sổ.

## Công việc đã hoàn thành

- [DONE] Hoàn thành Cổng A (PR #16): kiểm chứng độc lập trên `24,03M` hàng / `532` cảm biến, lưu bằng chứng `evidence_gate_a/`.
- [DONE] Xác nhận điều kiện cửa sổ `55 phút` và không nối qua gap/DST theo quy tắc đã thống nhất.
- [DONE] Bàn giao số liệu phục vụ đối chứng raw/clean cho benchmark.

## Công việc cần hoàn thành trong Tuần 9

1. [DONE — 16/12] Rà mô tả GIGO trong Word/slide; sửa Chương 2 trong Word, Markdown và nguồn sinh báo cáo cho đúng code.
2. [DONE — 16/12] Chốt input/output/imputed/unresolved; kiểm tra SHA-256, tổng theo 532 cảm biến và Data Contract. [Bằng chứng](03_Trung_doi_chieu_Tuan_9.json).
3. [DONE — chuẩn bị 16/12] Chốt lời trình bày slide 9–11 và 15–17 và câu trả lời về gap/DST; [xác nhận cuối và hỏi đáp](03_Trung_Xac_nhan_cuoi_Tuan_9.md).
4. [DONE — 16/12] Đối chiếu bằng chứng Cổng A với Chương 3, Word và slide hiện có.
5. [TODO — khi nhóm có lịch/bản dựng] Tham gia tập dượt/quay; duyệt lời nói và số liệu trong video thực tế.

- [DONE — 20/12] Đồng bộ mô tả GIGO cho PEMS-BAY và môi trường đo. Chạy lại Gate A từ gói nộp trên 532 cảm biến, và chạy demo GIGO/Exact KNN trên mẫu METR-LA.
- [DONE — 20/12] Ghi số dòng trước và sau GIGO trên slide 17. Bổ sung đường dẫn từ báo cáo và README gói nộp đến bằng chứng Gate A.
- [DONE — 20/12] Đối chiếu IQR với hai JSON GIGO, tách số PySpark khỏi kiểm toán dữ liệu thô. Đồng bộ báo cáo, slide 9 và bộ data + code trong gói nộp.

## Đầu ra bắt buộc

- Xác nhận cuối cho phần GIGO + Data Contract trong báo cáo.
- Danh sách số liệu cốt lõi đã đối chiếu xong để nhóm dùng thống nhất khi quay video.

## Phụ thuộc

- Đã rà bản hiện có sau khi pull `origin/main` tại `2baefb1`; xem [xác nhận cuối](03_Trung_Xac_nhan_cuoi_Tuan_9.md).
- Chờ Hôn nghiệm thu thay đổi, khóa Word/PDF; xác nhận lại nếu phần dữ liệu thay đổi sau lượt rà. Video thực tế vẫn chờ quay và duyệt bản dựng.
