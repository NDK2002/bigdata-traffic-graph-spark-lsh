# Kịch bản thuyết trình đồ án

**Nhóm 11 — Phân tích Dữ liệu lớn**<br>
**Thời lượng dự kiến:** 7–8 phút (khoảng 1 phút mỗi slide)

> Kịch bản khớp với bộ slide 8 trang của nhóm.
> Mỗi slide có khung **Thuật ngữ trên slide này** ngay dưới lời nói, để liếc khi cần giải thích. Không cần đọc to.
> Nếu một người trình bày cả bài thì đổi "nhóm" ở câu mở đầu thành "em xin thay mặt nhóm".

## Slide 1 — Trang bìa

“Kính chào thầy Tân và các bạn. Nhóm 11 xin trình bày đồ án: xây dựng pipeline xử lý dữ liệu lớn giao thông bằng Apache Spark, và thử các phương pháp tìm dữ liệu tương tự như LSH và ANN, tức là tìm các đoạn giao thông trong quá khứ giống với đoạn đang xét.

Dữ liệu chính là hai bộ METR-LA và PEMS-BAY của Mỹ. Ngoài ra nhóm có một phần minh họa ở khu vực Hàng Xanh, TP.HCM. Hôm nay nhóm sẽ trình bày dữ liệu, pipeline, các kết quả đã có, và hai câu hỏi mong được thầy góp ý.”

**Chuyển ý:** “Trước tiên là các nguồn dữ liệu.”

## Slide 2 — 1. Đề tài và 4 nguồn dữ liệu

“Đồ án có bốn nguồn dữ liệu, mỗi dòng trong bảng là một nguồn.

Hai dòng đầu là METR-LA và PEMS-BAY, tốc độ xe trên đường cao tốc ở Los Angeles và vùng vịnh San Francisco. Hai bộ này được công bố cùng mô hình DCRNN năm 2018 và nhóm tải từ Zenodo. Cảm biến ghi tốc độ mỗi 5 phút, nên METR-LA có 207 cảm biến nhân 34.272 mốc, khoảng 7,1 triệu dòng. PEMS-BAY có 325 cảm biến, khoảng 16,9 triệu dòng. Sau khi chuyển từ CSV sang Parquet, dung lượng giảm 3 đến 7 lần. Đây là dữ liệu chính để làm sạch, chạy benchmark và tìm kiếm tương tự.

Dòng thứ ba là đồ thị đường quanh ngã tư Hàng Xanh, lấy từ OpenStreetMap bằng thư viện OSMnx: 20 nút giao và 37 cạnh có hướng, tổng khoảng 12,7 km. Từ khoảng cách giữa các nút, nhóm tính ma trận kề Gaussian để biết nút nào gần nút nào.

Dòng cuối là thời tiết 90 ngày ở Hàng Xanh, lấy từ Open-Meteo theo từng giờ, gồm mưa, nhiệt độ, độ ẩm và gió.

Nhóm lưu ý: tốc độ xe là ở California, còn thời tiết là ở TP.HCM. Theo góp ý của thầy, vì chưa có tốc độ xe ở Hàng Xanh cùng thời gian, nhóm không ghép hai nguồn này để chạy hồi quy hay kết luận mưa gây kẹt xe.”

> **Thuật ngữ trên slide này**
>
> - **METR-LA, PEMS-BAY:** hai bộ dữ liệu chuẩn về tốc độ xe trên đường cao tốc. METR-LA đo 4 tháng năm 2012 ở Los Angeles. PEMS-BAY đo 6 tháng năm 2017 ở vùng vịnh San Francisco. Cảm biến gắn dưới mặt đường ghi tốc độ trung bình mỗi 5 phút.
> - **DCRNN:** mô hình học sâu dự báo giao thông trên đồ thị (Li và cộng sự, 2018). Bài báo này công bố kèm hai bộ dữ liệu trên nên chúng thành bộ chuẩn để so sánh.
> - **Zenodo:** kho lưu trữ dữ liệu nghiên cứu mở. "Record 5146275" là mã của bản lưu hai bộ dữ liệu.
> - **Mốc (5 phút) và dòng:** mỗi cảm biến có một giá trị ở mỗi mốc 5 phút. Số dòng = số cảm biến × số mốc, ví dụ 207 × 34.272 = 7.094.304.
> - **CSV → Parquet (7,1×, 3,2×):** cùng dữ liệu, file Parquet nhỏ hơn CSV 7,1 lần với METR-LA và 3,2 lần với PEMS-BAY.
> - **Pipeline:** chuỗi các bước xử lý nối tiếp nhau: tải dữ liệu, chuyển định dạng, làm sạch, phân tích, hiển thị.
> - **OpenStreetMap, OSMnx:** OpenStreetMap là bản đồ mở do cộng đồng đóng góp. OSMnx là thư viện Python lấy mạng lưới đường từ đó thành đồ thị.
> - **HX_01–HX_20:** mã nhóm đặt cho 20 nút giao, HX_01 là ngã tư Hàng Xanh.
> - **12,71 km:** tổng độ dài 37 cạnh có hướng. Đường hai chiều được tính hai lần.
> - **UTM 48N:** hệ tọa độ phẳng tính bằng mét (vùng 48 Bắc, phủ TP.HCM). Dùng để đo khoảng cách dễ hơn kinh độ / vĩ độ.
> - **GraphML:** định dạng file lưu đồ thị (nút, cạnh, thuộc tính), mở được bằng nhiều thư viện.
> - **Ma trận kề Gaussian, σ = 626,83 m:** bảng 20 × 20 cho biết mỗi cặp nút gần nhau tới đâu, giá trị từ 0 đến 1, càng xa càng nhỏ. σ là độ lệch chuẩn của khoảng cách đường đi giữa các cặp nút, dùng làm "độ rộng" của hàm Gaussian. Cặp quá xa thì gán 0.
> - **Open-Meteo Historical Weather API:** dịch vụ miễn phí trả về thời tiết lịch sử theo giờ cho một tọa độ. Số liệu là của cả một ô lưới mô hình, không phải trạm đo tại chỗ.
> - **UTC+7:** giờ Việt Nam.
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
> - **Long-format 6 cột:** mỗi dòng là một giá trị (thời điểm, cảm biến, tốc độ, ...) thay vì mỗi cảm biến một cột. Dễ lọc, dễ gom nhóm và giống nhau giữa hai bộ dữ liệu.
> - **TIMESTAMP_NTZ:** kiểu thời gian không gắn múi giờ. Giữ đúng giờ ghi trong dữ liệu gốc.
> - **DST:** giờ mùa hè ở Mỹ, đồng hồ nhảy 1 tiếng. Nếu đổi múi giờ sai thì sẽ có giờ bị trùng hoặc bị thiếu.
> - **Lưới 5 phút:** chuỗi mốc thời gian cách đều 5 phút của mỗi cảm biến. Xóa dòng sẽ tạo lỗ trên lưới.

**Chuyển ý:** “Tiếp theo là kết quả làm sạch dữ liệu và tinh chỉnh Spark.”

## Slide 4 — 3. Làm sạch GIGO và tinh chỉnh Spark

“Ở dữ liệu thô, METR-LA có khoảng 8,11% giá trị 0. Sau khi làm sạch, nhóm nội suy được hơn 24 nghìn điểm, còn khoảng 551 nghìn dòng không khôi phục được thì loại, còn lại 6,54 triệu dòng. PEMS-BAY gần như sạch, chỉ nội suy 868 điểm và loại 521 dòng.

Nhóm đã kiểm tra lưới 5 phút trên cả 532 cảm biến và xác nhận cửa sổ 12 mốc không nối qua khoảng thiếu hay giờ chuyển DST.

Về Spark, nhóm thay `toPandas()` bằng Parquet trung gian khi xuất vector. Nhờ vậy PEMS-BAY 16,92 triệu vector xuất xong trong khoảng 51 giây, dùng 3.893 MiB.”

> **Thuật ngữ trên slide này**
>
> - **Apache Spark, PySpark:** Spark là hệ thống xử lý dữ liệu lớn, chia dữ liệu thành nhiều phần (partition) và xử lý song song. PySpark là cách dùng Spark bằng Python.
> - **JVM:** máy ảo Java. Spark chạy trên JVM nên mỗi lần chạy phải khởi động nó trước, mất vài giây.
> - **toPandas():** lệnh gom toàn bộ dữ liệu Spark về một bảng Pandas trong RAM. Với hàng chục triệu dòng thì rất tốn RAM, nên nhóm thay bằng ghi ra Parquet rồi đọc lại.
> - **AQE, Kryo:** AQE cho Spark tự chỉnh số partition khi đang chạy. Kryo là cách đóng gói dữ liệu gọn và nhanh hơn mặc định.
> - **Partitions (48):** số phần Spark chia dữ liệu để xử lý song song.
> - **Cấu hình gốc và cấu hình tinh chỉnh:** cấu hình gốc là thiết lập Spark ban đầu của nhóm. Cấu hình tinh chỉnh thêm 48 partitions, AQE và Kryo.
> - **PyArrow, float32:** PyArrow là thư viện đọc ghi Parquet nhanh. float32 là số thực 4 byte, đủ chính xác cho tốc độ xe và tốn nửa RAM so với float64.
> - **Driver 2g:** tiến trình điều khiển của Spark được cấp 2 GB RAM.
> - **vCPU:** nhân CPU ảo của máy ảo.
> - **MB, MiB, GB, GiB:** MB = 1.000.000 byte, MiB = 1.048.576 byte. Số RAM đo bằng psutil là MiB, chênh khoảng 5%.

**Chuyển ý:** “Tiếp theo là benchmark giữa Pandas và PySpark.”

## Slide 5 — 4. Benchmark Pandas vs. PySpark

“Nhóm đo ba tác vụ: đọc dữ liệu, GroupBy theo cảm biến và giờ, và trung bình trượt 60 phút, ở bốn mốc từ 1 triệu đến gần 17 triệu dòng. Mỗi tác vụ chạy 5 lần lấy trung vị, RAM giới hạn ở 3.200 MiB.

Hình bên trái là speedup của từng tác vụ, nằm trên đường gạch "ngang nhau" là PySpark nhanh hơn. Ở 1 triệu dòng, cả ba đường đều nằm dưới, Pandas nhanh hơn 1,8 đến 8,5 lần, vì Spark tốn thời gian khởi động JVM và lập kế hoạch truy vấn.

Ở 10 triệu dòng, PySpark nhanh hơn ở GroupBy khoảng 1,4 lần, còn trung bình trượt thì gần ngang nhau. Hình bên phải là RAM của trung bình trượt. Ở gần 17 triệu dòng, Pandas vượt đường giới hạn 3.200 MiB và bị dừng, là dấu ✕ trên hình, còn PySpark chạy xong trong khoảng 4,2 giây.

Vậy kết luận không phải là Spark luôn nhanh hơn. Trên một máy, Spark chỉ nhanh hơn khoảng 1,3 đến 1,7 lần. Lợi thế chính là vẫn chạy được khi dữ liệu lớn hơn RAM mà Pandas cần.”

> **Thuật ngữ trên slide này**
>
> - **Pandas:** thư viện Python xử lý bảng dữ liệu trên một máy, toàn bộ dữ liệu phải nằm trong RAM.
> - **Benchmark:** chạy cùng một việc bằng nhiều công cụ rồi đo thời gian và RAM để so sánh.
> - **GroupBy:** gom các dòng theo nhóm rồi tính toán, ví dụ tốc độ trung bình theo từng cảm biến và từng giờ.
> - **Rolling mean 60 phút (trung bình trượt):** với mỗi thời điểm, lấy trung bình 12 giá trị 5 phút gần nhất của cùng cảm biến.
> - **Trung vị:** giá trị nằm giữa khi xếp các lần đo theo thứ tự. Ít bị ảnh hưởng bởi một lần chạy bất thường hơn giá trị trung bình.
> - **Speedup:** thời gian Pandas chia thời gian PySpark. Lớn hơn 1 là PySpark nhanh hơn.
> - **Lập kế hoạch truy vấn:** trước khi chạy, Spark dựng một kế hoạch các bước (DAG) rồi tối ưu nó. Việc này tốn thời gian cố định, dữ liệu nhỏ thì thấy rõ.
> - **Giới hạn RAM 3.200 MiB:** nhóm tự đặt để mô phỏng máy yếu. Tiến trình vượt mức này thì bị dừng và ghi là mem_limit.

**Chuyển ý:** “Phần thứ hai là tìm các cửa sổ giao thông giống nhau.”

## Slide 6 — 5. So sánh Exact KNN, Spark LSH và FAISS HNSW

“Bài toán ở slide này là: đầu vào là tốc độ 60 phút gần nhất của một cảm biến, tức 12 giá trị. Đầu ra là 10 đoạn 60 phút trong quá khứ giống nó nhất, đó là chữ k = 10 trong khung "Thiết lập" phía dưới.

Mỗi cảm biến cho một cửa sổ ở mọi mốc 5 phút, nên kho có 6,28 triệu vector ở METR-LA và 16,92 triệu vector ở PEMS-BAY. Nhóm lấy 200 cửa sổ làm truy vấn, dùng Exact KNN tìm 10 đáp án đúng, rồi đo hai cách còn lại tìm đúng được bao nhiêu, gọi là Recall@10, và mất bao lâu. Mỗi cấu hình chạy 3 lần lấy trung vị.

Trên hình, trục ngang là độ trễ, trục dọc là Recall@10, càng lên góc trên bên trái càng tốt. Ngôi sao đỏ là Exact KNN, đúng tuyệt đối nhưng nằm xa bên phải vì chậm. Các đường là FAISS HNSW, con số ghi cạnh mỗi điểm là giá trị efSearch.

Theo thẻ bên phải, ở METR-LA, mỗi truy vấn mất khoảng 0,2 mili giây, nhanh hơn 113 lần, Recall@10 gần 0,997. Ở PEMS-BAY 16,92 triệu vector, mất khoảng 0,5 mili giây, nhanh hơn 158 lần, Recall@10 là 0,974. Tăng efSearch lên 128 thì recall lên 0,992.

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
> - **Ứng viên:** các điểm thuật toán phải tính khoảng cách thật. Tỷ lệ ứng viên càng nhỏ thì càng nhanh. Exact KNN là 100%, HNSW chỉ khoảng 0,01–0,03%.
> - **K = 1:** Spark chỉ dùng một hàm băm cho mỗi bảng, nên không lọc mạnh được. Đây là lý do LSH không giảm ứng viên dưới 50% mà vẫn giữ recall.
> - **refine_fp64:** lấy dư ứng viên rồi tính lại khoảng cách bằng float64 để sắp xếp đúng.
> - **Chỉ mục:** cấu trúc dữ liệu dựng trước để tìm nhanh. 320 byte/vector nghĩa là bộ nhớ tăng đều theo số vector.
> - **RSS:** lượng RAM thật một tiến trình đang chiếm.
> - **Join theo lô:** tìm láng giềng cho cả 200 truy vấn cùng lúc trong một lệnh Spark. Ở 1,41 triệu vector thì tràn bộ nhớ heap của Java hoặc đầy đĩa tạm.
> - **ms:** mili giây, 1 giây = 1.000 ms.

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
> - **Tiêu chí PASS / WARN / FAIL:** các phép kiểm tra tự động trên dữ liệu đồ thị, ví dụ khoảng cách tính lại phải khớp cột trong file, đường hai chiều phải có cạnh ngược. WARN là cần lưu ý nhưng không sai.
> - **Bán kính 1 km:** vùng nhóm lấy đồ thị quanh ngã tư Hàng Xanh. HX_20 nằm hơi ngoài vùng này.
> - **Folium:** thư viện Python vẽ bản đồ tương tác, dùng cho các bản đồ trên Dashboard.

**Chuyển ý:** “Cuối cùng là các kết quả chính và hai câu hỏi xin thầy góp ý.”

## Slide 8 — 7. Kết quả chính và câu hỏi xin góp ý

“Tóm lại, nhóm rút ra bốn ý. Thứ nhất, Spark không nhanh hơn Pandas ở dữ liệu nhỏ, lợi thế của Spark là vẫn chạy được khi dữ liệu vượt RAM. Thứ hai, FAISS HNSW nhanh hơn Exact KNN hơn trăm lần mà vẫn giữ Recall@10 từ 0,97 trở lên ở 6 đến 17 triệu vector. Thứ ba, Spark LSH không lọc được loại dữ liệu 12 chiều này nên không hợp ở quy mô triệu vector. Thứ tư, phần TP.HCM chỉ dùng làm bối cảnh trên bản đồ.

Về so sánh dữ liệu thô và sạch, HNSW (efSearch = 64) trên dữ liệu sạch đạt Recall@10 0,998 với độ trễ 0,213 ms ở METR-LA và 0,990 với 0,490 ms ở PEMS-BAY; làm sạch không làm thay đổi kết luận.

Nhóm xin thầy góp ý hai câu hỏi. Thứ nhất, nhóm chỉ dùng đồ thị Hàng Xanh và thời tiết làm bối cảnh trên bản đồ, không ghép với dữ liệu California để chạy hồi quy. Như vậy đã đạt yêu cầu chưa ạ?

Thứ hai, sau khi làm sạch vẫn còn khoảng thiếu trên lưới 5 phút. Nhóm bỏ các cửa sổ đi qua khoảng thiếu hoặc giờ DST và so thô với sạch trên cùng cấu hình HNSW. Cách này có hợp lý không ạ?

Nhóm xin cảm ơn thầy và các bạn đã lắng nghe.”

## Nếu thầy hỏi thêm

- **Đầu vào và đầu ra của đề tài là gì?** (chỉ vào slide 6) Đầu vào là chuỗi tốc độ 60 phút gần nhất của một cảm biến, gồm 12 giá trị 5 phút. Đầu ra là 10 đoạn giao thông trong quá khứ giống nó nhất, tìm trong kho hàng triệu cửa sổ. Nhóm so sánh ba cách tìm về độ chính xác và tốc độ, và dùng Spark để xử lý khối dữ liệu đó.
- **Nhóm dùng mô hình gì?** (chỉ vào tiêu đề slide 6) Nhóm không làm dự báo nên không huấn luyện mô hình như LSTM hay DCRNN. Đồ án so sánh ba thuật toán tìm láng giềng gần nhất là Exact KNN, Spark LSH và FAISS HNSW, đánh giá bằng Recall@10 và độ trễ truy vấn. DCRNN chỉ là nguồn của bộ dữ liệu (cột "Tải từ đâu" ở slide 2) và cách dựng ma trận kề.
- **Tìm được 10 đoạn giống nhau thì dùng làm gì?** Đó là các "kịch bản" trong quá khứ có diễn biến giống hiện tại. Dùng để tra cứu mẫu ùn tắc tương tự, hoặc sau này làm cơ sở dự báo theo kiểu láng giềng. Đồ án dừng ở bước tìm kiếm.
- **Đánh giá đúng sai bằng cách nào?** (khung thiết lập slide 6: k = 10, 200 truy vấn) Lấy ngẫu nhiên 200 cửa sổ làm truy vấn và bỏ khỏi kho. Exact KNN cho 10 đáp án đúng. Recall@10 của LSH và HNSW là tỷ lệ trùng với 10 đáp án đó.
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

## Câu hỏi dự kiến đào sâu — Đầu vào, xử lý, đầu ra và mô hình

> Mục này giữ nguyên từ `main` (commit `17d6efd`, `30c198f`). Số `0,148 ms` và `Recall@10 = 0,981` ở câu 6 và 8 là lượt đo sơ bộ stride 12 trên 1,41 triệu vector; slide 6 hiện dùng kết quả stride 1 lặp 3 lần (6,28M và 16,92M vector). Khi trả lời, nói rõ đang dùng lượt đo nào.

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
