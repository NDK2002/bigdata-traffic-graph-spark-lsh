# KỊCH BẢN THUYẾT TRÌNH ĐỒ ÁN — 10 PHÚT

> **Nhóm 11 | Môn Phân tích dữ liệu lớn | Cập nhật 13/12/2026**
> **Deck đi kèm:** [Khung Slide Báo cáo Phân tích dữ liệu lớn.pptx](../Khung%20Slide%20Báo%20cáo%20Phân%20tích%20dữ%20liệu%20lớn.pptx) — 15 slide.
> Luyện ở tốc độ khoảng 110–120 từ/phút; giữ đúng mốc chuyển người nói và không đọc hết chữ trên slide. Các số liệu benchmark luôn kèm dataset, kích thước, stride và trạng thái thô/sạch.

## Phân bổ thời gian

| Thời gian | Slide | Người nói | Nội dung |
|---|---:|---|---|
| 00:00–01:45 | 1–3 | Trần Hoàng Hôn | Mở đầu, bài toán, mục tiêu và khoảng trống |
| 01:45–03:00 | 4 | Nguyễn Duy Khang | Kiến trúc Spark và Parquet |
| 03:00–04:50 | 5–7 | Phạm Thành Trung | GIGO, dữ liệu, kết quả kiểm toán |
| 04:50–05:35 | 8 | Vũ Văn Duy | Benchmark Pandas và PySpark |
| 05:35–06:50 | 9 | Nguyễn Duy Khang | KNN, LSH và FAISS HNSW |
| 06:50–07:30 | 10 | Phạm Thành Trung | Case study Hàng Xanh |
| 07:30–08:45 | 11–12 | Vũ Văn Duy | Dashboard và kết luận |
| 08:45–09:35 | 13–14 | Trần Hoàng Hôn | Hạn chế và tài liệu tham khảo |
| 09:35–10:00 | 15 | Vũ Văn Duy | Cảm ơn và hỏi đáp |

## Lời trình bày theo slide

### Slide 1 — Bìa | 00:00–00:15 | Trần Hoàng Hôn

Kính chào thầy Hà Minh Tân. Chúng em là Nhóm 11; hôm nay trình bày pipeline xử lý dữ liệu giao thông lớn bằng Spark và tìm kiếm láng giềng gần đúng.

### Slide 2 — Bối cảnh và động lực | 00:15–01:00 | Trần Hoàng Hôn

Đầu vào là tốc độ xe METR-LA và PEMS-BAY, ghi nhận mỗi 5 phút với quy mô lần lượt khoảng 7,09 và 16,94 triệu dòng. Nhóm tạo cửa sổ thời gian để tìm các mẫu tương đồng. Đầu ra là dữ liệu đã kiểm tra, chỉ số hiệu năng và các láng giềng gần nhất. Đây không phải mô hình dự báo: nhóm so sánh Exact KNN, Spark BRP-LSH và FAISS HNSW. Hàng Xanh cùng thời tiết TP.HCM là case study GIS riêng, không ghép với dữ liệu Mỹ.

### Slide 3 — Khoảng trống và hướng giải quyết | 01:00–01:45 | Trần Hoàng Hôn

Ba thách thức là giá trị 0 biểu thị mất tín hiệu, Pandas chạm giới hạn bộ nhớ, và Exact KNN tăng chi phí theo quy mô. Nhóm xây dựng pipeline Parquet, kiểm toán GIGO và benchmark tìm kiếm gần đúng trên dữ liệu công khai; đồ thị Hàng Xanh minh họa riêng cho GIS Việt Nam. Sau đây, bạn Khang trình bày tầng xử lý.

### Slide 4 — Spark và Parquet | 01:45–03:00 | Nguyễn Duy Khang

Nhóm lưu dữ liệu theo định dạng cột Parquet, nén Snappy và phân vùng theo tháng để giảm dung lượng và đọc đúng phần dữ liệu cần dùng. Data Contract quy định rõ kiểu thời gian, mã cảm biến, tốc độ và các trường thời gian dẫn xuất. PySpark chia phép tính thành các tác vụ trên Spark DAG; Catalyst tối ưu kế hoạch, còn AQE điều chỉnh thực thi theo dữ liệu thực tế. Với cấu hình tuning đã đo, 48 partitions, AQE và Kryo giúp tác vụ export cửa sổ trên tập kiểm thử giảm 25 phần trăm thời gian và 34 phần trăm RAM. Các mức cải thiện này gắn với cấu hình và phép đo đã ghi, không đại diện cho mọi cụm Spark. Mời bạn Trung trình bày kiểm soát chất lượng dữ liệu.

### Slide 5 — Nguyên tắc GIGO | 03:00–03:40 | Phạm Thành Trung

Trong hai bộ dữ liệu này, nhóm xem tốc độ bằng 0 là sentinel mất tín hiệu, đồng thời kiểm tra null, NaN và giá trị ngoài khoảng trên 0 đến 80 mph. Chỉ nội suy tối đa ba điểm thiếu khi có đủ hai mốc neo, cách nhau không quá 20 phút. Hàng không khôi phục được bị loại. IQR tính riêng từng cảm biến và mặc định chỉ dùng để rà soát vì tốc độ thấp có thể là ùn tắc thật.

### Slide 6 — Nguồn dữ liệu | 03:40–04:05 | Phạm Thành Trung

METR-LA có 207 cảm biến, PEMS-BAY có 325. Đồ thị Hàng Xanh gồm 20 nút, 37 cung; thời tiết Open-Meteo dùng để trình diễn bản đồ. Các nguồn có vai trò riêng, không ghép hồi quy thời tiết TP.HCM với tốc độ xe ở Mỹ.

### Slide 7 — Kiểm toán và làm sạch | 04:05–04:50 | Phạm Thành Trung

METR-LA có 575.302 ô 0, tương đương 8,11 phần trăm; nội suy 24.254 điểm, loại 551.048 hàng và còn 6.543.256 hàng sạch. PEMS-BAY nội suy 868 điểm, loại 521 hàng và còn 16.937.179 hàng sạch. Kiểm chứng Cổng A đối chiếu đủ 532 cảm biến. Bản sạch vẫn có gap; sau khi xác nhận timestamp duy nhất và đúng lưới 5 phút, cửa sổ 12 mốc phải có hai đầu cách nhau 55 phút để không đi qua gap hoặc DST.

### Slide 8 — Pandas và PySpark | 04:50–05:35 | Vũ Văn Duy

Nhóm so sánh cùng tác vụ đọc, nhóm theo cảm biến và giờ, rồi tính rolling mean trên PEMS-BAY từ một triệu đến 16,94 triệu dòng. Ở quy mô lớn nhất, Pandas chạm giới hạn bộ nhớ trên 3.217 MiB và không có số đo hoàn tất; PySpark hoàn thành trong 4,179 giây với đỉnh RAM 2.185 MiB. Ở một triệu dòng, Spark còn chịu thời gian khởi động JVM. Kết quả cho thấy cần cân nhắc quy mô và overhead: không phải trường hợp nào Spark cũng nhanh hơn.

### Slide 9 — Exact KNN, LSH và HNSW | 05:35–06:50 | Nguyễn Duy Khang

Exact KNN là chuẩn đối chiếu, nhưng chi phí tăng theo số vector. Trên dữ liệu thô, cấu hình FAISS HNSW stride 1, k bằng 10 và 200 truy vấn đạt Recall@10 bằng 0,9965 với METR-LA 6,28 triệu vector, độ trễ 0,204 mili giây; trên PEMS-BAY 16,92 triệu vector, Recall@10 bằng 0,9740 và độ trễ 0,516 mili giây. So với Exact KNN, mức tăng tốc tương ứng là 113 và 158 lần. Spark BRP-LSH chỉ được đo ở stride 12; tỷ lệ ứng viên cao và giới hạn bộ nhớ khiến kết quả này không thể suy rộng thành benchmark stride 1. Trên dữ liệu sạch, HNSW vẫn giữ Recall@10 cao, nhưng phép đo thô và sạch dùng mẫu truy vấn riêng. Mời bạn Trung chuyển sang case study Việt Nam.

### Slide 10 — Hàng Xanh và thời tiết | 06:50–07:30 | Phạm Thành Trung

Đồ thị OSMnx Hàng Xanh có 20 nút và 37 cung, trong đó có 9 cung một chiều. Kiểm định GIS đạt 19 trên 20 chỉ tiêu PASS, không có FAIL và còn một cảnh báo ở nút biên. Open-Meteo cung cấp 2.160 giờ dữ liệu, với 898 giờ có mưa. Đây là lớp bối cảnh để xem trên bản đồ; nhóm chưa có chuỗi tốc độ cảm biến Hàng Xanh cùng kỳ nên chưa định lượng tác động của mưa lên tốc độ.

### Slide 11 — Dashboard | 07:30–08:00 | Vũ Văn Duy

Dashboard Streamlit có bốn trang: tổng quan, GIS, benchmark và LSH/ANN. Các biểu đồ đọc từ CSV trong repository để có thể truy vết số liệu. AppTest đã đi qua đủ bốn trang không có ngoại lệ; ngày 14/12, nhóm đã kiểm tra trực quan 24 mục và lưu tám ảnh minh chứng. Khi so sánh Exact KNN, hai ô độ trễ thô dùng số lần đo tổng hợp khác nhau giữa Dashboard và bảng đối chứng; nhóm ghi rõ phạm vi để tránh hiểu nhầm.

### Slide 12 — Kết luận | 08:00–08:45 | Vũ Văn Duy

Đồ án xây dựng pipeline từ Parquet, làm sạch GIGO, đến benchmark Spark và tìm kiếm gần đúng trên hàng triệu cửa sổ. Trong phép đo, PySpark hoàn tất tác vụ lớn trong giới hạn RAM; FAISS HNSW giảm độ trễ so với Exact KNN và vẫn giữ Recall@10 cao. Case study Hàng Xanh minh họa GIS độc lập. Mỗi kết quả cần được hiểu cùng cấu hình và giới hạn đo.

### Slide 13 — Hạn chế và hướng phát triển | 08:45–09:25 | Trần Hoàng Hôn

Spark mới chạy local, chưa đo truyền dữ liệu đa nút; BRP-LSH chưa hiệu quả ở quy mô lớn; và Hàng Xanh chưa có dữ liệu tốc độ cùng kỳ thời tiết. Hướng tiếp theo là thử cụm phân tán, cải thiện cấu hình tìm kiếm và thu thập cảm biến tại chỗ khi được cấp quyền. Đây là đề xuất, chưa phải kết quả đã triển khai.

### Slide 14 — Tài liệu tham khảo | 09:25–09:35 | Trần Hoàng Hôn

Các phương pháp được đối chiếu với tài liệu nền về DCRNN, Apache Spark, OSMnx và FAISS. Trích dẫn đầy đủ nằm trong báo cáo.

### Slide 15 — Hỏi đáp | 09:35–10:00 | Vũ Văn Duy

Trên đây là phần trình bày của Nhóm 11. Chúng em xin cảm ơn thầy đã lắng nghe và sẵn sàng trả lời câu hỏi. Nếu cần, nhóm sẽ mở bảng kết quả tương ứng để làm rõ dataset, quy mô vector, stride, trạng thái dữ liệu và cấu hình benchmark.
