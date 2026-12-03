# CHƯƠNG 3. TRIỂN KHAI HỆ THỐNG, THỰC NGHIỆM & ĐÁNH GIÁ
## KẾT QUẢ THỰC NGHIỆM TRÊN METR-LA, PEMS-BAY, HỆ THỐNG ĐỐI CHỨNG VÀ CASE STUDY TP.HCM

> **Trạng thái bản thảo:** Phiên bản tổng hợp đầu Tuần 7 (`03/12/2026`). Toàn bộ số liệu dưới đây lấy trực tiếp từ các tệp thực nghiệm đã nghiệm thu trên nhánh `main` (`PR #1–#4`, `PR #6–#9`).  
> **Các ô đánh dấu `[CHỜ TUẦN 7]`** là phần đang chờ nhánh GIGO sạch của Trung (`[T4]`, `[T5]`, `[T7]`), mẻ đo `stride=1` quy mô 6,28M–16,92M vector của Khang (`[K6]`) và tab LSH/ANN trên Dashboard của Duy (`[D4]`).

---

## 3.1. MÔ TẢ CHI TIẾT DỮ LIỆU ĐA NGUỒN VÀ HẠ TẦNG TRIỂN KHAI

### 3.1.1. Tổng hợp quy mô dữ liệu thực nghiệm
Đề tài vận hành đồng thời bốn nguồn dữ liệu (bảng chuẩn hóa tại [data_sources.md](../01_data_ingestion/data_sources.md)):
1. **`METR-LA` (Zenodo `5146275` / DCRNN):** $207$ cảm biến vòng từ tại Los Angeles đo trong $4$ tháng (`2012-03-01` $\to$ `2012-06-27`, bước $5$ phút), gồm $34.272$ mốc thời gian và **$7.094.304$ bản ghi** (CSV thô $69{,}4\text{ MB}$ $\to$ Parquet phân vùng `year_month` nén Snappy còn **$9{,}8\text{ MB}$**, giảm $7{,}1\times$).
2. **`PEMS-BAY` (Zenodo `5146275`):** $325$ cảm biến tại Vịnh San Francisco đo trong $6$ tháng (`2017-01-01` $\to$ `2017-06-30`, bước $5$ phút), gồm $52.116$ mốc thời gian và **$16.937.700$ bản ghi** (CSV thô $81{,}7\text{ MB}$ $\to$ Parquet phân vùng `year_month` nén Snappy còn **$25{,}4\text{ MB}$**, giảm $3{,}2\times$).
3. **Đồ thị Hàng Xanh TP.HCM (`OSMnx`):** Khu vực bán kính $1.000\text{ m}$ quanh tâm `(10.8012, 106.7114)` được chuẩn hóa thành **$20$ nút (`HX_01`–`HX_20`) và $37$ cung đường có hướng (`E_01`–`E_37`)**, ma trận kề Gaussian có độ lệch chuẩn $\sigma = 626{,}83\text{ m}$ và $135/400$ ô khác $0$ ($33{,}8\%$).
4. **Dữ liệu Khí tượng Hàng Xanh (`Open-Meteo`):** $90$ ngày liên tục (`2026-08-16` $\to$ `2026-11-13`, bước $1$ giờ, múi giờ `Asia/Ho_Chi_Minh`), tổng cộng **$2.160$ bản ghi** với $4$ biến (`precipitation`, `temperature_2m`, `relative_humidity_2m`, `wind_speed_10m`).

### 3.1.2. Cấu hình môi trường và tinh chỉnh Spark (`[K1]`, `[K4]`)
Môi trường tính toán chuẩn được kiểm chứng `6/6 PASS` qua [spark_env_check.py](../02_pyspark_gigo/spark_env_check.py) ([ENV_SETUP.md](../02_pyspark_gigo/ENV_SETUP.md)): Python 3.10–3.12, OpenJDK 17, PySpark 3.5.9, PyArrow 25.0.1–26.0.1, Pandas 2.3.x, FAISS CPU 1.16.0. Các cấu hình chạy thực nghiệm khác nhau giữa các máy đo được ghi nhận minh bạch theo từng kịch bản:
* **Kịch bản Benchmark Pandas vs. PySpark (`[D3]`):** Máy `aarch64`, 4 CPU logic, 3,82 GB RAM (`--mem-limit-mb` kiểm soát ngưỡng tràn bộ nhớ).
* **Kịch bản Tuning Spark & Sơ bộ LSH/FAISS (`[K4]`, `[K6]`):** Máy VM Ubuntu 24.04, 6 vCPU, 7,75 GiB RAM (đã nâng cấp lên 16 GB / 15 GiB cho mẻ Tuần 7).

Theo kết quả quét tham số ở [spark_tuning.py](../02_pyspark_gigo/spark_tuning.py) (Run `4f0bc93b`, `26/11/2026` trên `16.937.700` dòng `PEMS-BAY`), cấu hình tinh chỉnh **`tuned`** (`shuffle.partitions = 48 = 8 × số lõi`, `AQE = true`, `advisoryPartitionSizeInBytes = 16m`, `KryoSerializer`, Arrow bật + tắt fallback) vượt trội cấu hình `k1_baseline` (`8 partitions`) ở mọi tác vụ Window/xuất dữ liệu quy mô lớn: nhanh hơn **$1{,}18\times\text{–}1{,}33\times$** và giảm RAM đỉnh **$31\text{–}40\%$** (`export_windows` giảm từ `47,75s / 5.273 MB` xuống `36,00s / 3.504 MB`). Đặc biệt, việc chuyển đường đưa vector về Python trong `windows_to_numpy()` sang **Parquet trung gian** thay vì `toPandas()` giúp giảm RAM đỉnh trên `METR-LA` 6,28M vector từ `6.265 MB` xuống `3.422 MB` (`22,8s`) và cho phép xuất trọn vẹn `16.924.298` vector `PEMS-BAY` trong `51,4s / 3.893 MB` (`driver=2g`).

---

## 3.2. KỊCH BẢN 1: KIỂM TOÁN DỮ LIỆU & TIỀN XỬ LÝ GIGO TRÊN PYSPARK

### 3.2.1. Kết quả kiểm toán chất lượng dữ liệu thô (`[T3]`)
Bảng 3.1 tổng hợp các chỉ số kiểm toán từ [gigo_audit_report.md](../01_data_ingestion/gigo_audit_report.md) trên toàn bộ $24.032.004$ ô dữ liệu giao thông thô.

*Bảng 3.1: Kết quả kiểm toán GIGO trước tiền xử lý trên METR-LA và PEMS-BAY.*

| Chỉ số kiểm toán | METR-LA | PEMS-BAY | Nhận xét kỹ thuật |
| :--- | :---: | :---: | :--- |
| Tổng số ô (mốc × cảm biến) | `7.094.304` | `16.937.700` | Lưới thời gian 5 phút |
| Quan sát hợp lệ $(0 < s \le 80\text{ mph})$ | `6.519.002` (`91,89%`) | `16.936.311` (`99,99%`) | PEMS-BAY sạch hơn rõ rệt |
| Giá trị `0.0` (Zero Sentinel) | **`575.302` (`8,11%`)** | `521` (`0,0031%`) | Mất tín hiệu phần cứng; không phải kẹt xe |
| Giá trị `NaN / ±Inf` | `0` (`0,00%`) | `0` (`0,00%`) | Không có NaN tường minh trong CSV |
| Ngoại lai vật lý ($<0$ hoặc $>80\text{ mph}$) | `0` (`0,00%`) | **`868` (`0,0051%`)** | Cần chuyển null trước khi phân tích |
| Miền vận tốc hợp lệ (`Min / Q1 / Median / Q3 / Max`) | `0,33 / 57,13 / 63,22 / 66,50 / 70,00` | `3,00 / 62,10 / 65,30 / 67,50 / 80,00` | Đơn vị mph |
| Hàng rào IQR (`[Low; High]`) | `[43,06; 80,56]` (`IQR = 9,38`) | `[54,00; 75,60]` (`IQR = 5,40`) | Cờ rà soát hiện tượng ùn tắc thật |
| Số điểm ngoài hàng rào IQR | `781.075` (`11,98%` hợp lệ) | `1.536.246` (`9,07%` hợp lệ) | Giữ lại để không mất mẫu kẹt xe |

Phân tích chi tiết theo cảm biến và khung giờ (`metr-la_hourly_audit.csv`, `metr-la_sensor_audit.csv`) cho thấy tình trạng mất tín hiệu trên `METR-LA` có hai thành phần: (i) nền mất tín hiệu đồng loạt toàn mạng lưới khiến mọi cảm biến đều có tối thiểu $\sim 6{,}3\%$ giá trị `0.0`, tập trung cao hơn vào ban đêm và sáng sớm (`00:00` đạt `10,45%`, `08:00–09:00` đạt `10,06%`, giảm xuống `3,96%` lúc `20:00`); và (ii) các cảm biến lỗi phần cứng cá biệt như `718076` (`20,10%` giá trị `0.0`), `716939` (`18,86%`), `760987` (`16,14%`).

### 3.2.2. Kiểm chứng phân phối sau làm sạch GIGO (`[CHỜ TUẦN 7 — [T4], [T5]`)
* **[CHỜ TUẦN 7]:** Khi PR pipeline làm sạch `02_pyspark_gigo/gigo_clean_pipeline.py` và dữ liệu `metr_la_cleaned.parquet/` được hợp nhất vào nhánh `main`, mục này sẽ bổ sung bảng đối chiếu Mean, Std, tỷ lệ `0.0` (kỳ vọng giảm từ `8,11%` xuống `0%`), tỷ lệ cửa sổ trượt hợp lệ giữ lại (so với mức mất `11,4%` từ `591.192` xuống `523.899` cửa sổ khi chưa nội suy) và thời gian chạy GIGO trên PySpark.*

---

## 3.3. KỊCH BẢN 2: BENCHMARK HIỆU NĂNG TÍNH TOÁN (PANDAS VS. PYSPARK 1M–17M DÒNG)

Kịch bản sử dụng [benchmark_scaling_pandas_vs_spark.py](../03_benchmarks_similarity/benchmark_scaling_pandas_vs_spark.py) với module đo độc lập `benchmark_profiler.py` trên $4$ lát cắt tăng dần theo thời gian của `PEMS-BAY`: `1M`, `5M`, `10M` và toàn bộ `16.937.700` dòng (Run `2befd6f5`, trung vị $5$ lần chạy sau $1$ lần khởi động; `RAM` là đỉnh RSS toàn cây tiến trình). Kết quả tổng hợp tại [benchmark_summary_pems_bay.md](../03_benchmarks_similarity/benchmark_summary_pems_bay.md) được trình bày ở Bảng 3.2.

*Bảng 3.2: Kết quả benchmark đối chứng Pandas vs. PySpark trên PEMS-BAY (1M $\to$ 16,94M dòng).*

| Số dòng | Tác vụ | Pandas (s) | PySpark (s) | Speedup | Pandas RAM (MB) | PySpark RAM (MB) |
| ---: | :--- | ---: | ---: | ---: | ---: | ---: |
| `1.000.000` | Đọc + quét | `0,015` | `0,127` | `0,12×` | `228` | `527` |
| `1.000.000` | GroupBy cảm biến × giờ | `0,049` | `0,192` | `0,26×` | `292` | `655` |
| `1.000.000` | Rolling mean 60 phút | `0,206` | `0,374` | `0,55×` | `386` | `827` |
| `5.000.000` | Đọc + quét | `0,065` | `0,123` | `0,53×` | `576` | `527` |
| `5.000.000` | GroupBy cảm biến × giờ | `0,210` | `0,269` | `0,78×` | `773` | `893` |
| `5.000.000` | Rolling mean 60 phút | `1,134` | `1,450` | `0,78×` | `1.123` | `1.161` |
| `10.000.000` | Đọc + quét | `0,124` | `0,126` | `0,99×` | `839` | `549` |
| `10.000.000` | GroupBy cảm biến × giờ | `0,417` | `0,298` | **`1,40×`** | `1.371` | `993` |
| `10.000.000` | Rolling mean 60 phút | `2,506` | `2,435` | **`1,03×`** | `2.154` | `1.638` |
| `16.937.700` | Đọc + quét | `0,199` | `0,155` | **`1,29×`** | `1.343` | **`566`** |
| `16.937.700` | GroupBy cảm biến × giờ | `0,837` | `0,498` | **`1,68×`** | `2.450` | **`1.153`** |
| `16.937.700` | Rolling mean 60 phút | **`mem_limit`** | **`4,179`** | **—** | **`> 3.217`** | **`2.185`** |

**Ba phát hiện thực nghiệm cốt lõi:**
1. **Điểm đảo chiều quy mô (*Scale Crossover*):** Ở mốc $1\text{M}$ dòng, Pandas nhanh hơn từ $1{,}8\times$ đến $8{,}5\times$ và tốn ít RAM hơn do PySpark chịu chi phí cố định lập lịch DAG/JVM ($\sim 120\text{ ms}$ và $\sim 527\text{ MB}$ nền). Tuy nhiên từ ngưỡng **$10\text{M}$ dòng**, Spark bắt đầu vượt lên (`GroupBy` nhanh hơn `1,40×`, `Rolling` nhanh hơn `1,03×`) và tiết kiệm RAM hơn rõ rệt.
2. **Điểm gãy bộ nhớ của Pandas tại $16{,}94\text{M}$ dòng:** Ở bài toán *Rolling mean 60 phút* trên toàn tập `PEMS-BAY`, Pandas vượt trần RAM (`> 3.217 MB`, kích hoạt trạng thái `mem_limit`) và thất bại, trong khi PySpark thực thi ổn định trong **`4,179 giây`** với đỉnh RAM **`2.185 MB`** nhờ cắt tỉa cột Parquet và xử lý phân vùng theo luồng Tungsten.
3. **Hiệu quả I/O của Columnar Parquet:** Tác vụ đọc + quét `16,94M` dòng trên PySpark chỉ tiêu thụ `566 MB` RAM và `0,155s` (so với `1.343 MB` của Pandas) do chỉ nạp đúng cột cần thiết thay vì toàn bộ DataFrame vào bộ nhớ Python.

*(Các biểu đồ đối chứng trực quan đính kèm từ `03_benchmarks_similarity/figures/`: `benchmark_pems_bay_wall_time.png`, `benchmark_pems_bay_peak_ram.png`, `benchmark_pems_bay_speedup.png`.)*

---

## 3.4. KỊCH BẢN 3: THỰC NGHIỆM TÌM KIẾM LÁNG GIỀNG (EXACT KNN VS. SPARK LSH VS. FAISS HNSW)

### 3.4.1. Kết quả đo đạc sơ bộ trên quy mô $10.000 \to 1.410.754$ vector (`[K3]`, `[K6]`)
Sử dụng [benchmark_knn_lsh_faiss.py](../03_benchmarks_similarity/benchmark_knn_lsh_faiss.py) (Run `20261125T174133Z`, $w=12$, $\text{stride}=12$, $k=10$, $200$ truy vấn ngẫu nhiên, *ground truth* vét cạn `float64`), Bảng 3.3 ghi nhận kết quả đại diện tại [knn_lsh_faiss_prelim_log.md](../03_benchmarks_similarity/knn_lsh_faiss_prelim_log.md) (Spark LSH `bucketLength=4, numHashTables=8`; FAISS HNSW `M=32, efConstruction=40, efSearch=64`).

*Bảng 3.3: Đối chứng sơ bộ Exact KNN, Spark BRP-LSH và FAISS HNSW trên METR-LA và PEMS-BAY (`stride=12`).*

| Tập dữ liệu | $N$ vector | Phương pháp | Recall@10 | Tỷ lệ ứng viên | Trễ TB (ms) | p95 (ms) | Build (s) | Index (MB) |
| :--- | ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `METR-LA` | `10.000` | Exact KNN | `1,000` | `100%` | `0,117` | `0,130` | `0,000` | `0,46` |
| | | Spark LSH (`ann`) | `0,953` | `82,2%` | `110,4` | `137,5` | `0,25` | `7,25` |
| | | Spark LSH (`join`) | `0,956` | `82,2%` | `19,7` | — | `0,25` | `7,25` |
| | | **FAISS HNSW** | **`1,000`** | **`7,19%`** | **`0,059`** | **`0,071`** | `0,13` | `3,05` |
| `METR-LA` | `523.699` | Exact KNN | `1,000` | `100%` | `1,523` | `1,688` | `0,008` | `24,0` |
| | | Spark LSH (`ann`) | `0,987` | `82,0%` | `281,4` | `421,7` | `6,83` | `379,6` |
| | | Spark LSH (`join`) | `0,955` | `82,0%` | `987,5` | — | `6,83` | `379,6` |
| | | **FAISS HNSW** | **`0,998`** | **`0,27%`** | **`0,126`** | **`0,153`** | `8,08` | `159,9` |
| `PEMS-BAY` | `1.410.754` | Exact KNN | `1,000` | `100%` | `5,186` | `5,418` | `0,089` | `64,6` |
| | | Spark LSH (`ann`) | `1,000` | `90,0%` | `488,2` | `534,7` | `2,02` | `1.022,6` |
| | | Spark LSH (`join`) | *OOM / skipped* | — | — | — | — | — |
| | | **FAISS HNSW** | **`0,981`** | **`0,10%`** | **`0,148`** | **`0,186`** | `28,63` | `430,7` |

**Phân tích thực nghiệm:**
* **FAISS HNSW đạt tăng tốc vượt trội và giữ độ chính xác $\ge 0{,}98$:** Khi tăng quy mô $141\times$ ($10\text{K} \to 1{,}41\text{M}$), độ trễ của HNSW chỉ tăng $2{,}7\times$ ($0{,}055 \to 0{,}148\text{ ms}$), nhanh hơn Exact KNN **`12×` trên METR-LA** và **`35×` trên PEMS-BAY**, trong khi chỉ phải tính khoảng cách trên **`0,10%–0,27%`** tập vector.
* **Khẳng định lý thuyết về Spark BRP-LSH (Mục 2.4.4):** Vì BRP-LSH của Spark chỉ dùng khuếch đại OR trên không gian $12$ chiều, mọi cấu hình đạt recall $\ge 0{,}95$ đều có tỷ lệ ứng viên $81\text{–}97\%$ và không giảm theo $N$. Với `approxSimilarityJoin`, chi phí nổ cặp ứng viên dẫn đến OOM ở mốc `1,41M` vector trên driver `4g`.
* **Khắc phục triệt tiêu số học `float32`:** Việc chuẩn hóaGround Truth bằng `float64`, trừ tâm $\boldsymbol{\mu}$ và `refine_fp64(4k)` đã xử lý thành công hiện tượng recall bị giới hạn giả tạo ở `0,97–0,995` do sai số dấu phẩy động.

### 3.4.2. Thực nghiệm chính thức Tuần 7 quy mô $6{,}28\text{M} \to 16{,}92\text{M}$ vector (`[CHỜ TUẦN 7 — [K6]`)
* **[CHỜ TUẦN 7]:** Bổ sung kết quả lặp $\ge 3$ lần của mẻ `stride=1` trên VM 16 GB (`METR-LA` 6,28M và `PEMS-BAY` 16,92M vector), đường cong đánh đổi `Recall@10` – `Latency` khi quét `efConstruction ∈ {100, 200}` và chạy đối chứng lại trên dữ liệu sạch `metr_la_cleaned.parquet` của `[T5]`.*

---

## 3.5. KỊCH BẢN 4: CASE STUDY TP.HCM (HÀNG XANH + OPEN-METEO) VÀ WEB DASHBOARD

### 3.5.1. Kiểm chứng GIS đồ thị Hàng Xanh và thống kê bối cảnh khí tượng
Quá trình kiểm định tự động tại [build_gis_inspection_map.py](../04_hcm_dashboard/build_gis_inspection_map.py) và rà soát thực địa tại [hang_xanh_field_verification.md](../04_hcm_dashboard/hang_xanh_field_verification.md) xác nhận:
* Đồ thị đạt **14/15 tiêu chí `PASS`, 0 `FAIL`**, không có nút cô lập, không cạnh trùng, sai lệch khoảng cách tâm UTM 48N – Haversine tối đa chỉ `4,9 m`.
* Cảnh báo `WARN` duy nhất tại nút biên `HX_20` (`1.117,4 m` trên trục Xô Viết Nghệ Tĩnh hướng Thị Nghè) được giải trình giữ lại để bảo toàn liên thông hành lang phía Nam.
* `9` cung một chiều (`E_05`, `E_08`, `E_13`, `E_19`, `E_21`, `E_27`, `E_31`, `E_35`, `E_36`) phản ánh chính xác tổ chức phân luồng thực tế quanh Cầu Đinh Bộ Lĩnh, Cầu Sơn, Cầu vượt Hàng Xanh và trục Điện Biên Phủ – Nguyễn Gia Trí.

Về bối cảnh khí tượng `Open-Meteo` tại tọa độ `(10.8012, 106.7114)` trong 90 ngày mùa mưa (`16/08 – 13/11/2026`, `2.160` giờ): ghi nhận **`898/2.160` giờ có mưa ($41{,}6\%$)**, **`88/90` ngày có mưa**, cường độ mưa giờ cao nhất đạt **`10,4 mm/h`**, tổng lượng mưa ngày cao nhất **`41,6 mm/ngày`**, nhiệt độ trung bình `27,8°C` (`24,2–34,7°C`) và độ ẩm trung bình `82,5%`. Tuân thủ nguyên tắc Mục 2.5.2, dữ liệu này được hiển thị như bối cảnh khí tượng GIS và **không chạy hồi quy OLS chéo vùng** với `METR-LA`/`PEMS-BAY`. *(Nếu trong Tuần 7 bổ sung được dữ liệu vận tốc nội địa cùng kỳ tại `[T7]`, mục này sẽ cập nhật kết quả OLS tương ứng.)*

### 3.5.2. Ứng dụng Web Dashboard Streamlit (`[D4]`)
Nhóm đã hoàn thiện bộ khung ứng dụng đa trang [04_hcm_dashboard/app.py](../04_hcm_dashboard/app.py) gồm 3 trang tương tác: (1) *Tổng quan pipeline* (hiển thị chỉ số quy mô dữ liệu, sơ đồ Graphviz, nguyên tắc ghép dữ liệu); (2) *GIS Hàng Xanh & METR-LA* (bản đồ Folium tương tác 20 nút/37 cạnh kèm kiểm định tự động và 207 cảm biến phân tầng zero sentinel); và (3) *Benchmark Explorer* (lọc trực tiếp theo `run_id`, tác vụ, chỉ số thời gian/RAM/Speedup từ CSV thực nghiệm). *([CHỜ TUẦN 7]: tích hợp thêm trang đối chứng LSH/ANN và lớp bối cảnh thời tiết Open-Meteo lên Dashboard.)*

---

## 3.6. TỔNG HỢP ĐÁNH GIÁ & KẾT LUẬN SƠ BỘ

Đến thời điểm hiện tại, pipeline giải quyết trọn vẹn các nút thắt đã đặt ra trong Research Gap:
1. Lưu trữ Parquet phân vùng nén `3,2× – 7,1×` dung lượng đĩa và kích hoạt *predicate/partition pushdown*.
2. PySpark vượt qua điểm gãy tràn bộ nhớ của Pandas tại mốc `16,94M` dòng (`4,18s` ổn định so với `mem_limit`).
3. FAISS HNSW giảm độ trễ tìm kiếm từ `5,19 ms` xuống `0,148 ms` (**35×**) trên `1,41M` vector với `Recall@10 = 0,981` và chỉ quét `0,10%` ứng viên.
4. Đồ thị `OSMnx` Hàng Xanh (`20 nút, 37 cạnh`) kiểm định sạch GIS và vận hành trực quan trên Streamlit Dashboard.
