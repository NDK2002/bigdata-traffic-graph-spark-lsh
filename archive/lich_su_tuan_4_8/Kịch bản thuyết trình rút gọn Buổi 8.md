# Kịch bản thuyết trình rút gọn — Buổi 8

**Nhóm 11 — Phân tích Dữ liệu lớn**  
**Thời lượng dự kiến:** 3–4 phút

## Slide 1 — Mở đầu

“Kính chào thầy và các bạn. Nhóm 11 xin báo cáo tiến độ đồ án xử lý dữ liệu giao thông bằng Apache Spark và thử nghiệm tìm kiếm dữ liệu tương tự.”

## Slide 2 — Dữ liệu

“Nhóm sử dụng hai bộ dữ liệu tốc độ giao thông METR-LA và PEMS-BAY để xử lý và thực nghiệm. Ngoài ra, nhóm xây dựng đồ thị Hàng Xanh từ OpenStreetMap và thu thập dữ liệu thời tiết để minh họa trên Dashboard.

Dữ liệu giao thông ở Mỹ và thời tiết ở TP.HCM được sử dụng riêng, không ghép để kết luận về quan hệ mưa và ùn tắc.”

## Slide 3 — Quy trình xử lý

“Dữ liệu đầu vào được chuẩn hóa và lưu dưới dạng Parquet. Sau đó, nhóm dùng PySpark kiểm tra và làm sạch các giá trị thiếu hoặc không hợp lệ.

Để tìm kiếm tương tự, nhóm gom 12 mốc tốc độ liên tiếp của một cảm biến thành một vector, tương ứng khoảng một giờ giao thông.”

## Slide 4 — Chất lượng dữ liệu và tối ưu

“Khi kiểm toán, nhóm ghi nhận khoảng 8,11% giá trị trong METR-LA bằng 0, có thể liên quan đến mất tín hiệu. Nhóm chỉ nội suy các khoảng thiếu ngắn khi đủ điều kiện; những điểm không khôi phục được sẽ được ghi nhận và loại khỏi bộ sạch.

Nhóm cũng thử điều chỉnh cấu hình Spark và dùng Parquet trung gian để giảm áp lực bộ nhớ khi xuất vector.”

## Slide 5 — Benchmark Pandas và Spark

“Ở mốc một triệu dòng, Pandas nhanh hơn trong các tác vụ được thử. Khi dữ liệu tăng, Spark có lợi thế ở một số tác vụ lớn.

Vì vậy, nhóm không kết luận Spark luôn tốt hơn; việc lựa chọn phụ thuộc vào quy mô dữ liệu, tác vụ và phần cứng.”

## Slide 6 — Tìm kiếm tương tự

“Nhóm so sánh ba phương pháp: Exact KNN làm mốc đối chứng, Spark LSH và FAISS HNSW là hai hướng tìm kiếm gần đúng.

Trong một lượt đo sơ bộ trên PEMS-BAY với khoảng 1,41 triệu vector, HNSW đạt Recall@10 khoảng 0,981 và độ trễ trung bình khoảng 0,148 mili giây. Kết quả này chỉ phản ánh cấu hình và môi trường đã thử.”

## Slide 7 — Hàng Xanh và Dashboard

“Phần Hàng Xanh hiện có đồ thị gồm 20 nút và 37 cung có hướng. Dashboard gồm bốn trang: tổng quan, GIS và thời tiết, benchmark, và tìm kiếm tương tự.

Nhóm dùng dữ liệu thời tiết làm bối cảnh trực quan, chưa dùng để kết luận tác động của mưa lên giao thông.”

## Slide 8 — Tiến độ và xin góp ý

“Nhóm đã có pipeline, kết quả kiểm toán, các benchmark và Dashboard. Công việc tiếp theo là kiểm tra tính liên tục của dữ liệu sau làm sạch, đối chứng kết quả raw và clean, rồi hoàn thiện báo cáo.

Nhóm mong thầy góp ý về cách trình bày case study Hàng Xanh và thiết kế thực nghiệm tìm kiếm tương tự. Nhóm xin cảm ơn thầy và các bạn.”

> **Lưu ý trước khi thuyết trình:** Đối chiếu lại slide 6 và slide 8 với kết quả mới nhất. Đã có một số mẻ Exact KNN/FAISS quy mô lớn trên dữ liệu thô, nhưng chưa nên trình bày là đã hoàn thành đối chứng raw/clean hoặc Spark LSH ở quy mô đầy đủ.
