# Kịch bản thuyết trình báo cáo tiến độ Buổi 8

**Nhóm 11 — Phân tích Dữ liệu lớn**<br>
**Thời lượng dự kiến:** 7–8 phút (khoảng 1 phút mỗi slide)

> Kịch bản cập nhật ngày 07/12, khớp với bộ slide sau khi có dữ liệu GIGO sạch và mẻ đo KNN / LSH / HNSW chính thức Tuần 7. Phần còn đang làm là đối chứng dữ liệu thô / sạch.
> Mỗi slide có khung **Thuật ngữ trên slide này** ngay dưới lời nói, để liếc khi cần giải thích. Không cần đọc to.
> Nếu một người trình bày cả bài thì đổi "nhóm" ở câu mở đầu thành "em xin thay mặt nhóm".

## Slide 1 — Trang bìa

“Kính chào thầy Tân và các bạn. Nhóm 11 xin báo cáo tiến độ đồ án: xây dựng pipeline xử lý dữ liệu lớn giao thông bằng Apache Spark, và thử các phương pháp tìm dữ liệu tương tự như LSH và ANN.

Dữ liệu chính là hai bộ METR-LA và PEMS-BAY của Mỹ. Ngoài ra nhóm có một phần minh họa ở khu vực Hàng Xanh, TP.HCM. Hôm nay nhóm sẽ trình bày dữ liệu, pipeline, các kết quả đã có, và hai câu hỏi mong được thầy góp ý.”

**Chuyển ý:** “Trước tiên là các nguồn dữ liệu.”

## Slide 2 — 1. Đề tài và 4 nguồn dữ liệu

“Đồ án có bốn nguồn dữ liệu. METR-LA và PEMS-BAY là tốc độ xe đo bằng cảm biến ở Mỹ, khoảng 7,1 triệu và 16,9 triệu giá trị. Đây là dữ liệu chính để kiểm tra chất lượng, chạy benchmark và thử tìm kiếm tương tự.

Phần Hàng Xanh lấy từ OpenStreetMap, gồm 20 nút và 37 cạnh có hướng. Nhóm lấy thêm thời tiết 90 ngày ở Hàng Xanh từ Open-Meteo để làm bối cảnh trên Dashboard.

Ở đây nhóm lưu ý: tốc độ xe là ở California, còn thời tiết là ở TP.HCM. Theo góp ý của thầy buổi 16/11, vì chưa có tốc độ xe ở Hàng Xanh cùng thời gian, nhóm không ghép hai nguồn này để chạy hồi quy hay kết luận mưa gây kẹt xe.”

> **Thuật ngữ trên slide này**
>
> - **METR-LA, PEMS-BAY:** hai bộ dữ liệu chuẩn về tốc độ xe trên đường cao tốc ở Los Angeles và vùng vịnh San Francisco. Cảm biến gắn dưới mặt đường ghi tốc độ trung bình mỗi 5 phút.
> - **Pipeline:** chuỗi các bước xử lý nối tiếp nhau: tải dữ liệu, chuyển định dạng, làm sạch, phân tích, hiển thị.
> - **OpenStreetMap, OSMnx:** OpenStreetMap là bản đồ mở do cộng đồng đóng góp. OSMnx là thư viện Python lấy mạng lưới đường từ đó thành đồ thị.
> - **Open-Meteo:** dịch vụ miễn phí cung cấp dữ liệu thời tiết lịch sử theo giờ cho một tọa độ.
> - **Hồi quy OLS:** phương pháp tìm đường thẳng khớp dữ liệu nhất, dùng để đo một biến (ví dụ lượng mưa) ảnh hưởng tới biến khác (ví dụ tốc độ xe) thế nào. Chỉ có nghĩa khi hai biến đo cùng nơi, cùng lúc.

**Chuyển ý:** “Từ các nguồn đó, nhóm tổ chức pipeline thành ba tầng.”

## Slide 3 — 2. Kiến trúc pipeline 3 tầng

“Tầng một là lưu trữ. Nhóm chuyển CSV sang Parquet theo một định dạng chung, chia thư mục theo tháng, nén Snappy, giảm dung lượng khoảng 3 đến 7 lần.

Tầng hai là làm sạch GIGO bằng PySpark. Giá trị 0 thường là cảm biến mất tín hiệu. Nhóm không xóa dòng vì sẽ làm đứt lưới 5 phút, mà nội suy các khoảng mất ngắn và đánh cờ các điểm bất thường.

Tầng ba là phần thực nghiệm và trực quan: so sánh Pandas với PySpark, so sánh Exact KNN, Spark LSH và FAISS HNSW, cùng bản đồ Hàng Xanh và Dashboard.”

> **Thuật ngữ trên slide này**
>
> - **Parquet:** định dạng file lưu theo cột. Đọc nhanh hơn CSV vì chỉ cần đọc cột cần dùng, và nén tốt hơn nhiều.
> - **Phân vùng theo tháng (partition):** chia dữ liệu thành nhiều thư mục con, mỗi tháng một thư mục. Khi chỉ cần một tháng thì Spark không phải đọc cả bộ.
> - **Snappy:** kiểu nén nhanh, giảm dung lượng file mà vẫn giải nén nhanh.
> - **GIGO (Garbage In, Garbage Out):** dữ liệu vào sai thì kết quả ra cũng sai. Vì vậy phải kiểm tra và làm sạch trước khi phân tích.
> - **Nội suy:** ước lượng giá trị bị thiếu từ các giá trị ngay trước và sau nó. Nhóm chỉ nội suy khoảng mất ngắn, khoảng dài thì loại.
> - **IQR:** cách tìm giá trị bất thường dựa trên khoảng giữa phần tư thứ nhất và thứ ba của dữ liệu. Nhóm chỉ đánh cờ, không xóa, vì tốc độ thấp có thể là kẹt xe thật.

**Chuyển ý:** “Tiếp theo là kết quả làm sạch dữ liệu và tinh chỉnh Spark.”

## Slide 4 — 3. Làm sạch GIGO và tinh chỉnh Spark

“Ở dữ liệu thô, METR-LA có khoảng 8,11% giá trị 0. Sau khi làm sạch, nhóm nội suy được hơn 24 nghìn điểm, còn khoảng 551 nghìn dòng không khôi phục được thì loại, còn lại 6,54 triệu dòng. PEMS-BAY gần như sạch, chỉ nội suy 868 điểm và loại 521 dòng.

Vì có dòng bị loại nên nhóm chưa dám khẳng định lưới 5 phút vẫn liên tục. Tuần 8 nhóm sẽ kiểm tra lại theo từng cảm biến.

Về Spark, nhóm thay `toPandas()` bằng Parquet trung gian khi xuất vector. Nhờ vậy PEMS-BAY 16,92 triệu vector xuất xong trong khoảng 51 giây, dùng khoảng 3,9 GB. Cấu hình tinh chỉnh cũng nhanh hơn cấu hình gốc khoảng 1,2 đến 1,3 lần và dùng ít RAM hơn.”

> **Thuật ngữ trên slide này**
>
> - **Apache Spark, PySpark:** Spark là hệ thống xử lý dữ liệu lớn, chia dữ liệu thành nhiều phần (partition) và xử lý song song. PySpark là cách dùng Spark bằng Python.
> - **JVM:** máy ảo Java. Spark chạy trên JVM nên mỗi lần chạy phải khởi động nó trước, mất vài giây.
> - **toPandas():** lệnh gom toàn bộ dữ liệu Spark về một bảng Pandas trong RAM. Với hàng chục triệu dòng thì rất tốn RAM, nên nhóm thay bằng ghi ra Parquet rồi đọc lại.
> - **AQE, Kryo:** AQE cho Spark tự chỉnh số partition khi đang chạy. Kryo là cách đóng gói dữ liệu gọn và nhanh hơn mặc định.

**Chuyển ý:** “Tiếp theo là benchmark giữa Pandas và PySpark.”

## Slide 5 — 4. Benchmark Pandas vs. PySpark

“Nhóm đo ba tác vụ: đọc dữ liệu, GroupBy theo cảm biến và giờ, và trung bình trượt 60 phút, ở bốn mốc từ 1 triệu đến gần 17 triệu dòng. Mỗi tác vụ chạy 5 lần lấy trung vị, RAM giới hạn ở 3,2 GB.

Ở 1 triệu dòng, Pandas nhanh hơn 1,8 đến 8,5 lần, vì Spark tốn thời gian khởi động JVM và lập kế hoạch truy vấn.

Ở 10 triệu dòng, PySpark nhanh hơn ở GroupBy khoảng 1,4 lần, còn trung bình trượt thì gần ngang nhau. Ở gần 17 triệu dòng, Pandas không chạy xong trung bình trượt vì vượt giới hạn RAM, còn PySpark chạy xong trong khoảng 4,2 giây.

Vậy kết luận không phải là Spark luôn nhanh hơn. Trên một máy, Spark chỉ nhanh hơn khoảng 1,3 đến 1,7 lần. Lợi thế chính là vẫn chạy được khi dữ liệu lớn hơn RAM mà Pandas cần.”

> **Thuật ngữ trên slide này**
>
> - **Pandas:** thư viện Python xử lý bảng dữ liệu trên một máy, toàn bộ dữ liệu phải nằm trong RAM.
> - **Benchmark:** chạy cùng một việc bằng nhiều công cụ rồi đo thời gian và RAM để so sánh.
> - **GroupBy:** gom các dòng theo nhóm rồi tính toán, ví dụ tốc độ trung bình theo từng cảm biến và từng giờ.
> - **Rolling mean 60 phút (trung bình trượt):** với mỗi thời điểm, lấy trung bình 12 giá trị 5 phút gần nhất của cùng cảm biến.
> - **Trung vị:** giá trị nằm giữa khi xếp các lần đo theo thứ tự. Ít bị ảnh hưởng bởi một lần chạy bất thường hơn giá trị trung bình.
> - **Speedup:** thời gian Pandas chia thời gian PySpark. Lớn hơn 1 là PySpark nhanh hơn.

**Chuyển ý:** “Phần thứ hai là tìm các cửa sổ giao thông giống nhau.”

## Slide 6 — 5. So sánh Exact KNN, Spark LSH và FAISS HNSW

“Đây là kết quả chính thức Tuần 7. Mỗi vector là một cửa sổ 60 phút của một cảm biến, nên METR-LA có 6,28 triệu vector và PEMS-BAY có 16,92 triệu vector. Mỗi cấu hình chạy 3 lần lấy trung vị.

FAISS HNSW nhanh hơn Exact KNN rất nhiều. Ở METR-LA, mỗi truy vấn mất khoảng 0,2 mili giây, nhanh hơn 113 lần, Recall@10 gần 0,997. Ở PEMS-BAY 16,92 triệu vector, mất khoảng 0,5 mili giây, nhanh hơn 158 lần, Recall@10 là 0,974. Tăng efSearch lên 128 thì recall lên 0,992.

Với Spark LSH, nhóm đã thử nhiều tham số nhưng không có cấu hình nào vừa bỏ được hơn nửa dữ liệu vừa giữ recall từ 0,9 trở lên. Mỗi truy vấn lại mất khoảng 770 mili giây, nên LSH chỉ đo ở quy mô nhỏ hơn. Nhóm ghi rõ đây là giới hạn.”

> **Thuật ngữ trên slide này**
>
> - **Vector cửa sổ 60 phút:** 12 giá trị tốc độ liên tiếp của một cảm biến, xem như một điểm trong không gian 12 chiều. Hai cửa sổ giống nhau là hai điểm nằm gần nhau.
> - **Stride:** bước dịch cửa sổ. Stride 1 là dịch 5 phút, tạo nhiều cửa sổ chồng nhau. Stride 12 là dịch 60 phút, các cửa sổ không chồng nhau.
> - **Exact KNN:** tìm đúng k điểm gần nhất bằng cách so với tất cả các điểm. Chính xác nhưng chậm khi dữ liệu lớn, nhóm dùng làm đáp án chuẩn.
> - **ANN (Approximate Nearest Neighbor):** tìm láng giềng gần đúng, chấp nhận sai một ít để nhanh hơn nhiều.
> - **LSH (Locality-Sensitive Hashing):** băm các vector sao cho vector gần nhau dễ rơi vào cùng một "xô", rồi chỉ so trong xô đó. Spark có sẵn bản BRP-LSH.
> - **bucketLength, số bảng băm (L):** bucketLength là độ rộng mỗi xô. L là số lần băm độc lập. L lớn thì ít bỏ sót hơn nhưng chậm hơn.
> - **FAISS:** thư viện của Meta để tìm kiếm vector nhanh.
> - **HNSW:** cách tổ chức các vector thành đồ thị nhiều tầng, mỗi điểm nối với các điểm gần nó. Khi tìm thì đi theo cạnh từ tầng trên xuống, nên chỉ phải so với rất ít điểm.
> - **M, efSearch, efConstruction:** M là số cạnh mỗi điểm. efSearch là số ứng viên giữ lại khi tìm, lớn thì chính xác hơn nhưng chậm hơn. efConstruction là số ứng viên khi dựng đồ thị.
> - **Recall@10:** trong 10 kết quả trả về, bao nhiêu phần trăm nằm trong 10 kết quả đúng của Exact KNN. 0,974 nghĩa là trung bình đúng khoảng 9,7 trên 10.
> - **Ground truth float64:** tính đáp án chuẩn bằng số thực độ chính xác cao, tránh sai số làm tròn của float32 khi các vector rất gần nhau.

**Chuyển ý:** “Song song với benchmark, nhóm có phần bản đồ và Dashboard cho Hàng Xanh.”

## Slide 7 — 6. Case study Hàng Xanh và Dashboard

“Đồ thị Hàng Xanh có 20 nút và 37 cạnh có hướng, trong đó 9 cạnh một chiều. Bộ kiểm tra GIS đạt 19 trên 20 tiêu chí, không có lỗi. Có một cảnh báo ở nút HX_20 nằm hơi ngoài bán kính 1 km, nhóm giữ lại để không làm đứt trục Xô Viết Nghệ Tĩnh.

Dữ liệu thời tiết gồm 90 ngày, có 898 giờ mưa. Trên Dashboard, thời tiết chỉ là bối cảnh cho bản đồ.

Dashboard có 4 trang: Tổng quan, GIS và thời tiết, Benchmark và LSH/ANN. Nếu thầy muốn, nhóm có thể mở ứng dụng để minh họa.”

> **Thuật ngữ trên slide này**
>
> - **GIS:** hệ thống thông tin địa lý, làm việc với dữ liệu gắn tọa độ trên bản đồ.
> - **Đồ thị có hướng:** nút là giao lộ, cạnh là đoạn đường có chiều đi. Đường hai chiều được tính là hai cạnh ngược nhau.
> - **Ma trận kề Gaussian:** bảng cho biết mỗi cặp nút "gần" nhau tới đâu. Giá trị tính từ khoảng cách, càng xa càng nhỏ, độ rộng điều chỉnh bằng σ (ở đây 626,83 m). Cặp quá xa thì gán 0.
> - **Streamlit:** thư viện Python để làm trang web xem dữ liệu nhanh, không cần viết HTML.
> - **Dashboard:** trang tổng hợp biểu đồ, bảng và bản đồ để xem kết quả ở một chỗ.

**Chuyển ý:** “Cuối cùng là tiến độ và hai câu hỏi xin thầy góp ý.”

## Slide 8 — 7. Tiến độ, kế hoạch và câu hỏi xin góp ý

“Về tiến độ, nhóm đã xong phần dữ liệu và làm sạch, benchmark Pandas với PySpark, so sánh KNN, LSH và HNSW ở quy mô 16,9 triệu vector, cùng bản đồ GIS và Dashboard.

Còn lại hai tuần. Tuần 8 nhóm so sánh dữ liệu thô với dữ liệu sạch và chốt Chương 3. Tuần 9 là báo cáo, slide và video, nộp trước 20/12.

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
