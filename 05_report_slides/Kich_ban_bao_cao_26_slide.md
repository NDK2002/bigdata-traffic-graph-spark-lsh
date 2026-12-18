# Kịch bản báo cáo cuối kỳ — 26 slide

**Nhóm 11 — bản chuẩn bị để cả nhóm review và tập dượt, chưa phải video đã hoàn thành.**

Theo sheet `YeuCau` trong [Final_Project.xlsx](../../Final_Project.xlsx), bộ trình bày gồm 25–30 slide và video báo cáo dài 20–30 phút, tất cả thành viên phải trình bày. Tài liệu của nhóm trước đó dùng 15 slide/10 phút; cần xác nhận với giảng viên nếu có hướng dẫn mới thay thế bảng này. Kịch bản dưới đây nhắm khoảng **23 phút**, nhưng thời lượng phải được đo khi tập dượt, không suy ra từ số lượng chữ.

Deck tương ứng: [Slide Báo cáo Đồ án - Nhóm 11.pptx](<../Nộp đồ án cuối kỳ - Nhóm 11/02 Trình bày/Slide Báo cáo Đồ án - Nhóm 11.pptx>) (deck nguồn 26 slide tại [source/](./source/)). Số slide trong tài liệu này không áp dụng cho deck 15 slide. Video demo sản phẩm 10–15 phút quay riêng theo [kịch bản demo](./Kich_Ban_2_Video_Tuan_9.md); mục video báo cáo 10 phút trong kịch bản cũ không theo bảng yêu cầu gốc.

## Mốc trình bày

| Thời gian | Slide | Người trình bày |
|---|---:|---|
| 00:00–05:00 | 1–7 | Hôn |
| 05:00–06:00 | 8 | Khang |
| 06:00–07:40 | 9–10 | Trung |
| 07:40–08:30 | 11 | Hôn |
| 08:30–11:15 | 12–14 | Khang |
| 11:15–12:05 | 15 | Trung |
| 12:05–12:55 | 16 | Duy |
| 12:55–13:55 | 17 | Trung |
| 13:55–15:00 | 18 | Duy |
| 15:00–16:10 | 19 | Khang |
| 16:10–17:00 | 20 | Trung |
| 17:00–19:45 | 21–23 | Duy |
| 19:45–23:00 | 24–26 | Hôn |

Mốc là thời gian phân bổ, không phải kết quả đo. Mỗi người mở slide, giải thích hình hoặc bảng, không đọc hết chữ. Thử tổng thời lượng ít nhất một lần và điều chỉnh nội dung nếu dưới 20 hoặc quá 30 phút.

## Lời dẫn và nội dung cần trình bày

### Slide 1 — Giới thiệu | Hôn

Kính chào thầy. Chúng em là Nhóm 11, thực hiện đề tài xây dựng pipeline phân tích dữ liệu giao thông lớn bằng Apache Spark và tìm kiếm láng giềng gần đúng. Bốn thành viên sẽ lần lượt trình bày bối cảnh, phương pháp, thực nghiệm và kết quả.

### Slide 2 — Bố cục | Hôn

Bài trình bày gồm bốn phần: lý do chọn bài toán và khảo sát, phương pháp xử lý và tìm kiếm, các kịch bản thực nghiệm, cuối cùng là kết luận và giới hạn. Nhóm sẽ phân biệt phần dữ liệu giao thông Mỹ với case study GIS tại TP.HCM.

### Slide 3 — Bài toán và đầu vào/đầu ra | Hôn

Đầu vào chính là dữ liệu tốc độ METR-LA và PEMS-BAY theo lưới 5 phút, tương ứng khoảng 7,09 triệu và 16,94 triệu dòng. Nhóm gom 12 mốc liên tiếp thành cửa sổ một giờ; đầu ra tìm kiếm là 10 cửa sổ quá khứ tương tự cùng các phép đo độ trễ, Recall@10 và bộ nhớ. Đây **không phải mô hình dự báo**: nhóm đối chứng Exact KNN, Spark BRP-LSH và FAISS HNSW. Dữ liệu Hàng Xanh và Open-Meteo được dùng riêng cho minh họa GIS.

### Slide 4 — Mục tiêu và phạm vi | Hôn

Nhóm đặt mục tiêu chuẩn hóa dữ liệu theo Parquet, kiểm toán và làm sạch GIGO, đo hiệu năng Pandas so với PySpark và đánh giá tìm kiếm gần đúng. Giải thích pipeline từ dữ liệu thô qua kiểm định, xử lý, benchmark đến Dashboard; nêu rõ đây là các mục tiêu thực nghiệm chứ không phải chứng minh tổng quát cho mọi môi trường.

### Slide 5 — Đặc trưng dữ liệu lớn | Hôn

Dùng ví dụ số lượng bản ghi, số cảm biến và tần suất 5 phút trên slide để giải thích Volume và Velocity. Dữ liệu có dạng chuỗi thời gian, đồ thị và thời tiết; chất lượng giá trị 0 hay ngoại lai thể hiện thách thức Veracity. Value là khả năng tìm mẫu tương đồng và phân tích hiệu năng, không phải dự báo ùn tắc.

### Slide 6 — Nghiên cứu liên quan | Hôn

Giới thiệu ngắn DCRNN và hai bộ dữ liệu giao thông; Spark và Spark SQL cho xử lý; FAISS, LSH và HNSW cho tìm kiếm gần đúng; OSMnx cho dữ liệu đường. Những công trình này là nền tảng tham khảo. Không nói nhóm đã tái hiện mô hình DCRNN hoặc huấn luyện dự báo.

### Slide 7 — Khoảng trống và kiến trúc | Hôn

Chỉ trên slide ba vấn đề: giới hạn bộ nhớ ở phép tính rolling, chi phí tìm kiếm chính xác khi số vector lớn, và nhu cầu minh họa GIS địa phương. Trình bày cách pipeline giải quyết từng phần và chuyển sang Khang giới thiệu Spark.

### Slide 8 — Spark và Parquet | Khang

Giải thích định dạng cột, nén Snappy, phân vùng theo tháng và Data Contract. Spark chia công việc thành các tác vụ; Catalyst và AQE hỗ trợ tối ưu thực thi. Làm rõ đây là phép đo trên máy đơn/VM chạy `local[*]`, không tuyên bố đã benchmark mạng giữa nhiều node.

### Slide 9 — GIGO | Trung

Giải thích vì sao giá trị 0 được coi là sentinel mất tín hiệu và cách kiểm tra giá trị không hợp lệ. Nội suy tuyến tính chỉ áp dụng khoảng thiếu ngắn có đủ điểm neo theo quy tắc pipeline; các hàng không xử lý được bị loại. Trình bày rằng dữ liệu sạch vẫn có khoảng trống, không giả định mọi cảm biến đều liên tục.

### Slide 10 — OLS và điều kiện hợp lệ | Trung

Giới thiệu ngắn ý tưởng hồi quy và giải thích điều kiện cùng địa điểm, thời gian, múi giờ và tần suất lấy mẫu. Nhóm không ghép thời tiết Hàng Xanh với dữ liệu California và **chưa có kết quả định lượng tác động của mưa lên tốc độ tại Hàng Xanh**. Slide này nói về phương pháp và điều kiện, không phải một thực nghiệm đã hoàn thành.

### Slide 11 — Đồ thị không–thời gian | Hôn

Giải thích các nút, cung và trọng số trong đồ thị có hướng; chỉ ví dụ Hàng Xanh gồm 20 nút và 37 cung. Trọng số dựa trên khoảng cách đường đi và hàm Gaussian. Phân biệt biểu diễn đồ thị minh họa GIS với vector tốc độ dùng cho các benchmark tìm kiếm.

### Slide 12 — Exact KNN | Khang

Mỗi cửa sổ được biểu diễn thành vector, tìm láng giềng theo khoảng cách. Exact KNN tính khoảng cách tới toàn bộ tập chỉ mục, làm chuẩn đo Recall cho thuật toán gần đúng. Chi phí một truy vấn tăng theo số vector và số chiều; không nhầm độ phức tạp một truy vấn với phép so sánh toàn tập.

### Slide 13 — LSH | Khang

Giải thích trực giác các điểm gần có xác suất rơi cùng bucket cao hơn và vai trò số bảng băm, độ rộng bucket. Spark BRP-LSH được khảo sát ở cấu hình và phạm vi thực nghiệm cụ thể. Không suy diễn kết quả stride 12 thành kết quả LSH stride 1 toàn tập.

### Slide 14 — FAISS HNSW | Khang

Nêu IVF-PQ là kiến thức nền, còn thực nghiệm chính dùng HNSW. Giải thích trực giác đồ thị nhiều tầng và đánh đổi giữa chất lượng truy vấn, thời gian và bộ nhớ khi thay đổi `M`, `efConstruction`, `efSearch`. Khi đọc kết quả Recall và độ trễ, phải kèm bộ dữ liệu và cấu hình.

### Slide 15 — Mô tả dữ liệu | Trung

METR-LA có 207 cảm biến và 7.094.304 bản ghi; PEMS-BAY có 325 cảm biến và 16.937.700 bản ghi. Giải thích thời gian, mã cảm biến, tốc độ và chu kỳ 5 phút; phân biệt dữ liệu giao thông dùng benchmark với dữ liệu Hàng Xanh và thời tiết dùng minh họa.

### Slide 16 — Môi trường và chỉ số | Duy

Chỉ hai môi trường đã ghi trên slide, tránh gộp kết quả đo giữa các máy. Giải thích wall-clock time, RAM đỉnh, Recall@10 và độ trễ truy vấn; các số liệu phải đọc cùng nguồn CSV, cấu hình, số lần lặp và quy mô. Đề cập giới hạn `local[*]`.

### Slide 17 — Audit và làm sạch | Trung

METR-LA có 575.302 ô 0; sau làm sạch còn 6.543.256 dòng, trong đó 24.254 điểm được nội suy và 551.048 dòng bị loại. PEMS-BAY còn 16.937.179 dòng, với 868 điểm nội suy và 521 dòng bị loại. Giải thích Cổng A kiểm chứng 532 cảm biến; cửa sổ 12 điểm chỉ hợp lệ khi khoảng từ đầu đến cuối là 55 phút, không băng qua gap/DST.

### Slide 18 — Pandas so với PySpark | Duy

Giới thiệu cùng nhóm tác vụ và quy mô từ 1 triệu đến 16,94 triệu dòng. Với rolling ở mức lớn nhất, Pandas dừng vì giới hạn bộ nhớ, còn PySpark hoàn thành 4,179 giây với RAM đỉnh 2.185 MiB theo lần đo trên slide. Không gọi đây là speedup định lượng cho Pandas khi Pandas không hoàn thành; Spark cũng có overhead khởi động.

### Slide 19 — KNN, LSH và HNSW | Khang

Với dữ liệu **thô**, stride 1 và 200 truy vấn, trình bày kết quả HNSW/Exact trên METR-LA 6,28 triệu vector và PEMS-BAY 16,92 triệu vector đúng theo slide. PEMS-BAY có Recall@10 0,974 và độ trễ 0,516 ms trong cấu hình đã đo. LSH chỉ đo stride 12; raw và clean dùng mẫu truy vấn riêng, do đó không diễn giải đối chứng như kết quả ghép cặp cùng truy vấn.

### Slide 20 — Case study Hàng Xanh | Trung

Giải thích 20 nút, 37 cung, trong đó 9 cung một chiều; kiểm định GIS có 19 PASS, 1 WARN, 0 FAIL. Thời tiết Open-Meteo là bối cảnh 90 ngày. Nhắc lại chưa có chuỗi tốc độ địa phương cùng kỳ để kết luận ảnh hưởng của mưa.

### Slide 21 — Dashboard | Duy

Giới thiệu bốn trang Tổng quan, GIS, Benchmark và LSH/ANN. Dữ liệu hiển thị truy vết về CSV; giải thích nhãn thô/sạch và các trường hợp dừng hoặc bỏ qua. Nghiệm thu 14/12 có 24 mục và 8 ảnh; hai ô Exact KNN raw dùng nhóm lần đo khác nhau giữa Dashboard và bảng raw–clean, nên cần đọc chú thích thay vì khẳng định hai giá trị phải giống hệt.

### Slide 22 — Tái lập và demo | Duy

Giới thiệu luồng demo riêng: cấu trúc repo và Data Contract; kết quả GIGO; benchmark và file nguồn; kiểm định GIS; thao tác Dashboard. Các test được chạy lại trên phiên bản nhóm chốt và trình chiếu đúng kết quả thực tế. Không chạy lại benchmark toàn tập trong lúc quay rồi tuyên bố hoàn tất nếu không đủ thời gian hoặc tài nguyên.

### Slide 23 — Kết luận | Duy

Tóm tắt pipeline từ dữ liệu đến làm sạch, benchmark và Dashboard. PySpark hoàn tất phép rolling lớn trong giới hạn máy thử; HNSW giảm độ trễ trong cấu hình và tập truy vấn đã đo. Nhấn mạnh đây là kết luận theo điều kiện thực nghiệm, không khẳng định mọi dữ liệu hoặc mọi cấu hình đều cho cùng kết quả.

### Slide 24 — Hạn chế và hướng phát triển | Hôn

Trình bày `local[*]` chưa kiểm tra cụm đa node, dữ liệu sạch còn gap, LSH chưa đo stride 1 toàn tập và chưa có dữ liệu tốc độ Hàng Xanh cùng kỳ. Hướng phát triển là thu thập dữ liệu phù hợp, đánh giá trên hạ tầng lớn hơn và kiểm chứng phương pháp với các mẫu truy vấn tương đồng.

### Slide 25 — Tài liệu tham khảo | Hôn

Giới thiệu các nhóm nguồn: dữ liệu giao thông, Spark, ANN/LSH/HNSW và OSMnx. Trước khi quay, đối chiếu tài liệu tham khảo trên slide với báo cáo Word/PDF và rà lại trích dẫn.

### Slide 26 — Kết thúc | Hôn

Cảm ơn thầy đã theo dõi. Đề nghị các thành viên chuẩn bị giải thích phần do mình phụ trách, đặc biệt là đầu vào/đầu ra, điều kiện cửa sổ, cách đo benchmark và giới hạn kết luận.

## Kiểm tra trước khi nộp

- [ ] Đã xác nhận thời hạn cụ thể, nơi nộp và có hướng dẫn mới thay thế sheet `YeuCau` hay không.
- [ ] Đã duyệt deck 26 slide và đối chiếu số liệu với bản báo cáo cuối.
- [ ] Video báo cáo có đủ bốn người trình bày; thời lượng đo thực tế 20–30 phút; âm thanh, màn hình và số liệu rõ.
- [ ] Video demo riêng 10–15 phút; mã nguồn và dữ liệu được chuẩn bị theo yêu cầu.
- [ ] Đã xem lại video, kiểm tra quyền truy cập, Word/PDF đồng nhất và toàn bộ tệp trước khi nộp.
