# Mã nguồn Đồ án Phân tích dữ liệu lớn - Nhóm 11 (CITD / UIT)

**Đề tài:** Xây dựng pipeline xử lý dữ liệu lớn mạng lưới giao thông trên cấu trúc đồ thị không–thời gian bằng Apache Spark và kỹ thuật tìm kiếm láng giềng gần đúng (LSH/ANN): Thực nghiệm đối chứng trên METR-LA/PEMS-BAY và ứng dụng phân tích tại TP.HCM kết hợp thời tiết.  
**Giảng viên hướng dẫn:** TS. Hà Minh Tân

## Cấu trúc thư mục `code/`

| Thư mục / Tệp | Vai trò |
| :--- | :--- |
| `01_data_ingestion/` | Tải dữ liệu `METR-LA`, `PEMS-BAY`, kiểm tra GIGO thô, trích xuất đồ thị đường bộ Hàng Xanh (`OSMnx`) và dữ liệu thời tiết `Open-Meteo`. |
| `02_pyspark_gigo/` | Kiểm tra môi trường Spark (`spark_env_check.py`), chuyển CSV sang Parquet phân vùng theo tháng (`csv_to_partitioned_parquet.py`), làm sạch GIGO (`gigo_cleaning.py`), tinh chỉnh Spark (`spark_tuning.py`) và kiểm chứng tính toàn vẹn dữ liệu (`verify_gate_a.py`). |
| `03_benchmarks_similarity/` | Benchmark hiệu năng Pandas vs. PySpark (`1M → 17M` dòng) và đối chứng tìm kiếm tương đồng Exact KNN vs. Spark LSH vs. FAISS HNSW (`benchmark_knn_lsh_faiss.py`). |
| `04_hcm_dashboard/` | Bản đồ GIS Folium (`build_gis_inspection_map.py`) và Web Dashboard Streamlit 4 trang (`app.py`, `views/`). |
| `requirements.txt` | Danh sách thư viện Python (`Python 3.10+`). |

## Cài đặt môi trường

```bash
pip install -r requirements.txt
```

> Lưu ý: Để chạy PySpark ghi/đọc Parquet trên Windows cần cấu hình `JAVA_HOME` (JDK 11/17) và `HADOOP_HOME` (`winutils.exe`, `hadoop.dll`), hoặc chạy trong Ubuntu/WSL2. Chi tiết xem `02_pyspark_gigo/ENV_SETUP.md`.

## Chạy Web Dashboard Streamlit

Dashboard đọc trực tiếp các tệp CSV/hình ảnh đã tổng hợp trong `01_data_ingestion/` và `03_benchmarks_similarity/` (không yêu cầu Spark hay dữ liệu Parquet lớn):

```bash
streamlit run 04_hcm_dashboard/app.py
```

## Chạy các kiểm thử đơn vị (Unit Tests)

```bash
python -B -m unittest discover -s 02_pyspark_gigo -p "test_*.py"
python -B -m unittest discover -s 03_benchmarks_similarity -p "test_*.py"
python -B -m unittest discover -s 04_hcm_dashboard -p "test_*.py"
```

## Lưu ý về thư mục `data/`

- Thư mục `data/` (`raw/`, `interim/`, `external/`) trong gói nộp nằm ngang hàng với `code/` (`../data/`). Các script ở `01_data_ingestion/`, `02_pyspark_gigo/`, `03_benchmarks_similarity/` mặc định tham chiếu `<code_root>/data/...`, nên khi chạy lại pipeline với dữ liệu ở thư mục chị em `../data/`, hãy truyền tham số `--input` / `--output` / `--raw-dir` / `--slice-dir` trỏ tới `../data/...` (hoặc đặt thư mục `data/` vào trong `code/`). Riêng `02_pyspark_gigo/verify_gate_a.py` tự động nhận diện `../data/` (hoặc nhận qua `--data-dir`).
- Thư mục `data/external/` được giữ trống sẵn làm vùng chờ tích hợp nguồn tốc độ giao thông thực địa TP.HCM theo thời gian thực ở hướng phát triển tiếp theo; dữ liệu đồ thị Hàng Xanh (OSMnx) và thời tiết Open-Meteo hiện đã đặt trực tiếp tại `code/01_data_ingestion/` để Web Dashboard đọc trực tiếp.
- Trong `03_benchmarks_similarity/benchmark_knn_lsh_faiss.py`, có thể truyền `--calib-queries N` (ví dụ `N = 50`) để tách tập hiệu chỉnh ngưỡng `approxSimilarityJoin` độc lập với tập truy vấn đánh giá.
