# Kịch bản thuyết trình báo cáo tiến độ Buổi 8

**Nhóm 11 — Phân tích Dữ liệu lớn**<br>
**Thời lượng dự kiến:** 7–8 phút (khoảng 1 phút mỗi slide)

> Kịch bản cập nhật ngày 07/12, khớp với bộ slide sau khi merge GIGO sạch (PR #12) và mẻ đo [K7] chính thức (PR #11). Phần còn đang làm là đối chứng dữ liệu thô / sạch.
> Nếu một người trình bày cả bài thì đổi "nhóm" ở câu mở đầu thành "em xin thay mặt nhóm".

## Slide 1 — Trang bìa

“Kính chào thầy Tân và các bạn. Nhóm 11 xin báo cáo tiến độ đồ án: xây dựng pipeline xử lý dữ liệu lớn giao thông bằng Apache Spark, và thử các phương pháp tìm dữ liệu tương tự như LSH và ANN.

Dữ liệu chính là hai bộ METR-LA và PEMS-BAY của Mỹ. Ngoài ra nhóm có một phần minh họa ở khu vực Hàng Xanh, TP.HCM. Hôm nay nhóm sẽ trình bày dữ liệu, pipeline, các kết quả đã có, và hai câu hỏi mong được thầy góp ý.”

**Chuyển ý:** “Trước tiên là các nguồn dữ liệu.”

## Slide 2 — 1. Đề tài và 4 nguồn dữ liệu

“Đồ án có bốn nguồn dữ liệu. METR-LA và PEMS-BAY là tốc độ xe đo bằng cảm biến ở Mỹ, khoảng 7,1 triệu và 16,9 triệu giá trị. Đây là dữ liệu chính để kiểm tra chất lượng, chạy benchmark và thử tìm kiếm tương tự.

Phần Hàng Xanh lấy từ OpenStreetMap, gồm 20 nút và 37 cạnh có hướng. Nhóm lấy thêm thời tiết 90 ngày ở Hàng Xanh từ Open-Meteo để làm bối cảnh trên Dashboard.

Ở đây nhóm lưu ý: tốc độ xe là ở California, còn thời tiết là ở TP.HCM. Theo góp ý của thầy buổi 16/11, vì chưa có tốc độ xe ở Hàng Xanh cùng thời gian, nhóm không ghép hai nguồn này để chạy hồi quy hay kết luận mưa gây kẹt xe.”

**Chuyển ý:** “Từ các nguồn đó, nhóm tổ chức pipeline thành ba tầng.”

## Slide 3 — 2. Kiến trúc pipeline 3 tầng

“Tầng một là lưu trữ. Nhóm chuyển CSV sang Parquet theo một định dạng chung, chia thư mục theo tháng, nén Snappy, giảm dung lượng khoảng 3 đến 7 lần.

Tầng hai là làm sạch GIGO bằng PySpark. Giá trị 0 thường là cảm biến mất tín hiệu. Nhóm không xóa dòng vì sẽ làm đứt lưới 5 phút, mà nội suy các khoảng mất ngắn và đánh cờ các điểm bất thường.

Tầng ba là phần thực nghiệm và trực quan: so sánh Pandas với PySpark, so sánh Exact KNN, Spark LSH và FAISS HNSW, cùng bản đồ Hàng Xanh và Dashboard.”

**Chuyển ý:** “Tiếp theo là kết quả làm sạch dữ liệu và tinh chỉnh Spark.”

## Slide 4 — 3. Làm sạch GIGO và tinh chỉnh Spark

“Ở dữ liệu thô, METR-LA có khoảng 8,11% giá trị 0. Sau khi làm sạch, nhóm nội suy được hơn 24 nghìn điểm, còn khoảng 551 nghìn dòng không khôi phục được thì loại, còn lại 6,54 triệu dòng. PEMS-BAY gần như sạch, chỉ nội suy 868 điểm và loại 521 dòng.

Vì có dòng bị loại nên nhóm chưa dám khẳng định lưới 5 phút vẫn liên tục. Tuần 8 nhóm sẽ kiểm tra lại theo từng cảm biến.

Về Spark, nhóm thay `toPandas()` bằng Parquet trung gian khi xuất vector. Nhờ vậy PEMS-BAY 16,92 triệu vector xuất xong trong khoảng 51 giây, dùng khoảng 3,9 GB. Cấu hình tinh chỉnh cũng nhanh hơn cấu hình gốc khoảng 1,2 đến 1,3 lần và dùng ít RAM hơn.”

**Chuyển ý:** “Tiếp theo là benchmark giữa Pandas và PySpark.”

## Slide 5 — 4. Benchmark Pandas vs. PySpark

“Nhóm đo ba tác vụ: đọc dữ liệu, GroupBy theo cảm biến và giờ, và trung bình trượt 60 phút, ở bốn mốc từ 1 triệu đến gần 17 triệu dòng. Mỗi tác vụ chạy 5 lần lấy trung vị, RAM giới hạn ở 3,2 GB.

Ở 1 triệu dòng, Pandas nhanh hơn 1,8 đến 8,5 lần, vì Spark tốn thời gian khởi động JVM và lập kế hoạch truy vấn.

Ở 10 triệu dòng, PySpark nhanh hơn ở GroupBy khoảng 1,4 lần, còn trung bình trượt thì gần ngang nhau. Ở gần 17 triệu dòng, Pandas không chạy xong trung bình trượt vì vượt giới hạn RAM, còn PySpark chạy xong trong khoảng 4,2 giây.

Vậy kết luận không phải là Spark luôn nhanh hơn. Trên một máy, Spark chỉ nhanh hơn khoảng 1,3 đến 1,7 lần. Lợi thế chính là vẫn chạy được khi dữ liệu lớn hơn RAM mà Pandas cần.”

**Chuyển ý:** “Phần thứ hai là tìm các cửa sổ giao thông giống nhau.”

## Slide 6 — 5. So sánh Exact KNN, Spark LSH và FAISS HNSW

“Đây là kết quả chính thức Tuần 7. Mỗi vector là một cửa sổ 60 phút của một cảm biến, nên METR-LA có 6,28 triệu vector và PEMS-BAY có 16,92 triệu vector. Mỗi cấu hình chạy 3 lần lấy trung vị.

FAISS HNSW nhanh hơn Exact KNN rất nhiều. Ở METR-LA, mỗi truy vấn mất khoảng 0,2 mili giây, nhanh hơn 113 lần, Recall@10 gần 0,997. Ở PEMS-BAY 16,92 triệu vector, mất khoảng 0,5 mili giây, nhanh hơn 158 lần, Recall@10 là 0,974. Tăng efSearch lên 128 thì recall lên 0,992.

Với Spark LSH, nhóm đã thử nhiều tham số nhưng không có cấu hình nào vừa bỏ được hơn nửa dữ liệu vừa giữ recall từ 0,9 trở lên. Mỗi truy vấn lại mất khoảng 770 mili giây, nên LSH chỉ đo ở quy mô nhỏ hơn. Nhóm ghi rõ đây là giới hạn.”

**Chuyển ý:** “Song song với benchmark, nhóm có phần bản đồ và Dashboard cho Hàng Xanh.”

## Slide 7 — 6. Case study Hàng Xanh và Dashboard

“Đồ thị Hàng Xanh có 20 nút và 37 cạnh có hướng, trong đó 9 cạnh một chiều. Bộ kiểm tra GIS đạt 19 trên 20 tiêu chí, không có lỗi. Có một cảnh báo ở nút HX_20 nằm hơi ngoài bán kính 1 km, nhóm giữ lại để không làm đứt trục Xô Viết Nghệ Tĩnh.

Dữ liệu thời tiết gồm 90 ngày, có 898 giờ mưa. Trên Dashboard, thời tiết chỉ là bối cảnh cho bản đồ.

Dashboard có 4 trang: Tổng quan, GIS và thời tiết, Benchmark và LSH/ANN. Nếu thầy muốn, nhóm có thể mở ứng dụng để minh họa.”

**Chuyển ý:** “Cuối cùng là tiến độ và hai câu hỏi xin thầy góp ý.”

## Slide 8 — 7. Tiến độ, kế hoạch và câu hỏi xin góp ý

“Về tiến độ, phần dữ liệu, làm sạch GIGO, benchmark Pandas – Spark, mẻ đo KNN / LSH / HNSW quy mô lớn, bản đồ GIS và Dashboard đã có kết quả. Chương 3 đã cập nhật các số liệu này.

Tuần 8, nhóm kiểm tra lưới thời gian sau làm sạch, so sánh dữ liệu thô và sạch nếu đủ điều kiện, kiểm thử Dashboard và chốt Chương 3. Tuần 9 là xuất báo cáo, làm slide và quay video, nộp trước 20/12.

Nhóm xin thầy góp ý hai câu hỏi. Thứ nhất, nhóm chỉ dùng đồ thị Hàng Xanh và thời tiết làm bối cảnh trên bản đồ, không ghép với dữ liệu California để chạy hồi quy. Như vậy đã đạt yêu cầu chưa ạ?

Thứ hai, sau khi làm sạch vẫn còn khoảng thiếu trên lưới 5 phút. Nhóm định bỏ các cửa sổ đi qua khoảng thiếu, và chỉ so thô với sạch trên cùng tập truy vấn. Cách này có hợp lý không ạ?

Nhóm xin cảm ơn thầy và các bạn đã lắng nghe.”

## Nếu thầy hỏi thêm

- **Sao 1 triệu dòng Pandas lại nhanh hơn?** Spark mất vài giây khởi động JVM và chia task. Dữ liệu nhỏ thì phần này lớn hơn phần tính toán thật.
- **Sao Pandas hết RAM mà Spark không?** Pandas giữ cả bảng và các bản sao trung gian trong RAM. Spark xử lý theo từng partition và có thể ghi tạm ra đĩa.
- **So sánh có công bằng không?** Cùng file, cùng phép tính, có checksum để so kết quả. Điểm chưa công bằng là ở tác vụ đọc, Spark chỉ đọc cột cần dùng, nhóm đã ghi rõ trong báo cáo.
- **Sao không chạy Spark LSH ở 16,92 triệu vector?** Mỗi truy vấn là một Spark job quét gần hết dữ liệu, ở 1,41 triệu vector đã mất khoảng 0,8 giây và join theo lô thì tràn bộ nhớ. Lên 16,92 triệu vector sẽ mất vài giây mỗi truy vấn, không còn ý nghĩa so với HNSW.
- **Thời tiết có đo đúng ở Hàng Xanh không?** Open-Meteo trả về dữ liệu của cả một ô lưới, tâm ô cách ngã tư khoảng 1,15 km. Dùng được để xem xu hướng mưa, không dùng để kết luận chính xác tại ngã tư.

## Gợi ý phân chia người trình bày

Nếu cả bốn thành viên cùng nói, có thể chia như sau:

- **Trần Hoàng Hôn:** Slide 1, slide 2 và slide 8.
- **Nguyễn Duy Khang:** Slide 3, 4 và slide 6.
- **Vũ Văn Duy:** Slide 5 và slide 7.
- **Phạm Thành Trung:** Bổ sung ngắn ở slide 2 hoặc slide 4 về dữ liệu và GIGO.

Chuyển người nói tại các câu “Chuyển ý” để bài liền mạch. Nếu một người trình bày cả bài, slide 5 và 6 nhiều số nhất, chỉ cần đọc các số trong thẻ bên phải, không cần đọc trục biểu đồ.
