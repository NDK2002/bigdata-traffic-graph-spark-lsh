# Trung — Xác nhận GIGO, Data Contract và số liệu Tuần 9

Ngày rà: **16/12/2026**. Bản nền: `origin/main` tại `2baefb1`. Phạm vi là phần dữ liệu/GIGO của Trung trong hồ sơ hiện có; nghiệm thu bản PDF, bố cục và video cuối thực hiện cùng nhóm sau khi khóa nội dung.

## Kết quả rà và chỉnh sửa

- Đã đọc phần GIGO trong Word, nguồn sinh Word, bản thảo Chương 2–3, Data Contract và slide chính **5–7, 10** của deck 15 slide. Số liệu làm sạch và cửa sổ trong Chương 3/slide khớp bằng chứng Cổng A.
- Đã sửa Chương 2 trong Markdown, `populate_report_docx.py` và **file Word thực tế**: bỏ mô tả điền tiến/lùi, trung vị và giữ đủ mọi hàng; mô tả đúng nội suy hai mốc neo, tối đa ba điểm thiếu, loại hàng chưa khôi phục được. Bản sạch có gap.
- Đã phân biệt IQR gộp trong audit `[T3]` với IQR riêng từng cảm biến trong GIGO; mặc định giữ ứng viên IQR và giữ đơn vị mph. Min-Max/Z-score là kiến thức cho hướng mở rộng, chưa áp dụng vào Parquet sạch K7.
- Đã làm rõ cửa sổ 12 mốc cách nhau 5 phút có **span 55 phút**; điều kiện hai đầu chỉ được dùng sau kiểm tra khóa duy nhất và lưới thời gian. Khoảng neo nội suy tối đa 20 phút là khoảng giữa hai mốc hợp lệ, khác với 15 phút của ba điểm thiếu.
- Đã kiểm tra SHA-256 toàn bộ tệp nguồn/sạch/JSON được liệt kê trong Cổng A, cộng bảng của **532 cảm biến**, đối chiếu hai JSON GIGO và kiểm tra Data Contract hai bản sạch. Tất cả khớp; không cần chạy lại GIGO/K7 khi dữ liệu không đổi.
- Đã tính lại các thống kê Hàng Xanh/Open-Meteo dùng trong phần KB4 và bản nháp kết luận mưa: khớp dữ liệu CSV. Chưa có chuỗi tốc độ Hàng Xanh cùng kỳ nên chưa thể kết luận định lượng mưa làm giảm tốc độ.

## Bảng số liệu chốt để dùng thống nhất

| Chỉ tiêu | METR-LA | PEMS-BAY |
|---|---:|---:|
| Hàng đầu vào | 7.094.304 | 16.937.700 |
| Hàng đầu ra sạch | 6.543.256 | 16.937.179 |
| Nội suy | 24.254 | 868 = 521 số 0 + 347 điểm >80 mph |
| Chưa khôi phục, bị loại | 551.048 số 0 | 521 điểm >80 mph |
| Cảm biến | 207 | 325 |
| Khoảng hở trong chuỗi sạch | 11.016 | 393 |
| Mốc thiếu nội bộ | 549.235 | 4.421 = 3.900 DST + 521 loại |
| Hàng bị loại ngoài biên chuỗi sạch | 1.813 | 0 |
| Ứng viên IQR theo cảm biến, giữ mặc định | 595.110 | 1.632.911 |
| Cửa sổ raw → sạch, stride=1 | 6.275.355 → 6.426.241 | 16.924.298 → 16.929.304 |
| Tăng cửa sổ hợp lệ | +150.886 | +5.006 = +6.252 − 1.246 |

Đầu vào − số hàng loại = đầu ra. Số điểm nội suy đã nằm trong đầu vào, **không cộng thêm lần nữa vào đầu ra**. METR-LA: `549.235 + 1.813 = 551.048` hàng loại. Với PEMS-BAY, 3.900 mốc DST đã thiếu ở nguồn, không tính vào 521 hàng GIGO loại.

Data Contract bản sạch: `timestamp`, `sensor_id`, `speed`, `hour`, `day_of_week`, `year_month`; timestamp microsecond không gắn múi giờ (`TIMESTAMP_NTZ`), tốc độ mph, thứ ISO 1–7, Snappy, phân vùng tháng. Bản K2 có thể cho phép null; bản sạch bàn giao không còn null/NaN hoặc tốc độ ngoài `(0, 80] mph`.

KB4: Hàng Xanh **20 nút, 37 cung, 9 cung không có cung ngược trong bộ dữ liệu**; Open-Meteo **90 ngày, 2.160 giờ, 898 giờ mưa, 88 ngày mưa, tổng 696,5 mm, nhiệt độ trung bình 27,81°C**. Có 111 giờ mưa ≥2 mm/h, trong đó 57 giờ rơi vào 13:00–17:59. Đây là thống kê thời tiết, chưa chứng minh quan hệ mưa–tốc độ; không ghép với tốc độ ở Mỹ.

## Bằng chứng và lệnh tái lập phần rà

[Kết quả đối chiếu JSON](03_Trung_doi_chieu_Tuan_9.json) có tổng số và mã SHA-256 của Word/slide/nguồn sinh báo cáo đã rà. [Script kiểm tra](verify_trung_week9.py) dùng pandas, PyArrow, python-docx và các nguồn `[T1]` đang có trên máy:

```powershell
python 06_phan_cong_thanh_vien/verify_trung_week9.py
```

Chạy từ gốc repo, không dùng `-O`. Lượt này kiểm tra bằng chứng đã có và nội dung tài liệu, không đo lại latency/recall hoặc chạy lại phép ghép cặp 10K cục bộ ngày 06/12.

## Lời nói và câu trả lời để quay video

Lời trình bày chính đã chỉnh tại [kịch bản 10 phút](../05_report_slides/Kich_Ban_Thuyet_Trinh_10_Phut.md): **slide 5–7 lúc 03:00–04:50**, **slide 10 lúc 06:50–07:30**, tổng khoảng **2 phút 30 giây**. Tập dượt theo đồng hồ cùng nhóm trước khi quay.

| Thầy hỏi | Câu trả lời ngắn |
|---|---|
| Em phụ trách gì? | Em thu thập, chuẩn hóa và làm sạch dữ liệu bằng PySpark; kiểm chứng GIGO, Data Contract và cửa sổ thời gian đầu vào. |
| Đầu vào/đầu ra phần em? | Đầu vào là tốc độ theo thời gian và cảm biến của METR-LA/PEMS-BAY; đầu ra là hai bộ Parquet sạch cùng báo cáo kiểm chứng. |
| Có train model không? | Thực nghiệm hiện tại dựng chỉ mục và tìm mẫu tương tự bằng KNN/LSH/HNSW; chưa huấn luyện mô hình dự báo giao thông. |
| Sao nội suy tối đa ba điểm? | Đây là giới hạn thiết kế để chỉ khôi phục đoạn ngắn có hai mốc neo, tránh suy diễn qua mất tín hiệu dài. Nhóm chưa đánh giá độ nhạy để khẳng định đây là ngưỡng tối ưu. |
| Xóa hàng thì cửa sổ có sai không? | Bản sạch có gap. Nhóm kiểm tra timestamp duy nhất, đúng lưới; chỉ lấy 12 mốc có hai đầu cách nhau 55 phút. |
| DST được xử lý thế nào? | Giữ nhãn thời gian nguồn. PEMS-BAY thiếu giờ 02:00–02:55 ngày 12/03/2017; không nội suy hoặc tạo cửa sổ đi qua bước nhảy đó. |
| Sao không xóa mọi ngoại lai IQR? | Tốc độ thấp có thể là ùn tắc thật nên IQR chỉ đánh dấu nghi vấn; mặc định vẫn giữ. |
| Mưa làm giảm tốc độ bao nhiêu? | Nhóm chưa định lượng vì thiếu tốc độ Hàng Xanh cùng kỳ; hiện chỉ trình bày thời tiết và GIS. |

## Việc còn phụ thuộc sản phẩm cuối

- Hôn review và tích hợp PR, cập nhật field/TOC trong Word rồi xuất và nghiệm thu PDF. Lượt này đã kiểm tra nội dung Word, chưa xác nhận bố cục hoặc số trang của PDF cuối.
- Trung tham gia tập dượt/quay theo lịch nhóm, kiểm tra phần lời nói và hình trong bản dựng. Chưa có bản dựng để đánh dấu việc này hoàn thành.
- Nếu nội dung GIGO/số liệu thay đổi sau lượt rà, đối chiếu lại đúng phiên bản cuối trước khi nộp; không coi xác nhận này là nghiệm thu mọi thay đổi về sau.
