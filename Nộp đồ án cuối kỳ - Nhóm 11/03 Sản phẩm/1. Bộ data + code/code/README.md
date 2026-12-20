# ĐỒ ÁN MÔN HỌC: PHÂN TÍCH DỮ LIỆU LỚN (BIG DATA ANALYTICS)

> **Gói mã nguồn và dữ liệu nộp cuối kỳ, Nhóm 11.** Chạy các lệnh trong hướng dẫn từ thư mục `code/`. Dữ liệu đầu vào nằm ở thư mục ngang hàng `../data/`.

## PIPELINE XỬ LÝ DỮ LIỆU LỚN GIAO THÔNG ĐỒ THỊ KHÔNG–THỜI GIAN BẰNG APACHE SPARK & LSH/ANN (METR-LA/PEMS-BAY VÀ CASE STUDY TP.HCM)

> **Đơn vị đào tạo:** Trường Đại học Công nghệ Thông tin (UIT) – ĐHQG-HCM (CITD)  
> **Giảng viên hướng dẫn:** TS. Hà Minh Tân  
> **Nhóm thực hiện:** Nhóm 11 *(4 thành viên – HK1, Năm học 2026–2027)*

---

## 1. Thành viên Nhóm 11

| STT (Lớp) | Họ và Tên | MSSV | Vai Trò Chuyên Trách Trong Đồ Án |
| :---: | :--- | :---: | :--- |
| 1 *(52)* | **Trần Hoàng Hôn** *(NT)* | `26410046` | Trưởng nhóm / PM, Kiến trúc đồ thị `OSMnx` TP.HCM, Mở đầu + Chương 1 & biên tập Báo cáo |
| 2 *(55)* | **Nguyễn Duy Khang** | `26410055` | Kỹ sư **Apache Spark (PySpark) / Parquet** & Thuật toán tìm kiếm lớn (**KNN vs. LSH vs. ANN FAISS**) |
| 3 *(70)* | **Phạm Thành Trung** | `26410141` | Kỹ sư Dữ liệu (`METR-LA`, `PEMS-BAY`, `Open-Meteo`) & Pipeline tiền xử lý **GIGO** |
| 4 *(47)* | **Vũ Văn Duy** | `26410031` | Kỹ sư **Benchmark Pandas vs. PySpark (`1M–17M` dòng)**, **Web Dashboard (`Streamlit/Folium`)** & Slide/Video |

---

## 2. Cấu trúc Gói Dữ liệu & Mã nguồn

Gói nộp tại thư mục `1. Bộ data + code/` gồm 2 thư mục ngang hàng: `code/` và `data/`.

| Thư mục | Mục đích & Các thành phần chính |
| :--- | :--- |
| `code/01_data_ingestion/` | Thu thập dữ liệu giao thông thô (`download_traffic_datasets.py`), kiểm toán GIGO thô (`gigo_data_audit.py`, `gigo_audit_report.md`), trích xuất cấu trúc đồ thị mạng lưới đường Hàng Xanh (`extract_hang_xanh_graph.py`: 20 nút giao, 37 cạnh) và dữ liệu thời tiết Open-Meteo (`fetch_open_meteo.py`). |
| `code/02_pyspark_gigo/` | Kiểm tra môi trường Spark (`spark_env_check.py`), chuẩn hóa Parquet phân vùng tháng theo [Data Contract](02_pyspark_gigo/parquet_schema_contract.md) (`csv_to_partitioned_parquet.py`), làm sạch GIGO (`gigo_cleaning.py`), tinh chỉnh Spark (`spark_tuning.py`) và kiểm chứng độc lập Cổng A kèm SHA-256 (`verify_gate_a.py`, `evidence_gate_a/`). |
| `code/03_benchmarks_similarity/` | Khung đo tài nguyên (`benchmark_profiler.py`), benchmark Pandas vs. PySpark `1M → 17M` dòng (`smoke_test_pandas_vs_spark.py`, `benchmark_scaling_pandas_vs_spark.py`), vector hóa cửa sổ trượt & đối chứng Exact KNN vs. Spark LSH vs. FAISS (`HNSW`, `IVF-Flat`, `IVF-PQ`) và đồ thị 24D (`smoke_test_lsh_faiss.py`, `benchmark_knn_lsh_faiss.py`, `plot_recall_latency.py`, `paired_raw_clean_audit.py`). |
| `code/04_hcm_dashboard/` | Bản đồ GIS Folium (`build_gis_inspection_map.py`, `hang_xanh_gis_check.html`, `metr_la_sensors_map.html`), kiểm chứng thực địa (`hang_xanh_field_verification.md`), nghiệm thu Dashboard (`nghiem_thu_dashboard.md`) và ứng dụng **Web Dashboard Streamlit 4 trang** (`app.py`, `dashboard_data.py`, `views/`). |
| `data/raw/` | Dữ liệu nguồn thô (`METR-LA.csv`, `PEMS-BAY.csv`, `PEMS-BAY-META.csv`, `adj_mx.pkl`, `adj_mx_bay.pkl`). |
| `data/interim/` | Parquet thô dạng dài (`metr-la.parquet`, `pems-bay.parquet`), Parquet sạch phân vùng theo tháng, báo cáo JSON GIGO và kết quả đối chứng ghép cặp. Để chạy lại phép đo trên Parquet thô phân vùng, tạo hai bản `*_sample.parquet` theo mục 4.5. |
| `data/external/` | Ghi chú tham chiếu vị trí dữ liệu ngoài (`README.md`); các tệp OSMnx/Open-Meteo đặt tại `code/01_data_ingestion/`. |

### Đối chiếu kết quả trong báo cáo và slide

| Nội dung | Bằng chứng trong gói |
| :--- | :--- |
| Tinh chỉnh Spark, Bảng 3.2 và slide 16 | [CSV Spark Tuning](02_pyspark_gigo/spark_tuning_results.csv), lượt `4f0bc93b`, tác vụ `export_windows`, so sánh `k1_baseline` với `tuned`. |
| Kiểm toán và làm sạch, Bảng 3.5–3.7 và slide 17 | [Kiểm toán dữ liệu thô](01_data_ingestion/gigo_audit_report.md), [tổng hợp Gate A](02_pyspark_gigo/evidence_gate_a/summary.json) và bảng kết quả theo cảm biến trong cùng thư mục. |
| Pandas và PySpark, Bảng 3.8 và slide 18 | [CSV benchmark](03_benchmarks_similarity/benchmark_results.csv), lượt `2befd6f5`. Xem `wall_s`, `peak_rss_mb` và `status`. `mem_limit` là giới hạn bộ nhớ đặt cho phép đo. |
| Tìm kiếm tương đồng, Bảng 3.11 và 3.14–3.15, slide 19–20 | [CSV Exact KNN, LSH và FAISS](03_benchmarks_similarity/knn_lsh_faiss_results.csv). Ở phép đo toàn tập với `stride=1`, lọc theo `n_base`, phương pháp và cấu hình. Lượt chia theo thời gian dùng `20261219T045737Z` (12D), `20261219T051549Z` (METR-LA 24D) và `20261219T052335Z` (PEMS-BAY 24D). `index_mb` là dung lượng chỉ mục, còn `build_peak_rss_mb` là đỉnh RSS khi dựng. |
| GIS và ứng dụng, Bảng 3.16–3.18 và slide 21–22 | [Biên bản kiểm định GIS](04_hcm_dashboard/gis_inspection_notes.md), [CSV Open-Meteo](01_data_ingestion/open_meteo_hcm_sample.csv) và [biên bản nghiệm thu Dashboard](04_hcm_dashboard/nghiem_thu_dashboard.md). |

---

## 3. Kiến trúc Hệ thống (Pipeline Big Data)

```text
METR-LA / PEMS-BAY → Parquet → PySpark GIGO → benchmark và truy vấn → Dashboard
OSMnx Hàng Xanh + Open-Meteo → kiểm định GIS và thống kê thời tiết → Dashboard
```

> **Nguyên tắc ghép dữ liệu & chống rò rỉ:**
> - Không ghép thời tiết Hàng Xanh với `METR-LA`/`PEMS-BAY` tại California. Thời tiết chỉ trình bày như bối cảnh GIS; hồi quy OLS mưa–tốc độ chỉ hợp lệ khi có chuỗi giao thông và thời tiết cùng khu vực và cùng kỳ quan sát.
> - Trong `03_benchmarks_similarity/smoke_test_lsh_faiss.py`, chế độ `--split-mode auto` mặc định tách **temporal** theo trục thời gian (`base | buffer | calib | buffer | queries`) để ngăn rò rỉ cửa sổ chồng lấn và rò rỉ đồng thời điểm giữa các cảm biến đồ thị 24D; cột `split_mode` trong `knn_lsh_faiss_results.csv` ghi rõ từng mẻ đo (`random` ở các mẻ lịch sử `stride=1` đầu kỳ và `temporal` ở các mẻ cập nhật).
> - Trong `02_pyspark_gigo/gigo_cleaning.py`, hỗ trợ `--causal-only` và `--split-ts` để khóa nội suy tiền phương (không nhìn tương lai) khi dùng dữ liệu sạch cho dự báo trực tuyến; bộ `*_cleaned.parquet` mặc định phục vụ kiểm chứng Cổng A dùng nội suy tuyến tính hai chiều trong giới hạn `max_gap_steps=3` (15 phút) đúng như ghi nhận trong `*_cleaned_gigo_report.json`.

---

## 4. Hướng dẫn Cài đặt & Chạy Lại (Từ thư mục `code/`)

### 4.1. Cài đặt môi trường

Yêu cầu Python `3.10+` và JDK `11` hoặc `17` (đặt `JAVA_HOME` hoặc có `java` trong `PATH`).

```bash
pip install -r requirements.txt
```

### 4.2. Chạy toàn bộ bộ kiểm thử đơn vị (Unit Tests)

Thực thi từ bên trong thư mục `code/`:

```bash
python -B -m unittest discover -s 01_data_ingestion -p "test_*.py" -v
python -B -m unittest discover -s 02_pyspark_gigo -p "test_*.py" -v
python -B -m unittest discover -s 03_benchmarks_similarity -p "test_*.py" -v
python -B -m unittest discover -s 04_hcm_dashboard -p "test_*.py" -v
```

### 4.3. Khởi chạy Web Dashboard tương tác (Streamlit)

```bash
streamlit run 04_hcm_dashboard/app.py
```

### 4.4. Chạy thử từ gói nộp

Từ thư mục `code/`, chạy hai lệnh sau. Gate A đọc Parquet thô và sạch đi kèm. Ví dụ GIGO truy vấn một lát cắt của METR-LA và in 10 cửa sổ lịch sử gần nhất. Dùng một đường dẫn đầu ra mới mỗi lần chạy Gate A.

```bash
python -B 02_pyspark_gigo/verify_gate_a.py --output-dir ../data/interim/gate_a_recheck
python -B 02_pyspark_gigo/demo_gigo_query.py
```

Nếu bản lấy từ Git thiếu dữ liệu, tải CSV bằng `python 01_data_ingestion/download_traffic_datasets.py`, tạo hai Parquet thô dạng dài bằng `python 01_data_ingestion/convert_traffic_to_parquet.py` và tạo Parquet sạch theo mục 4.5. Các CSV kết quả benchmark và Dashboard có thể xem trước trong `code/`.

### 4.5. Tái tạo đầu vào và chạy lại pipeline

Các script dưới đây tự động tìm `../data/` khi bỏ qua cờ `--input`/`--output`, hoặc truyền tường minh `../data/...` khi chạy từ `code/`:

```bash
# 1. Chuẩn hóa CSV nguồn sang Parquet phân vùng tháng
python 02_pyspark_gigo/csv_to_partitioned_parquet.py --input ../data/raw/METR-LA.csv --output ../data/interim/metr_la_sample.parquet
python 02_pyspark_gigo/csv_to_partitioned_parquet.py --input ../data/raw/PEMS-BAY.csv --output ../data/interim/pems_bay_sample.parquet

# 2. Tái tạo bản sạch vào thư mục mới và đối chiếu Gate A
python 02_pyspark_gigo/spark_env_check.py
python 02_pyspark_gigo/gigo_cleaning.py --input ../data/interim/metr_la_sample.parquet --output ../data/interim/rebuild/metr_la_cleaned.parquet
python 02_pyspark_gigo/gigo_cleaning.py --input ../data/interim/pems_bay_sample.parquet --output ../data/interim/rebuild/pems_bay_cleaned.parquet
python 02_pyspark_gigo/verify_gate_a.py --metr-clean ../data/interim/rebuild/metr_la_cleaned.parquet --pems-clean ../data/interim/rebuild/pems_bay_cleaned.parquet --output-dir ../data/interim/rebuild/gate_a

# 3. Đo lại và lưu CSV riêng. Các số trong báo cáo lấy từ lượt 2befd6f5
python 03_benchmarks_similarity/benchmark_scaling_pandas_vs_spark.py --source ../data/interim/pems_bay_sample.parquet --repeats 5 --mem-limit-mb 3200 --output ../data/interim/rebuild/benchmark_scaling.csv
python 03_benchmarks_similarity/benchmark_knn_lsh_faiss.py --input ../data/interim/rebuild/metr_la_cleaned.parquet --include-ivf --output ../data/interim/rebuild/benchmark_ann.csv

# 4. Dựng lại bản đồ GIS Folium
python 04_hcm_dashboard/build_gis_inspection_map.py --strict --output-dir ../data/interim/rebuild/gis
```

Kết quả chạy lại phụ thuộc phần cứng, phiên bản thư viện và cấu hình. Lượt ANN quy mô lớn dùng `stride=1`, chia ngẫu nhiên để đo chịu tải. Lượt mở rộng dùng `stride=12`, chia theo thời gian có vùng đệm và tách truy vấn hiệu chỉnh của Spark LSH. Xem [nguồn số liệu](03_benchmarks_similarity/knn_lsh_faiss_results.csv) để đối chiếu `run_id`, `split_mode`, thời gian dựng và thời gian truy vấn.

Thông tin chi tiết nguồn dữ liệu và giấy phép xem tại [01_data_ingestion/data_sources.md](01_data_ingestion/data_sources.md) và hướng dẫn cấu hình Spark tại [02_pyspark_gigo/ENV_SETUP.md](02_pyspark_gigo/ENV_SETUP.md).
