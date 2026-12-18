# CẬP NHẬT TIẾN ĐỘ ĐỒ ÁN TUẦN 7 (02/12 – 08/12/2026)
## MÔN: PHÂN TÍCH DỮ LIỆU LỚN (`BIG DATA ANALYTICS`) — NHÓM 11

> **Mốc đối chiếu:** Chốt cuối Tuần 7 ngày **`08/12/2026`** trên nhánh `main` — đã hợp nhất các PR #10–#13, nhánh `fix/post-merge-review-pr10-13` (`08/12/2026`), bộ script audit/đối chứng `06/12/2026`, tài liệu thuyết trình Buổi 8 (`07/12/2026`) và đồng bộ Báo cáo Word chính.
> **Giảng viên hướng dẫn:** TS. Hà Minh Tân.
> **Nguyên tắc ghi nhận:** Phân biệt rõ mã nguồn/tài liệu đã tích hợp trên nhánh `main` với các tệp dữ liệu kết quả lớn nằm trong `data/interim/audit_week4/` (được `.gitignore` bỏ qua tại local).

---

## I. TIẾN ĐỘ ĐÃ CÓ BẰNG CHỨNG ĐẾN `08/12/2026`

### 1. Hạng mục đã hợp nhất trên nhánh `main` (đến commit `338afe5`)

| Hạng mục | Tình trạng trên `main` | Bằng chứng & thông số đã kiểm chứng |
| :--- | :--- | :--- |
| **Nâng cấp Dashboard & phân tích KB2 (`[D5]`, `[D6]`)** | **Đã merge — PR #10 (`04/12`).** | Phân tích 3 pha Pandas vs. PySpark (`draft_c3_benchmark_analysis.md`) và Web Dashboard Streamlit **4 trang**: Tổng quan, GIS/thời tiết Open-Meteo, Benchmark Explorer, LSH/ANN Explorer. |
| **Benchmark `[K7]` `stride=1` dữ liệu thô & LSH tuning** | **Đã merge — PR #11 (`05/12`).** | Exact KNN và FAISS HNSW lặp 3 lần (báo cáo trung vị) đến toàn bộ dữ liệu: `METR-LA` (`6.275.355` cửa sổ, `6.275.155` vector chỉ mục: HNSW `M=32, ef=64` đạt Recall@10 `0,9965` / `0,204 ms` — nhanh `113×`) và `PEMS-BAY` (`16.924.298` cửa sổ, `16.924.098` vector chỉ mục: HNSW đạt Recall@10 `0,9740` / `0,516 ms` — nhanh `158×`). Kèm quét Spark BRP-LSH `stride=12` (`r ∈ {0,25; 0,5; 1}`, `L ∈ {16, 32}`) chứng minh không có cấu hình nào vừa lọc `< 50%` ứng viên vừa giữ Recall@10 `≥ 0,9`; join ở `1,41M` bị bỏ qua (`skipped` / OOM ở `L=32`). |
| **Pipeline làm sạch GIGO (`[T4]/[T5]`)** | **Đã merge — PR #12 (`05/12`); Issue `#5` đã đóng.** | Đưa lên `main` script `gigo_cleaning.py`, hướng dẫn `GIGO.md`, báo cáo JSON và 2 bộ Parquet sạch: `METR-LA` (`7.094.304 → 6.543.256` dòng; `24.254` nội suy; `551.048` loại) và `PEMS-BAY` (`16.937.700 → 16.937.179` dòng; `868` nội suy; `521` loại). Đầu ra không còn `speed` null/NaN, `≤ 0` hoặc `> 80 mph`. |
| **Slide & Kịch bản Buổi 8** | **Đã merge — PR #13 (`05/12`).** | Bộ slide 8 trang (`Slide Báo cáo Tiến độ Buổi 8 Nhóm 11.pptx`) và kịch bản thuyết trình chi tiết (`Kịch bản thuyết trình Slide Buổi 8.md`). |
| **Hồ sơ kế hoạch Tuần 7–8** | **Đã merge (`06/12`).** | Commit `d0fd7ea` (Báo cáo Tuần 7 giữa tuần + `build_week_7_report.py`) và `338afe5` (`Kế hoạch thực hiện Tuần 8.md` chi tiết theo 4 thành viên). |

### 2. Sửa lỗi & đồng bộ hậu kiểm tra từ nhánh `fix/post-merge-review-pr10-13` (`08/12/2026`, đã hợp nhất vào `main`)

| Commit | Phạm vi | Nội dung kỹ thuật đã hoàn tất trên nhánh review |
| :--- | :--- | :--- |
| `eb5f564` | **GIGO & `.gitignore`** | Siết kiểm tra trùng/lồng đường dẫn `--input`/`--output`/`--report`, ép kiểm tra `TIMESTAMP_NTZ` trước khi ghi, làm sạch đường dẫn tương đối trong `*_cleaned_gigo_report.json`, bổ sung lưu ý về khoảng hở lưới 5 phút sau làm sạch trong `GIGO.md` và bỏ qua `*.local.*`. |
| `b5215d2` | **Web Dashboard** | Cập nhật `dashboard_data.py` và `views/similarity.py`: gom các lần chạy lặp `[K7]` theo trung vị, thêm fallback hiển thị cho Spark LSH và tăng cường xử lý thời tiết/số thực. |
| `c6a24b6` | **Benchmark & Biểu đồ** | Tối ưu `faiss_index_mb()` trong `smoke_test_lsh_faiss.py` bằng `PyCallbackIOWriter` đếm byte trực tiếp (không tạo bản sao RAM hay file tạm); sửa lỗi tràn nhãn biểu đồ `plot_recall_latency.py` và cập nhật `knn_lsh_faiss_recall_latency.png`. |
| `17d6efd` | **Tài liệu & Slide Buổi 8** | Đồng bộ trung vị `Exact KNN` tổng hợp 9 lần lặp ở mốc `all` (`23,002 ms` trên `METR-LA 6,28M` và `81,670 ms` trên `PEMS-BAY 16,92M`) vào `Bản thảo Chương 3 Khung thực nghiệm.md` và `knn_lsh_faiss_prelim_log.md`; cập nhật Slide 6 & 8 của `Slide Báo cáo Tiến độ Buổi 8 Nhóm 11.pptx` (phản ánh PR #11/#12 đã xong, chỉ còn audit lưới và đối chứng bản sạch). |

### 3. Kết quả kiểm chứng và bộ script audit/thuyết trình bổ sung (`06–08/12/2026`)

> Các script kiểm chứng, test và kịch bản Buổi 8 dưới đây đã được đưa lên `main`; các bảng CSV/JSON trung gian trong `data/interim/audit_week4/` được lưu cục bộ theo quy tắc `.gitignore`.

| Hạng mục | Bằng chứng cục bộ | Kết quả chính đã đo |
| :--- | :--- | :--- |
| **Audit lưới 5 phút & nguồn gốc khoảng thiếu (GIGO)** | `02_pyspark_gigo/gap_origin_audit.py`, `data/interim/audit_week4/bao_cao_bo_sung_week4.md` | • `METR-LA` sạch: `207` cảm biến, `0` trùng, `0` bước lệch lưới 5 phút, có `11.016` khoảng gián đoạn / `549.235` mốc thiếu nội bộ (`100%` là hàng `0.0` bị loại, cộng `1.813` hàng `0.0` bị loại ngoài khoảng đầu–cuối của bản clean = `551.048`).<br>• `PEMS-BAY` sạch: `325` cảm biến, `0` trùng, `0` bước lệch lưới, có `393` khoảng gián đoạn / `4.421` mốc thiếu nội bộ (`3.900` mốc thiếu sẵn trong raw khớp 12 mốc × 325 cảm biến chuyển DST `12/03/2017` + `521` hàng `> 80 mph` bị loại). |
| **Đối chứng ghép cặp `raw/clean` 10K** | `03_benchmarks_similarity/paired_raw_clean_audit.py`, `paired_neighbor_audit.py`, `data/interim/audit_week4/paired_raw_clean_*` | Trên `10.000` cửa sổ chỉ mục + `50` truy vấn ghép cặp chung `(sensor_id, start_ts, end_ts)` (`window=12, stride=12`): khi loại cửa sổ raw chứa `0.0` như K3 mặc định, `0/10.050` vector đổi (`100%` trùng top-10); ở lượt thăm dò giữ `0.0` trong raw, `247/10.050` vector chỉ mục đổi và `10/50` truy vấn đổi tập top-10 (trùng trung bình `97,8%`). |
| **Sửa đường dẫn Windows & kiểm tra K3/D1/Dashboard** | `03_benchmarks_similarity/smoke_test_lsh_faiss.py`, `data/interim/audit_week4/nghiem_thu_week4_laptop.csv` | Sửa `to_uri()` đọc đường dẫn Unicode trên Windows và `results_succeeded()` kiểm tra trạng thái tất cả phương pháp; chạy `spark_lsh_join` `1K` (`Recall@10 = 0,74`, `456,95 ms/truy vấn`); đối chứng `D1` trên laptop (`19` dòng, sai lệch checksum `≤ 1,28e-14`); kiểm tra Dashboard 4 trang trên `localhost:8501` (`GIS: 14 PASS, 1 WARN, 0 FAIL`). |
| **Tài liệu Buổi 8 & đồng bộ Báo cáo Word** | `Kịch bản thuyết trình Slide Buổi 8.md/.docx`, `Kịch bản thuyết trình rút gọn Buổi 8.md/.docx`, `populate_report_docx.py`, `Khung Báo cáo Đồ án Phân tích dữ liệu lớn.docx` | Bổ sung 9 câu hỏi đáp chuyên sâu & bản rút gọn `3–4 phút`; đồng bộ toàn bộ số liệu PR #11, PR #12 và audit `06/12` vào `populate_report_docx.py` và sinh lại quyển Báo cáo Word chính (`> 40` trang). |

### Các mốc GitHub đã hợp nhất trên `main`

- [PR #10 — nâng cấp Dashboard 4 trang & KB2](https://github.com/mrkiss-it/bigdata-traffic-graph-spark-lsh/pull/10)
- [PR #11 — benchmark stride=1 dữ liệu thô & LSH tuning](https://github.com/mrkiss-it/bigdata-traffic-graph-spark-lsh/pull/11)
- [PR #12 — pipeline GIGO & Parquet sạch](https://github.com/mrkiss-it/bigdata-traffic-graph-spark-lsh/pull/12) ([Issue #5](https://github.com/mrkiss-it/bigdata-traffic-graph-spark-lsh/issues/5) đã đóng)
- [PR #13 — slide và kịch bản Buổi 8](https://github.com/mrkiss-it/bigdata-traffic-graph-spark-lsh/pull/13)

---

## II. CHECKLIST NGHIỆM THU TUẦN 7 (CHỐT `08/12/2026` — ĐẠT ~`85%` KẾ HOẠCH TUẦN)

- [x] **Hợp nhất GIGO và đóng Issue #5:** pipeline và dữ liệu sạch đã có trên `main` (PR #12).
- [x] **Nghiệm thu GIGO theo lưới thời gian:** đã chạy thống kê khoảng thiếu theo cảm biến và đối chiếu nguồn gốc gap (`gap_origin_audit.py`), chứng minh cần lọc khoảng cách timestamp khi sinh cửa sổ (script đã tích hợp lên `main`).
- [x] **K7 dữ liệu thô:** đã hoàn thành mẻ `stride=1` Exact KNN/FAISS HNSW lặp 3 lần (PR #11) và đồng bộ trung vị 9 lần lặp Exact KNN trên `main`.
- [ ] **K7 dữ liệu sạch quy mô lớn:** mới có đối chứng ghép cặp mẫu `10.000` vector (`06/12`); **cần quyết định chạy đối chứng quy mô lớn trên dữ liệu sạch** (hoặc ghi rõ giới hạn khoảng thiếu/tài nguyên) trong Tuần 8.
- [x] **Dashboard 4 trang và tài liệu Buổi 8:** đã merge PR #10/#13 và tích hợp bản vá gom trung vị K7 (`b5215d2`) cùng bộ hỏi đáp/kịch bản rút gọn lên `main`.
- [ ] **Nghiệm thu cuối Dashboard sau bản vá:** chạy checklist nghiệm thu Dashboard trên phiên bản `main` mới nhất với đầy đủ nhãn `raw/clean` và `skipped`.
- [x] **Đồng bộ Chương 3, Báo cáo Word chính & Báo cáo Tuần 7:** đã cập nhật bản thảo Chương 3, nạp số liệu mới vào [Khung Báo cáo Đồ án](<./Khung Báo cáo Đồ án Phân tích dữ liệu lớn.docx>) và xuất Báo cáo Tuần 7 chốt `08/12/2026`.

---

## III. CÔNG VIỆC CHUYỂN TIẾP SANG TUẦN 8 (`09/12 – 15/12/2026`)

1. **Chốt phân công Tuần 8 & quy tắc cửa sổ sạch:** tại buổi sync đầu tuần (`09/12`), xác nhận phân công và quyết định phạm vi chạy đối chứng `raw/clean` quy mô lớn dựa trên kết quả audit khoảng thiếu đã tích hợp.
2. **Đạt Cổng A & Cổng B cho đối chứng `raw/clean` `[K7]`:** Trung & Khang chốt điều kiện cửa sổ không bắc qua gap trên dữ liệu sạch, chạy đối chứng Exact KNN / FAISS HNSW ở các mốc phù hợp tài nguyên (hoặc ghi nhận rõ giới hạn nếu không khả thi).
3. **Nghiệm thu Dashboard sau bản vá (Duy):** kiểm thử 4 trang sau khi merge `b5215d2`, chụp ảnh minh họa phục vụ báo cáo Word và bộ 26 slide cuối kỳ.
4. **Khóa Chương 3 & chuẩn bị sản phẩm Tuần 9 (Hôn + cả nhóm):** khóa số liệu đối chứng `raw/clean`, chuẩn bị xuất Word/PDF đồng nhất (`> 40` trang), hoàn thiện nội dung 26 slide (`Khung Slide Báo cáo Phân tích dữ liệu lớn.pptx`) và phân công quay 2 video (Demo 10–15p, Thuyết trình đủ 4 người 20–30p) trong Tuần 9 trước hạn `20/12/2026`.

Kế hoạch chi tiết tuần tới: [Kế hoạch thực hiện Tuần 8.md](<./Kế hoạch thực hiện Tuần 8.md>).
