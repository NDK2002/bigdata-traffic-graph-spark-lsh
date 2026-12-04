# CHƯƠNG 3. TRIỂN KHAI HỆ THỐNG, THỰC NGHIỆM & ĐÁNH GIÁ
## KẾT QUẢ THỰC NGHIỆM TRÊN METR-LA, PEMS-BAY, HỆ THỐNG ĐỐI CHỨNG VÀ CASE STUDY TP.HCM

> **Trạng thái bản thảo:** Phiên bản mở rộng đồng bộ với [populate_report_docx.py](../populate_report_docx.py) (`04/12/2026`). Toàn bộ số liệu dưới đây lấy trực tiếp từ các tệp thực nghiệm và nhật ký đã nghiệm thu trên nhánh `main` (`PR #1–#4`, `PR #6–#10`).  
> **Các ô đánh dấu `[CHỜ TUẦN 7]`** là phần đang chờ nhánh GIGO sạch của Trung (`[T4]`, `[T5]`, `[T7]`) và mẻ đo `stride=1` quy mô `6,28M–16,92M` vector của Khang (`[K7]`). *(Phần phân tích KB2 `[D5]` và nâng cấp Dashboard 4 trang `[D6]` đã nghiệm thu trong `PR #10`.)*

---

## 3.1. MÔ TẢ CHI TIẾT DỮ LIỆU ĐA NGUỒN VÀ HẠ TẦNG TRIỂN KHAI

### 3.1.1. Tổng hợp quy mô và chuẩn hóa lưu trữ 4 nguồn dữ liệu
Đề tài vận hành đồng thời bốn nguồn dữ liệu (chuẩn hóa tại [data_sources.md](../01_data_ingestion/data_sources.md) và [Data Contract [K2]](../02_pyspark_gigo/parquet_schema_contract.md)):

| Nguồn dữ liệu | Số lượng & Mốc thời gian | Dung lượng CSV → Parquet | Đặc tả kỹ thuật & Vai trò thực nghiệm |
| :--- | :--- | :--- | :--- |
| **`METR-LA`** (Los Angeles) | `207` cảm biến × `34.272` mốc (`03–06/2012`) = **`7.094.304`** dòng | `69,4 MB` → **`9,8 MB`** (giảm `7,1×`, `4` partitions) | Lưới 5 phút liên tục; `TIMESTAMP_NTZ`; `575.302` ô `0.0` (`8,11%`) phục vụ KB1 & KB3 (`6,28M` vector `stride=1`) |
| **`PEMS-BAY`** (Vịnh San Francisco) | `325` cảm biến × `52.116` mốc (`01–06/2017`) = **`16.937.700`** dòng | `81,7 MB` → **`25,4 MB`** (giảm `3,2×`, `6` partitions) | Lưới 5 phút (khuyết 1 giờ DST `12/03/2017`); phục vụ KB1, KB2 (`1M–17M` dòng) & KB3 (`16,92M` vector `stride=1`) |
| **Đồ thị Hàng Xanh** (`OSMnx`) | `20` nút (`HX_01`–`HX_20`), `37` cung đường (`12,707 km` có hướng) | CSV/GraphML (`400` ô ma trận $W$) | Hệ chiếu UTM 48N (`EPSG:32648`); 14 cặp 2 chiều + 9 cung 1 chiều; $\sigma = 626{,}83\text{ m}$; phục vụ KB4 & Dashboard |
| **Khí tượng `Open-Meteo`** (TP.HCM) | `90` ngày (`16/08–13/11/2026`) × 24h = **`2.160`** bản ghi | CSV `2.160` dòng (`4` biến khí tượng) | Múi giờ `Asia/Ho_Chi_Minh`; `898` giờ mưa; làm lớp bối cảnh GIS KB4 (**không ghép chéo OLS**) |

### 3.1.2. Kiểm định môi trường và Tinh chỉnh cấu hình Spark Tuning (`[K1]`, `[K4]`)
Môi trường thực thi được kiểm chứng `6/6 PASS` qua [spark_env_check.py](../02_pyspark_gigo/spark_env_check.py) ([ENV_SETUP.md](../02_pyspark_gigo/ENV_SETUP.md)): Python 3.10–3.12, OpenJDK 17.0.21, PySpark 3.5.9, PyArrow 25.0.1–26.0.1, Pandas 2.3.3, FAISS CPU 1.16.0. Thông số phần cứng theo từng kịch bản:
* **Kịch bản Benchmark Pandas vs. PySpark (`[D3]`):** Máy `aarch64`, 4 CPU logic, 3,82 GB RAM (`--mem-limit-mb` kiểm soát ngưỡng tràn bộ nhớ).
* **Kịch bản Tuning Spark & Sơ bộ LSH/FAISS (`[K4]`, `[K6]`):** Máy VM Ubuntu 24.04 x86_64, 6 vCPU, 7,75 GiB RAM (đã nâng cấp lên 16 GB / 15 GiB cho mẻ Tuần 7).

Theo kết quả quét tham số tại [spark_tuning.py](../02_pyspark_gigo/spark_tuning.py) (`spark_tuning_results.csv`, Run `4f0bc93b` qua 4 lát cắt `1M → 16,94M` dòng `PEMS-BAY`, median 3 lần đo), cấu hình **`tuned`** (`shuffle.partitions = 48 = 8 × số lõi`, `AQE = true`, `advisoryPartitionSizeInBytes = 16m`, `KryoSerializer`, Arrow bật + tắt fallback) khắc phục điểm nghẽn 8 partition cố định của `k1_baseline`: ở mốc `16,94M` dòng, nhanh hơn **`1,18×–1,33×`** và giảm RAM đỉnh **`31–40%`** (`export_windows` từ `47,75s / 5.273 MB` xuống `36,00s / 3.504 MB`, xem [Hình 3.1](./figures/fig_3_5_spark_tuning_scaling.png)). Kết quả quét số partition (`spark_tuning_sweep.csv`: `24 / 48 / 96 / 200`) xác nhận mốc `48` đạt tốc độ và RAM tối ưu cho hai tác vụ `vectorize_windows` (`10,21s / 2.643 MB`) và `export_windows` (`34,15s / 3.728 MB`).

Đặc biệt, việc chuyển đường đưa vector về Python trong `windows_to_numpy()` từ `toPandas()` sang **Parquet trung gian (12 cột `float32` + PyArrow)** giúp tách RAM khỏi heap JVM: giảm RAM đỉnh trên `METR-LA` `6.275.355` vector từ `6.265 MB` (`53,0s`) xuống `3.422 MB` (`22,8s`) và cho phép xuất trọn vẹn `16.924.298` vector `PEMS-BAY` trong `51,4s / 3.893 MB` với `driver=2g` (thay vì lỗi `OutOfMemoryError: Java heap space` khi dùng `toPandas()`).

---

## 3.2. KỊCH BẢN 1: KIỂM TOÁN DỮ LIỆU & TIỀN XỬ LÝ GIGO TRÊN PYSPARK

### 3.2.1. Kết quả kiểm toán chất lượng dữ liệu thô theo cảm biến và khung giờ (`[T3]`)
Bảng thống kê tổng hợp từ [gigo_audit_report.md](../01_data_ingestion/gigo_audit_report.md) trên toàn bộ $24.032.004$ ô dữ liệu giao thông thô:

| Chỉ số kiểm toán | METR-LA (207 cảm biến) | PEMS-BAY (325 cảm biến) | Nhận xét kỹ thuật |
| :--- | :---: | :---: | :--- |
| Tổng số ô (mốc × cảm biến) | `7.094.304` (`34.272` mốc) | `16.937.700` (`52.116` mốc) | Lưới thời gian 5 phút |
| Quan sát hợp lệ $(0 < s \le 80\text{ mph})$ | `6.519.002` (`91,8906%`) | `16.936.311` (`99,9918%`) | PEMS-BAY sạch hơn rõ rệt |
| Giá trị `0.0` (Zero Sentinel) | **`575.302` (`8,1094%`)** | `521` (`0,0031%`) | Mất tín hiệu phần cứng; không phải kẹt xe |
| Giá trị `NaN / ±Inf` | `0` (`0,0000%`) | `0` (`0,0000%`) | Không có NaN tường minh trong CSV |
| Ngoại lai vật lý ($<0$ hoặc $>80\text{ mph}$) | `0` (`0,0000%`) | **`868` (`0,0051%`)** | Cần chuyển null trước khi phân tích |
| Miền vận tốc hợp lệ (`Min / Q1 / Median / Q3 / Max`) | `0,33 / 57,125 / 63,22 / 66,50 / 70,00` | `3,00 / 62,10 / 65,30 / 67,50 / 80,00` | Đơn vị mph |
| Hàng rào IQR (`[Low; High]`) | `[43,0625; 80,5625]` (`IQR = 9,375`) | `[54,00; 75,60]` (`IQR = 5,40`) | Cờ rà soát hiện tượng ùn tắc thật |
| Số điểm ngoài hàng rào IQR | `781.075` (`11,98%` hợp lệ) | `1.536.246` (`9,07%` hợp lệ) | Giữ lại để không mất mẫu kẹt xe |

Phân tích sâu từ `metr-la_hourly_audit.csv` và `metr-la_sensor_audit.csv`:
1. Mọi cảm biến trong `207` cảm biến `METR-LA` đều có tối thiểu **`6,27%`** giá trị `0.0` (trung vị `6,97%`) do các giai đoạn sập tín hiệu đồng loạt toàn mạng.
2. Theo giờ ghi nhận, tỷ lệ `0.0` đạt đỉnh lúc **`00:00` (`10,45%`)** và duy trì cao buổi sáng (`08:00–09:00` đạt `10,06%`), giảm thấp nhất lúc `20:00` (`3,96%`).
3. Có **`34` cảm biến lỗi $\ge 10\%$** và **`8` cảm biến lỗi $\ge 15\%$**, dẫn đầu là `718076` (`20,10%`), `716939` (`18,86%`), `760987` (`16,14%`), `716955` (`15,68%`), `769418` (`15,61%`). Trong khi đó, `PEMS-BAY` có tối đa `0,0077%` (`4` ô/cảm biến) nhưng có khoảng nhảy 1 giờ DST `2017-03-12 01:55 → 03:00` cần lọc bằng điều kiện `span = 55 phút` khi tạo cửa sổ trượt.

### 3.2.2. Tác động lên cửa sổ trượt & Kiểm chứng sau làm sạch GIGO (`[CHỜ TUẦN 7 — [T4], [T5]`)
Trên dữ liệu thô `METR-LA`, loại bỏ cửa sổ chứa `0.0` làm mất **`11,38%`** mẫu ở `stride=12` (từ `591.192` xuống `523.899` cửa sổ) và giữ lại `6.275.355` cửa sổ ở `stride=1`.
* **[CHỜ TUẦN 7]:** Khi PR pipeline làm sạch `02_pyspark_gigo/gigo_clean_pipeline.py` và dữ liệu `metr_la_cleaned.parquet/` được hợp nhất vào nhánh `main`, mục này sẽ bổ sung bảng đối chiếu Mean, Std, tỷ lệ `0.0` (`8,11% → 0%`), số cửa sổ trượt được phục hồi và thời gian chạy GIGO trên PySpark.

---

## 3.3. KỊCH BẢN 2: BENCHMARK HIỆU NĂNG TÍNH TOÁN (PANDAS VS. PYSPARK 1M–17M DÒNG)

Kịch bản sử dụng [benchmark_scaling_pandas_vs_spark.py](../03_benchmarks_similarity/benchmark_scaling_pandas_vs_spark.py) với module `benchmark_profiler.py` trên `PEMS-BAY` (`1M`, `5M`, `10M`, `16.937.700` dòng; Run `2befd6f5`, median 5 lần chạy sau 1 warm-up; máy `aarch64`, 4 CPU logic, 3,82 GB RAM; Spark startup median `3,08s` tách riêng). Tổng hợp từ [benchmark_summary_pems_bay.md](../03_benchmarks_similarity/benchmark_summary_pems_bay.md):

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

**Ba pha quy luật & Phân tích kỹ thuật (`[D5]` — chi tiết tại [draft_c3_benchmark_analysis.md](./draft_c3_benchmark_analysis.md)):**
1. **Pha 1 (`1M–5M` dòng):** Pandas nhanh hơn `1,8×–8,5×` ở mốc `1M` vì Spark chịu chi phí cố định DAG/JVM (`~527 MB` nền, `~120 ms`).
2. **Pha 2 (`10M` dòng — Điểm đảo chiều quy mô):** PySpark vượt lên ở cả `GroupBy` (`1,40×`) và `Rolling` (`1,03×`) cùng đỉnh RAM thấp hơn rõ rệt.
3. **Pha 3 (`16,94M` dòng — Điểm gãy bộ nhớ Pandas):** Ở *Rolling mean 60 phút*, RAM Pandas tăng đều `~200 MiB/1M dòng` (`386 → 1.123 → 2.154`) và chạm ngưỡng **`mem_limit` (`> 3.217 MiB`)** (khớp lần chạy `53585bbd` bị hệ điều hành kill ở `~3,1 GiB`), trong khi PySpark hoàn tất trong **`4,179 giây / 2.185 MiB`**. Ở tác vụ *Đọc + quét*, Parquet cắt tỉa cột giúp Spark chỉ đọc cột `speed` (`566 MiB`, `2,37×` ít hơn Pandas do script Pandas đọc cả 3 cột).
4. **Kiểm chứng tính đúng, độ dao động & tinh chỉnh Spark:** Checksum hai engine khớp tới chữ số thứ `13` (sai lệch tương đối `≤ 1,3×10⁻¹³`). Độ dao động giữa 5 lần lặp ở tác vụ nhỏ (`< 0,5 s`) đạt tới `57%` với PySpark nhưng giảm còn `~15%` (PySpark) và `~5%` (Pandas) từ `10M` dòng; theo `[K4]`, cấu hình `tuned` chỉ làm `GroupBy`/`Rolling` đổi `0,92–1,18×` nên kết luận quy mô không đổi.

---

## 3.4. KỊCH BẢN 3: THỰC NGHIỆM TÌM KIẾM LÁNG GIỀNG (EXACT KNN VS. SPARK LSH VS. FAISS HNSW)

### 3.4.1. Kết quả đo sơ bộ (`10.000 → 1.410.754` vector) & Khắc phục `float32` (`[K3]`, `[K6]`)
Sử dụng [benchmark_knn_lsh_faiss.py](../03_benchmarks_similarity/benchmark_knn_lsh_faiss.py) (Run `20261125T174133Z`, $w=12$, $\text{stride}=12$, $k=10$, `200` truy vấn `seed=11`, dung sai $\varepsilon = 10^{-3}$; Spark LSH đo `30` truy vấn đơn đầu). Số liệu 90 dòng tại [knn_lsh_faiss_results.csv](../03_benchmarks_similarity/knn_lsh_faiss_results.csv), tóm tắt trong [knn_lsh_faiss_prelim_log.md](../03_benchmarks_similarity/knn_lsh_faiss_prelim_log.md) và [Hình 3.6](./figures/fig_3_6_knn_lsh_faiss_tradeoff.png):

| Tập dữ liệu | $N$ vector | Phương pháp | Recall@10 | Ứng viên | Trễ TB / p95 (ms) | Build (s) | Index (MiB) |
| :--- | ---: | :--- | ---: | ---: | :---: | ---: | ---: |
| `METR-LA` | `10.000` | Exact KNN (`fp64`) | `1,000` | `100%` | `0,117 / 0,130` | `0,000` | `0,46` |
| | | Spark LSH (`ann` / `join`) | `0,953 / 0,956` | `82,2%` | `110,4 / 19,7` | `0,25` | `7,25` |
| | | **FAISS HNSW** (`M=32, ef=64`) | **`1,000`** | **`7,19%`** | **`0,059 / 0,071`** | `0,13` | `3,05` |
| `METR-LA` | `523.699` | Exact KNN (`fp64`) | `1,000` | `100%` | `1,523 / 1,688` | `0,008` | `24,0` |
| | | Spark LSH (`ann` / `join`) | `0,987 / 0,955` | `82,0%` | `281,4 / 987,5` | `6,83` | `379,6` |
| | | **FAISS HNSW** (`M=32, ef=64`) | **`0,998`** | **`0,27%`** | **`0,126 / 0,153`** | `8,08` | `159,9` |
| `PEMS-BAY` | `1.410.754` | Exact KNN (`fp64`) | `1,000` | `100%` | `5,186 / 5,418` | `0,089` | `64,6` |
| | | Spark LSH (`ann` / `join`) | `1,000 / skipped` | `90,0%` | `488,2 / OOM` | `2,02` | `1.022,6` |
| | | **FAISS HNSW** (`M=32, ef=64`) | **`0,981`** | **`0,10%`** | **`0,148 / 0,186`** | `28,63` | `430,7` |

**Phân tích kỹ thuật & độ nhạy siêu tham số:**
* **Khắc phục triệt tiêu số học `float32`:** *Ground truth* `float64`, `center()` trừ tâm $\boldsymbol{\mu}$ và `refine_fp64(x4)` xử lý dứt điểm giới hạn `0,97–0,995` của `IndexFlatL2`.
* **Giới hạn Spark BRP-LSH:** Do thiếu khuếch đại AND ($K=1$) trên $d=12$, tỷ lệ ứng viên bất biến theo $N$ (`65–97%`), trễ truy vấn đơn bị chi phối bởi job Spark (`281–488 ms`), `approxSimilarityJoin` OOM ở `1,41M` trên `4g`, và bộ nhớ `DenseVector` đạt `1.022,6 MiB`.
* **Độ nhạy `M` và `efSearch` của HNSW:** Trên `PEMS-BAY 1,41M`, `M=16` bị kẹt tối đa ở `0,948` (`efSearch=128`, `0,148 ms`), trong khi `M=32` đạt `0,954 → 0,975 → 0,981 → 0,992` (từ `0,079 ms` đến `0,252 ms`), dung lượng `430,7 MiB` khớp sát công thức $N(4d + 8M)$ cộng ~5,3% tầng trên.

### 3.4.2. Thực nghiệm chính thức Tuần 7 quy mô $6{,}28\text{M} \to 16{,}92\text{M}$ vector (`[CHỜ TUẦN 7 — [K7]]`)
* **[CHỜ TUẦN 7]:** Bổ sung kết quả lặp $\ge 3$ lần của mẻ `stride=1` trên VM 16 GB (`METR-LA` 6,28M và `PEMS-BAY` 16,92M vector; dự toán đỉnh RSS `10,5–11,5 GB`), đường cong `Recall@10` – `Latency` với `efConstruction ∈ {100, 200}` và đối chứng trên dữ liệu sạch `metr_la_cleaned.parquet` của `[T5]`.

---

## 3.5. KỊCH BẢN 4: CASE STUDY TP.HCM (HÀNG XANH + OPEN-METEO) VÀ WEB DASHBOARD

### 3.5.1. Kiểm chứng GIS 15 tiêu chí, rà soát thực địa & bối cảnh khí tượng
* **Đồ thị Hàng Xanh (`[D2]`, `[H9]`):** Đạt **19/20 tiêu chí `PASS` tổng hợp (14/15 Hàng Xanh + 5/5 METR-LA), 0 `FAIL`**, 1 `WARN` duy nhất tại nút biên `HX_20` (`1.117,4 m` trục Xô Viết Nghệ Tĩnh hướng Thị Nghè) được giữ lại để bảo toàn liên thông hành lang Nam; sai lệch tâm UTM 48N – Haversine tối đa `4,9 m`. Toàn bộ `9` cung một chiều (`E_05, E_08, E_13, E_19, E_21, E_27, E_31, E_35, E_36`) và `14` cặp hai chiều (`28` cung) khớp tổ chức giao thông thực tế ([hang_xanh_field_verification.md](../04_hcm_dashboard/hang_xanh_field_verification.md)).
* **Khí tượng `Open-Meteo` (`90` ngày, `2.160` giờ `16/08–13/11/2026`):** Ghi nhận **`898/2.160` giờ có mưa (`41,6%`)**, **`88/90` ngày có mưa** (tổng `696,5 mm`, ngày cao nhất `41,6 mm` ngày `22/09/2026`), cường độ giờ cực đại `10,4 mm/h` (`18/08 11:00`). Trong `111` giờ mưa vừa–lớn ($\ge 2{,}0\text{ mm/h}$), tần suất tập trung đậm vào khung tan tầm **`13:00–17:00`** (16h: `18` lần, 17h: `11` lần). Nhiệt độ TB `27,82°C` (`24,2–34,7°C`), ẩm TB `82,51%`, gió TB `7,37 km/h`. Tuân thủ Mục 2.5.2, dữ liệu chỉ đóng vai trò bối cảnh GIS và **không chạy hồi quy OLS chéo vùng**.

### 3.5.2. Ứng dụng Web Dashboard Streamlit (`[D4]`, `[D6]` — `PR #8`, `PR #10`)
Ứng dụng đa trang [04_hcm_dashboard/app.py](../04_hcm_dashboard/app.py) đã hoàn thiện **4 trang tương tác** đọc trực tiếp CSV/HTML đã nghiệm thu: (1) *Tổng quan pipeline* (`views/overview.py`, sơ đồ Graphviz nối trực tiếp LSH/ANN và bối cảnh thời tiết); (2) *GIS Hàng Xanh, METR-LA & thời tiết* (`views/gis.py`), tích hợp bản đồ Folium kèm tab **Bối cảnh thời tiết Open-Meteo** (`[D6]`: lượng mưa theo ngày, số giờ mưa `≥ 2,0 mm/h` theo giờ trong ngày và bản đồ đối chiếu vị trí ô lưới cách tâm Hàng Xanh `1.151 m`); (3) *Benchmark Explorer* (`views/benchmark.py`, hỗ trợ Dark Mode, hiển thị `mem_limit`, tự làm mới cache theo `mtime`); và (4) *LSH/ANN Explorer* (`views/similarity.py`, `[D6]`: vẽ đường cong đánh đổi `Recall@10` – độ trễ, scaling cấu hình đại diện, xử lý lặp trung vị và tự động nhận lần chạy chính thức `[K7]` khi cập nhật `knn_lsh_faiss_results.csv`).

---

## 3.6. ĐÁNH GIÁ ƯU NHƯỢC ĐIỂM VÀ KHẢ NĂNG MỞ RỘNG

* **Ưu điểm:** Tính tái lập cao (Data Contract 6 cột, đo tài nguyên cô lập `psutil`, khắc phục `float32` bằng `refine_fp64`, giải pháp Parquet trung gian cho `windows_to_numpy()`), minh bạch phương pháp luận (tách bạch California và TP.HCM).
* **Hạn chế:** Cụm Spark chạy `local[*]` nên chưa đo chi phí mạng cụm đa máy; Spark BRP-LSH thiếu khuếch đại AND trên 12 chiều; chưa có dữ liệu tốc độ thực địa 24/7 cùng kỳ tại Hàng Xanh để chạy OLS.
* **Mở rộng:** Sẵn sàng chuyển sang cụm YARN/EMR nhiều node, kết nối luồng Kafka + Structured Streaming và tích hợp dữ liệu Camera AI TP.HCM lên 37 cạnh đồ thị Hàng Xanh.
