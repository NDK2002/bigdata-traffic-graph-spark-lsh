# KỊCH BẢN QUAY 2 VIDEO CUỐI KỲ — NHÓM 11
## MÔN: PHÂN TÍCH DỮ LIỆU LỚN (`BIG DATA ANALYTICS`) — CITD / UIT

> **Cập nhật chốt Giai đoạn 4 (`19/12/2026`):** Đồng bộ 100% với **Quyển Báo cáo Word/PDF (65 trang, 0 lỗi Mục lục)**, **bộ trình bày 26 slide**, **52/52 unit test PASS** trong gói nộp (`61/61` toàn repo), **810 dòng** `knn_lsh_faiss_results.csv` (6 phương pháp + `+graph 24D`) và lượt chuẩn `2befd6f5` (`benchmark_results.csv`).  
> **Video Trình bày (`20–30 phút`, 26 slide, 4/4 thành viên):** Xem lời dẫn chi tiết từng slide tại [Kich_ban_bao_cao_26_slide.md](./Kich_ban_bao_cao_26_slide.md).  
> **Video Demo sản phẩm (`10–15 phút`, mục tiêu `12–14 phút`):** Sử dụng trực tiếp kịch bản & lệnh đã chạy kiểm chứng bên dưới.

---

## 0. NGUYÊN TẮC QUAY ĐỂ ĐÁP ỨNG CƠ CHẾ CHẤM CHÉO AI AGENT + GIẢNG VIÊN

1. **Mỗi con số đọc to đều đang hiện trên màn hình** (slide, terminal, file CSV/JSON hoặc Dashboard) và khớp 100% với Quyển Báo cáo & 26 Slide.
2. **Mỗi con số luôn kèm nhãn lượt đo:** tên bộ dữ liệu, số vector, `stride=1` hay `stride=12`, dữ liệu thô hay sạch GIGO, `run_id`.
3. **Trả lời rõ 3 ý cốt lõi trong 2 phút đầu của cả hai video:**
   > *"Đầu vào là chuỗi vận tốc 5 phút của METR-LA (`7,09 triệu` dòng, 207 cảm biến) và PEMS-BAY (`16,94 triệu` dòng, 325 cảm biến) lưu Parquet phân vùng `year_month`, gom 12 bước liên tiếp thành vector cửa sổ trượt 60 phút (`span = 55 phút`). Đầu ra là 10 cửa sổ lịch sử tương tự nhất cùng các độ đo hiệu năng (`Wall-clock Time`, `Peak RSS`, `Recall@10`, độ trễ `ms`, `index_mb`). Đề tài tập trung vào pipeline Big Data (PySpark/Parquet) và tìm kiếm tương đồng (Exact KNN, Spark BRP-LSH, FAISS HNSW/IVF-Flat/IVF-PQ), **không huấn luyện mô hình dự báo sâu**. Đồ thị Hàng Xanh (OSMnx) và thời tiết 90 ngày (Open-Meteo) là case study GIS độc lập, không ghép OLS với dữ liệu Mỹ."*
4. **Dùng cờ `python -B` khi chạy lệnh demo trong gói nộp** để Python không sinh thư mục rác `__pycache__` vào `03 Sản phẩm/1. Bộ data + code/code/`.
5. **Nói rõ giới hạn bằng lời:** Spark chạy `local[*]` trên máy đơn; Spark BRP-LSH chỉ có khuếch đại OR (`K=1`) nên chỉ đo ở `stride=12`; chưa có dữ liệu vận tốc 5 phút cùng kỳ tại Hàng Xanh để ước lượng OLS.

---

## I. YÊU CẦU ĐÓNG GÓI & TÊN TỆP ĐÍCH (THEO CHECKLIST)

| Tiêu chí | Video 1 — Trình bày đồ án (`02 Trình bày/`) | Video 2 — Demo sản phẩm (`03 Sản phẩm/2. Video demo sản phẩm/`) |
| :--- | :--- | :--- |
| **Đường dẫn & Tên tệp nộp** | `02 Trình bày/Video Trình bày Đồ án - Nhóm 11.mp4` | `03 Sản phẩm/2. Video demo sản phẩm/Video Demo Sản phẩm - Nhóm 11.mp4` |
| **Thời lượng quy định** | **20 – 30 phút** (mục tiêu `21 – 24 phút`, bám 26 slide) | **10 – 15 phút** (mục tiêu `12 – 14 phút`) |
| **Thành viên tham gia** | **Bắt buộc đủ 100% 4 thành viên** (`Hôn`, `Khang`, `Trung`, `Duy`) | Vũ Văn Duy dẫn chính (hoặc phối hợp phân đoạn với Hôn/Khang/Trung) |
| **Chất lượng khuyến nghị** | `1920×1080`, `30 fps`, H.264 + AAC 48 kHz (`-16 LUFS`), bật webcam | `1920×1080`, `30 fps`, H.264 + AAC 48 kHz (`-16 LUFS`), chữ terminal ≥ `14 pt` |

---

## II. KỊCH BẢN DEMO SẢN PHẨM `12 – 14 PHÚT` (ĐÃ CHẠY KIỂM CHỨNG NGÀY `19/12/2026`)

### Chuẩn bị trước khi bấm nút Record (5 phút)
- [ ] Tắt thông báo Windows/Zalo/Messenger; phóng chữ Terminal (`14–16 pt`) và trình duyệt (`110%`); **đảm bảo máy có Internet** để nền bản đồ OpenStreetMap hiển thị sắc nét.
- [ ] Mở sẵn 3 cửa sổ:
  1. **VS Code** mở thư mục `Đồ án/Nộp đồ án cuối kỳ - Nhóm 11/03 Sản phẩm/1. Bộ data + code/` (thấy rõ cả `code/` và `data/`).
  2. **PowerShell Terminal** đứng tại `Đồ án/Nộp đồ án cuối kỳ - Nhóm 11/03 Sản phẩm/1. Bộ data + code/code/` (đã trỏ đúng `.venv`).
  3. **Trình duyệt** mở sẵn `http://localhost:8501` sau khi chạy `streamlit run 04_hcm_dashboard/app.py`.

### Bảng lệnh demo đã kiểm chứng thực tế trên Windows PowerShell (`code/`)

> Đặt biến đường dẫn Python môi trường ảo một lần duy nhất trước khi quay:
> ```powershell
> $py = "..\..\..\..\.venv\Scripts\python.exe"
> ```
> *(Nếu quay trên macOS/Linux từ thư mục gốc repo `Đồ án/`, kích hoạt `source .venv/bin/activate` rồi thay `& $py` bằng `python` và `$env:TEMP\gis_demo` bằng `/tmp/gis_demo`.)*

| Mốc thời gian | Phân đoạn | Thao tác & Lệnh chạy trực tiếp trên màn hình | Kết quả thật phải xuất hiện & Điểm nhấn thuyết minh |
| :---: | :--- | :--- | :--- |
| **00:00 – 02:00** | **1. Cấu trúc gói nộp, Môi trường Spark & 52/52 Unit Tests** | 1. Chỉ cây thư mục `code/` (`01_data_ingestion` → `04_hcm_dashboard`, `requirements.txt`, `README.md`) và `data/` (`raw/`, `interim/`, `external/`).<br>2. Chạy kiểm tra môi trường:<br>`& $py -B 02_pyspark_gigo\spark_env_check.py`<br>3. Chạy trọn bộ unit tests của gói nộp:<br>`foreach ($d in @('01_data_ingestion','02_pyspark_gigo','03_benchmarks_similarity','04_hcm_dashboard')) { & $py -B -m unittest discover -s $d -p "test_*.py" -v }` | - Đọc ngắn gọn **đầu vào / đầu ra / phạm vi không huấn luyện dự báo sâu** (Mục 0).<br>- `spark_env_check.py` hiện **`KẾT QUẢ: 5/5 PASS`** (Java 17, PySpark 3.5, PyArrow, FAISS, Parquet Snappy phân vùng `year_month`, Arrow fallback=disabled).<br>- Tổng unit tests trong gói nộp đạt **`52/52 PASS`** (`5` ingestion + `18` GIGO/Cổng A + `24` benchmark/similarity + `5` dashboard AppTest 4/4 trang). *(Nếu chạy thêm `05_report_slides` ở repo gốc là `61/61 PASS`.)* |
| **02:00 – 05:00** | **2. Kiểm chứng GIGO, Data Contract & Cổng A (`532/532` cảm biến)** | 1. Mở nhanh `02_pyspark_gigo/parquet_schema_contract.md`, `02_pyspark_gigo/gigo_cleaning.py` (hàm `clean_frame` có kiểm định `split_ts` và ngưỡng nội suy `≤ 3 bước = 15 phút`) và `02_pyspark_gigo/evidence_gate_a/summary.json`.<br>2. Mở `01_data_ingestion/gigo_audit_report.md` chỉ rõ `575.302` ô `0.0` (`8,11%`) trên METR-LA. | - Giải thích Data Contract 6 cột `TIMESTAMP_NTZ`, nén Snappy (`METR-LA: 69,4 → 9,8 MiB` nén `7,11×`; `PEMS-BAY: 81,8 → 25,4 MiB` nén `3,22×`).<br>- Trình bày kết quả làm sạch & xác nhận Cổng A (`532/532` cảm biến kèm SHA-256): `METR-LA` `7.094.304 → 6.543.256` (`24.254` nội suy, `551.048` loại, `11.016` gap); `PEMS-BAY` `16.937.700 → 16.937.179` (`868` nội suy, `521` loại, `393` gap gồm 1 giờ DST `12/03/2017`).<br>- Chỉ rõ trong `smoke_test_lsh_faiss.py` điều kiện bắt buộc `span = 55 phút` (`11 × 300 s`) để không nối cửa sổ qua gap/DST. |
| **05:00 – 08:30** | **3. Benchmark Pandas vs. PySpark & Exact KNN / LSH / FAISS (HNSW, IVF-Flat, IVF-PQ, +graph 24D)** | 1. Mở `03_benchmarks_similarity/benchmark_summary_pems_bay.md` (lượt chuẩn **`2befd6f5`**) và các biểu đồ `03_benchmarks_similarity/figures/benchmark_pems_bay_*.png`.<br>2. Mở `03_benchmarks_similarity/knn_lsh_faiss_results.csv` (`810` dòng, đủ 6 phương pháp) và `03_benchmarks_similarity/smoke_test_lsh_faiss.py` (chỉ rõ hàm `run_ivf_pq()` tính lại khoảng cách thật `float64` ngoài khối đo giờ và `split_windows()` chia `temporal` holdout không dồn mốc 23:55).<br>3. Mở `03_benchmarks_similarity/figures/knn_lsh_faiss_recall_latency.png`. | - **Kịch bản 2 (`run 2befd6f5`, aarch64 4 CPU / `3,82 GB` RAM):** Mốc `1M` Pandas nhanh hơn do Spark chịu khởi động JVM `3,08 s`; đảo chiều ở `10M` (`GroupBy 1,40×`, `Rolling 1,03×`); tại `16,94M` dòng `rolling`, Pandas chạm `mem_limit > 3.217 MiB` còn PySpark hoàn tất trong **`4,179 s`** với **`2.185 MiB`**. Nhấn mạnh ngưỡng OOM phụ thuộc RAM máy đơn.<br>- **Kịch bản 3 chính (`stride=1`, 200 truy vấn):** FAISS HNSW (`M=32, efC=40, efS=64`) nhanh hơn Exact KNN **`113×`** trên `6,28M` METR-LA (`0,204 ms`, `Recall@10 = 0,9965`) và **`158×`** trên `16,92M` PEMS-BAY (`0,516 ms`, `Recall@10 = 0,9740`); ổn định trên bản sạch GIGO (`0,998 / 0,213 ms` & `0,990 / 0,490 ms`). Giải thích Spark BRP-LSH chỉ đo `stride=12` do `K=1` giữ `57%–97%` ứng viên.<br>- **Kịch bản 3 mở rộng (`stride=12`, `temporal`, `--calib-queries 50`):** `IVF-Flat` đạt `Recall@10 = 0,9970` (`0,268 ms`, chỉ **`66,38 MiB`** — gọn hơn HNSW `5,7×`); `IVF-PQ` nén còn `14,28 MiB` nhưng Recall thật `fp64` giới hạn `0,5950` (12D) / `0,3750` (24D); `+graph 24D` giúp HNSW đạt `0,9950` (`0,130 ms`, `+15%` RAM). |
| **08:30 – 13:00** | **4. Kiểm định GIS `--strict` & Demo trực tiếp Web Dashboard 4 trang (có nền OSM)** | 1. Chạy kiểm định GIS ra thư mục tạm:<br>`$tmp = Join-Path $env:TEMP "gis_demo"; New-Item -ItemType Directory -Force $tmp \| Out-Null; & $py -B 04_hcm_dashboard\build_gis_inspection_map.py --strict --output-dir $tmp`<br>2. Chuyển sang trình duyệt đã khởi chạy `streamlit run 04_hcm_dashboard/app.py` (`http://localhost:8501`), thao tác trực tiếp qua đủ **4 trang**:<br>• **Trang 1 (Tổng quan):** chỉ thẻ KPI 24,03M dòng & luồng 3 tầng.<br>• **Trang 2 (GIS Hàng Xanh / METR-LA & Thời tiết):** phóng to bản đồ nền **OpenStreetMap** cụm Hàng Xanh (`20` nút, `37` cung, `9` cung một chiều), chuyển tab METR-LA (`207` cảm biến) và biểu đồ 90 ngày mưa Open-Meteo (`898/2.160` giờ mưa, `27,81°C`).<br>• **Trang 3 (Benchmark Explorer):** xác nhận mặc định hiển thị lượt `2befd6f5`, đổi qua lại giữa Thời gian, Peak RAM và Speedup, chỉ điểm `mem_limit` của Pandas.<br>• **Trang 4 (LSH/ANN Explorer):** đổi giữa `METR-LA`, `PEMS-BAY`, bản sạch GIGO và `+graph 24D`, chỉ rõ cả 6 phương pháp (`Exact KNN`, `HNSW`, `IVF-Flat`, `IVF-PQ`, `Spark LSH`, `Spark LSH join`) cùng nhãn `skipped`. | - Log GIS hiện **`19 PASS / 1 WARN (HX_20: 1122 m) / 0 FAIL`**.<br>- Nhấn mạnh Dashboard đọc trực tiếp CSV/Parquet (không nhập tay), giữ tách biệt hoàn toàn dữ liệu Mỹ vs. bối cảnh TP.HCM (không chạy OLS chéo vùng) và hiển thị minh bạch mọi trường hợp `mem_limit` / `skipped`. |
| **13:00 – 13:30** | **5. Kiểm tra cổng gói nộp & Kết thúc** | 1. Chạy nhanh kiểm tra cổng tự động (từ repo gốc `Đồ án/`):<br>`& .\.venv\Scripts\python.exe -B 05_report_slides\verify_submission_package.py --skip-tests`<br>2. Tóm tắt khả năng tái lập sạch sẽ của toàn bộ sản phẩm và chào kết thúc. | - Khẳng định toàn bộ mã nguồn, dữ liệu, biểu đồ, Dashboard, Báo cáo 65 trang và 26 Slide đều đồng nhất 100% và tái lập được trực tiếp từ gói nộp `03 Sản phẩm/1. Bộ data + code/`. |

---

## III. QUY TRÌNH QUAY, GHÉP & CHUẨN HÓA ÂM LƯỢNG

1. **Quay Video Trình bày (`20–30 phút`, 4 thành viên):**
   - **Cách ít rủi ro nhất (Phương án A):** Họp Google Meet / MS Teams 4 người, 1 người chia sẻ toàn màn hình `Slide Báo cáo Đồ án - Nhóm 11.pptx` (26 slide), ghi bằng OBS (`1920×1080`, `30 fps`), cả 4 bạn bật mic + webcam và nối lời theo [Kich_ban_bao_cao_26_slide.md](./Kich_ban_bao_cao_26_slide.md).
   - **Dự phòng nếu lệch lịch (Phương án B):** Mỗi thành viên tự quay riêng phần slide của mình (`1920×1080`, bật webcam góc phải), rồi ghép và chuẩn hóa âm lượng `-16 LUFS` bằng `05_report_slides/video_tools/ghep_video.sh` (macOS/Linux/Git Bash có `ffmpeg`):
     ```bash
     bash 05_report_slides/video_tools/ghep_video.sh \
       -o "Nộp đồ án cuối kỳ - Nhóm 11/02 Trình bày/Video Trình bày Đồ án - Nhóm 11.mp4" \
       01_Hon_S1-7.mp4 02_Khang_S8.mp4 03_Trung_S9-11.mp4 04_Khang_S12-14.mp4 \
       05_Trung_S15.mp4 06_Duy_S16.mp4 07_Trung_S17.mp4 08_Duy_S18.mp4 \
       09_Khang_S19-20.mp4 10_Trung_S21.mp4 11_Duy_S22-24.mp4 12_Hon_S25.mp4 13_Duy_S26.mp4
     ```
2. **Quay Video Demo (`10–15 phút`):**
   - Quay 1 mạch bằng OBS (`1920×1080`, `30 fps`), có thể chạy qua `ghep_video.sh` với 1 clip để chuẩn hóa âm lượng `-16 LUFS` và `faststart` rồi lưu đúng vào:
     `Nộp đồ án cuối kỳ - Nhóm 11/03 Sản phẩm/2. Video demo sản phẩm/Video Demo Sản phẩm - Nhóm 11.mp4`.
3. **Rà soát cuối trước khi tải lên Google Drive:**
   - Đóng toàn bộ cửa sổ Word / PowerPoint để không còn tệp khóa tạm `~$*.docx` / `~$*.pptx`.
   - Chạy `python -B 05_report_slides/verify_submission_package.py` để xác nhận **100% PASS** mọi cổng kiểm tra (kể cả thời lượng 2 file MP4).
   - Xóa sạch mọi bản nháp cũ trên Google Drive lớp và **chỉ giữ duy nhất 1 phiên bản cuối cùng**.
