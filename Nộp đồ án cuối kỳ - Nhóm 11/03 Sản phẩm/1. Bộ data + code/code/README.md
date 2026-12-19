# ĐỒ ÁN MÔN HỌC: PHÂN TÍCH DỮ LIỆU LỚN (BIG DATA ANALYTICS)

> **Gói mã nguồn & dữ liệu nộp cuối kỳ (`19/12/2026`) — Nhóm 11.** Toàn bộ đường dẫn trong thư mục `code/` tự động nhận diện thư mục dữ liệu ngang hàng `../data/` thông qua `default_data_dir()`. Bộ kiểm thử đơn vị của cả 4 phân hệ đạt **69/69 unit test PASS**.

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
| `data/interim/` | Parquet phân vùng theo `year_month` trước và sau GIGO (`metr_la_sample.parquet`, `pems_bay_sample.parquet`, `metr_la_cleaned.parquet`, `pems_bay_cleaned.parquet`), báo cáo JSON GIGO, lát cắt benchmark `bench/` và kết quả đối chứng ghép cặp `paired_raw_clean_*`. |
| `data/external/` | Ghi chú tham chiếu vị trí dữ liệu ngoài (`README.md`); các tệp OSMnx/Open-Meteo đặt tại `code/01_data_ingestion/`. |

---

## 3. Kiến trúc Hệ thống (Pipeline Big Data)

```text
[ LÕI DỮ LIỆU LỚN: METR-LA (~7.1M) & PEMS-BAY (~17M) ] ──┐
[ CASE STUDY TP.HCM: OSMnx (Hàng Xanh) + Open-Meteo  ] ──┼──> [ PySpark GIGO & Columnar Parquet ]
                                                                     │
          ┌──────────────────────────────────────────────────────────┴───────────────────────────────┐
          ▼                                                                                          ▼
[ BENCHMARK HIỆU NĂNG (1M -> 17M DÒNG) ]                                       [ TRUY VẤN LỚN & TRỰC QUAN HÓA ]
• Pandas đơn máy vs. PySpark phân tán                                          • Exact KNN vs. Spark LSH vs. FAISS (HNSW / IVF)
• Wall-clock Time, Peak RAM, Speedup                                           • Case Study TP.HCM (đồ thị + bối cảnh thời tiết) + Dashboard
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

### 4.4. Chạy lại các bước pipeline chính (khi cần tái tạo từ đầu)

Các script dưới đây tự động tìm `../data/` khi bỏ qua cờ `--input`/`--output`, hoặc truyền tường minh `../data/...` khi chạy từ `code/`:

```bash
# 1. Kiểm toán dữ liệu thô & tái tạo đồ thị Hàng Xanh
python 01_data_ingestion/gigo_data_audit.py
python 01_data_ingestion/extract_hang_xanh_graph.py

# 2. Kiểm tra môi trường Spark, làm sạch GIGO & kiểm chứng độc lập Cổng A
python 02_pyspark_gigo/spark_env_check.py
python 02_pyspark_gigo/gigo_cleaning.py --input ../data/interim/metr_la_sample.parquet --output ../data/interim/metr_la_cleaned.parquet
python 02_pyspark_gigo/gigo_cleaning.py --input ../data/interim/pems_bay_sample.parquet --output ../data/interim/pems_bay_cleaned.parquet
python 02_pyspark_gigo/verify_gate_a.py --output-dir ../data/interim/gate_a_recheck

# 3. Benchmark Pandas vs. PySpark & Tìm kiếm tương đồng KNN / LSH / FAISS
python 03_benchmarks_similarity/benchmark_scaling_pandas_vs_spark.py --source ../data/interim/pems_bay_sample.parquet
python 03_benchmarks_similarity/benchmark_knn_lsh_faiss.py --input ../data/interim/metr_la_cleaned.parquet --include-ivf
python 03_benchmarks_similarity/plot_recall_latency.py

# 4. Dựng lại bản đồ GIS Folium
python 04_hcm_dashboard/build_gis_inspection_map.py
```

Thông tin chi tiết nguồn dữ liệu và giấy phép xem tại [01_data_ingestion/data_sources.md](01_data_ingestion/data_sources.md) và hướng dẫn cấu hình Spark tại [02_pyspark_gigo/ENV_SETUP.md](02_pyspark_gigo/ENV_SETUP.md).
