# KỊCH BẢN QUAY 2 VIDEO CUỐI KỲ — TUẦN 9 (NHÓM 11)
## MÔN: PHÂN TÍCH DỮ LIỆU LỚN (`BIG DATA ANALYTICS`) — CITD / UIT

> **Cảnh báo rà soát ngày 15/12:** Sheet `YeuCau` trong [Final_Project.xlsx](../../Final_Project.xlsx) ghi video báo cáo **20–30 phút, 25–30 slide**, tất cả thành viên trình bày; video demo sản phẩm **10–15 phút**. Vì vậy phần video báo cáo 10 phút và các mục 15 slide dưới đây là kế hoạch cũ, chưa phù hợp bảng yêu cầu gốc, trừ khi giảng viên xác nhận có thay đổi. Dùng [kịch bản báo cáo 26 slide](./Kich_ban_bao_cao_26_slide.md) để chuẩn bị; phần demo bên dưới vẫn dùng để tham khảo và phải cập nhật kết quả test khi quay.

> **Cập nhật phần demo ngày `18/12/2026`:** số test đổi thành `34/34` sau khi thêm `1` test Dashboard (`4 → 5`, nghiệm thu 14/12) và `2` tệp test báo cáo/slide (`+5` test case, `1 → 6`, ngày 16/12). Thêm mục "Lệnh trên macOS" cho máy quay demo. Mọi lệnh trong mục đó đã chạy thử trên `main` `a81573a`.

> **Trạng thái:** Cập nhật ngày `13/12/2026` (đồng bộ sau PR #15 Cổng B, PR #16 Cổng A, rà soát hậu kiểm `fix/post-merge-review-pr15-16` và kiểm thử lại `28/28` unit test + AppTest đủ 4 view) để nhóm rà tại buổi review chéo `15/12` và quay/dựng trong `16–19/12/2026` (nộp trước hạn `20/12/2026`).
> **Đồng bộ với:** [Khung Slide Báo cáo Phân tích dữ liệu lớn.pptx](../Khung%20Slide%20Báo%20cáo%20Phân%20tích%20dữ%20liệu%20lớn.pptx) (15 slide) · [Kịch bản thuyết trình 10 phút](./Kich_Ban_Thuyet_Trinh_10_Phut.md) · [Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md](./Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md)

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
5. **Không khẳng định vượt quá bằng chứng.** Lệnh nào chạy trên video thì kết quả trên màn hình phải đúng như lời nói (số test hiện tại là `34/34`, chạy lại ngày `18/12`. Không dùng số cũ `16/16`, `18/18`, `25/25`, `27/27` hay `28/28`).
6. Xuất thêm **phụ đề `.srt`** và **mục lục mốc giờ** đặt trong mô tả lúc nộp, để người chấm nhảy đúng đoạn.

### 0.1. Câu mẫu: đầu vào, đầu ra, mô hình (nói ở Video 1 phân đoạn 1 và Video 2 slide 3)

> "Đầu vào là dữ liệu tốc độ xe của METR-LA (7,09 triệu dòng) và PEMS-BAY (16,94 triệu dòng). Mỗi dòng gồm thời điểm, mã cảm biến và tốc độ, theo lưới 5 phút, lưu dạng Parquet. Nhóm gom 12 mốc liên tiếp của một cảm biến thành một vector 60 phút.
> Đầu ra là 10 cửa sổ trong quá khứ giống cửa sổ hiện tại nhất, cùng các số đo benchmark: độ trễ, Recall@10, bộ nhớ.
> Đồ án **không huấn luyện mô hình dự báo**. Nhóm so sánh 3 phương pháp tìm kiếm: Exact KNN làm chuẩn, Spark BRP-LSH và FAISS HNSW. Đồ thị Hàng Xanh và thời tiết Open-Meteo chỉ là bối cảnh GIS, không ghép với dữ liệu Mỹ."

---

## I. YÊU CẦU CHUNG & CHUẨN KỸ THUẬT QUAY

| Tiêu chí | Video 1: Demo Hệ thống & Mã nguồn | Video 2: Thuyết trình Đồ án cuối kỳ |
| :--- | :--- | :--- |
| **Thời lượng yêu cầu** | **10 – 15 phút** theo sheet `YeuCau` | **20 – 30 phút** theo sheet `YeuCau` (mục tiêu `~23 phút` theo [kịch bản 26 slide](./Kich_ban_bao_cao_26_slide.md)) |
| **Thành viên tham gia** | Vũ Văn Duy dẫn chính (hoặc phối hợp Hôn/Khang/Trung theo phân hệ) | **Bắt buộc đủ 100% 4 thành viên**, chia mốc theo 26 slide |
| **Định dạng khuyến nghị** | MP4 (`1920×1080`, `30 fps`, H.264, âm thanh rõ, không rè) | MP4 (`1920×1080`, `30 fps`, bật webcam góc màn hình khi thuyết trình) |
| **Tên tệp nộp gợi ý** | `Nhom11_Video1_Demo_HeThong_Code.mp4` | `Nhom11_Video2_ThuyetTrinh_4ThanhVien.mp4` |

### Checklist chuẩn bị trước khi bấm nút Record (10 phút)
- [ ] Tắt thông báo Windows/Zalo/Messenger; dọn thanh bookmark trình duyệt; phóng chữ terminal (`14–16 pt`) và trình duyệt (`110%`) để giảng viên đọc rõ trên video.
- [ ] Đồng bộ nhánh `main` sau khi nhóm chốt các sửa đổi, kiểm tra `git status` và kích hoạt đúng môi trường `.venv` của repo (không yêu cầu worktree sạch nếu chưa commit).
- [ ] Mở sẵn 3 cửa sổ: (1) VS Code hiển thị cây thư mục repo, (2) Terminal tại thư mục gốc `Đồ án`, (3) Trình duyệt mở sẵn `http://localhost:8501` (Dashboard đã tải xong cả nền bản đồ Leaflet).
- [ ] **Nguyên tắc quay Demo:** Không chờ Spark/FAISS chạy toàn tập trong thời gian quay; thay vào đó chạy trực tiếp **kiểm định GIS `--strict`**, **bộ 34/34 unit test** (`15` GIGO/Cổng A + `8` benchmark + `5` dashboard, trong đó AppTest đi qua đủ 4 view + `6` báo cáo/slide; chạy lại ngày `18/12`, đều OK), **tái tạo biểu đồ**, mở **báo cáo JSON/CSV & bằng chứng Cổng A (`evidence_gate_a/`) kết quả thật đã ghi `run_id`/SHA-256** và thao tác trực tiếp trên **Web Dashboard 4 trang**.

### Lệnh trên macOS (máy quay demo)

Bảng ở mục II ghi lệnh PowerShell. Máy quay demo dùng macOS nên thay bằng các lệnh dưới đây, chạy từ thư mục gốc repo. Kết quả ghi kèm là kết quả chạy thử ngày `18/12` trên `main` `a81573a`.

**Chuẩn bị một lần trước buổi quay:**

```bash
python3.11 -m venv .venv          # cần Python >= 3.10, python3 mặc định của macOS là 3.9
source .venv/bin/activate
pip install -r requirements.txt   # cần đủ python-docx và python-pptx cho 6 test của 05_report_slides
```

**Lệnh theo phân đoạn:**

| Phân đoạn | Lệnh | Kết quả phải thấy trên màn hình |
| :--- | :--- | :--- |
| 2. GIGO & Cổng A | `python -m unittest discover -s 02_pyspark_gigo -p "test_*.py" -v` | `Ran 15 tests` … `OK` |
| 3. Benchmark | `python 05_report_slides/build_ch3_figures.py` | 2 dòng `Saved: …fig_3_5_spark_tuning_scaling.png` và `…fig_3_6_knn_lsh_faiss_tradeoff.png` |
| 4. KNN / LSH / HNSW | `python -m unittest discover -s 03_benchmarks_similarity -p "test_*.py" -v` | `Ran 8 tests` … `OK` |
| 5. GIS | `mkdir -p /tmp/gis_demo && python 04_hcm_dashboard/build_gis_inspection_map.py --strict --output-dir /tmp/gis_demo` | 19 dòng `[PASS]`, 1 dòng `[WARN] … HX_20 (1122 m)`, dòng cuối `(0 kiểm tra FAIL)` |
| 5. Dashboard | `streamlit run 04_hcm_dashboard/app.py` | Trình duyệt mở `http://localhost:8501` |
| 6. Tái lập | `python -m unittest discover -s 04_hcm_dashboard -p "test_*.py" -v` rồi `python -m unittest discover -s 05_report_slides -p "test_*.py" -v` | `Ran 5 tests` … `OK` và `Ran 6 tests` … `OK` |

**Lưu ý:**

- `build_ch3_figures.py` ghi đè 2 hình đang được Git theo dõi. Ảnh vẽ lại giống nội dung nhưng khác byte, nên `git status` sẽ báo 2 file thay đổi. Quay xong chạy `git restore 05_report_slides/figures/` để trả lại bản gốc.
- Phân đoạn 4: điều kiện cửa sổ 55 phút nằm trong hàm `sliding_windows` của `03_benchmarks_similarity/smoke_test_lsh_faiss.py`, ở dòng so `timestampdiff(...)` với `(window - 1) * STEP_SECONDS`, tức 11 × 300 s = 3.300 s.
- Khi mở dashboard trên video, máy phải có Internet để bản đồ có nền OSM.

---

## II. VIDEO 1 — KỊCH BẢN DEMO HỆ THỐNG & MÃ NGUỒN (`~13 PHÚT`)

> **Phụ trách dẫn chính:** Vũ Văn Duy (`26410031`) — 6 phân đoạn chi tiết trong video demo, tổng mục tiêu khoảng 13 phút.

| Mốc thời gian | Phân đoạn | Thao tác / Lệnh chạy trực tiếp trên màn hình | Điểm nhấn cần thuyết minh |
| :---: | :--- | :--- | :--- |
| **00:00 – 01:00** | **1. Mở đầu & Kiến trúc Repo** | Mở VS Code chỉ cây thư mục `01_data_ingestion/` → `05_report_slides/` và `README.md`. | Đọc câu mẫu **mục 0.1** (đầu vào / đầu ra / mô hình). Giới thiệu Nhóm 11, kiến trúc 3 tầng: lõi Big Data Mỹ (`METR-LA` 7,09M, `PEMS-BAY` 16,94M) tách biệt rõ với Case Study TP.HCM (`Hàng Xanh` + `Open-Meteo`). |
| **01:00 – 03:30** | **2. Tầng Dữ liệu, Data Contract Parquet, GIGO & Cổng A** | Mở `02_pyspark_gigo/parquet_schema_contract.md`, `gigo_cleaning.py`, `verify_gate_a.py` và `evidence_gate_a/summary.json`. Chạy: `.\.venv\Scripts\python.exe -m unittest discover -s 02_pyspark_gigo -p "test_*.py" -v` (kết quả trên màn hình: `Ran 15 tests ... OK`) | Giải thích Data Contract 6 cột `TIMESTAMP_NTZ` phân vùng `year_month` (nén `3,22×–7,11×`). Chỉ rõ kết quả PR #12 & xác nhận Cổng A PR #16 (532 cảm biến + SHA-256): `METR-LA` `7.094.304 → 6.543.256` (`24.254` nội suy, `551.048` loại, `11.016` gap); `PEMS-BAY` `16.937.700 → 16.937.179` (`868` nội suy, `521` loại, `393` gap gồm `3.900` mốc DST `12/03/2017`). Khẳng định điều kiện `55 phút` không nối qua gap/DST. |
| **03:30 – 06:00** | **3. Tầng Benchmark Pandas vs. PySpark & Tinh chỉnh `[K4]`** | Mở `02_pyspark_gigo/spark_tuning.py` và `03_benchmarks_similarity/benchmark_results.csv` (`Run 2befd6f5`). Chạy: `.\.venv\Scripts\python.exe 05_report_slides\build_ch3_figures.py` rồi mở nhanh `fig_3_5_spark_tuning_scaling.png`. | Trình bày cơ chế tối ưu `[K4]` (`48` partitions + `AQE` + `Kryo` giảm `25%` thời gian & `34%` RAM). Chỉ rõ tại `16,94M` dòng tác vụ `rolling`, Pandas dừng vì `mem_limit > 3.217 MiB` còn PySpark hoàn tất trong `4,179 s` với `2.185 MiB` RAM. |
| **06:00 – 08:30** | **4. Tầng Truy vấn Lớn Exact KNN vs. Spark LSH vs. FAISS HNSW** | Mở `03_benchmarks_similarity/smoke_test_lsh_faiss.py` (hàm `sliding_windows` kiểm tra `end_ts - start_ts == 55 phút`), `knn_lsh_faiss_results.csv` và hình `03_benchmarks_similarity/figures/knn_lsh_faiss_recall_latency.png`. Chạy: `.\.venv\Scripts\python.exe -m unittest discover -s 03_benchmarks_similarity -p "test_*.py" -v` (`Ran 8 tests ... OK`) | Trình bày kết quả `[K7]` `stride=1` (`k=10`, 200 truy vấn): FAISS HNSW (`M=32, efC=40, efS=64`) nhanh hơn Exact KNN **`113×`** trên `6,28M` METR-LA (`0,204 ms`, `Recall@10=0,9965`) và **`158×`** trên `16,92M` PEMS-BAY (`0,516 ms`, `Recall@10=0,9740`); trên bản sạch GIGO (PR #15: `6,43M` & `16,93M`) giữ ổn định `0,998 / 0,213 ms` & `0,990 / 0,490 ms`. Giải thích vì sao **Spark BRP-LSH chỉ đo ở `stride=12`** (tới `1,41M` vector PEMS-BAY) và **không chạy ở `stride=1`**: cấu hình mặc định `L=8` phải tính `82–97%` ứng viên (`485–493 ms`/truy vấn); tinh chỉnh `L=16/32` giữ Recall@10 `≥ 0,9` vẫn cần `57–87%` ứng viên và `773–1.452 ms`/truy vấn; join theo lô tràn bộ nhớ ở `1,41M`. Nói rõ đây là giới hạn đo, không phải kết quả stride 1. |
| **08:30 – 12:00** | **5. Kiểm định GIS `--strict` & Demo trực tiếp Web Dashboard 4 trang** | Chạy: `mkdir $env:TEMP\gis_demo -Force; .\.venv\Scripts\python.exe 04_hcm_dashboard\build_gis_inspection_map.py --strict --output-dir $env:TEMP\gis_demo` (ghi HTML ra thư mục tạm để không ghi đè 2 file HTML đang được Git theo dõi, giữ `git status` sạch) → chỉ rõ `19/20 PASS, 0 FAIL` và `1 WARN` ở nút biên `HX_20` (log in `1122 m` theo Haversine; Chương 3 ghi `1.117,4 m` theo cột `dist_center_m`, chênh `4,3 m` nằm trong ngưỡng kiểm tra `≤ 25 m` → khi nói dùng "khoảng 1,12 km"). Chuyển sang trình duyệt `http://localhost:8501` (`streamlit run 04_hcm_dashboard/app.py`), bấm lần lượt 4 trang: **(1) Tổng quan**, **(2) GIS & Open-Meteo** (zoom cụm Hàng Xanh, mở tab thời tiết 90 ngày), **(3) Benchmark Explorer** (đổi metric thời gian / Peak RAM / Speedup), **(4) LSH/ANN Explorer** (đổi dataset, bật/tắt gộp trung vị theo `run_id`, chỉ mục `skipped`). | Nhấn mạnh Dashboard đọc trực tiếp CSV đã commit (không nhập tay), tự cập nhật theo kết quả mới, tách biệt bối cảnh thời tiết TP.HCM với dữ liệu Mỹ (không chạy OLS chéo vùng) và hiển thị minh bạch cấu hình `mem_limit`/`skipped`. |
| **12:00 – 13:00** | **6. Kiểm chứng Tái lập & Kết thúc** | Chạy nhanh kiểm thử còn lại (`04_hcm_dashboard` 5 + `05_report_slides` 6 → `11/11`; cả 4 nhóm test tổng **`34/34 PASS`** = `15` GIGO, gồm `9/9` test `verify_gate_a.py` + `8` benchmark + `5` dashboard (AppTest đủ 4 view) + `6` báo cáo/slide) và mở nhanh `05_report_slides/Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md`. | Khẳng định toàn bộ mã nguồn, bảng và biểu đồ trong Báo cáo Word/PDF đều truy vết được về CSV/JSON nguồn và tái lập sạch lỗi. Chào kết thúc. |

---

## III. VIDEO 2 — KẾ HOẠCH CŨ 15 SLIDE (`10 PHÚT`, THAM KHẢO)

> **Lưu ý:** Bảng 15 slide / 10 phút dưới đây là phương án cũ; bản nộp chính theo sheet `YeuCau` (`20–30 phút, 25–30 slide`) dùng [kịch bản báo cáo 26 slide](./Kich_ban_bao_cao_26_slide.md). Giữ lại để đối chiếu nếu giảng viên yêu cầu bản rút gọn.
> Bám sát **15 slide** trong [deck báo cáo](../Khung%20Slide%20Báo%20cáo%20Phân%20tích%20dữ%20liệu%20lớn.pptx). Lời thoại đầy đủ và mốc chuyển người nằm trong [kịch bản 10 phút](./Kich_Ban_Thuyet_Trinh_10_Phut.md).

| Thời gian | Slide | Người trình bày | Nội dung |
| :---: | :---: | :--- | :--- |
| **00:00–01:45** | **1–3** | Trần Hoàng Hôn | Mở đầu, đầu vào/đầu ra/mô hình, khoảng trống và kiến trúc |
| **01:45–03:00** | **4** | Nguyễn Duy Khang | Spark, Parquet và tuning |
| **03:00–04:50** | **5–7** | Phạm Thành Trung | GIGO, dữ liệu và kiểm chứng |
| **04:50–05:35** | **8** | Vũ Văn Duy | Pandas vs. PySpark |
| **05:35–06:50** | **9** | Nguyễn Duy Khang | Exact KNN, LSH và FAISS HNSW |
| **06:50–07:30** | **10** | Phạm Thành Trung | Case study Hàng Xanh |
| **07:30–08:45** | **11–12** | Vũ Văn Duy | Dashboard và kết luận |
| **08:45–09:35** | **13–14** | Trần Hoàng Hôn | Hạn chế và tham khảo |
| **09:35–10:00** | **15** | Vũ Văn Duy | Cảm ơn và hỏi đáp |

---

## IV. QUY TRÌNH QUAY & KIỂM DUYỆT TRƯỚC KHI NỘP (`16–19/12/2026`)

1. **Cách quay ít rủi ro nhất cho Video 2 (4 thành viên online):**
   - **Phương án A (tự nhiên nhất):** Họp Google Meet/Teams 4 người, Hôn share full-screen deck **26 slide**, ghi hình bằng OBS (`1080p`), cả 4 bạn bật mic/cam và nối lời theo [kịch bản báo cáo 26 slide](./Kich_ban_bao_cao_26_slide.md) (`20–30 phút`).
   - **Phương án B (dự phòng nếu lệch lịch):** Mỗi thành viên quay riêng phần slide của mình ở cùng độ phân giải `1920×1080` + bật cam góc trên-phải, gửi file về Duy ghép bằng script `05_report_slides/video_tools/ghep_video.sh` (mục 3 bên dưới).
2. **Checklist kiểm duyệt trước khi tải lên Drive lớp (`19/12`):**
   - [ ] Video 1 nằm trong `10–15 phút`, chữ terminal/Dashboard đọc rõ, không bị lỗi `Traceback` chưa giải thích.
   - [ ] Video 2 trình bày trong `20–30 phút` theo [kịch bản báo cáo 26 slide](./Kich_ban_bao_cao_26_slide.md), có đủ mặt/giọng của cả 4 thành viên (`Hôn`, `Khang`, `Trung`, `Duy`).
   - [ ] Báo cáo Word/PDF cuối cùng đạt `50–70 trang`; slide báo cáo có `25–30 slide` (sheet `YeuCau`).
   - [ ] Mọi con số đọc trong 2 video khớp 100% với **Báo cáo Word + PDF cuối kỳ** và deck báo cáo **26 slide**.
   - [ ] Mỗi con số đọc to **đều đang hiện trên màn hình** và có nhãn lượt đo (dataset, số vector, stride, thô/sạch) — mục 0, quy tắc 1–2.
   - [ ] Cả 2 video có đoạn trả lời **đầu vào / đầu ra / mô hình** (mục 0.1) trong 2 phút đầu.
   - [ ] Các giới hạn được nói bằng lời: LSH chỉ stride 12, `local[*]`, chưa định lượng tác động của mưa.
   - [ ] Lệnh chạy trên video cho đúng kết quả đã nói (`34/34` test, GIS `19 PASS / 1 WARN / 0 FAIL`).
   - [ ] Có phụ đề `.srt` và mục lục mốc giờ đi kèm khi nộp.
   - [ ] Thử phát lại 2 tệp MP4 trên máy khác / Google Drive trước khi chốt nộp ngày `20/12/2026`.
3. **Ghép và chuẩn hoá video** bằng `05_report_slides/video_tools/ghep_video.sh` (cần `ffmpeg`, macOS cài bằng `brew install ffmpeg`):

   ```bash
   bash 05_report_slides/video_tools/ghep_video.sh -o Nhom11_Video2_BaoCao.mp4 -s Nhom11_Video2.srt \
     01_Hon.mp4 02_Khang.mp4 03_Trung.mp4 04_Duy.mp4
   ```

   - Mỗi đoạn được đưa về `1920×1080`, `30 fps`, H.264 + AAC 48 kHz stereo, âm lượng `-16 LUFS` (đo 2 lượt bằng `loudnorm`). Đoạn quay 720p hoặc khác tỉ lệ được giữ tỉ lệ và thêm viền đen. Đoạn không có tiếng được chèn track im lặng để ghép không lỗi.
   - Các đoạn nối theo đúng thứ tự truyền vào. Đặt tên file có số thứ tự để không nhầm.
   - `-s` gắn **1 tệp phụ đề chung** cho toàn bộ video đã ghép (dạng bật/tắt được); thêm `--burn` nếu muốn in cứng phụ đề lên hình (chắc chắn hiện khi xem trên Drive). Nếu quay rời từng đoạn (Phương án B), nên ghép ra bản MP4 trước rồi mới tạo `.srt` trên bản ghép để khớp mốc giờ; sau đó có thể gắn nhanh soft-sub mà không cần encode lại bằng `ffmpeg -i joined.mp4 -sub_charenc UTF-8 -i sub.srt -map 0 -map 1 -c copy -c:s mov_text -metadata:s:s:0 language=vie -movflags +faststart out.mp4`.
   - Script ghi thêm file `<tên output>.chapters.txt` chứa mốc bắt đầu từng đoạn, dùng làm mục lục mốc giờ khi nộp.
   - Video 1 quay một mạch thì vẫn chạy script với 1 clip để chuẩn hoá âm lượng và định dạng.
   - Đã chạy thử ngày `18/12` với 3 clip mẫu (720p 25 fps tiếng nhỏ `-47,8 LUFS`, 1080p 30 fps mono `-22,8 LUFS`, 1440×900 60 fps không tiếng): kết quả 1080p30, từng đoạn đo lại `-16,0 LUFS`, phụ đề tiếng Việt hiển thị đúng dấu.
