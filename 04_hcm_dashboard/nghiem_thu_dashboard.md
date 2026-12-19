# Nghiệm thu trực quan Dashboard 4 trang `[D4]` `[D6]`

> **Người kiểm tra:** Vũ Văn Duy (`26410031`) · **Ngày:** 14/12/2026
> **Phiên bản kiểm tra:** `main` tại `12da6c3`, sau đó kiểm lại trên nhánh `feat/duy-week9-dashboard-acceptance` sau khi sửa
> **Dữ liệu:** các file CSV đang có trên `main`. Không dùng dữ liệu giả.
> **Phạm vi:** kiểm tra nghiệm thu 4 trang Dashboard (checklist PASS/FAIL, ảnh minh chứng, đối chiếu với CSV raw/clean, `run_id`, đơn vị, `skipped`).

---

## 1. Cách kiểm tra

1. Chạy `streamlit.testing.v1.AppTest` cho từng trang và đổi lần lượt các lựa chọn: mẻ đo, bộ dữ liệu, chế độ gộp / từng `run_id`. Kiểm tra không có lỗi.
2. Lấy số hiển thị trên trang rồi so với số tính trực tiếp từ CSV bằng pandas. Với trang LSH/ANN thì so thêm với bảng §3.4.2(c) và (d) của Chương 3.
3. Chụp ảnh từng trang bằng Chromium (Playwright, khung rộng 1440 px) từ đúng phiên bản đang kiểm. Ảnh nằm trong thư mục `nghiem_thu_anh/`.
4. Chạy lại unit test của thư mục: `python -B -m unittest discover -s 04_hcm_dashboard -p "test_*.py" -v`.

**Môi trường:** Python 3.13, Streamlit 1.67, Chromium headless. Máy chụp ảnh không ra Internet nên bản đồ trong ảnh không có nền OSM. Trên máy có mạng thì nền hiện bình thường.

**Lệnh chạy dashboard:** `streamlit run 04_hcm_dashboard/app.py` (Python ≥ 3.10, Streamlit ≥ 1.51).

## 2. Nguồn dữ liệu từng trang

| Trang | File đọc | Ghi chú |
| --- | --- | --- |
| Tổng quan | `01_data_ingestion/metr-la_sensor_audit.csv`, `pems-bay_sensor_audit.csv`, các CSV Hàng Xanh | Số mốc và tổng bản ghi cộng từ bảng audit GIGO |
| GIS | `hang_xanh_nodes.csv`, `hang_xanh_edges.csv`, `graph_sensor_locations.csv`, `metr-la_sensor_audit.csv`, `open_meteo_hcm_sample.csv` | Bản đồ dựng lại từ CSV bằng code của `build_gis_inspection_map.py` |
| Benchmark | `03_benchmarks_similarity/benchmark_results.csv`, `smoke_benchmark_results.csv` | Chỉ có dữ liệu thô PEMS-BAY / METR-LA |
| LSH/ANN | `03_benchmarks_similarity/knn_lsh_faiss_results.csv` (810 dòng, 36 `run_id`) | Dữ liệu sạch nhận ra nhờ `_cleaned`, đồ thị 24D nhận ra nhờ `+graph` trong cột `dataset` |

Mọi trang dùng `st.cache_data` theo thời gian sửa file, nên đổi CSV thì trang tự đọc lại.

## 3. Checklist

Cột "Trước" là kết quả trên `12da6c3`, cột "Sau" là sau khi sửa trên nhánh này.

### 3.1. Tổng quan pipeline

| # | Kiểm tra | Trước | Sau | Ghi chú |
| --- | --- | --- | --- | --- |
| T1 | Trang chạy không lỗi | PASS | PASS | |
| T2 | METR-LA 7.094.304 bản ghi = 207 cảm biến × 34.272 mốc | PASS | PASS | Khớp Bảng 3.1 |
| T3 | PEMS-BAY 16.937.700 bản ghi = 325 cảm biến × 52.116 mốc | PASS | PASS | |
| T4 | Tỷ lệ giá trị 0: 8,109% và 0,003% | PASS | PASS | Khớp 8,1094% / 0,0031% ở §3.2.1 |
| T5 | Hàng Xanh 20 nút, 37 cạnh, 207 cảm biến có tọa độ | PASS | PASS | |

### 3.2. GIS Hàng Xanh, METR-LA và thời tiết

| # | Kiểm tra | Trước | Sau | Ghi chú |
| --- | --- | --- | --- | --- |
| G1 | Trang và 3 tab chạy không lỗi | PASS | PASS | |
| G2 | 20 nút, 37 cạnh, 9 cạnh một chiều, tổng 12,71 km | PASS | PASS | Khớp 12,707 km ở Bảng 3.1 |
| G3 | Hàng Xanh: 14 PASS, 1 WARN (HX_20 cách tâm 1.122 m), 0 FAIL | PASS | PASS | Khớp Bảng 3.14 |
| G4 | METR-LA: 207 cảm biến, tỷ lệ 0 nhỏ nhất 6,27%, 8 cảm biến ≥ 15% | PASS | PASS | |
| G5 | Thời tiết: 898 / 2.160 giờ mưa, 88 / 90 ngày, 696,5 mm, cực đại 10,4 mm/h, 111 giờ ≥ 2 mm/h | PASS | PASS | |
| G6 | Có ghi chú thời tiết chỉ là bối cảnh, không ghép với dữ liệu California | PASS | PASS | |
| G7 | Bản đồ vẽ đủ nút, cạnh, chú thích, cạnh một chiều nét đứt có mũi tên | PASS | PASS | |

### 3.3. Benchmark Explorer

| # | Kiểm tra | Trước | Sau | Ghi chú |
| --- | --- | --- | --- | --- |
| B1 | Trang chạy không lỗi với cả 2 nguồn | PASS | PASS | |
| B2 | Mặc định chọn lần chạy `2befd6f5` | PASS | PASS | |
| B3 | Bảng tổng hợp khớp bảng §3.3 (12 dòng) | PASS | PASS | Ví dụ 16.937.700 dòng GroupBy: 0,837 / 0,498 s, speedup 1,68 |
| B4 | Pandas rolling 16.937.700 dòng hiện `mem_limit`, RSS lúc dừng 3.217 MB, không hiện số 0 | PASS | PASS | |

### 3.4. LSH/ANN Explorer

| # | Kiểm tra | Trước | Sau | Ghi chú |
| --- | --- | --- | --- | --- |
| L1 | Chạy không lỗi ở cả 4 mẻ đo, 6 bộ dữ liệu, chế độ gộp và từng `run_id` | PASS | PASS | Đã mở rộng thêm mẻ `AMD64` (`IVF-Flat`, `IVF-PQ`, `+graph 24D`), sửa đường nối `IVF` theo `nlist` và khóa `efConstruction=40` ở cấu hình đại diện HNSW |
| L2 | Gộp đúng các lần lặp theo nhóm cấu hình và hiển thị số lần đo | PASS | PASS | HNSW có 3 lần/cấu hình; Exact KNN ở mốc lớn nhất có 9 lần qua 3 mẻ `efConstruction`, xem mục 5 |
| L3 | Có đủ Spark LSH trên biểu đồ theo quy mô ở mẻ stride=12 | PASS | PASS | Tự dùng cấu hình `r=0,5, L=16` khi mẻ đo không có `bucketLength=4` |
| L4 | Phân biệt rõ dữ liệu thô / sạch | FAIL | PASS | Lỗi 1 |
| L5 | Số trên bảng chi tiết khớp quy ước tổng hợp và ghi rõ khác biệt khi đối chiếu §3.4.2(d) | FAIL | PASS* | 18/20 ô khớp số; 2 ô Exact KNN dùng nhóm số lần đo khác nhau, đã giải thích ở mục 5 |
| L6 | Tỷ lệ ứng viên của HNSW không hiện như số 0 | FAIL | PASS | Lỗi 3 |
| L7 | Cấu hình `skipped` nằm ở bảng riêng, ô số liệu hiện "—" | PASS | PASS | 6 cấu hình join theo lô ở PEMS-BAY 1.410.754 vector |
| L8 | Số vector trên trang khớp số cửa sổ ở Chương 3 | PASS | PASS | Trang ghi số vector trong chỉ mục = số cửa sổ − 200 truy vấn, ví dụ 16.929.304 − 200 = 16.929.104 |

`PASS*` ở L5 nghĩa là số liệu được đối chiếu theo đúng cohort và khác biệt giữa hai cách tổng hợp đã được ghi rõ; không có tuyên bố rằng cả 20 ô đều bằng nhau.

## 4. Lỗi tìm thấy và cách sửa

### Lỗi 1. Không ghi rõ dữ liệu thô

- **Tái hiện:** LSH/ANN, mẻ stride=1, ô "Bộ dữ liệu" có `METR-LA` và `METR-LA (sạch)`. Bản thô không có nhãn nên người xem phải tự suy ra.
- **Sửa:** tên bộ dữ liệu luôn kèm "(thô)" hoặc "(sạch)". Tên file khi tải CSV không đổi.

### Lỗi 2. Làm tròn khác Chương 3

- **Tái hiện:** mẻ stride=1, mốc lớn nhất. Ba ô độ trễ lệch 0,001 so với bảng §3.4.2(d):

  | Bộ dữ liệu | Cấu hình | Dashboard (trước) | Chương 3 |
  | --- | --- | --- | --- |
  | METR-LA (thô) | HNSW efSearch=16 | 0,088 | 0,089 |
  | PEMS-BAY (thô) | HNSW efSearch=64 | 0,515 | 0,516 |
  | METR-LA (sạch) | HNSW efSearch=128 | 0,367 | 0,368 |

- **Nguyên nhân:** trung vị là 0,0885 / 0,5155 / 0,3675. Python làm tròn theo số thực nhị phân nên ra số dưới. Chương 3 ghi rõ dùng quy ước làm tròn nửa lên.
- **Sửa:** thêm hàm `fmt_float_half_up()` và dùng cho bảng chi tiết của trang LSH/ANN. Các trang khác giữ cách làm tròn cũ, vì bảng benchmark §3.3 đang ghi theo cách cũ (0,015 / 0,124 / 4,179). Có thêm unit test cho hàm mới.

### Lỗi 3. Tỷ lệ ứng viên HNSW hiện thành 0,00 / 0,01

- **Tái hiện:** mẻ stride=1, PEMS-BAY (sạch), 16.929.104 vector: cột "Ứng viên (%)" của HNSW hiện 0,00 và 0,01.
- **Sửa:** giá trị dưới 1% hiện 4 chữ số thập phân, ví dụ 0,0097. Tooltip trên biểu đồ cũng giữ đủ chữ số.

## 5. Đối chiếu với Chương 3 sau khi sửa

**Bảng §3.4.2(d), mốc lớn nhất, Recall@10 và độ trễ trung bình:** 18 / 20 ô khớp trực tiếp. Hai ô Exact KNN dùng nhóm lần đo khác nhau theo hai mục đích phân tích; đây là khác biệt về mẫu tổng hợp, không phải sai số tính toán.

| Ô khác mẫu tổng hợp | Dashboard | Chương 3 | Lý do |
| --- | --- | --- | --- |
| METR-LA (thô), Exact KNN, trễ TB | 23,002 ms | 23,011 ms | Dashboard lấy trung vị 9 lần Exact KNN qua 3 mẻ `efConstruction`; bảng đối chứng lấy 3 lần cùng mẻ `efConstruction=40` với HNSW |
| PEMS-BAY (thô), Exact KNN, trễ TB | 81,670 ms | 81,698 ms | Cùng quy ước như trên |

Exact KNN không phụ thuộc `efConstruction`. Dashboard gộp đủ 9 phép đo độc lập sẵn có qua 3 mẻ HNSW để thể hiện trung vị chung. Bảng §3.4.2(d) dùng 3 lần đo raw trong cùng mẻ `efConstruction=40` với HNSW và 3 lần đo clean, nhằm giữ số lần lặp cân bằng trong đối chứng raw–clean. Vì vậy hai số raw Exact KNN không phải cùng một mẫu tổng hợp; chênh lệch dưới 0,05% là dự kiến và không cần thay đổi số liệu.

**Bảng §3.4.2(c), Spark LSH `r=0,5, L=16`:**

| Bộ dữ liệu | Dashboard | Chương 3 |
| --- | --- | --- |
| METR-LA 523.699 vector | Recall 0,843 · ứng viên 43,7% · 315,6 ms | 0,843 · 43,7% · 316 ms |
| PEMS-BAY 1.410.754 vector | Recall 0,973 · ứng viên 63,6% · 773,0 ms | 0,973 · 63,6% · 773 ms |

## 6. Ảnh minh chứng (`nghiem_thu_anh/`)

Tất cả ảnh chụp sau khi sửa, trên nhánh này.

| File | Nội dung | Dùng cho |
| --- | --- | --- |
| `01_tong_quan.png` | Trang Tổng quan, sơ đồ pipeline và số liệu nguồn | §3.5.3, slide giới thiệu |
| `02a_gis_hang_xanh.png` | Đồ thị Hàng Xanh và bảng kiểm tra 14 PASS / 1 WARN | §3.5.1 |
| `02b_gis_metr_la.png` | 207 cảm biến METR-LA tô màu theo tỷ lệ giá trị 0 | §3.2.1 |
| `02c_gis_thoi_tiet.png` | Tab thời tiết Open-Meteo | §3.5.2 |
| `03_benchmark.png` | Benchmark Explorer, lần chạy `2befd6f5` | §3.3 |
| `04_lsh_ann_stride1_metr_la_tho.png` | LSH/ANN, mẻ stride=1, METR-LA (thô) | §3.4.2(b) |
| `05_lsh_ann_stride1_pems_bay_sach.png` | LSH/ANN, mẻ stride=1, PEMS-BAY (sạch), 16.929.104 vector | §3.4.2(d) |
| `06_lsh_ann_stride12_pems_bay_tho.png` | LSH/ANN, mẻ stride=12, PEMS-BAY (thô), có Spark LSH và bảng `skipped` | §3.4.2(c) |
| `07_lsh_ann_stride12_pems_bay_graph24d.png` | LSH/ANN, mẻ stride=12, PEMS-BAY (sạch · đồ thị 24D), có `IVF-Flat` & `IVF-PQ` | §3.4.3 |

## 7. Kết luận

- 4 / 4 trang chạy không lỗi ở mọi lựa chọn đã thử. Unit test `04_hcm_dashboard`: 8 / 8 PASS (sau khi mở rộng kiểm thử `IVF` scaling key, `efConstruction=40` đại diện, gom trùng trong cùng `run_id` và kiểm tra khớp tiêu đề 4 trang).
- Đã kiểm tra đủ 24 mục checklist; 18/20 ô số liệu đối chiếu khớp trực tiếp. Hai ô Exact KNN còn lại được giải thích bằng khác biệt mẫu tổng hợp (9 lần cho dashboard, 3 lần cùng cohort cho đối chứng raw–clean), không phải lỗi tính toán.

**Người kiểm tra:** Vũ Văn Duy · 14/12/2026
