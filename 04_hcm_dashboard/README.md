# [D4] Web Dashboard Streamlit

Dashboard 3 trang đọc trực tiếp dữ liệu và kết quả trong repo:

- **Tổng quan pipeline**: số bản ghi METR-LA / PEMS-BAY, sơ đồ luồng xử lý, nguyên tắc ghép dữ liệu.
- **GIS Hàng Xanh & METR-LA**: bản đồ Folium dựng lại từ CSV hiện tại, bảng kết quả kiểm tra của [D2].
- **Benchmark Explorer**: chọn lần chạy, chỉ số (thời gian / đỉnh RAM / speedup) và tác vụ. Có biểu đồ tương tác, bảng tổng hợp, danh sách lần chạy bị dừng và CSV thô.

## Chuẩn bị

- Python 3.10+, cài thư viện từ thư mục gốc repo: `pip install -r requirements.txt` (cần `streamlit>=1.51`).
- Không cần Spark hay dữ liệu Parquet. Dashboard chỉ đọc các file đã commit:
  - `01_data_ingestion/hang_xanh_nodes.csv`, `hang_xanh_edges.csv`, `graph_sensor_locations.csv`, `*_sensor_audit.csv`
  - `03_benchmarks_similarity/benchmark_results.csv`, `smoke_benchmark_results.csv`, `figures/*.png`
- Cần Internet để tải nền bản đồ và thư viện Leaflet từ CDN.

## Chạy

```bash
streamlit run 04_hcm_dashboard/app.py
```

Mở `http://localhost:8501`. Chạy lệnh từ thư mục gốc repo hay từ `04_hcm_dashboard/` đều được.

## Cấu trúc

| File | Vai trò |
|---|---|
| `app.py` | Điểm vào, khai báo 3 trang bằng `st.navigation` |
| `dashboard_data.py` | Nạp dữ liệu có cache, dùng lại hàm kiểm tra / vẽ bản đồ của `build_gis_inspection_map.py` và hàm tổng hợp của `benchmark_scaling_pandas_vs_spark.py` |
| `views/overview.py` | Trang Tổng quan pipeline |
| `views/gis.py` | Trang GIS |
| `views/benchmark.py` | Trang Benchmark Explorer |

## Lưu ý

- Số liệu không nhập tay. Chạy lại benchmark hoặc cập nhật CSV đồ thị thì dashboard tự phản ánh sau khi tải lại trang. Nếu không thấy thay đổi, chọn **Clear cache** trong menu ⋮.
- Một lần chạy benchmark mới được ghi nối vào `benchmark_results.csv` với `run_id` riêng. Dashboard mặc định hiển thị lần chạy mới nhất.
- Bảng dùng định dạng số Việt Nam: dấu chấm phân cách nghìn, dấu phẩy thập phân.

## Một số lỗi thường gặp

- `TypeError: ... altair_chart() got an unexpected keyword argument 'width'`: Streamlit cũ hơn 1.51, chạy `pip install -U "streamlit>=1.51"`. Lưu ý một số bản Streamlit mới ràng buộc `pyarrow<26`; nếu môi trường đang dùng `pyarrow>=26` thì cài tương thích theo yêu cầu của Streamlit.
- Bản đồ trống, console báo `L is not defined`: máy không tải được Leaflet từ `cdn.jsdelivr.net` (mất mạng hoặc bị chặn).
- `ModuleNotFoundError: psutil`: chưa cài đủ `requirements.txt`. Module benchmark được import để dùng chung hàm tổng hợp.
