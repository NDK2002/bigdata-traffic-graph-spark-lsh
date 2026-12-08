# Kịch bản thuyết trình báo cáo tiến độ Buổi 8

**Nhóm 11 — Phân tích Dữ liệu lớn**<br>
**Thời lượng dự kiến:** 7–9 phút

> Kịch bản phân biệt rõ kết quả sơ bộ với các mẻ đo quy mô lớn còn đang chờ thực hiện.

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

“Ở dữ liệu thô, METR-LA có 575.302 giá trị 0, tương đương khoảng 8,11%. Đây là dấu hiệu có thể liên quan đến mất tín hiệu, nên nhóm không xem các giá trị này như tốc độ ùn tắc và cũng không xóa dòng một cách máy móc. Với PEMS-BAY, nhóm ghi nhận 868 giá trị vượt ngưỡng 80 mph và một khoảng khuyết liên quan đến DST cần được xử lý thận trọng.

Về xử lý vector, nhóm thay cách đưa dữ liệu trực tiếp lên Pandas bằng Parquet trung gian và PyArrow. Trên mẻ xuất PEMS-BAY khoảng 16,92 triệu vector, bước này chạy trong khoảng 51 giây, với mức dùng bộ nhớ được ghi nhận khoảng 3,9 GB trong cấu hình thử nghiệm.

Nhóm cũng thử cấu hình Spark có 48 partitions, AQE và Kryo trên máy 16 GB. Các kết quả hiện có cho thấy cấu hình này giảm thời gian và bộ nhớ ở một số tác vụ lớn. Đây là kết quả trong môi trường thử nghiệm của nhóm, không phải khẳng định Spark luôn nhanh hơn ở mọi quy mô.”

**Chuyển ý:** “Điểm này cũng thể hiện rõ trong benchmark trực tiếp giữa Pandas và Spark.”

## Slide 5 — Benchmark Pandas và PySpark

“Ở mốc 1 triệu dòng, Pandas nhanh hơn khoảng 1,8 đến 8,5 lần tùy tác vụ. Nguyên nhân chính là Spark có chi phí khởi tạo JVM và DAG, nên ở quy mô nhỏ phần chi phí này khá đáng kể.

Đến khoảng 10 triệu dòng, PySpark bắt đầu vượt Pandas ở GroupBy và Rolling 60 phút trong mẻ thử nghiệm này. Ở gần 16,94 triệu dòng, Pandas không hoàn thành tác vụ Rolling do chạm giới hạn bộ nhớ, trong khi PySpark hoàn thành trong khoảng 4,18 giây với mức RAM đo được khoảng 2,2 GB.

Vì vậy, kết luận của nhóm không phải là ‘Spark luôn tốt hơn’, mà là lựa chọn công cụ phụ thuộc vào quy mô dữ liệu và chi phí xử lý.”

**Chuyển ý:** “Ngoài xử lý dữ liệu, nhóm cũng đang so sánh các phương pháp tìm kiếm những cửa sổ giao thông tương tự.”

## Slide 6 — Exact KNN, Spark LSH và FAISS HNSW

“Các con số trên slide này là **kết quả sơ bộ**, với quy mô hiện tại đến khoảng 1,41 triệu vector; chưa phải kết quả cuối của mẻ đo 6,28 và 16,92 triệu vector.

Ở mốc PEMS-BAY 1,41 triệu vector, FAISS HNSW với cấu hình M bằng 32 có độ trễ trung bình khoảng 0,148 mili giây và Recall@10 khoảng 0,981 trong lần thử nghiệm được báo cáo. Exact KNN làm mốc đối chứng chính xác, còn Spark LSH có độ trễ truy vấn đơn cao trong cấu hình hiện tại vì mỗi truy vấn tạo một Spark job. Bước nối gần đúng cũng gặp OOM ở mốc này trong môi trường thử nghiệm.

Nhóm đã khắc phục một vấn đề sai số số học float32 bằng cách tính ground truth ở float64, trừ tâm dữ liệu và refine các ứng viên. Kết quả lặp 3 lần ở stride 1 trên dữ liệu thô (6,28 và 16,92 triệu vector) đã ghi nhận trong repo; việc tiếp theo là kiểm tra tính liên tục của lưới 5 phút sau làm sạch GIGO và chạy đối chứng trên dữ liệu sạch.”

**Chuyển ý:** “Song song với benchmark, nhóm có phần minh họa bản đồ và Dashboard cho khu vực Hàng Xanh.”

## Slide 7 — Case study Hàng Xanh và Dashboard

“Đồ thị Hàng Xanh hiện có 20 nút và 37 cung có hướng. Bộ kiểm tra GIS ghi nhận 19 trên 20 tiêu chí đạt, không có lỗi nghiêm trọng; một cảnh báo nằm ở nút biên HX_20. Nhóm giữ nút này để bảo toàn kết nối của trục đường và sẽ nêu rõ giới hạn phạm vi trong báo cáo.

Dữ liệu Open-Meteo gồm 90 ngày, với 898 giờ có mưa. Trên Dashboard, dữ liệu thời tiết được dùng làm bối cảnh GIS, không được diễn giải như bằng chứng về quan hệ nhân quả với tốc độ giao thông.

Dashboard hiện có bốn trang: Tổng quan, GIS và thời tiết, Benchmark Explorer, cùng LSH/ANN Explorer. Nhóm có thể mở ứng dụng để minh họa trực tiếp sau phần trình bày nếu thầy yêu cầu.”

**Chuyển ý:** “Cuối cùng, nhóm xin tổng hợp tiến độ và nêu hai nội dung muốn xin ý kiến.”

## Slide 8 — Tiến độ, kế hoạch và xin góp ý

“Về tiến độ, nhóm **ước lượng nội bộ** đã hoàn thành khoảng 80% khối lượng. Các phần hạ tầng dữ liệu, pipeline làm sạch GIGO, benchmark Pandas–Spark, mẻ đo stride 1 trên dữ liệu thô, bản đồ GIS và Dashboard đã có kết quả hoặc bản triển khai. Tuy nhiên, phần audit lưới 5 phút sau làm sạch, đối chứng trên dữ liệu sạch và việc chốt báo cáo, slide, video vẫn còn phải hoàn thành.

Nhóm xin thầy góp ý hai câu hỏi. Thứ nhất, với việc chưa có dữ liệu tốc độ Hàng Xanh cùng kỳ, cách trình bày đồ thị và thời tiết như bối cảnh GIS, không ghép chéo để chạy OLS, đã phù hợp chưa ạ?

Thứ hai, sau khi ghi nhận giới hạn của Spark BRP-LSH ở quy mô trung bình và lỗi OOM khi join ở 1,41 triệu vector, hướng chốt Exact KNN và FAISS HNSW trên VM 16 GB làm bộ đối chứng chính thức và nêu rõ giới hạn so sánh với LSH đã hợp lý chưa ạ?

Nhóm xin cảm ơn thầy và các bạn đã lắng nghe, và mong nhận được góp ý để hoàn thiện đồ án.”

## Gợi ý phân chia người trình bày

Nếu cả bốn thành viên cùng nói, có thể chia như sau:

- **Trần Hoàng Hôn:** Mở đầu, slide 2 và kết luận ở slide 8.
- **Nguyễn Duy Khang:** Slide 3–4 và slide 6.
- **Vũ Văn Duy:** Slide 5 và slide 7.
- **Phạm Thành Trung:** Bổ sung ngắn ở slide 2 hoặc slide 4 về dữ liệu và GIGO.

Chia sẻ thời lượng đều và chuyển người nói tại các câu “Chuyển ý” để bài trình bày liền mạch.

## Câu hỏi dự kiến đào sâu — Đầu vào, xử lý, đầu ra và mô hình

### 1. Đầu vào của hệ thống là gì?

“Với phần xử lý và tìm kiếm tương tự, đầu vào chính là dữ liệu METR-LA và PEMS-BAY. Mỗi dòng sau chuẩn hóa gồm thời điểm đo, mã cảm biến và tốc độ xe; dữ liệu được lưu dạng Parquet long-format. Hai bộ này có số đo tốc độ theo lưới 5 phút. Phần Hàng Xanh lấy đồ thị đường từ OpenStreetMap và thời tiết từ Open-Meteo, được dùng riêng cho minh họa GIS chứ không ghép với dữ liệu California.”

### 2. Nhóm đưa dữ liệu vào hệ thống và xử lý như thế nào?

“Nhóm chuyển dữ liệu nguồn sang Parquet theo một Data Contract thống nhất, sau đó dùng PySpark kiểm tra và làm sạch. Giá trị 0, giá trị không hợp lệ và khoảng thiếu được xử lý theo quy tắc GIGO; chỉ nội suy khoảng thiếu ngắn khi đủ điểm neo, còn trường hợp không thể khôi phục thì loại khỏi bộ sạch và ghi nhận trong báo cáo kiểm toán.

Để tìm dữ liệu tương tự, nhóm lấy 12 mốc liên tiếp của cùng một cảm biến — tương ứng một giờ — làm một vector 12 chiều. Cửa sổ phải đủ giá trị và liên tục đúng nhịp 5 phút; cửa sổ đi qua khoảng hở thời gian hoặc chứa sentinel 0 trong dữ liệu thô sẽ bị loại. Ở lượt đo sơ bộ, các cửa sổ không chồng lấn.”

### 3. Đầu ra của đồ án là gì?

“Đầu ra có ba nhóm. Thứ nhất là bộ Parquet đã chuẩn hóa và bộ Parquet sạch, kèm báo cáo số dòng đầu vào, số điểm được nội suy, số dòng bị loại và số dòng đầu ra. Thứ hai, trong mỗi truy vấn, thuật toán trả về các cửa sổ gần nhất và khoảng cách Euclid; benchmark hiện dùng k bằng 10. Thứ ba là bảng CSV và Dashboard tổng hợp thời gian dựng chỉ mục, độ trễ truy vấn, bộ nhớ chỉ mục, Recall@10 và tỷ lệ ứng viên phải kiểm tra. Vì đây là đồ án benchmark, đầu ra chính được lưu là số liệu đánh giá, không phải dự báo tốc độ giao thông.”

### 4. Nhóm sử dụng mô hình nào? Có mô hình dự đoán hay mô hình AI được huấn luyện không?

“Đồ án hiện không huấn luyện mô hình dự báo như LSTM hay mô hình học sâu. Bài toán chính là xử lý dữ liệu lớn và tìm kiếm các cửa sổ tốc độ tương tự, nên nhóm so sánh ba phương pháp: Exact KNN làm chuẩn đối chứng chính xác; Spark BRP-LSH để thử tìm kiếm gần đúng trên hệ Spark; và FAISS HNSW để thử tìm kiếm láng giềng gần đúng với độ trễ thấp. Đây là các thuật toán/chỉ mục tìm kiếm, không phải mô hình dự báo được huấn luyện trên nhãn.”

### 5. Tại sao nhóm chọn các phương pháp đó?

“Exact KNN cho kết quả chuẩn để đối chiếu độ chính xác của phương pháp gần đúng, dù chi phí tăng khi số vector lớn. Spark BRP-LSH được chọn vì có sẵn trong Spark ML và phù hợp để đánh giá hướng tìm kiếm phân tán trong cùng hệ sinh thái xử lý dữ liệu. FAISS HNSW được chọn để đánh giá khả năng tra cứu nhanh trên chỉ mục láng giềng gần đúng; trong kết quả sơ bộ, phương pháp này cho độ trễ thấp và Recall@10 cao ở cấu hình đã thử. So sánh cả ba giúp nhóm nhìn đồng thời độ chính xác, tốc độ và chi phí bộ nhớ thay vì chỉ chọn thuật toán nhanh nhất.”

### 6. “HNSW M=32, Recall@10=0,981” có nghĩa là gì?

“M bằng 32 là tham số quy định số liên kết láng giềng của đồ thị HNSW. Recall@10 bằng khoảng 0,981 nghĩa là kết quả gần đúng đạt khoảng 98,1% theo tiêu chí đối chiếu top 10 láng giềng chính xác của lượt thử đó. Đây là số liệu sơ bộ trên khoảng 1,41 triệu vector, chưa phải kết quả cuối của các mẻ đo quy mô lớn và chưa đại diện cho mọi dữ liệu hay cấu hình.”

### 7. Vì sao không dùng LSTM hoặc dự báo tốc độ giao thông?

“Phạm vi hiện tại tập trung vào pipeline dữ liệu lớn và benchmark tìm kiếm tương tự, không phải dự báo tương lai. Ngoài ra, phần dữ liệu Hàng Xanh hiện chưa có chuỗi tốc độ giao thông đồng thời với dữ liệu thời tiết. Vì vậy, nhóm không huấn luyện mô hình dự báo hay kết luận quan hệ mưa–ùn tắc từ các nguồn không cùng địa điểm và thời kỳ.”

### 8. Các kết quả thực nghiệm được chạy trên phần cứng nào?

“Nhóm sử dụng các môi trường khác nhau tùy thí nghiệm. Benchmark Pandas–PySpark chạy trên máy kiến trúc ARM64, có 4 CPU logic và khoảng 3,82 GB RAM; Spark chạy ở chế độ local trên một máy. Lượt đo sơ bộ LSH và FAISS, bao gồm kết quả Recall@10 khoảng 0,981 và độ trễ 0,148 ms, chạy trên VM Ubuntu 24.04 x86-64, 6 vCPU và 7,75 GiB RAM. Một số mẻ Exact KNN và FAISS quy mô lớn sau đó được ghi nhận trên VM Linux x86-64, 6 vCPU và khoảng 15,62 GiB RAM.”

“Máy đang mở Dashboard có cấu hình khác: Intel Core i5-12500H, 12 lõi, 16 luồng và khoảng 15,69 GB RAM khả dụng. Nhóm không dùng cấu hình máy mở demo để mô tả phần cứng của các lượt benchmark đã chạy trên VM.”

**Lưu ý trước khi trình bày:** Slide 6, Slide 8 và kịch bản đã được đồng bộ theo kết quả mẻ Exact KNN/FAISS quy mô lớn trên dữ liệu thô (PR #11) và pipeline GIGO (PR #12); không nói đã có kết quả đối chứng quy mô lớn `raw/clean` hoặc Spark LSH ở quy mô đầy đủ khi chưa có bằng chứng.

### 9. Công việc của từng thành viên trong nhóm là gì?

“Nhóm em chia thành bốn mảng chính:

- **Trần Hoàng Hôn** là trưởng nhóm, điều phối tiến độ, phụ trách đồ thị Hàng Xanh bằng OSMnx, viết phần Mở đầu và Chương 1, đồng thời biên tập báo cáo.
- **Nguyễn Duy Khang** phụ trách PySpark và Parquet, tối ưu xử lý, xây dựng vector cửa sổ giao thông và thực nghiệm Exact KNN, Spark LSH, FAISS HNSW; đồng thời phụ trách Chương 2.
- **Phạm Thành Trung** phụ trách nguồn dữ liệu METR-LA, PEMS-BAY và Open-Meteo; kiểm toán và làm sạch dữ liệu bằng pipeline GIGO, bao gồm xử lý giá trị thiếu và nội suy.
- **Vũ Văn Duy** phụ trách benchmark Pandas–PySpark, phát triển Dashboard Streamlit/Folium và thực hiện slide, video.”

“Các đầu việc tiếp nối trong kế hoạch Tuần 8 hiện là đề xuất chờ cả nhóm thống nhất; nhóm sẽ xác nhận người phụ trách và hạn hoàn thành tại buổi sync.”

### Câu trả lời rút gọn khi thầy hỏi nhanh

> “Đầu vào là tốc độ theo cảm biến và thời gian, chuẩn hóa thành Parquet. PySpark làm sạch rồi gom 12 mốc 5 phút thành vector một giờ. Đầu ra là các cửa sổ tương tự và số đo benchmark như Recall@10, độ trễ, bộ nhớ. Nhóm không huấn luyện mô hình dự báo; nhóm đối chiếu Exact KNN, Spark BRP-LSH và FAISS HNSW. Exact KNN làm chuẩn, LSH đại diện hướng tìm kiếm trong Spark, còn HNSW được thử vì tốc độ tra cứu và độ chính xác sơ bộ tốt.”
