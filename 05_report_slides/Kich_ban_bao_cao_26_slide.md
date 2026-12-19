# KỊCH BẢN THUYẾT TRÌNH CUỐI KỲ — 26 SLIDE (NHÓM 11)

> **Cập nhật:** `19/12/2026` — số liệu lấy từ speaker notes của 26 slide, báo cáo Word/PDF (65 trang), Dashboard và mã nguồn.  
> **Deck nguồn:** [Slide Báo cáo Đồ án - Nhóm 11.pptx](<../Nộp đồ án cuối kỳ - Nhóm 11/02 Trình bày/Slide Báo cáo Đồ án - Nhóm 11.pptx>) (`26 slide`, chuẩn `25–30 slide`).  
> **Tệp video đích:** `Nộp đồ án cuối kỳ - Nhóm 11/02 Trình bày/Video Trình bày Đồ án - Nhóm 11.mp4`.  
> **Thời lượng mục tiêu:** **`21 – 24 phút`** (nằm an toàn trong chuẩn `20 – 30 phút` của sheet `YeuCau`).  
> **Bắt buộc:** **4/4 thành viên** trực tiếp thuyết trình phần được phân công, giải thích hình/bảng bằng lời của mình, **không đọc nguyên văn kịch bản**, và mỗi con số đọc ra phải khớp với chữ đang hiện trên slide.

---

## I. PHÂN CÔNG & MỐC THỜI GIAN CHUẨN (4 THÀNH VIÊN — 26 SLIDE)

| Mốc dự kiến | Slide | Người trình bày | MSSV | Số slide | Trọng tâm nội dung |
| :---: | :---: | :--- | :---: | :---: | :--- |
| **00:00 – 04:45** | **1 – 7** | **Trần Hoàng Hôn** | `26410046` | 7 | Bìa, bố cục, mở đầu (3 KPI), mục tiêu & phạm vi không dự báo sâu, 5V Big Data, khảo sát [1]–[5], 3 khoảng trống & kiến trúc 3 tầng Hình 1.1 |
| **04:45 – 05:45** | **8** | **Nguyễn Duy Khang** | `26410055` | 1 | Kiến trúc lưu trữ Parquet (`TIMESTAMP_NTZ`, `year_month`, RLE) và Apache Spark (Catalyst/AQE/Tungsten) |
| **05:45 – 08:25** | **9 – 11** | **Phạm Thành Trung** | `26410141` | 3 | Quy trình GIGO 4 bước & nội suy có chặn ($\le 15$ phút); OLS & 4 điều kiện đồng bộ không–thời gian; đồ thị Hàng Xanh UTM 48N & nhân Gaussian $W$ |
| **08:25 – 11:05** | **12 – 14** | **Nguyễn Duy Khang** | `26410055` | 3 | Exact KNN 12D (`span = 55 phút`) & sửa lỗi `float32`; LSH $p$-ổn định & giới hạn Spark BRP ($K=1$); lý thuyết FAISS IVF-Flat, IVF-PQ & HNSW |
| **11:05 – 11:50** | **15** | **Phạm Thành Trung** | `26410141` | 1 | Tổng quan 4 nguồn dữ liệu thực nghiệm (Bảng 3.1: METR-LA, PEMS-BAY, Hàng Xanh, Open-Meteo) |
| **11:50 – 12:45** | **16** | **Vũ Văn Duy** | `26410031` | 1 | 3 cấu hình phần cứng đo kiểm, Spark Tuning `48` partitions & giải pháp Parquet trung gian |
| **12:45 – 13:45** | **17** | **Phạm Thành Trung** | `26410141` | 1 | Kịch bản 1 — Kiểm toán 24,03M ô thô (`8,11%` số `0.0`) & kết quả làm sạch GIGO khớp 532/532 cảm biến |
| **13:45 – 14:45** | **18** | **Vũ Văn Duy** | `26410031` | 1 | Kịch bản 2 — Đối chứng Pandas vs. PySpark (`1M–16,94M`, lượt `2befd6f5`, điểm đảo chiều 10M & `mem_limit`) |
| **14:45 – 16:55** | **19 – 20** | **Nguyễn Duy Khang** | `26410055` | 2 | Kịch bản 3 chính (`stride=1`: 6,28M & 16,92M, HNSW nhanh 113×–158×) & Kịch bản 3 mở rộng (`stride=12`: IVF-Flat, IVF-PQ đo `fp64`, `+graph 24D`, `calib=True`) |
| **16:55 – 17:50** | **21** | **Phạm Thành Trung** | `26410141` | 1 | Kịch bản 4 — Kiểm định GIS Hàng Xanh (`19/20 PASS`, nền OSM) & thống kê 90 ngày mưa Open-Meteo |
| **17:50 – 20:15** | **22 – 24** | **Vũ Văn Duy** | `26410031` | 3 | Web Dashboard 4 trang Streamlit/Folium (nền OSM, AppTest 4/4 PASS); Kết luận 5/5 mục tiêu; 3 Hạn chế & 3 Hướng phát triển |
| **20:15 – 20:35** | **25** | **Trần Hoàng Hôn** | `26410046` | 1 | Danh mục 20 Tài liệu tham khảo chuẩn IEEE ([1]–[15] công trình + [16]–[20] nguồn dữ liệu & công nghệ) |
| **20:35 – 21:00** | **26** | **Vũ Văn Duy** | `26410031` | 1 | Cảm ơn GVHD TS. Hà Minh Tân và kết thúc phần trình bày |

**Phân bổ tổng:** Trần Hoàng Hôn **8 slide** (`1–7, 25`) · Nguyễn Duy Khang **6 slide** (`8, 12–14, 19–20`) · Phạm Thành Trung **6 slide** (`9–11, 15, 17, 21`) · Vũ Văn Duy **6 slide** (`16, 18, 22–24, 26`).

---

## II. NGUYÊN TẮC KHI NÓI

1. **Trả lời 3 câu hỏi trọng tâm ngay ở Slide 3–4:**
   - **Đầu vào:** Chuỗi vận tốc 5 phút của `METR-LA` (`7.094.304` dòng, 207 cảm biến) và `PEMS-BAY` (`16.937.700` dòng, 325 cảm biến) lưu Parquet phân vùng `year_month`, gom thành cửa sổ trượt 12 bước (`60 phút`, bắt buộc `span = 55 phút`).
   - **Đầu ra:** Top-`10` cửa sổ lịch sử tương tự gần nhất cùng bộ chỉ số định lượng (`Wall-clock Time`, `Peak RSS`, `Recall@10`, độ trễ truy vấn `ms`, dung lượng chỉ mục `MiB`).
   - **Phạm vi mô hình:** Đề tài tập trung vào **pipeline xử lý dữ liệu lớn bằng Apache Spark/Parquet và tìm kiếm tương đồng quy mô lớn (Exact KNN, Spark BRP-LSH, FAISS HNSW/IVF-Flat/IVF-PQ)**; **KHÔNG huấn luyện mô hình học sâu dự báo (ST-GNN/LSTM)** theo đúng định hướng đã thống nhất với GVHD tại Buổi 8.
2. **Nhắc rõ nhãn lượt đo khi đọc số:** luôn nêu rõ `stride=1` (bảng chính `6,28M–16,92M`) tách biệt với `stride=12` (thí nghiệm mở rộng `IVF-Flat / IVF-PQ / +graph 24D / calib=True` và `Spark BRP-LSH`), tách biệt dữ liệu thô và dữ liệu sạch GIGO.
3. **Tách rõ dữ liệu Mỹ và TP.HCM:** đồ thị Hàng Xanh (`OSMnx`) và thời tiết 90 ngày `Open-Meteo` là **case study GIS độc lập**, không ghép OLS với dữ liệu tốc độ California.
4. **Nói rõ giới hạn bằng lời:** Spark chạy `local[*]` trên máy đơn (4–16 CPU), `Spark BRP-LSH` chỉ có khuếch đại OR (`K=1`) và chỉ đo tới `stride=12`, chưa có dữ liệu tốc độ 5 phút cùng kỳ tại Hàng Xanh để ước lượng OLS.

---

## III. BẢNG CÁCH ĐỌC THUẬT NGỮ KHÔNG PHẢI TIẾNG VIỆT

> Cách đọc phiên âm gần đúng để nói cho trôi; không cần đọc chuẩn tiếng Anh. Thống nhất cả 4 thành viên dùng cùng một cách đọc. Với ký hiệu và số, đọc theo cột "Cách đọc".

| Thuật ngữ | Cách đọc | Ghi chú |
| :--- | :--- | :--- |
| Big Data | "biếc đây-ta" | |
| Apache Spark / PySpark | "a-pa-chi spác" / "pai-spác" | |
| Parquet | "pác-kê" | |
| Pandas | "pan-đớt" | |
| Snappy | "sờ-náp-pi" | |
| `TIMESTAMP_NTZ` | "tai-sờ-tem, en-ti-dét" | Có thể nói "kiểu thời gian không múi giờ" |
| `year_month` | "i-ơ, mân" | Có thể nói "phân vùng theo năm-tháng" |
| RLE | "a-eo-i" | Mã hóa lặp |
| Catalyst / AQE / Tungsten | "ca-ta-lít" / "ây-kiu-i" / "tăng-sờ-tần" | |
| Apache Arrow | "a-pa-chi ar-rô" | |
| `local[*]` | "lô-cồ, sao" | |
| JVM / DAG / RAM / CPU | "dê-vê-em" / "đác" / "ram" / "xi-pi-diu" | |
| Peak RSS | "pích a-ét-ét" | Đỉnh bộ nhớ thực tế |
| Wall-clock Time | "woa-clốc tai-m" | Thời gian thực |
| OOM / `mem_limit` | "âu-âu-em" / "mem lim-mít" | |
| GIGO | "gi-gô" | "rác vào, rác ra" |
| OLS | "âu-eo-ét" | Bình phương nhỏ nhất |
| KNN / Exact KNN | "ca-en-en" / "ek-zắc ca-en-en" | |
| LSH | "eo-ét-hát" | |
| BRP-LSH | "bê-a-pê, eo-ét-hát" | |
| ANN | "ây-en-en" | |
| FAISS | "phai-ts" (như "face") | |
| HNSW | "hát-en-ét-đáp-liu" | Có thể nói "chỉ mục HNSW" |
| IVF-Flat / IVF-PQ | "ai-vi-ép phờ-lát" / "ai-vi-ép pi-kiu" | |
| `n_probe` / `n_list` | "en-prốp" / "en-lít" | |
| `efConstruction` / `efSearch` | "i-ép con-struc-sần" / "i-ép sơ-ch" | |
| Recall@10 | "ri-côn át mười" | |
| stride | "sờ-trai" | `stride=1`: "sờ-trai bằng một" |
| temporal split | "tem-po-rồ sờ-plít" | Chia theo thời gian |
| float32 / float64 / fp64 | "phờ-lốt ba mươi hai" / "sáu mươi tư" / "ép-pi sáu mươi tư" | |
| `refine_fp64` | "ri-phai-n, ép-pi sáu mươi tư" | |
| METR-LA | "mét-tơ, eo-ây" | |
| PEMS-BAY | "pem-s, bây" | |
| OSMnx / OpenStreetMap | "ô-ét-em-en-ích" / "âu-pần strít-map" | |
| Open-Meteo | "âu-pần mê-tê-ô" | |
| UTM 48N | "diu-ti-em bốn mươi tám en" | |
| Dijkstra | "đai-xờ-tra" | |
| Gaussian | "gau-xi-an" | |
| DCRNN / ST-GNN / LSTM | "đi-xi-a-en-en" / "ét-ti-gi-en-en" / "eo-ét-ti-em" | |
| DST | "đi-ét-ti" | Giờ mùa hè |
| IEEE | "ai-ba-i" | |
| SHA-256 | "sa hai trăm năm mươi sáu" | |
| Streamlit / Folium | "sờ-trim-lít" / "phô-li-um" | |
| AppTest | "áp-test" | |
| Kafka / YARN / Kubernetes | "ca-ph-ca" / "da-n" / "ku-be-nê-tít" | |
| ms / MiB / GB | "mi-li-giây" / "mê-bi-bai" / "ghi-ga-bai" | |
| WARN / PASS / FAIL | "oa-n" / "pát" / "phêu" | Có thể nói "cảnh báo / đạt / lỗi" |

---

## IV. LỜI DẪN CHI TIẾT THEO TỪNG SLIDE (26 SLIDE)

### Phần 1: Mở đầu, 5V Big Data & Kiến trúc hệ thống — Trần Hoàng Hôn (`00:00 – 04:45`)

- **Slide 1 — Trang bìa (`00:00 – 00:20`):** Kính chào thầy Hà Minh Tân. Em là Trần Hoàng Hôn, đại diện Nhóm 11 gồm 4 thành viên: Trần Hoàng Hôn, Nguyễn Duy Khang, Phạm Thành Trung và Vũ Văn Duy. Hôm nay nhóm xin trình bày đồ án môn Phân tích dữ liệu lớn: *Pipeline xử lý dữ liệu lớn đồ thị giao thông bằng Apache Spark & LSH/ANN trên tập METR-LA, PEMS-BAY và case study TP.HCM*.
- **Slide 2 — Nội dung trình bày (`00:20 – 00:40`):** Bài trình bày gồm 4 phần chính: Mở đầu và kiến trúc hệ thống; Phương pháp áp dụng; Thực nghiệm 4 kịch bản cùng Web Dashboard; và Kết luận, hạn chế cùng hướng phát triển. Cả 4 thành viên sẽ lần lượt báo cáo các phân hệ mình trực tiếp xây dựng.
- **Slide 3 — Mở đầu và lý do chọn đề tài (`00:40 – 01:30`):** Bối cảnh giao thông thông minh (ITS) sinh ra hàng chục triệu bản ghi vận tốc mỗi 5 phút. Qua khảo sát trực tiếp dữ liệu, nhóm chỉ ra 3 thách thức định lượng: thứ nhất, `8,11%` ô tốc độ trên METR-LA bị gắn giá trị `0.0` do mất tín hiệu cảm biến; thứ hai, ở quy mô `16,94 triệu` dòng của PEMS-BAY, phép tính trượt `rolling` trên Pandas vượt giới hạn RAM của máy đơn; và thứ ba, tìm kiếm vét cạn Exact KNN trên `16,92 triệu` vector tốn tới `81,67 ms` mỗi truy vấn. Đầu vào của hệ thống là chuỗi vận tốc 5 phút dạng Parquet gom thành vector 1 giờ; đầu ra là 10 cửa sổ lịch sử tương tự gần nhất cùng bộ đo hiệu năng.
- **Slide 4 — Mục tiêu và phạm vi thực hiện (`01:30 – 02:20`):** Nhóm triển khai 5 mục tiêu: chuẩn hóa lưu trữ Parquet/Spark; kiểm toán và làm sạch GIGO; đối chứng hiệu năng Pandas và PySpark từ `1M` đến `16,94M` dòng; đánh giá tìm kiếm tương đồng đa phương pháp; và xây dựng case study GIS Hàng Xanh kèm Dashboard 4 trang. Về phạm vi đã thống nhất với thầy tại Buổi 8: đề tài tập trung trọn vẹn vào pipeline Big Data và tìm kiếm tương đồng, **không huấn luyện mô hình học sâu dự báo như ST-GNN hay LSTM**, mà bàn giao tập Parquet sạch cùng ma trận trọng số $W$ sẵn sàng cho giai đoạn dự báo tiếp theo.
- **Slide 5 — Đặc trưng 5V Big Data (`02:20 – 03:05`):** Gắn từng chữ V với số đo thực tế: *Volume* `24.032.004` bản ghi tốc độ 5 phút (`16,94M` PEMS-BAY và `7,09M` METR-LA); *Velocity* nhịp lấy mẫu liên tục 5 phút và yêu cầu phản hồi truy vấn tương đồng dưới `1 ms`; *Variety* kết hợp 4 loại nguồn gồm bảng tốc độ, đồ thị đường bộ `OSMnx`, ma trận kề `pickle` và thời tiết `Open-Meteo`; *Veracity* với `575.302` ô `0.0` và `1.389` điểm bất thường cần làm sạch GIGO; *Value* là truy hồi mẫu ùn tắc lịch sử nhanh và cung cấp tập sạch đáng tin cậy.
- **Slide 6 — Khảo sát nghiên cứu và công nghệ liên quan (`03:05 – 03:50`):** Điểm nhanh 5 công trình nền tảng `[1]–[5]` trên bảng đối chiếu: DCRNN của Li et al. định chuẩn đồ thị giao thông METR-LA/PEMS-BAY; Apache Spark và Spark SQL của Zaharia và Armbrust giải quyết xử lý phân tán và nén cột Parquet; FAISS của Johnson et al. cùng HNSW của Malkov & Yashunin giải quyết truy vấn láng giềng gần đúng; OSMnx của Boeing cung cấp đồ thị đường bộ có hướng. Nhóm kế thừa nền tảng này chứ không huấn luyện lại DCRNN.
- **Slide 7 — Khoảng trống nghiên cứu và kiến trúc hệ thống (`03:50 – 04:45`):** Chỉ ra 3 khoảng trống nhóm giải quyết và đi qua sơ đồ kiến trúc 3 tầng Hình 1.1: Tầng 1 thu thập & chuẩn hóa Parquet 6 cột; Tầng 2 làm sạch GIGO và tinh chỉnh PySpark; Tầng 3 tách bạch hoàn toàn nhánh **3A** (Benchmark & LSH/ANN trên dữ liệu California) và nhánh **3B** (Case study đồ thị Hàng Xanh + thời tiết Open-Meteo tại TP.HCM), tất cả hội tụ vào Web Dashboard. Tiếp theo, xin mời bạn **Nguyễn Duy Khang** trình bày kiến trúc Parquet và Apache Spark.

---

### Phần 2: Phương pháp áp dụng — Khang & Trung (`04:45 – 11:05`)

- **Slide 8 — Kiến trúc lưu trữ Parquet và Apache Spark | Nguyễn Duy Khang (`04:45 – 05:45`):** Giải thích lý do chọn Parquet nén Snappy phân vùng `year_month` với kiểu `TIMESTAMP_NTZ` không phụ thuộc múi giờ. Chỉ rõ mẹo sắp xếp khóa `(timestamp, sensor_id)` để tận dụng mã hóa lặp RLE, nén METR-LA từ `69,4 MiB` xuống chỉ `9,8 MiB` (trong khi đảo khóa tăng gấp đôi lên `20,9 MiB`). Ở tầng tính toán, Spark kết hợp bộ tối ưu Catalyst, AQE và quản lý bộ nhớ ngoài heap Tungsten cùng cầu nối Apache Arrow. Lưu ý các phép đo được tiến hành trên `local[*]`, và giải pháp Parquet trung gian giúp giảm `34%` RAM khi xuất ma trận vector. Tiếp theo mời bạn **Phạm Thành Trung** trình bày quy trình GIGO, OLS và đồ thị.
- **Slide 9 — Nguyên lý GIGO và nội suy tuyến tính có chặn | Phạm Thành Trung (`05:45 – 06:40`):** Trình bày lưu đồ 4 bước làm sạch trên PySpark: giữ nguyên lưới 5 phút `TIMESTAMP_NTZ`; đánh dấu các điểm mất tín hiệu (`speed = 0.0`, `null/NaN` hoặc vượt ngoài dải vật lý `[0, 80]` mph); chỉ nội suy tuyến tính đối với các đoạn thiếu ngắn tối đa `3` bước (`≤ 15 phút`, hai mốc neo cách nhau `≤ 20 phút`); các đoạn mất tín hiệu dài hơn bị loại bỏ thay vì nội suy bừa để tránh bóp méo phân phối. Nhấn mạnh không lọc ngoại lai theo IQR vì vận tốc thấp `1–15 mph` là ùn tắc thật chứ không phải nhiễu.
- **Slide 10 — Hồi quy OLS và nguyên tắc đồng bộ không–thời gian | Phạm Thành Trung (`06:40 – 07:30`):** Nêu công thức ước lượng OLS $\hat{\beta} = (X^T X)^{-1} X^T y$ và 4 điều kiện bắt buộc để phép hồi quy mưa–vận tốc có nghĩa khoa học: cùng địa bàn địa lý, cùng khung thời gian, cùng múi giờ và cùng bước lấy mẫu. Nhấn mạnh kỷ luật khoa học của nhóm: tuyệt đối **không** ghép thời tiết Hàng Xanh năm 2026 với vận tốc đường cao tốc California năm 2012/2017; vì chưa có chuỗi vận tốc thực địa cùng kỳ tại Hàng Xanh nên phần thời tiết chỉ dùng làm bối cảnh GIS.
- **Slide 11 — Biểu diễn đồ thị không–thời gian và ma trận Gaussian | Phạm Thành Trung (`07:30 – 08:25`):** Giải thích mô hình đồ thị có hướng $G=(V, E, W)$ trên hệ tọa độ phẳng UTM 48N cho khu vực Ngã tư Hàng Xanh gồm `20` nút giao (`HX_01` đến `HX_20`) và `37` cung đường (`28` cung 2 chiều và `9` cung 1 chiều, tổng chiều dài `12.706,71 m`). Từ `343` đường đi ngắn nhất Dijkstra hữu hạn ($\mu = 1.257,44\text{ m}$, $\sigma = 626,83\text{ m}$), áp dụng nhân Gaussian ngưỡng cắt cho ra ma trận trọng số $W$ có `33,8%` phần tử khác 0 như trên Hình 2.1. Tiếp theo xin mời bạn **Nguyễn Duy Khang** trình bày các thuật toán tìm kiếm tương đồng.
- **Slide 12 — Tìm kiếm vét cạn Exact KNN và khắc phục float32 | Nguyễn Duy Khang (`08:25 – 09:20`):** Mỗi cửa sổ trượt 60 phút gồm `12` bước liên tiếp của một cảm biến là một vector 12 chiều, bắt buộc điều kiện `end_ts - start_ts = 55 phút` để không bắc cầu qua khoảng thiếu hay giờ mùa hè DST. Exact KNN có độ phức tạp $O(N \cdot d)$ mỗi truy vấn nên dùng làm chuẩn vàng tính `Recall@10`. Lưu ý một lỗi kỹ thuật nhóm đã gặp: công thức rút gọn bình phương trên `IndexFlatL2` dạng `float32` gây triệt tiêu số học khi nhiều cảm biến cùng giữ tốc độ cao `65–70 mph`; nhóm khắc phục bằng 3 bước: tính chuẩn vàng bằng `float64`, dịch tâm `center()` trước khi lập chỉ mục và tinh lọc khoảng cách `refine_fp64`.
- **Slide 13 — Băm LSH và giới hạn cài đặt Spark BRP | Nguyễn Duy Khang (`09:20 – 10:15`):** Trình bày hàm băm $p$-ổn định của Datar et al. và cơ chế khuếch đại AND/OR của Gionis et al. Chỉ ra nguyên nhân cốt lõi khiến `Spark BucketedRandomProjectionLSH` kém hiệu quả trên 12 chiều: Spark MLlib chỉ hỗ trợ khuếch đại OR với `K = 1` (chỉ cần trùng 1 trong $L$ bảng băm đã bị giữ lại thành ứng viên), dẫn đến tỷ lệ ứng viên vọt lên `82%–97%` và mỗi truy vấn sinh một Spark job riêng trên JVM.
- **Slide 14 — Tìm kiếm ANN với FAISS (IVF-PQ và HNSW) | Nguyễn Duy Khang (`10:15 – 11:05`):** So sánh trực tiếp 4 phương pháp theo Bảng 2.3: Exact KNN chính xác tuyệt đối nhưng tuyến tính theo $N$; Spark BRP-LSH phân tán nhưng dư thừa ứng viên ở 12D; FAISS IVF-Flat/IVF-PQ phân vùng Voronoi theo `n_list`, chỉ quét `n_probe` ô và nén lượng tử tích `m` đoạn 8-bit rất tiết kiệm RAM; còn FAISS HNSW dựng đồ thị thế giới nhỏ đa tầng (`M`, `efConstruction`, `efSearch`) cho độ trễ tiệm cận $O(\log N)$ và Recall rất cao nhưng tốn RAM hơn cho các danh sách kề. Chuyển sang Phần 3 Thực nghiệm, xin mời bạn **Phạm Thành Trung** giới thiệu 4 nguồn dữ liệu.

---

### Phần 3: Thực nghiệm 4 Kịch bản & Web Dashboard — Trung, Duy, Khang (`11:05 – 18:40`)

- **Slide 15 — Tổng quan bốn nguồn dữ liệu thực nghiệm | Phạm Thành Trung (`11:05 – 11:50`):** Tóm tắt Bảng 3.1: `METR-LA` (`7.094.304` dòng, 207 cảm biến) nén từ `69,4 MiB` CSV xuống `9,8 MiB` Parquet (`7,11×`); `PEMS-BAY` (`16.937.700` dòng, 325 cảm biến) nén từ `81,8 MiB` CSV xuống `25,4 MiB` Parquet (`3,22×`); mạng đường Hàng Xanh gồm `20` nút, `37` cung; và thời tiết Open-Meteo `90` ngày (`2.160` giờ). Một lần nữa nhấn mạnh tách bạch hoàn toàn dữ liệu Mỹ (`TIMESTAMP_NTZ`) và TP.HCM (`UTC+7`). Tiếp theo mời bạn **Vũ Văn Duy** trình bày môi trường và Spark Tuning.
- **Slide 16 — Môi trường thực thi và tinh chỉnh Spark Tuning | Vũ Văn Duy (`11:50 – 12:45`):** Giới thiệu 3 cấu hình phần cứng đo kiểm tách biệt (không trộn lẫn kết quả giữa các máy): `aarch64` 4 CPU / `3,82 GB` RAM cho Kịch bản 2; VM Ubuntu `x86_64` 6 vCPU / `15,6 GiB` RAM cho Spark Tuning và Kịch bản 3 `stride=1`; máy `x86_64` 16 CPU / `15,69 GB` RAM cho Kịch bản 3 mở rộng `stride=12`. Khi quét tham số Spark Tuning trên `16,94M` dòng (Hình 3.1), cấu hình `48` shuffle partitions kết hợp AQE và Kryo giảm `25%` thời gian xuất dữ liệu và `34%` RAM; đặc biệt cơ chế ghi Parquet trung gian giải quyết triệt để lỗi tràn Heap JVM khi xuất trọn `16,92 triệu` vector. Mời **Phạm Thành Trung** trình bày Kịch bản 1.
- **Slide 17 — Kịch bản 1 — Kiểm toán và làm sạch GIGO | Phạm Thành Trung (`12:45 – 13:45`):** Trên `24,03 triệu` ô dữ liệu thô, `METR-LA` có `575.302` ô `0.0` (`8,11%`), dồn nhiều nhất vào lúc `00:00` (Hình 3.2a). `PEMS-BAY` gần như sạch, chỉ có `521` ô `0.0` và 1 giờ lệch do đổi giờ mùa hè. Sau làm sạch, `METR-LA` còn `6.543.256` dòng và `PEMS-BAY` còn `16.937.179` dòng; các con số nội suy, loại bỏ và khoảng trống xem trên slide. Script `verify_gate_a.py` đối chiếu khớp `532/532` cảm biến. Mời **Vũ Văn Duy** trình bày Kịch bản 2.
- **Slide 18 — Kịch bản 2 — Đối chứng Pandas và PySpark (1M–17M) | Vũ Văn Duy (`13:45 – 14:45`):** Đây là lượt đo `2befd6f5` trên PEMS-BAY từ `1M` đến `16,94M` dòng, máy `aarch64` 4 CPU / `3,82 GB` RAM. Ở `1M–5M` dòng, Pandas nhanh hơn vì Spark mất khoảng `3,08 s` khởi động JVM. Đến `10M` dòng, PySpark bắt đầu nhanh hơn (`GroupBy` `1,40×`, `Rolling` `1,03×`) và dùng ít RAM hơn. Ở `16,94M` dòng với tác vụ `rolling 60 phút`, Pandas dừng do `mem_limit`, còn PySpark chạy xong trong `4,179 s` (Hình 3.3 và 3.4). Cần nói rõ ngưỡng này phụ thuộc RAM của máy đơn. Mời **Nguyễn Duy Khang** trình bày Kịch bản 3.
- **Slide 19 — Kịch bản 3 — Exact KNN, Spark LSH và FAISS HNSW | Nguyễn Duy Khang (`14:45 – 15:55`):** Đây là phép đo chính với `stride=1`, `k=10`, `200` truy vấn. Trên `6,28 triệu` vector METR-LA, FAISS HNSW có độ trễ `0,204 ms`, `Recall@10 = 0,9965`, nhanh hơn Exact KNN khoảng `113×`. Trên `16,92 triệu` vector PEMS-BAY, HNSW đạt `0,516 ms`, `Recall@10 = 0,9740`, nhanh hơn khoảng `158×` (Hình 3.7). Trên dữ liệu đã làm sạch, Recall vẫn ở mức `0,99` trở lên. Spark BRP-LSH chỉ đo được ở `stride=12` (Hình 3.6) vì muốn Recall từ `0,90` trở lên thì phải giữ lại hơn một nửa số ứng viên.
- **Slide 20 — Kịch bản 3 mở rộng — IVF và đồ thị 24D | Nguyễn Duy Khang (`15:55 – 16:55`):** Thí nghiệm này tách riêng khỏi bảng chính: `stride=12`, dữ liệu sạch, chia tập theo thời gian (`temporal split`) và dùng `50` truy vấn hiệu chỉnh riêng (`--calib-queries 50`), chạy trên máy `x86_64` 16 CPU. Kết quả có 3 điểm chính:
  1. IVF-Flat (`n_probe = 16`) đạt `Recall@10 = 0,9970` trong `0,268 ms`, chỉ mục `66,38 MiB`, nhỏ hơn HNSW khoảng `5,7×`.
  2. IVF-PQ nén chỉ mục xuống `14,28 MiB`, nhưng Recall tính theo khoảng cách `float64` thật chỉ đạt `0,5950` (12D) và `0,3750` (24D).
  3. Thêm đặc trưng đồ thị (`+graph 24D`) giúp HNSW đạt `Recall@10 = 0,9950` trong `0,130 ms`, RAM tăng khoảng `15%`. Tiếp theo mời bạn Phạm Thành Trung trình bày Kịch bản 4.
- **Slide 21 — Kịch bản 4 — Đồ thị Hàng Xanh và thời tiết | Phạm Thành Trung (`16:55 – 17:50`):** Trình bày kết quả kiểm định GIS tự động (`--strict`) trên lớp nền bản đồ OpenStreetMap (Hình 3.9): đạt **`19/20 PASS`, `0 FAIL`**, chỉ có `1 WARN` ở nút biên `HX_20` cách tâm khoảng `1,12 km` vượt nhẹ bán kính trích `1.000 m`; toàn bộ `9` cung một chiều khớp đúng phân luồng thực địa Đinh Bộ Lĩnh, Xô Viết Nghệ Tĩnh và Điện Biên Phủ. Bên phải là phân bố thời tiết Open-Meteo `90` ngày (`08–11/2026`, Hình 3.2b): `898/2.160` giờ có mưa (`88/90` ngày, tổng `696,5 mm`, nhiệt độ TB `27,81°C`), mưa tập trung vào khung giờ chiều `13h–17h` trùng cao điểm tan tầm. Nhắc lại: phần này là bối cảnh GIS độc lập, không chạy OLS chéo vùng. Mời bạn **Vũ Văn Duy** trình bày Dashboard và Kết luận.
- **Slide 22 — Web Dashboard tương tác Streamlit và Folium | Vũ Văn Duy (`17:50 – 18:40`):** Giới thiệu ứng dụng Web Dashboard 4 trang (`04_hcm_dashboard/app.py`): Tổng quan pipeline, Bản đồ GIS Hàng Xanh/METR-LA kèm thời tiết Open-Meteo, Benchmark Explorer (hiển thị mặc định lượt chuẩn `2befd6f5`) và LSH/ANN Explorer (đầy đủ 6 phương pháp kể cả `IVF-Flat`, `IVF-PQ` và `+graph 24D`). Toàn bộ thẻ chỉ số và biểu đồ nạp động từ CSV thực nghiệm, hiển thị tường minh trạng thái `mem_limit`/`skipped`, đã có đầy đủ lớp nền bản đồ OpenStreetMap và vượt qua kiểm thử tự động `Streamlit AppTest 4/4` trang PASS.

---

### Phần 4: Kết luận, Hạn chế & Tài liệu tham khảo — Duy & Hôn (`18:40 – 21:00`)

- **Slide 23 — Kết luận tổng hợp và đối chiếu 5 mục tiêu | Vũ Văn Duy (`18:40 – 19:30`):** Đối chiếu nhanh Bảng 4.1 khẳng định hoàn thành **5/5 mục tiêu**: (1) Parquet nén `7,11×` và `3,22×`, Spark Tuning giảm `31–40%` RAM; (2) GIGO kiểm toán `24,03M` ô khớp `532/532` cảm biến; (3) Benchmark Pandas vs. PySpark chỉ rõ điểm đảo chiều `10M` và vượt `mem_limit` ở `16,94M`; (4) FAISS HNSW nhanh `113×–158×` với Recall `0,974–0,998` và IVF-Flat gọn RAM `5,7×`; (5) Case study Hàng Xanh `19/20 PASS` và Dashboard `AppTest 4/4 PASS`. Số liệu được đối chiếu giữa mã nguồn, CSV, báo cáo, Dashboard và slide.
- **Slide 24 — Hạn chế hiện tại và hướng phát triển tiếp theo | Vũ Văn Duy (`19:30 – 20:15`):** Nhóm nêu 3 hạn chế đi kèm 3 hướng mở rộng: (1) mới đo trên `local[*]` máy đơn → triển khai lên cụm Spark đa node (YARN/Kubernetes) kết nối Kafka Streaming; (2) Spark BRP-LSH thiếu khuếch đại AND và IVF-PQ nén mạnh làm giảm Recall → nghiên cứu chỉ mục lai `IVF-PQ + IndexRefineFlat` để vừa nén RAM `10×–20×` vừa giữ Recall `> 0,95`; (3) chưa có dữ liệu vận tốc 5 phút công khai đồng kỳ tại Hàng Xanh → tích hợp luồng tốc độ Camera AI/API đô thị để ước lượng OLS chuẩn 4 điều kiện và đưa tập Parquet sạch + ma trận $W$ vào huấn luyện mô hình dự báo ST-GNN. Xin mời trưởng nhóm **Trần Hoàng Hôn** trình bày Tài liệu tham khảo.
- **Slide 25 — Tài liệu tham khảo chính | Trần Hoàng Hôn (`20:15 – 20:35`):** Trình bày danh mục `20` tài liệu tham khảo chuẩn IEEE trên slide, gồm `15` công trình nghiên cứu nền tảng `[1]–[15]` (DCRNN, Spark, FAISS, LSH, HNSW, OSMnx, Spark SQL/Parquet) và `5` nguồn dữ liệu & tài liệu công nghệ chính thức `[16]–[20]` (Zenodo 5146275, Open-Meteo, OpenStreetMap, Apache Parquet và Apache Spark 3.5).
- **Slide 26 — Cảm ơn và Hỏi – Đáp | Vũ Văn Duy (`20:35 – 21:00`):** Thay mặt 4 thành viên Nhóm 11, em xin chân thành cảm ơn TS. Hà Minh Tân đã hướng dẫn và góp ý xuyên suốt quá trình thực hiện đồ án. Nhóm kính chúc thầy sức khỏe và sẵn sàng giải đáp các câu hỏi phản biện của thầy. Em xin trân trọng cảm ơn!

---

## V. CHECKLIST TRƯỚC KHI XUẤT VIDEO TRÌNH BÀY

- [ ] **Đủ 4/4 thành viên** xuất hiện/thuyết trình đúng mốc Slide đã phân công (`Hôn`, `Khang`, `Trung`, `Duy`).
- [ ] **Thời lượng thực tế** nằm trong **`20 – 30 phút`** (mục tiêu `21 – 24 phút`), độ phân giải `1920×1080`, `30 fps`, âm lượng chuẩn `-16 LUFS` (có thể ghép và chuẩn hóa bằng `05_report_slides/video_tools/ghep_video.sh`).
- [ ] **Đặt đúng tên & vị trí lưu:** `Nộp đồ án cuối kỳ - Nhóm 11/02 Trình bày/Video Trình bày Đồ án - Nhóm 11.mp4`.
- [ ] Chạy kiểm chứng cuối bằng `python 05_report_slides/verify_submission_package.py` trước khi tải lên Google Drive.
