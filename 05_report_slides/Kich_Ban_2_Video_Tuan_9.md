# KỊCH BẢN QUAY 2 VIDEO CUỐI KỲ — TUẦN 9 (NHÓM 11)
## MÔN: PHÂN TÍCH DỮ LIỆU LỚN (`BIG DATA ANALYTICS`) — CITD / UIT

> **Trạng thái:** Cập nhật ngày `13/12/2026` (đồng bộ sau PR #15 Cổng B, PR #16 Cổng A, rà soát hậu kiểm `fix/post-merge-review-pr15-16` và kiểm thử lại `28/28` unit test + AppTest đủ 4 view) để nhóm rà tại buổi review chéo `15/12` và quay/dựng trong `16–19/12/2026` (nộp trước hạn `20/12/2026`).
> **Đồng bộ với:** [Khung Slide Báo cáo Phân tích dữ liệu lớn.pptx](../Khung%20Slide%20Báo%20cáo%20Phân%20tích%20dữ%20liệu%20lớn.pptx) (26 slide) · [Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md](./Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md)

---

## 0. NGUYÊN TẮC QUAY ĐỂ CHẤM QUA VIDEO — ĐỌC TRƯỚC KHI QUAY

**Bối cảnh ghi nhận tại buổi 8 (`07/12/2026`):**

- Bài cuối kỳ nộp **bằng video** và giảng viên **chấm dựa trên video**; giảng viên có thể dùng công cụ hỗ trợ để xem và đối chiếu nội dung giữa các nhóm, sau đó liên hệ riêng nhóm nào cần làm rõ. Hạn `20/12/2026` lấy theo kế hoạch nhóm, cần xác nhận lại với lớp.
- Khi nhóm báo cáo tiến độ, thầy hỏi hai câu: **"dữ liệu đầu vào là gì"** và **"mô hình của nhóm là gì"**, đồng thời góp ý cần trình bày kết quả sâu và kỹ hơn.

**Quy tắc quay** (cả lời nói lẫn chữ trên màn hình đều có thể được dùng để đối chiếu, nên làm đủ cả hai):

1. **Mỗi con số vừa đọc to, vừa hiện trên màn hình** (slide, terminal hoặc file CSV đang mở), và đọc đúng như chữ trên màn hình.
2. **Mỗi con số đi kèm nhãn lượt đo**: bộ dữ liệu, số vector, `stride`, dữ liệu thô hay đã làm sạch. Ví dụ: "HNSW trên PEMS-BAY 16,92 triệu vector, stride 1, dữ liệu thô: Recall@10 0,974". Không đọc số sơ bộ (`0,981`, `0,148 ms`, stride 12) như kết quả chính.
3. **Trả lời thẳng 2 câu thầy đã hỏi** ở đầu cả hai video (câu mẫu ở mục 0.1).
4. **Nói rõ giới hạn bằng lời**, không lướt qua: LSH chỉ đo ở stride 12; Spark chạy `local[*]`; chưa định lượng được tác động của mưa.
5. **Không khẳng định vượt quá bằng chứng.** Lệnh nào chạy trên video thì kết quả trên màn hình phải đúng như lời nói (số test hiện tại là `28/28`, không dùng số cũ `16/16`, `18/18`, `25/25` hay `27/27`).
6. Xuất thêm **phụ đề `.srt`** và **mục lục mốc giờ** đặt trong mô tả lúc nộp, để người chấm nhảy đúng đoạn.

### 0.1. Câu mẫu: đầu vào, đầu ra, mô hình (nói ở Video 1 phân đoạn 1 và Video 2 slide S04)

> "Đầu vào là dữ liệu tốc độ xe của METR-LA (7,09 triệu dòng) và PEMS-BAY (16,94 triệu dòng). Mỗi dòng gồm thời điểm, mã cảm biến và tốc độ, theo lưới 5 phút, lưu dạng Parquet. Nhóm gom 12 mốc liên tiếp của một cảm biến thành một vector 60 phút.
> Đầu ra là 10 cửa sổ trong quá khứ giống cửa sổ hiện tại nhất, cùng các số đo benchmark: độ trễ, Recall@10, bộ nhớ.
> Đồ án **không huấn luyện mô hình dự báo**. Nhóm so sánh 3 phương pháp tìm kiếm: Exact KNN làm chuẩn, Spark BRP-LSH và FAISS HNSW. Đồ thị Hàng Xanh và thời tiết Open-Meteo chỉ là bối cảnh GIS, không ghép với dữ liệu Mỹ."

---

## I. YÊU CẦU CHUNG & CHUẨN KỸ THUẬT QUAY

| Tiêu chí | Video 1: Demo Hệ thống & Mã nguồn | Video 2: Thuyết trình Đồ án cuối kỳ |
| :--- | :--- | :--- |
| **Thời lượng chuẩn rubric** | **10 – 15 phút** *(mục tiêu: **13 phút**)* | **20 – 30 phút** *(mục tiêu: **25 phút**)* |
| **Thành viên tham gia** | Vũ Văn Duy dẫn chính (hoặc phối hợp Hôn/Khang/Trung theo phân hệ) | **Bắt buộc đủ 100% 4 thành viên** (mỗi bạn `5,5 – 7,0 phút`) |
| **Định dạng khuyến nghị** | MP4 (`1920×1080`, `30 fps`, H.264, âm thanh rõ, không rè) | MP4 (`1920×1080`, `30 fps`, bật webcam góc màn hình khi thuyết trình) |
| **Tên tệp nộp gợi ý** | `Nhom11_Video1_Demo_HeThong_Code.mp4` | `Nhom11_Video2_ThuyetTrinh_4ThanhVien.mp4` |

### Checklist chuẩn bị trước khi bấm nút Record (10 phút)
- [ ] Tắt thông báo Windows/Zalo/Messenger; dọn thanh bookmark trình duyệt; phóng chữ terminal (`14–16 pt`) và trình duyệt (`110%`) để giảng viên đọc rõ trên video.
- [ ] Đồng bộ nhánh `main` sau khi nhóm chốt các sửa đổi, kiểm tra `git status` và kích hoạt đúng môi trường `.venv` của repo (không yêu cầu worktree sạch nếu chưa commit).
- [ ] Mở sẵn 3 cửa sổ: (1) VS Code hiển thị cây thư mục repo, (2) Terminal tại thư mục gốc `Đồ án`, (3) Trình duyệt mở sẵn `http://localhost:8501` (Dashboard đã tải xong cả nền bản đồ Leaflet).
- [ ] **Nguyên tắc quay Demo:** Không chờ Spark/FAISS chạy full `16,94M` vector suốt 20–30 phút ngay trên video; thay vào đó chạy trực tiếp **kiểm định GIS `--strict`**, **bộ 28/28 unit test** (`15` GIGO/Cổng A + `8` benchmark + `4` dashboard, trong đó AppTest đi qua đủ 4 view + `1` hình báo cáo; đã chạy lại ngày `13/12`, đều OK), **tái tạo biểu đồ**, mở **báo cáo JSON/CSV & bằng chứng Cổng A (`evidence_gate_a/`) kết quả thật đã ghi `run_id`/SHA-256** và thao tác trực tiếp trên **Web Dashboard 4 trang**.

---

## II. VIDEO 1 — KỊCH BẢN DEMO HỆ THỐNG & MÃ NGUỒN (`~13 PHÚT`)

> **Phụ trách dẫn chính:** Vũ Văn Duy (`26410031`) — 6 phân đoạn chi tiết khớp đúng 4 phần thời lượng trên **Slide 22** (`00:00–03:30`, `03:30–08:30`, `08:30–12:00`, `12:00–13:00`).

| Mốc thời gian | Phân đoạn | Thao tác / Lệnh chạy trực tiếp trên màn hình | Điểm nhấn cần thuyết minh |
| :---: | :--- | :--- | :--- |
| **00:00 – 01:00** | **1. Mở đầu & Kiến trúc Repo** | Mở VS Code chỉ cây thư mục `01_data_ingestion/` → `05_report_slides/` và `README.md`. | Đọc câu mẫu **mục 0.1** (đầu vào / đầu ra / mô hình). Giới thiệu Nhóm 11, kiến trúc 3 tầng: lõi Big Data Mỹ (`METR-LA` 7,09M, `PEMS-BAY` 16,94M) tách biệt rõ với Case Study TP.HCM (`Hàng Xanh` + `Open-Meteo`). |
| **01:00 – 03:30** | **2. Tầng Dữ liệu, Data Contract Parquet, GIGO & Cổng A** | Mở `02_pyspark_gigo/parquet_schema_contract.md`, `gigo_cleaning.py`, `verify_gate_a.py` và `evidence_gate_a/summary.json`. Chạy: `.\.venv\Scripts\python.exe -m unittest discover -s 02_pyspark_gigo -p "test_*.py" -v` (kết quả trên màn hình: `Ran 15 tests ... OK`) | Giải thích Data Contract 6 cột `TIMESTAMP_NTZ` phân vùng `year_month` (nén `3,22×–7,11×`). Chỉ rõ kết quả PR #12 & xác nhận Cổng A PR #16 (532 cảm biến + SHA-256): `METR-LA` `7.094.304 → 6.543.256` (`24.254` nội suy, `551.048` loại, `11.016` gap); `PEMS-BAY` `16.937.700 → 16.937.179` (`868` nội suy, `521` loại, `393` gap gồm `3.900` mốc DST `12/03/2017`). Khẳng định điều kiện `55 phút` không nối qua gap/DST. |
| **03:30 – 06:00** | **3. Tầng Benchmark Pandas vs. PySpark & Tinh chỉnh `[K4]`** | Mở `02_pyspark_gigo/spark_tuning.py` và `03_benchmarks_similarity/benchmark_results.csv` (`Run 2befd6f5`). Chạy: `.\.venv\Scripts\python.exe 05_report_slides\build_ch3_figures.py` rồi mở nhanh `fig_3_5_spark_tuning_scaling.png`. | Trình bày cơ chế tối ưu `[K4]` (`48` partitions + `AQE` + `Kryo` giảm `25%` thời gian & `34%` RAM). Chỉ rõ tại `16,94M` dòng tác vụ `rolling`, Pandas dừng vì `mem_limit > 3.217 MiB` còn PySpark hoàn tất trong `4,179 s` với `2.185 MiB` RAM. |
| **06:00 – 08:30** | **4. Tầng Truy vấn Lớn Exact KNN vs. Spark LSH vs. FAISS HNSW** | Mở `03_benchmarks_similarity/smoke_test_lsh_faiss.py` (hàm `sliding_windows` kiểm tra `end_ts - start_ts == 55 phút`), `knn_lsh_faiss_results.csv` và hình `03_benchmarks_similarity/figures/knn_lsh_faiss_recall_latency.png`. Chạy: `.\.venv\Scripts\python.exe -m unittest discover -s 03_benchmarks_similarity -p "test_*.py" -v` (`Ran 8 tests ... OK`) | Trình bày kết quả `[K7]` `stride=1` (`k=10`, 200 truy vấn): FAISS HNSW (`M=32, efC=40, efS=64`) nhanh hơn Exact KNN **`113×`** trên `6,28M` METR-LA (`0,204 ms`, `Recall@10=0,9965`) và **`158×`** trên `16,92M` PEMS-BAY (`0,516 ms`, `Recall@10=0,9740`); trên bản sạch GIGO (PR #15: `6,43M` & `16,93M`) giữ ổn định `0,998 / 0,213 ms` & `0,990 / 0,490 ms`. Giải thích vì sao **Spark BRP-LSH chỉ đo ở `stride=12`** (tới `1,41M` vector PEMS-BAY) và **không chạy ở `stride=1`**: cấu hình mặc định `L=8` phải tính `82–97%` ứng viên (`485–493 ms`/truy vấn); tinh chỉnh `L=16/32` giữ Recall@10 `≥ 0,9` vẫn cần `57–87%` ứng viên và `773–1.452 ms`/truy vấn; join theo lô tràn bộ nhớ ở `1,41M`. Nói rõ đây là giới hạn đo, không phải kết quả stride 1. |
| **08:30 – 12:00** | **5. Kiểm định GIS `--strict` & Demo trực tiếp Web Dashboard 4 trang** | Chạy: `mkdir $env:TEMP\gis_demo -Force; .\.venv\Scripts\python.exe 04_hcm_dashboard\build_gis_inspection_map.py --strict --output-dir $env:TEMP\gis_demo` (ghi HTML ra thư mục tạm để không ghi đè 2 file HTML đang được Git theo dõi, giữ `git status` sạch) → chỉ rõ `19/20 PASS, 0 FAIL` và `1 WARN` ở nút biên `HX_20` (log in `1122 m` theo Haversine; Chương 3 ghi `1.117,4 m` theo cột `dist_center_m`, chênh `4,3 m` nằm trong ngưỡng kiểm tra `≤ 25 m` → khi nói dùng "khoảng 1,12 km"). Chuyển sang trình duyệt `http://localhost:8501` (`streamlit run 04_hcm_dashboard/app.py`), bấm lần lượt 4 trang: **(1) Tổng quan**, **(2) GIS & Open-Meteo** (zoom cụm Hàng Xanh, mở tab thời tiết 90 ngày), **(3) Benchmark Explorer** (đổi metric thời gian / Peak RAM / Speedup), **(4) LSH/ANN Explorer** (đổi dataset, bật/tắt gộp trung vị theo `run_id`, chỉ mục `skipped`). | Nhấn mạnh Dashboard đọc trực tiếp CSV đã commit (không nhập tay), tự cập nhật theo kết quả mới, tách biệt bối cảnh thời tiết TP.HCM với dữ liệu Mỹ (không chạy OLS chéo vùng) và hiển thị minh bạch cấu hình `mem_limit`/`skipped`. |
| **12:00 – 13:00** | **6. Kiểm chứng Tái lập & Kết thúc** | Chạy nhanh kiểm thử còn lại (`04_hcm_dashboard` 4 + `05_report_slides` 1 → `5/5`; cả 4 nhóm test tổng **`28/28 PASS`** = `15` GIGO, gồm `9/9` test `verify_gate_a.py` + `8` benchmark + `4` dashboard (AppTest đủ 4 view) + `1` hình báo cáo) và mở nhanh `05_report_slides/Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md`. | Khẳng định toàn bộ mã nguồn, bảng và biểu đồ trong Báo cáo Word/PDF đều truy vết được về CSV/JSON nguồn và tái lập sạch lỗi. Chào kết thúc. |

---

## III. VIDEO 2 — KỊCH BẢN THUYẾT TRÌNH ĐỦ 4 THÀNH VIÊN (`~25 PHÚT`)

> **Bám sát 100% 26 slide** trong [Khung Slide Báo cáo Phân tích dữ liệu lớn.pptx](../Khung%20Slide%20Báo%20cáo%20Phân%20tích%20dữ%20liệu%20lớn.pptx).
> **Phân bổ thời lượng cân bằng cho cả 4 thành viên** (tổng **25 phút**, nằm đúng giữa ngưỡng `20–30 phút`):
> - **Trần Hoàng Hôn** (`26410046`): **6,5 phút** — Slides `1–7`, `11`, `24`, `26`
> - **Nguyễn Duy Khang** (`26410055`): **7,0 phút** — Slides `8`, `12–14`, `19`
> - **Phạm Thành Trung** (`26410141`): **6,0 phút** — Slides `9–10`, `15`, `17`, `20`
> - **Vũ Văn Duy** (`26410031`): **5,5 phút** — Slides `16`, `18`, `21–23`

### Bảng kịch bản chi tiết theo từng Slide

| Mốc giờ | Slide | Người trình bày | Thời lượng | Ý trọng tâm cần nói & Câu chuyển lời |
| :---: | :---: | :--- | :---: | :--- |
| **00:00 – 00:45** | **S01 – S02** | **Trần Hoàng Hôn** | 0,75p | Chào TS. Hà Minh Tân, giới thiệu Nhóm 11 đủ 4 thành viên, tên đề tài và cấu trúc 5 phần của bài báo cáo. |
| **00:45 – 02:30** | **S03 – S04** | **Trần Hoàng Hôn** | 1,75p | Đọc câu mẫu **mục 0.1** (đầu vào / đầu ra / mô hình). Động lực bài toán giao thông đồ thị 5 phút; nêu 3 nút thắt (8,11% ô `0.0`, Pandas tràn RAM `> 3.217 MiB`, Exact KNN tuyến tính) và kiến trúc lai Xương sống Mỹ + Minh họa Hàng Xanh TP.HCM. |
| **02:30 – 04:45** | **S05 – S07** | **Trần Hoàng Hôn** | 2,25p | Trình bày 5V Big Data (`7,09M` & `16,94M`), tóm tắt 5 công trình nền tảng (DCRNN, OSMnx, Spark, LSH, FAISS/HNSW) và 3 **Research Gap** gắn thẳng số liệu đo kiểm (`4,179 s`, `113×–158×`, `19/20 PASS`). *Chuyển lời:* *"Sau đây bạn Khang sẽ trình bày phần kiến trúc phân tán Apache Spark."* |
| **04:45 – 06:15** | **S08** | **Nguyễn Duy Khang** | 1,50p | Kiến trúc HDFS/Parquet Snappy (`TIMESTAMP_NTZ`, partition `year_month`), Spark DAG/Catalyst/AQE; chỉ vào **Hình Spark Tuning `[K4]`** chứng minh giảm `25%` thời gian (`47,75 s → 36,00 s`) và `34%` RAM (`5.273 → 3.504 MB`). *Chuyển lời cho Trung.* |
| **06:15 – 08:15** | **S09 – S10** | **Phạm Thành Trung** | 2,00p | Nguyên lý GIGO trên PySpark (sentinel `0.0`, giới hạn nội suy ≤ 3 bước / 20 phút, giữ ứng viên IQR, giữ đơn vị `mph`); nêu 4 điều kiện bắt buộc của OLS và kỷ luật **tuyệt đối không ghép** thời tiết TP.HCM 2026 với dữ liệu Mỹ 2012/2017. *Chuyển lời cho Hôn.* |
| **08:15 – 09:30** | **S11** | **Trần Hoàng Hôn** | 1,25p | Công thức đồ thị có hướng $G=(V,E,W)$ Hàng Xanh (`20` nút, `37` cung, `9` cung một chiều, `12.706,71 m`), chỉ vào **Hình 2.1** giải thích ma trận Gaussian ($\sigma = 626,83\text{ m}$, `135/400` ô khác 0 = `33,8%`) và Laplacian chuẩn hóa. *Chuyển lời cho Khang.* |
| **09:30 – 13:00** | **S12 – S14** | **Nguyễn Duy Khang** | 3,50p | Phân tích nút thắt Exact KNN $O(N\cdot d)$ và $O(N^2\cdot d)$; cơ chế toán học LSH ($(r_1, r_2, p_1, p_2)$-sensitive, $p$-stable L2, `bucketLength` & `numHashTables`); kiến trúc ANN FAISS (IVF-PQ về lý thuyết và trọng tâm thực nghiệm **HNSW** đồ thị đa tầng `M`, `efConstruction`, `efSearch`). *Chuyển lời cho Trung sang Chương 3.* |
| **13:00 – 14:00** | **S15** | **Phạm Thành Trung** | 1,00p | Mô tả quy mô thực tế 4 nguồn dữ liệu: `METR-LA` (`69,43 → 9,77 MiB`, `7,11×`), `PEMS-BAY` (`81,75 → 25,39 MiB`, `3,22×`), Hàng Xanh (`20/37`) và Open-Meteo (`90` ngày, `2.160` giờ, `27,81°C`, `696,5 mm`). *Chuyển lời cho Duy.* |
| **14:00 – 15:00** | **S16** | **Vũ Văn Duy** | 1,00p | Giới thiệu 3 môi trường thực nghiệm (`aarch64` 4 vCPU / 3,82 GiB cho `[D1–D3]`, VM `Ubuntu 24.04 x86_64` 6 vCPU / 7,75 GiB cho `[K4]/[K6]` nâng lên 15,6 GiB cho `[K7]`, WSL/Python 3.10–3.11 cho GIGO/Cổng A/Dashboard) và bộ 2 nhóm chỉ số hệ thống & truy vấn (`Recall@10` chuẩn `float64`, trung vị lặp). *Chuyển lời cho Trung.* |
| **15:00 – 16:45** | **S17** | **Phạm Thành Trung** | 1,75p | Trình bày **KB1 GIGO** kèm **Hình 3.1**: audit thô (`575.302` ô `0.0` = `8,11%`, đỉnh `00:00` `10,45%`), kết quả làm sạch PR #12 (`6.543.256` & `16.937.179` dòng) và xác nhận độc lập Cổng A PR #16 trên 532 cảm biến (`verify_gate_a.py`, lưu CSV & SHA-256: `11.016` gap METR-LA; `393` gap gồm `3.900` mốc DST PEMS-BAY; quy tắc `55 phút` không nối qua gap/DST). *Chuyển lời cho Duy.* |
| **16:45 – 18:15** | **S18** | **Vũ Văn Duy** | 1,50p | Trình bày **KB2 Pandas vs. PySpark (`1M–16,94M`)** kèm **Hình thời gian thực thi**: chỉ rõ dấu `× mem_limit` của Pandas tại `16,94M` rolling (`> 3.217 MiB`), PySpark hoàn tất `4,179 s / 2.185 MiB` và điểm hòa vốn vượt startup JVM (`3,08 s`). *Chuyển lời cho Khang.* |
| **18:15 – 20:15** | **S19** | **Nguyễn Duy Khang** | 2,00p | Trình bày **KB3 Exact KNN vs. Spark LSH vs. FAISS HNSW** kèm **Hình `[K7]`**: chỉ rõ cụm điểm HNSW nằm góc trên-trái (`0,204 ms / 113× / 0,9965` và `0,516 ms / 158× / 0,9740`) so với ngôi sao đỏ Exact KNN (`23,002 ms` & `81,670 ms`); phân tích vì sao Spark BRP-LSH chỉ đo được ở `stride=12` (cấu hình `L=8` cần `82–97%` ứng viên, `485–493 ms`/truy vấn; join theo lô tràn bộ nhớ ở `1,41M`) nên không đưa vào mẻ stride 1, và kết quả đối chứng `raw→sạch` PR #15 đã chốt Cổng A qua PR #16 (`0,998 / 0,213 ms` trên `6,43M` & `0,990 / 0,490 ms` trên `16,93M`, khẳng định làm sạch giữ nguyên đánh đổi HNSW, không nối qua gap/DST). *Chuyển lời cho Trung.* |
| **20:15 – 21:30** | **S20** | **Phạm Thành Trung** | 1,25p | Trình bày **KB4 Case Study TP.HCM**: kết quả kiểm định GIS `19/20 PASS (0 FAIL)`, đặc trưng mùa mưa Open-Meteo (`898/2.160` giờ mưa, đỉnh `41,6 mm/ngày`, `111` giờ `≥ 2 mm/h`) và nhắc lại ranh giới không chạy OLS khi chưa có chuỗi tốc độ Hàng Xanh cùng kỳ. **Câu kết luận về mưa** (nháp chờ nhóm duyệt: [draft_ket_luan_tac_dong_mua.md](./draft_ket_luan_tac_dong_mua.md)): *"Hơn một nửa số giờ mưa vừa–lớn (57/111) rơi vào khung 13:00–17:59, nên mưa là yếu tố cần đưa vào khi phân tích ùn tắc ở Hàng Xanh; nhưng nhóm chưa định lượng được mức giảm tốc độ vì chưa có dữ liệu tốc độ Hàng Xanh cùng kỳ."* *Chuyển lời cho Duy.* |
| **21:30 – 24:30** | **S21 – S23** | **Vũ Văn Duy** | 3,00p | Giới thiệu **Web Dashboard Streamlit 4 trang** (S21 — chỉ ảnh màn hình thực tế sau khi cập nhật Tuần 8), tóm lược luồng **Video Demo 10–15 phút** (S22) và tổng kết 4 thành tựu định lượng chính của đồ án (S23). *Chuyển lời cuối cho Hôn.* |
| **24:30 – 25:30** | **S24 – S26** | **Trần Hoàng Hôn** | 1,00p | Thẳng thắn nêu 4 hạn chế kỹ thuật (`local[*]`, gap lưới 5 phút, giới hạn BRP-LSH, thiếu cảm biến 24/7 Hàng Xanh), đề xuất hướng phát triển (Kafka + Spark Streaming đa node + ST-GNN/GraphRAG), điểm qua danh mục 5 tài liệu tham khảo chính (S25) và cảm ơn Thầy (S26). |

---

## IV. QUY TRÌNH QUAY & KIỂM DUYỆT TRƯỚC KHI NỘP (`16–19/12/2026`)

1. **Cách quay ít rủi ro nhất cho Video 2 (4 thành viên online):**
   - **Phương án A (tự nhiên nhất):** Họp Google Meet/Teams 4 người, Hôn share full-screen Slide 26 trang, ghi hình bằng OBS (`1080p`), cả 4 bạn bật mic/cam và nối lời trực tiếp theo bảng mốc giờ ở Mục III (chỉ cần tập dượt 1 lượt `16/12` rồi quay chốt `17/12`).
   - **Phương án B (dự phòng nếu lệch lịch):** Mỗi thành viên quay riêng phần slide của mình ở cùng độ phân giải `1920×1080` + bật cam góc trên-phải, gửi file về Duy ghép nối bằng CapCut/FFmpeg và cân bằng âm lượng đồng nhất (`-16 LUFS`).
2. **Checklist kiểm duyệt trước khi tải lên Drive lớp (`19/12`):**
   - [ ] Video 1 nằm trong `10–15 phút`, chữ terminal/Dashboard đọc rõ, không bị lỗi `Traceback` chưa giải thích.
   - [ ] Video 2 nằm trong `20–30 phút`, có đủ mặt/giọng của cả 4 thành viên (`Hôn`, `Khang`, `Trung`, `Duy`).
   - [ ] Mọi con số đọc trong 2 video khớp 100% với **Báo cáo Word + PDF cuối kỳ** và **Slide 26 trang**.
   - [ ] Mỗi con số đọc to **đều đang hiện trên màn hình** và có nhãn lượt đo (dataset, số vector, stride, thô/sạch) — mục 0, quy tắc 1–2.
   - [ ] Cả 2 video có đoạn trả lời **đầu vào / đầu ra / mô hình** (mục 0.1) trong 2 phút đầu.
   - [ ] Các giới hạn được nói bằng lời: LSH chỉ stride 12, `local[*]`, chưa định lượng tác động của mưa.
   - [ ] Lệnh chạy trên video cho đúng kết quả đã nói (`28/28` test, GIS `19 PASS / 1 WARN / 0 FAIL`).
   - [ ] Có phụ đề `.srt` và mục lục mốc giờ đi kèm khi nộp.
   - [ ] Thử phát lại 2 tệp MP4 trên máy khác / Google Drive trước khi chốt nộp ngày `20/12/2026`.
