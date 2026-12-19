# ĐỒ ÁN MÔN HỌC: PHÂN TÍCH DỮ LIỆU LỚN (BIG DATA ANALYTICS)
> **Trạng thái chốt nộp bài (`19/12/2026`):** Đã đồng bộ 100% theo sheet `YeuCau` trong [Final_Project.xlsx](../Final_Project.xlsx): Quyển báo cáo Word/PDF **62 trang** (0 lỗi Mục lục/Bookmark), bộ trình bày **26 slide** tại [Slide Báo cáo Đồ án - Nhóm 11.pptx](Nộp%20đồ%20án%20cuối%20kỳ%20-%20Nhóm%2011/02%20Trình%20bày/Slide%20Báo%20cáo%20Đồ%20án%20-%20Nhóm%2011.pptx) kèm kịch bản thuyết trình 4 thành viên (`20–30 phút`) tại [Kich_ban_bao_cao_26_slide.md](05_report_slides/Kich_ban_bao_cao_26_slide.md), và kịch bản demo sản phẩm (`10–15 phút`) tại [Kich_Ban_2_Video_Tuan_9.md](05_report_slides/Kich_Ban_2_Video_Tuan_9.md). Toàn bộ mã nguồn kiểm thử đạt **69/69 unit test PASS** trong gói nộp.

## PIPELINE XỬ LÝ DỮ LIỆU LỚN GIAO THÔNG ĐỒ THỊ KHÔNG–THỜI GIAN BẰNG APACHE SPARK & LSH/ANN (METR-LA/PEMS-BAY VÀ CASE STUDY TP.HCM)

> **Đơn vị đào tạo:** Trường Đại học Công nghệ Thông tin (UIT) – ĐHQG-HCM (CITD)  
> **Giảng viên hướng dẫn:** TS. Hà Minh Tân  
> **Nhóm thực hiện:** Nhóm 11 *(4 thành viên – HK1, Năm học 2026–2027)*  
> **Phạm vi thực hiện:** Đồ án độc lập, trọn vẹn cho môn *Phân tích dữ liệu lớn* (`Tuần 4 – Tuần 9`, hoàn tất trước `20/12/2026`)

---

## 1. Thành viên Nhóm 11

| STT (Lớp) | Họ và Tên | MSSV | Vai Trò Chuyên Trách Trong Đồ Án |
| :---: | :--- | :---: | :--- |
| 1 *(52)* | **Trần Hoàng Hôn** *(NT)* | `26410046` | Trưởng nhóm / PM, Kiến trúc đồ thị `OSMnx` TP.HCM, Mở đầu + Chương 1 & biên tập Báo cáo (PDF nộp `62` trang, yêu cầu trên `40` trang) |
| 2 *(55)* | **Nguyễn Duy Khang** | `26410055` | Kỹ sư **Apache Spark (PySpark) / Parquet** & Thuật toán tìm kiếm lớn (**KNN vs. LSH vs. ANN FAISS**), Chương 2 (`12` trang, trang `20–31` của PDF nộp) |
| 3 *(70)* | **Phạm Thành Trung** | `26410141` | Kỹ sư Dữ liệu (`METR-LA`, `PEMS-BAY`, `Open-Meteo`) & Pipeline tiền xử lý **GIGO**; OLS chỉ với dữ liệu giao thông–thời tiết khớp địa điểm và thời gian |
| 4 *(47)* | **Vũ Văn Duy** | `26410031` | Kỹ sư **Benchmark Pandas vs. PySpark (`1M–17M` dòng)**, **Web Dashboard (`Streamlit/Folium`)** & Slide/Video |

---

## 2. Cấu trúc Hồ sơ Đồ án (Chuẩn hóa theo Bộ Biểu mẫu CITD/UIT)

Toàn bộ biểu mẫu tuân thủ chuẩn văn bản CITD/UIT và đáp ứng đầy đủ rubric `YeuCau` trong [Final_Project.xlsx](../Final_Project.xlsx):

| STT | Tệp tài liệu | Mục đích & Chuẩn tham chiếu |
| :-: | :--- | :--- |
| 1 | [Đề cương chi tiết Đồ án Phân tích dữ liệu lớn.md](Đề%20cương%20chi%20tiết%20Đồ%20án%20Phân%20tích%20dữ%20liệu%20lớn.md) | Thuyết minh Đề cương chi tiết 7 mục + lộ trình `Tuần 4 – Tuần 9` (Markdown). |
| 2 | [Đề cương chi tiết Đồ án Phân tích dữ liệu lớn.docx](Đề%20cương%20chi%20tiết%20Đồ%20án%20Phân%20tích%20dữ%20liệu%20lớn.docx) | Bản Đề cương Word định dạng bảng chuẩn **CITD/UIT** (`Table 0` Quốc hiệu + `Table 1` 8x2) sẵn sàng ký duyệt. |
| 3 | [Kế hoạch thực hiện Đồ án Phân tích dữ liệu lớn.xlsx](Kế%20hoạch%20thực%20hiện%20Đồ%20án%20Phân%20tích%20dữ%20liệu%20lớn.xlsx) | Bảng theo dõi tiến độ `Tuần 4 – Tuần 9` (`11/11 – 20/12/2026`, cột `SV tự đánh giá` / `GV đánh giá`). |
| - | Kế hoạch chi tiết (`archive/lich_su_tuan_4_8/`): [Tuần 4](<./archive/lich_su_tuan_4_8/Kế hoạch thực hiện Tuần 4.md>) \| [Tuần 5](<./archive/lich_su_tuan_4_8/Kế hoạch thực hiện Tuần 5.md>) \| [Tuần 6](<./archive/lich_su_tuan_4_8/Kế hoạch thực hiện Tuần 6.md>) \| [Tiến độ Tuần 7](<./archive/lich_su_tuan_4_8/Kế hoạch thực hiện Tuần 7.md>) \| [Kế hoạch Tuần 8](<./archive/lich_su_tuan_4_8/Kế hoạch thực hiện Tuần 8.md>) | Các kế hoạch tuần đã lưu trữ; phân công Tuần 8 là đề xuất chờ nhóm thống nhất. |
| 4 | [Báo cáo Tuần 4 Phân tích dữ liệu lớn.docx](archive/lich_su_tuan_4_8/Báo%20cáo%20Tuần%204%20Phân%20tích%20dữ%20liệu%20lớn.docx) | Báo cáo tiến độ Tuần 4 chính thức (chuẩn biểu mẫu CITD/UIT, bảng 3 cột). |
| 5 | [Báo cáo Tuần 5 Phân tích dữ liệu lớn.docx](archive/lich_su_tuan_4_8/Báo%20cáo%20Tuần%205%20Phân%20tích%20dữ%20liệu%20lớn.docx) | Báo cáo tiến độ Tuần 5 chính thức (chuẩn biểu mẫu CITD/UIT, cập nhật nghiệm thu PR #6). |
| 6 | [Báo cáo Tuần 6 Phân tích dữ liệu lớn.docx](archive/lich_su_tuan_4_8/Báo%20cáo%20Tuần%206%20Phân%20tích%20dữ%20liệu%20lớn.docx) | Báo cáo tiến độ Tuần 6 theo biểu mẫu CITD/UIT. |
| 7 | [Báo cáo Tuần 7 Phân tích dữ liệu lớn.docx](archive/lich_su_tuan_4_8/Báo%20cáo%20Tuần%207%20Phân%20tích%20dữ%20liệu%20lớn.docx) | Báo cáo chốt cuối Tuần 7 đến `08/12/2026`; tái tạo bằng [build_week_7_report.py](archive/lich_su_tuan_4_8/build_week_7_report.py). |
| 8 | [Báo cáo Tuần 8 Phân tích dữ liệu lớn.docx](archive/lich_su_tuan_4_8/Báo%20cáo%20Tuần%208%20Phân%20tích%20dữ%20liệu%20lớn.docx) | Bản nháp Báo cáo tiến độ Tuần 8 (cập nhật `13/12/2026`, kiểm thử `28/28`); tái tạo bằng [build_week_8_report.py](archive/lich_su_tuan_4_8/build_week_8_report.py). |
| 9 | [Mẫu Báo cáo tuần Phân tích dữ liệu lớn.docx](archive/lich_su_tuan_4_8/Mẫu%20Báo%20cáo%20tuần%20Phân%20tích%20dữ%20liệu%20lớn.docx) | Mẫu báo cáo tiến độ tuần chuẩn CITD điền sẵn danh sách 4 thành viên Nhóm 11. |
| 10 | [Khung Báo cáo Đồ án Phân tích dữ liệu lớn.docx](Khung%20Báo%20cáo%20Đồ%20án%20Phân%20tích%20dữ%20liệu%20lớn.docx) | Quyển Báo cáo Word & PDF chuẩn bìa/style CITD (**62 trang**, đạt ngưỡng > 40 trang; Chương 2 `12` trang, trang `20–31` của PDF nộp, 0 lỗi Mục lục/Bookmark). Nguồn tạo tại [populate_report_docx.py](populate_report_docx.py); truy vết tại [Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md](05_report_slides/Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md). |
| 11 | [Khung Slide Báo cáo Phân tích dữ liệu lớn.pptx](Khung%20Slide%20Báo%20cáo%20Đồ%20án%20Phân%20tích%20dữ%20liệu%20lớn.pptx) | Deck báo cáo **26 slide** (chuẩn `25–30 slide`), kế thừa theme CITD. Tái tạo bằng [update_final_slides.py](update_final_slides.py) từ deck nguồn 26 slide tại [05_report_slides/source/](05_report_slides/source/), đồng bộ 100% với Quyển Word/PDF và Dashboard. |

### Cấu trúc Phân hệ Mã nguồn & Tài liệu trên Repository

| Thư mục | Mục đích & Các thành phần chính |
| :--- | :--- |
| `01_data_ingestion/` | Thu thập dữ liệu giao thông thô, trích xuất cấu trúc đồ thị mạng lưới đường Hàng Xanh (`20` nút giao, `37` cạnh) và cào dữ liệu thời tiết Open-Meteo. |
| `02_pyspark_gigo/` | Pipeline tiền xử lý PySpark, kiểm tra môi trường (`spark_env_check.py`), Data Contract Parquet phân vùng tháng, làm sạch GIGO (`gigo_cleaning.py`) và cấu hình Spark cho lát cắt $1\text{M} \to 17\text{M}$ dòng (`spark_tuning.py`, `[K4]`). |
| `03_benchmarks_similarity/` | Khung đo kiểm tài nguyên `benchmark_profiler.py`, benchmark Pandas vs. PySpark $1\text{M} \to 17\text{M}$ dòng (`benchmark_scaling_pandas_vs_spark.py`), vectorizer cửa sổ trượt & đối chứng Exact KNN vs. Spark LSH vs. FAISS HNSW (`smoke_test_lsh_faiss.py`, `[K3]`; `benchmark_knn_lsh_faiss.py`, `[K6]`). |
| `04_hcm_dashboard/` | Trực quan hóa bản đồ GIS Folium (`build_gis_inspection_map.py`), kiểm chứng thực địa 20 nút Hàng Xanh (`hang_xanh_field_verification.md`), 207 cảm biến METR-LA và ứng dụng **Web Dashboard Streamlit 4 trang** (`app.py`, `views/`: Tổng quan, GIS & thời tiết Open-Meteo, Benchmark Explorer, LSH/ANN Explorer). |
| `05_report_slides/` | Bản thảo học thuật Mở đầu & Chương 1, toàn văn **Chương 2 (`Bản thảo Toàn văn Chương 2.md`, `12` trang trong PDF nộp)**, khung **Chương 3 (`Bản thảo Chương 3 Khung thực nghiệm.md`)**, sơ đồ hình vẽ `figures/`, biên bản họp GVHD và khảo sát 5 công trình IEEE/ACM. |

---

## 3. Kiến trúc Hệ thống Độc lập (Pipeline Big Data)

```text
[ LÕI DỮ LIỆU LỚN: METR-LA (~7.1M) & PEMS-BAY (~17M) ] ──┐
[ CASE STUDY TP.HCM: OSMnx (Hàng Xanh) + Open-Meteo  ] ──┼──> [ PySpark GIGO & Columnar Parquet ]
                                                                     │
          ┌──────────────────────────────────────────────────────────┴───────────────────────────────┐
          ▼                                                                                          ▼
[ BENCHMARK HIỆU NĂNG (1M -> 17M DÒNG) ]                                       [ TRUY VẤN LỚN & TRỰC QUAN HÓA ]
• Pandas đơn máy vs. PySpark phân tán                                          • KNN vét cạn vs. LSH vs. ANN (FAISS)
• Wall-clock Time, Peak RAM, Speedup                                           • Case Study TP.HCM (đồ thị + bối cảnh thời tiết) + Dashboard
```

> **Ghép dữ liệu để phân tích OLS:** Không ghép thời tiết Hàng Xanh với METR-LA/PEMS-BAY tại California. Hồi quy mưa–tốc độ chỉ hợp lệ khi dữ liệu cùng khu vực và kỳ quan sát; nếu chưa có tốc độ Hàng Xanh thì dashboard chỉ trình bày thời tiết như bối cảnh GIS.

Nguồn và quy chuẩn tái tạo dữ liệu được ghi nhận chi tiết tại [01_data_ingestion/data_sources.md](01_data_ingestion/data_sources.md). CSV nguồn thô được lưu trữ tại `data/raw/`. Nhóm chuẩn bị 2 hình thức chuyển đổi Parquet phục vụ các mục đích khác nhau:
- **Kiểm thử & Tiền xử lý cục bộ (`[T1]`):** Tạo bằng script [convert_traffic_to_parquet.py](01_data_ingestion/convert_traffic_to_parquet.py) (Pandas/PyArrow, nén Snappy, không partition, 3 cột: `timestamp[us]`, `sensor_id`, `speed`).
- **Chuẩn hóa phân tán PySpark & Phân vùng tháng (`[K2]`):** Tuân thủ chặt chẽ [Data Contract](02_pyspark_gigo/parquet_schema_contract.md), tạo bằng script PySpark [csv_to_partitioned_parquet.py](02_pyspark_gigo/csv_to_partitioned_parquet.py) (6 cột: `timestamp` NTZ microsecond, `sensor_id`, `speed`, `hour`, `day_of_week`, `year_month`, tự động partition theo `year_month` tại `data/interim/<dataset>_sample.parquet/`).
- **Làm sạch GIGO (`[T4]/[T5]`):** Chạy [gigo_cleaning.py](02_pyspark_gigo/gigo_cleaning.py) trên Parquet `[K2]` để nội suy khoảng thiếu ngắn, loại hàng chưa khôi phục được và ghi `metr_la_cleaned.parquet` cho benchmark LSH/ANN; quy tắc và lệnh chạy ở [GIGO.md](02_pyspark_gigo/GIGO.md).

### Lưu ý về thư mục `data/` và lệnh kiểm thử nhanh

- Toàn bộ các script pipeline có đường dẫn mặc định ở `01_data_ingestion/`, `02_pyspark_gigo/` và `03_benchmarks_similarity/` đều tự động nhận diện `<repo_root>/data/` và dự phòng sang thư mục chị em `../data/` thông qua `default_data_dir()` (chạy thống nhất cả từ `Đồ án/` lẫn từ thư mục `code/` trong gói nộp). Các script ngoại lệ yêu cầu đường dẫn tường minh gồm `02_pyspark_gigo/gap_origin_audit.py` (`--raw`, `--clean`, `--gap-report`, `--output-dir`), `03_benchmarks_similarity/paired_neighbor_audit.py` (`--paired-dir`), và các cờ tùy chọn như `--input`, `--output`, `--adj-mx`.
- Kiểm thử toàn bộ 4 phân hệ mã nguồn và kịch bản sinh biểu đồ (trên Windows PowerShell, đặt `$env:PYTHONUTF8 = '1'` trước khi chạy để tránh lỗi mã hóa ở test `03`, `05` và `verify_submission_package.py`):
  ```bash
  python -B -m unittest discover -s 01_data_ingestion -p "test_*.py"
  python -B -m unittest discover -s 02_pyspark_gigo -p "test_*.py"
  python -B -m unittest discover -s 03_benchmarks_similarity -p "test_*.py"
  python -B -m unittest discover -s 04_hcm_dashboard -p "test_*.py"
  python -B -m unittest discover -s 05_report_slides -p "test_*.py"
  ```
- Khởi chạy Web Dashboard tương tác:
  ```bash
  streamlit run 04_hcm_dashboard/app.py
  ```

---

## 4. Checklist Nghiệm thu Bắt buộc (Hạn chót 20/12/2026)

- [x] Chốt đề tài độc lập Hướng 3 & cập nhật Hàng 33 [Final_Project.xlsx](../Final_Project.xlsx)
- [x] **Tuần 4 (`11/11 – 17/11`):** Tải `METR-LA` & `PEMS-BAY`, trích xuất đồ thị `OSMnx` TP.HCM & API `Open-Meteo` (Đã hoàn thành 100%, xuất bản Báo cáo Tuần 4)
- [x] **Tuần 5 (`18/11 – 24/11`):** Pipeline **PySpark GIGO + Parquet**, hoàn thành **Mở đầu + Chương 1**, bản đồ GIS Folium & hoàn tất các PR #1–#4, PR #6 (Đạt ~92%)
- [x] **Tuần 6 (`25/11 – 01/12`):** Thi giữa kỳ 90p, tinh chỉnh Spark `[K4]`, dựng khung Web Dashboard Streamlit `[D4]`, đo sơ bộ KNN/LSH/FAISS `[K6]`, tổng biên tập toàn văn **Chương 2 (`12` trang trong PDF nộp)** nạp vào Word & xuất Báo cáo Tuần 6. Pipeline GIGO được hợp nhất sau đó qua PR #12 trong Tuần 7.
- [x] **Tuần 7 (`02/12 – 08/12`, chốt cuối tuần `08/12`, đạt `85%` kế hoạch tuần):** Đã hợp nhất lên `main` các PR #10 (Dashboard 4 trang + KB2), PR #11 (benchmark `[K7]` `stride=1` Exact KNN/FAISS HNSW trên dữ liệu thô và LSH tuning `stride=12`), PR #12 (pipeline và 2 bộ Parquet sạch GIGO, đóng Issue #5), PR #13 (slide/kịch bản Buổi 8), cùng bản vá hậu kiểm tra `fix/post-merge-review-pr10-13` (`08/12`: gom trung vị K7 trên Dashboard, `PyCallbackIOWriter` FAISS, guard đường dẫn GIGO, đồng bộ Slide Buổi 8 + Ch.3), bộ script kiểm toán khoảng thiếu & đối chứng ghép cặp `raw/clean` 10K (`gap_origin_audit.py`, `paired_raw_clean_audit.py`), kịch bản hỏi đáp/rút gọn Buổi 8 và quyển Báo cáo Word chính (`> 40` trang). Còn chuyển tiếp: chạy đối chứng `raw/clean` quy mô lớn (nếu đạt cổng) và nghiệm thu Dashboard sau bản vá.
- [x] **Tuần 8 (`09/12 – 15/12`, hoàn thành):** Hợp nhất **PR #15** (Cổng B: đối chứng `[K7]` `stride=1` trên dữ liệu sạch GIGO), **PR #16** (Cổng A: kiểm chứng độc lập `24,03M` dòng / `532` cảm biến kèm SHA-256 bằng `verify_gate_a.py`), nghiệm thu trực quan 24 mục Web Dashboard 4 trang kèm ảnh minh chứng và hoàn thiện toàn bộ bản thảo Chương 1–4.
- [x] **Tuần 9: Hoàn thiện Mã nguồn, Báo cáo & Slide (`16/12 – 19/12`):** Khắc phục lỗi Recall ADC trên `IndexIVFPQ`, lỗi phân chia `temporal` trên `split_windows()`, đồng bộ Kịch bản 2 (`run 2befd6f5`) và Kịch bản 3 mở rộng (`IVF-Flat`, `IVF-PQ`, `+graph 24D`, `calib=True`; `810` dòng CSV); chụp lại ảnh Dashboard đầy đủ lớp nền OpenStreetMap; xuất Quyển Word + PDF đồng nhất **62 trang** (0 lỗi Mục lục/Bookmark); hoàn thiện **26 slide** kèm Speaker Notes cho 4 thành viên; kiểm thử đạt **69/69 unit test PASS** trong gói nộp (`81/81` khi thêm `05_report_slides` ở repo gốc) và đồng bộ trọn gói sang `Nộp đồ án cuối kỳ - Nhóm 11/`.
- [ ] **Tuần 9: Ghi hình 2 Video & Nộp Google Drive:** Ghi hình Video trình bày 4 thành viên (`20–30 phút`, 26 slide → `02 Trình bày/Video Trình bày Đồ án - Nhóm 11.mp4`), Video demo sản phẩm (`10–15 phút` → `03 Sản phẩm/2. Video demo sản phẩm/Video Demo Sản phẩm - Nhóm 11.mp4`), chạy `05_report_slides/verify_submission_package.py` và tải duy nhất 1 phiên bản cuối lên Google Drive lớp.
