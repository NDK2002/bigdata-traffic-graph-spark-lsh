# Kịch bản thuyết trình báo cáo tiến độ Buổi 8

**Nhóm 11 — Phân tích Dữ liệu lớn**<br>
**Thời lượng dự kiến:** 7–9 phút

> Kịch bản cập nhật ngày 07/12 theo các kết quả đã merge: GIGO sạch (PR #12) và mẻ đo [K7] chính thức (PR #11). Phần còn đang làm là đối chứng dữ liệu thô / sạch.

## Slide 1 — Mở đầu

“Kính chào thầy Tân và các bạn. Nhóm 11 xin báo cáo tiến độ đồ án với đề tài xây dựng pipeline xử lý dữ liệu lớn giao thông bằng Apache Spark, đồng thời thử nghiệm các phương pháp tìm kiếm dữ liệu tương tự như LSH và ANN.

Bên cạnh hai bộ dữ liệu giao thông METR-LA và PEMS-BAY của Mỹ, nhóm có một phần minh họa địa phương tại khu vực Hàng Xanh, TP.HCM. Trong phần trình bày hôm nay, nhóm sẽ báo cáo dữ liệu, pipeline, các kết quả thử nghiệm hiện có và những nội dung nhóm mong được thầy góp ý.”

**Chuyển ý:** “Trước tiên, nhóm xin làm rõ các nguồn dữ liệu và vai trò của từng nguồn.”

## Slide 2 — Đề tài và bốn nguồn dữ liệu

“Đồ án có bốn nguồn dữ liệu độc lập. METR-LA và PEMS-BAY là dữ liệu tốc độ giao thông của Mỹ, lần lượt có khoảng 7,1 triệu và 16,9 triệu giá trị cảm biến. Đây là phần dữ liệu chính để kiểm tra chất lượng, benchmark xử lý và thử nghiệm tìm kiếm tương tự.

Phần Hàng Xanh được xây dựng từ OpenStreetMap thông qua OSMnx, gồm 20 nút và 37 cung có hướng. Ngoài ra, nhóm lấy dữ liệu thời tiết lịch sử cho khu vực Hàng Xanh trong 90 ngày để trình bày bối cảnh trên Dashboard.

Nhóm muốn nhấn mạnh rằng dữ liệu tốc độ giao thông là ở California, còn thời tiết là ở TP.HCM. Do chưa có chuỗi tốc độ Hàng Xanh cùng thời kỳ, nhóm không ghép hai nguồn này để chạy hồi quy OLS hay kết luận thời tiết gây ra ùn tắc.”

**Chuyển ý:** “Từ các nguồn đó, nhóm tổ chức hệ thống thành ba tầng chính.”

## Slide 3 — Kiến trúc pipeline ba tầng

“Tầng thứ nhất là Data Contract và Parquet. Nhóm chuẩn hóa dữ liệu theo dạng dài, thống nhất các trường và phân vùng theo tháng để các bước sau đọc dữ liệu nhất quán.

Tầng thứ hai là xử lý GIGO bằng PySpark. Với các giá trị 0 có thể biểu thị mất tín hiệu, nhóm không xóa dòng vì việc đó có thể làm đứt lưới thời gian 5 phút. Hướng xử lý là giữ cấu trúc thời gian, nội suy có giới hạn cho khoảng mất ngắn và theo dõi các điểm ngoại lai bằng cờ riêng.

Tầng thứ ba gồm benchmark, tìm kiếm tương tự và phần minh họa GIS. Nhóm so sánh Pandas với PySpark, sau đó đối chiếu Exact KNN, Spark LSH và FAISS HNSW. Phần Hàng Xanh và Dashboard giúp trình bày kết quả trực quan hơn.”

**Chuyển ý:** “Tiếp theo là một số kết quả kiểm toán dữ liệu và tối ưu hạ tầng.”

## Slide 4 — GIGO và Spark tuning

“Ở dữ liệu thô, METR-LA có 575.302 giá trị 0, khoảng 8,11%. Đây là dấu hiệu mất tín hiệu nên nhóm không coi là kẹt xe và cũng không xóa dòng một cách máy móc.

Pipeline làm sạch GIGO bằng PySpark đã xong. Với METR-LA, nhóm nội suy được 24.254 điểm ở các khoảng mất ngắn, còn 551.048 dòng không khôi phục được thì loại, còn lại khoảng 6,54 triệu dòng. PEMS-BAY gần như sạch: nội suy 868 điểm và loại 521 dòng.

Vì có dòng bị loại nên nhóm chưa khẳng định lưới 5 phút vẫn liên tục. Tuần 8 nhóm sẽ kiểm tra theo từng cảm biến trước khi tạo cửa sổ.

Về Spark, nhóm thay `toPandas()` bằng Parquet trung gian để xuất vector. Với PEMS-BAY 16,92 triệu vector, bước này chạy khoảng 51 giây, dùng khoảng 3,9 GB. Cấu hình 48 partitions, AQE và Kryo trên máy 16 GB giúp giảm thời gian và RAM ở các tác vụ lớn, trong môi trường thử nghiệm của nhóm.”

**Chuyển ý:** “Tiếp theo là benchmark trực tiếp giữa Pandas và Spark.”

## Slide 5 — Benchmark Pandas và PySpark

“Nhóm đo 3 tác vụ là đọc + quét, GroupBy theo cảm biến và giờ, và trung bình trượt 60 phút, ở 4 mốc từ 1 triệu đến gần 17 triệu dòng. Mỗi tác vụ chạy 5 lần, lấy trung vị, và giới hạn RAM ở 3,2 GB.

Ở 1 triệu dòng, Pandas nhanh hơn khoảng 1,8 đến 8,5 lần. Lý do là Spark tốn chi phí cố định cho JVM và lập kế hoạch truy vấn, riêng tiến trình Java đã chiếm khoảng 500 MB.

Ở 10 triệu dòng, PySpark nhanh hơn ở GroupBy, khoảng 1,4 lần, còn trung bình trượt thì hai bên gần ngang nhau. Ở gần 17 triệu dòng, Pandas không chạy xong trung bình trượt vì vượt giới hạn RAM, còn PySpark chạy xong trong khoảng 4,18 giây với khoảng 2,2 GB.

Kết luận của nhóm không phải là ‘Spark luôn tốt hơn’. Trên một máy, Spark chỉ nhanh hơn 1,3 đến 1,7 lần. Lợi thế chính là chạy được khi dữ liệu vượt quá RAM mà Pandas cần.”

**Chuyển ý:** “Phần thứ hai là so sánh các phương pháp tìm cửa sổ giao thông giống nhau.”

## Slide 6 — Exact KNN, Spark LSH và FAISS HNSW

“Đây là kết quả chính thức của mẻ đo Tuần 7. Mỗi cảm biến sinh một cửa sổ 60 phút ở mọi mốc 5 phút, nên METR-LA có 6,28 triệu vector và PEMS-BAY có 16,92 triệu vector. Mỗi cấu hình lặp 3 lần và lấy trung vị.

Với FAISS HNSW cấu hình M bằng 32, độ trễ ở METR-LA khoảng 0,2 mili giây, Recall@10 khoảng 0,997, nhanh hơn Exact KNN khoảng 113 lần. Ở PEMS-BAY 16,92 triệu vector, độ trễ khoảng 0,5 mili giây, Recall@10 là 0,974, nhanh hơn Exact KNN khoảng 158 lần. Nếu tăng efSearch lên 128 thì recall lên 0,992.

Với Spark LSH, nhóm đã thử thêm nhiều giá trị bucketLength và số bảng băm. Kết quả là không có cấu hình nào vừa lọc bớt hơn một nửa dữ liệu vừa giữ Recall@10 từ 0,9 trở lên. Cấu hình tốt nhất cho recall khoảng 0,97 nhưng mất khoảng 770 mili giây mỗi truy vấn, chậm hơn HNSW hàng nghìn lần. Join theo lô thì tràn bộ nhớ ở 1,41 triệu vector. Vì vậy LSH chỉ được đo ở quy mô nhỏ hơn, và nhóm ghi rõ đây là giới hạn.

Về bộ nhớ, chỉ mục HNSW tốn đúng 320 byte mỗi vector, khoảng 5 GB ở 16,92 triệu vector, vừa với máy ảo 15 GB.”

**Chuyển ý:** “Song song với benchmark, nhóm có phần minh họa bản đồ và Dashboard cho khu vực Hàng Xanh.”

## Slide 7 — Case study Hàng Xanh và Dashboard

“Đồ thị Hàng Xanh có 20 nút và 37 cạnh có hướng, trong đó 9 cạnh một chiều. Bộ kiểm tra GIS không có lỗi nghiêm trọng. Có một cảnh báo ở nút biên HX_20 nằm hơi ngoài bán kính 1 km. Nhóm giữ nút này để không làm đứt trục đường.

Dữ liệu Open-Meteo gồm 90 ngày, 898 giờ có mưa. Trên Dashboard, thời tiết chỉ là bối cảnh cho bản đồ, nhóm không dùng nó để kết luận mưa làm chậm giao thông.

Dashboard có 4 trang: Tổng quan, GIS và thời tiết, Benchmark và LSH/ANN. Trang LSH/ANN đã cập nhật để lấy trung vị các lần lặp của mẻ đo Tuần 7 và ghi rõ đang xem dữ liệu thô hay sạch. Nhóm có thể mở ứng dụng để minh họa nếu thầy yêu cầu.”

**Chuyển ý:** “Cuối cùng, nhóm xin tổng hợp tiến độ và nêu hai nội dung muốn xin ý kiến.”

## Slide 8 — Tiến độ, kế hoạch và xin góp ý

“Về tiến độ, phần dữ liệu, làm sạch GIGO, benchmark Pandas – Spark, mẻ đo KNN / LSH / HNSW quy mô lớn, bản đồ GIS và Dashboard đã có kết quả. Chương 3 của báo cáo đã cập nhật các số liệu này.

Tuần 8, nhóm kiểm tra lưới thời gian sau làm sạch, chạy đối chứng trên dữ liệu thô và sạch nếu đủ điều kiện, kiểm thử Dashboard và chốt Chương 3. Tuần 9 là xuất báo cáo Word / PDF, làm slide và quay hai video, nộp trước 20/12.

Nhóm xin thầy góp ý hai câu hỏi. Thứ nhất, với việc chưa có dữ liệu tốc độ Hàng Xanh cùng kỳ, cách trình bày đồ thị và thời tiết như bối cảnh GIS, không ghép chéo để chạy OLS, đã phù hợp chưa ạ?

Thứ hai, sau khi làm sạch vẫn còn khoảng thiếu trên lưới 5 phút. Nhóm dự kiến bỏ các cửa sổ đi qua khoảng thiếu và chỉ so thô / sạch trên các mốc chung với cùng tập truy vấn. Cách thiết kế này đã hợp lý chưa ạ?

Nhóm xin cảm ơn thầy và các bạn đã lắng nghe.”

## Gợi ý phân chia người trình bày

Nếu cả bốn thành viên cùng nói, có thể chia như sau:

- **Trần Hoàng Hôn:** Mở đầu, slide 2 và kết luận ở slide 8.
- **Nguyễn Duy Khang:** Slide 3–4 và slide 6.
- **Vũ Văn Duy:** Slide 5 và slide 7.
- **Phạm Thành Trung:** Bổ sung ngắn ở slide 2 hoặc slide 4 về dữ liệu và GIGO.

Chia sẻ thời lượng đều và chuyển người nói tại các câu “Chuyển ý” để bài trình bày liền mạch.

Nếu chỉ một người trình bày, giữ khoảng 1 phút mỗi slide. Slide 5 và 6 có nhiều số nhất, chỉ cần đọc các số trong thẻ bên phải, không cần đọc hết trục biểu đồ.
