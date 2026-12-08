# CHECKLIST ĐỐI CHIẾU TRUY VẾT SỐ LIỆU BÁO CÁO & BIÊN BẢN SYNC TUẦN 8

> **Người lập:** Trần Hoàng Hôn (`26410046`) — Trưởng nhóm / Tổng biên tập Báo cáo Nhóm 11  
> **Ngày rà soát:** `08/12/2026` (đối chiếu với nhánh `main` tại commit `30c198f`)  
> **Phạm vi:** Thực hiện đầu việc Tuần 8 của Trưởng nhóm theo [Kế hoạch thực hiện Tuần 8.md](../Kế%20hoạch%20thực%20hiện%20Tuần%208.md) — rà nguồn số liệu toàn bộ Quyển Báo cáo, giữ ranh giới giữa phần đã đo/đã merge, phần đo cục bộ chờ xác nhận Cổng A, và phần chờ Cổng B / Tuần 9.

---

## I. PHÂN LOẠI TRẠNG THÁI CHỨNG CỨ ĐẾN `08/12/2026`

| Ký hiệu | Ý nghĩa ranh giới | Cách đưa vào Báo cáo |
| :---: | :--- | :--- |
| **`[OK-MAIN]`** | Đã chạy, có tệp CSV/JSON/code nguồn trên `main` và đã đối khớp tự động ngày `08/12`. | Trình bày như kết quả chính thức đã kiểm chứng. |
| **`[OK-LOCAL]`** | Script đã lên `main`, nhưng kết quả chạy cục bộ (`06/12`) nằm trong `data/interim/audit_week4/` (bị `.gitignore`), cần **Trung** xác nhận chéo tại Cổng A. | Nêu rõ là kết quả kiểm toán/thăm dò cục bộ ngày `06/12` cùng giới hạn phạm vi (không khái quát thành benchmark quy mô lớn). |
| **`[PENDING]`** | Chưa chạy hoặc chưa nghiệm thu sau bản vá mới nhất (`08/12`). | Ghi rõ trạng thái chờ Tuần 8–9 hoặc giới hạn; **không** đánh dấu hoàn thành trước khi có tệp nguồn và review. |

---

## II. BẢNG TRUY VẾT SỐ LIỆU BÁO CÁO → NGUỒN CHỨNG CỨ

| Bảng / Hình / Mục trong Báo cáo | Nguồn kiểm chứng trực tiếp trên repo | Trạng thái | Ghi chú đối chiếu (`08/12/2026`) |
| :--- | :--- | :---: | :--- |
| **Bảng 0.1** (Danh mục từ viết tắt) | Chuẩn hóa từ các thuật ngữ dùng xuyên suốt Ch.1–3 | `[OK-MAIN]` | 17 thuật ngữ khớp văn bản toàn quyển. |
| **Bảng 1.1 & Bảng 3.1** (Quy mô 4 nguồn dữ liệu) | `01_data_ingestion/gigo_audit_report.md`, `hang_xanh_nodes.csv`, `hang_xanh_edges.csv`, `hang_xanh_adjacency_gaussian.csv`, `open_meteo_hcm_sample.csv`, kích thước thực `data/raw/*.csv` & `data/interim/*_sample.parquet` | `[OK-MAIN]` | `METR-LA`: `69,43 MiB → 9,77 MiB` (`7,11×`, 4 partitions, `7.094.304` dòng); `PEMS-BAY`: `81,75 MiB → 25,39 MiB` (`3,22×`, 6 partitions, `16.937.700` dòng); Hàng Xanh: `20` nút / `37` cạnh (`12.706,71 m`); Open-Meteo: `2.160` dòng (`90` ngày). |
| **Bảng 1.2** (Ánh xạ thư mục mã nguồn) | Cấu trúc repo `01_data_ingestion/` – `05_report_slides/` | `[OK-MAIN]` | Khớp vai trò từng thành viên trong `README.md`. |
| **Bảng 1.3** (Khảo sát 5 công trình IEEE/ACM) | `05_report_slides/literature_survey_notes.md`, 15 TLTK IEEE | `[OK-MAIN]` | Khớp trích dẫn `[1]–[5]`. |
| **Bảng 1.4** (Ma trận Research Gap) | `03_benchmarks_similarity/benchmark_results.csv`, `knn_lsh_faiss_results.csv`, `04_hcm_dashboard/gis_inspection_notes.md` | `[OK-MAIN]` | **Đã rà & sửa ngày `08/12`:** cập nhật `Gap 2` bổ sung mốc `[K7]` `6,28M/16,92M` (`0,204 ms / 113×`, `0,516 ms / 158×`) cạnh mốc sơ bộ `1,41M`, và đồng bộ `Gap 3` thành `19/20 PASS (14/15 Hàng Xanh + 5/5 METR-LA, 0 FAIL)`. |
| **Hình 1.1** (Kiến trúc Pipeline 3 tầng) | `05_report_slides/figures/fig_1_1_pipeline_architecture.png` | `[OK-MAIN]` | Tồn tại trên đĩa (`fig_1_1_pipeline_architecture.png`). |
| **Bảng 2.1** (Cấu hình Spark `[K1]` & `[K4]`) | `02_pyspark_gigo/spark_tuning.py`, `Hướng dẫn tối ưu Spark và lát cắt.md` | `[OK-MAIN]` | Khớp `K1_CONF` và `tuned_conf()` (`48` partitions, `AQE`, `16m`, `KryoSerializer`, Arrow fallback=`false`). |
| **Bảng 2.2 & Hình 2.1** (20 nút Hàng Xanh & ma trận Gaussian $W$) | `01_data_ingestion/hang_xanh_nodes.csv`, `hang_xanh_adjacency_gaussian.csv`, `05_report_slides/figures/fig_2_1_hang_xanh_gaussian_graph.png` | `[OK-MAIN]` | `20` nút (`HX_01–HX_20`), `37` cạnh (`28` hai chiều + `9` một chiều), `343` cặp Dijkstra hữu hạn ($\mu = 1.257,44\text{ m}$, $\sigma = 626,83\text{ m}$), `135/400` ô $W \neq 0$ (`33,75%` → `33,8%`). |
| **Bảng 2.3** (So sánh lý thuyết Exact KNN, Spark BRP-LSH, IVF-PQ, HNSW) | `05_report_slides/draft_c2_spark_lsh_math.md` & `Bản thảo Toàn văn Chương 2.md` | `[OK-MAIN]` | Khớp ký hiệu và độ phức tạp chuẩn hóa. |
| **Bảng 3.2, 3.3, 3.4 & Hình 3.1** (Spark Tuning `[K4]` & `windows_to_numpy()`) | `02_pyspark_gigo/spark_tuning_results.csv` (`Run 4f0bc93b`), `spark_tuning_sweep.csv`, `Hướng dẫn tối ưu Spark và lát cắt.md` §4, `fig_3_5_spark_tuning_scaling.png` | `[OK-MAIN]` | Kiểm tra toàn bộ `16` hàng × `3` profile trong Bảng 3.2 và `4` mức partition trong Bảng 3.3 đều khớp trung vị CSV. |
| **Bảng 3.5, 3.6 & Hình 3.2** (Audit GIGO dữ liệu thô `[T3]`) | `01_data_ingestion/gigo_audit_report.md`, `metr-la_sensor_audit.csv`, `metr-la_hourly_audit.csv`, `pems-bay_sensor_audit.csv`, `pems-bay_hourly_audit.csv`, `fig_3_1_gigo_and_weather_context.png` | `[OK-MAIN]` | `METR-LA`: `575.302` ô `0.0` (`8,1094%`), `34` cảm biến $\ge 10\%$, `8` cảm biến $\ge 15\%$, đỉnh giờ `00:00` (`10,45%`), thấp nhất `20:00` (`3,96%`), top `718076` (`20,10%`). `PEMS-BAY`: `521` ô `0.0`, `868` ngoại lai `> 80 mph`. |
| **Bảng 3.7** (Kết quả pipeline GIGO `[T4]/[T5]` — PR #12) | `data/interim/metr_la_cleaned_gigo_report.json`, `pems_bay_cleaned_gigo_report.json` | `[OK-MAIN]` | `METR-LA`: `7.094.304 → 6.543.256` (`24.254` nội suy, `551.048` loại, `34,871 s`). `PEMS-BAY`: `16.937.700 → 16.937.179` (`868` nội suy, `521` loại, `57,131 s`). |
| **Bảng 3.7 (2 dòng cuối) & §3.2.2 / §3.4.2(d)** (Audit lưới 5 phút & ghép cặp `10K`) | `02_pyspark_gigo/gap_origin_audit.py`, `03_benchmarks_similarity/paired_raw_clean_audit.py`, `data/interim/audit_week4/bao_cao_bo_sung_week4.md` | `[OK-LOCAL]` | `METR-LA` clean: `0` trùng, `0` lệch lưới, `11.016` gap / `549.235` mốc thiếu nội bộ + `1.813` ngoài biên clean = `551.048`. `PEMS-BAY` clean: `393` gap / `4.421` mốc thiếu nội bộ (`3.900` DST + `521` `>80 mph`). Ghép cặp `10K`: `0/10.050` đổi khi loại `0.0`; `247/10.050` đổi (`10/50` truy vấn đổi top-10, trùng TB `97,8%`) khi giữ `0.0`. **Chờ Trung xác nhận Cổng A.** |
| **Bảng 3.8 & Hình 3.3–3.5** (Pandas vs. PySpark `1M–16,94M`) | `03_benchmarks_similarity/benchmark_results.csv` (`Run 2befd6f5`), `benchmark_summary_pems_bay.md`, `05_report_slides/draft_c3_benchmark_analysis.md`, `benchmark_pems_bay_{wall_time,peak_ram,speedup}.png` | `[OK-MAIN]` | Khớp tuyệt đối cả `12` tổ hợp dòng × tác vụ (`startup median = 3,08 s`, Pandas `mem_limit > 3.217 MiB`, PySpark `4,179 s / 2.185 MiB`). |
| **Bảng 3.9, 3.10 & Hình 3.6** (Sơ bộ Exact KNN vs. Spark LSH vs. FAISS HNSW `stride=12` `[K3]/[K6]`) | `03_benchmarks_similarity/knn_lsh_faiss_results.csv` (`run_id=20261125T174133Z`), `knn_lsh_faiss_prelim_log.md`, `fig_3_6_knn_lsh_faiss_tradeoff.png` | `[OK-MAIN]` | Khớp toàn bộ `19` dòng Bảng 3.9 và `4` dòng độ nhạy `M=16/32` Bảng 3.10. |
| **Bảng 3.11, 3.12 & Hình 3.7** (Chính thức `[K7]` `stride=1` raw & LSH tuning `stride=12` — PR #11 + `17d6efd`) | `03_benchmarks_similarity/knn_lsh_faiss_results.csv` (`19` runs `stride=1`, `6` runs `stride=12` ngày `03–04/12`), `03_benchmarks_similarity/figures/knn_lsh_faiss_recall_latency.png` | `[OK-MAIN]` | Khớp trung vị 3 lần lặp (và trung vị 9 lần lặp Exact KNN mốc `all`: `23,002 ms` METR-LA, `81,670 ms` PEMS-BAY), đỉnh RSS `5.674 MiB` & `10.481 MiB`, `index_mb` `1.915,9` & `5.166,9 MiB`. |
| **§3.4.2(d) — Đối chứng `[K7]` quy mô lớn trên Parquet sạch** | `03_benchmarks_similarity/knn_lsh_faiss_results.csv` (`0` dòng `*_cleaned.parquet`) | `[PENDING]` | **Chờ Khang & Trung qua Cổng A/B** trong Tuần 8 (`10–12/12`) hoặc chốt phân tích giới hạn. |
| **Bảng 3.13 & Bảng 3.14** (Kiểm chứng GIS Hàng Xanh & METR-LA) | `04_hcm_dashboard/build_gis_inspection_map.py --strict`, `gis_inspection_notes.md`, `hang_xanh_field_verification.md`, `hang_xanh_edges.csv` | `[OK-MAIN]` | Đã chạy lại `--strict` ngày `08/12`: `14 PASS + 1 WARN (HX_20) + 0 FAIL` (Hàng Xanh) và `5 PASS + 0 FAIL` (METR-LA) = `19/20 PASS`; `9` cung một chiều khớp từng m/làn đường. |
| **Bảng 3.15** (Thống kê 90 ngày Open-Meteo Hàng Xanh) | `01_data_ingestion/open_meteo_hcm_sample.csv` | `[OK-MAIN]` | **Đã sửa ngày `08/12`:** nhiệt độ TB chính xác là **`27,81°C`** (`27,8149°C`), bản cũ ghi `27,82°C`. Các chỉ số khác (`898/2.160` giờ mưa, `88/90` ngày, `696,5 mm`, đỉnh ngày `41,6 mm`, đỉnh giờ `10,4 mm/h`, `111` giờ $\ge 2,0\text{ mm/h}$, ẩm `82,51%`, gió `7,37 km/h`) khớp 100%. |
| **§3.5.3 — Web Dashboard 4 trang** | `04_hcm_dashboard/app.py`, `dashboard_data.py`, `views/*.py` | `[PENDING]` | Mã nguồn đã merge (`b5215d2`, `08/12`); **chờ Duy** chạy checklist nghiệm thu cuối trên giao diện sau bản vá và chụp ảnh minh họa. |
| **Bảng 4.1 & Kết luận** | Tổng hợp Ch.1–Ch.3 | `[OK-MAIN]` | Đã rà đồng bộ `19/20` chỉ tiêu GIS (`08/12`); **giữ nguyên lưu ý chờ Tuần 8** cho phần đối chứng sạch `[K7]` cho đến khi Khang bàn giao kết quả. |
| **Mục lục, Danh mục Hình/Bảng (.docx) & PDF cuối kỳ** | `populate_report_docx.py`, `Khung Báo cáo Đồ án Phân tích dữ liệu lớn.docx` | `[OK-MAIN]` *(Word TOC)* / `[PENDING]` *(PDF)* | Bản `.docx` cập nhật lại TOC & Danh mục Hình/Bảng bằng Microsoft Word ngày `08/12`; xuất PDF nộp cuối kỳ chuyển tiếp sang Tuần 9 (`16–20/12`) sau khi khóa Chương 3. |

---

## III. CÁC SAI LỆCH ĐÃ PHÁT HIỆN & XỬ LÝ NGAY NGÀY `08/12/2026`

1. **Nhiệt độ trung bình Open-Meteo (`Bảng 3.15` & Chương 3 §3.5.2):** Sửa `27,82°C` $\rightarrow$ **`27,81°C`** theo `mean(temperature_2m) = 27.814861°C` từ `open_meteo_hcm_sample.csv`.
2. **Đồng bộ Chương 1 (`Bảng 1.4` trong `populate_report_docx.py`):** Bổ sung kết quả chính thức `[K7]` (`0,204 ms / 113×` trên `6,28M` METR-LA và `0,516 ms / 158×` trên `16,92M` PEMS-BAY) bên cạnh mốc sơ bộ `1,41M`, và đồng bộ chỉ tiêu GIS `19/20 PASS (14/15 Hàng Xanh + 5/5 METR-LA, 0 FAIL)` giữa `Bảng 1.4`, `Bảng 3.13` và `Bảng 4.1`.
3. **Đồng bộ [Bản thảo Mở đầu và Chương 1.md](./Bản%20thảo%20Mở%20đầu%20và%20Chương%201.md):** Chuẩn hóa dấu thập phân tiếng Việt (`7,09`, `69,4 MB`, `9,8 MB`, `25,4 MB`), sửa ký hiệu độ phức tạp `O(N) -> O(1)` thành `O(N·d) -> xấp xỉ O(log N)` cho HNSW, cập nhật đúng hạ tầng thực nghiệm (`aarch64` 4 vCPU & VM `Ubuntu 24.04 x86_64` 6 vCPU/15 GiB RAM) và vai trò Web Dashboard Streamlit.
4. **Cập nhật Mục lục & Danh mục Hình/Bảng trong Word (`populate_report_docx.py`):** Bổ sung cơ chế fallback gọi PowerShell COM (`Word.Application` với `Find` theo style) khi môi trường Python chưa cài `pywin32`, giúp `DANH MỤC HÌNH VẼ` và `DANH MỤC BẢNG` mang số trang thật thay vì `(Cập nhật số trang trong Word)`.

---

## IV. KHUNG BIÊN BẢN SYNC KHỞI ĐỘNG TUẦN 8 (CHỜ NHÓM XÁC NHẬN `09/12/2026`)

> Trưởng nhóm (**Trần Hoàng Hôn**) chuẩn bị sẵn khung quyết định dưới đây để cả 4 thành viên rà và xác nhận tại buổi sync đầu Tuần 8:

1. **Cổng A (`09–10/12`, Trung + Khang):**
   - [ ] Trung xác nhận chéo số liệu `gap_origin_audit.py` (`06/12`) với `*_cleaned_gigo_report.json` và kiểm tra biên đầu/cuối; ký chốt điều kiện cửa sổ `end_ts - start_ts = 55 phút` trên `*_cleaned.parquet`.
   - [ ] Trung & Khang thống nhất cách chọn tập truy vấn giữa `raw` và `clean` khi `n_windows` chênh lệch (dùng `split_base_queries` riêng kèm ghi rõ giới hạn hay dùng khóa chung).
2. **Cổng B (`10–12/12`, Khang):**
   - [ ] Chạy `benchmark_knn_lsh_faiss.py` (`Exact KNN` vs `FAISS HNSW`, `--keep-zero --skip-lsh`) trên `metr_la_cleaned.parquet` / `pems_bay_cleaned.parquet` ở các mốc khả thi trên VM 16 GB **hoặc** chốt văn bản ghi rõ giới hạn (dựa trên đối chứng ghép cặp `10K`).
3. **Nghiệm thu Dashboard & Slide 26 trang (`12–14/12`, Duy + cả nhóm):**
   - [ ] Duy kiểm thử 4 trang Dashboard sau bản vá `b5215d2`, chụp ảnh minh họa và cập nhật [Khung Slide Báo cáo Phân tích dữ liệu lớn.pptx](../Khung%20Slide%20B%C3%A1o%20c%C3%A1o%20Ph%C3%A2n%20t%C3%ADch%20d%E1%BB%AF%20li%E1%BB%87u%20l%E1%BB%9Bn.pptx) khớp số liệu PR #11/#12.
4. **Khóa Chương 3 & lịch Tuần 9 (`14–15/12`, Hôn + cả nhóm):**
   - [ ] Review chéo toàn quyển Word (`> 40` trang), chốt lịch xuất PDF đồng nhất và lịch quay 2 Video (Demo 10–15p, Thuyết trình 4 người 20–30p) trước hạn `20/12/2026`.
