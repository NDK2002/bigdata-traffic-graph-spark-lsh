# KẾ HOẠCH THỰC HIỆN ĐỒ ÁN TUẦN 7 (02/12 – 08/12/2026)
## MÔN: PHÂN TÍCH DỮ LIỆU LỚN (`BIG DATA ANALYTICS`) — NHÓM 11

> **Khoảng thời gian:** Thứ Tư `02/12/2026` – Thứ Ba `08/12/2026` *(Tuần 7 — Dứt điểm Pipeline GIGO, Thực nghiệm LSH/FAISS Quy mô Triệu Vector, Nâng cấp Dashboard & Hoàn thiện Chương 3 > 13 trang)*  
> **Giảng viên hướng dẫn:** TS. Hà Minh Tân *(Lịch học cố định: Chiều/Tối Thứ Hai hàng tuần — buổi họp kế tiếp: `07/12/2026`)*  
> **Tài liệu tham chiếu:** [Đề cương chi tiết Đồ án Phân tích dữ liệu lớn.md](./Đề%20cương%20chi%20tiết%20Đồ%20án%20Phân%20tích%20dữ%20liệu%20lớn.md) | [Kế hoạch thực hiện Tuần 6.md](./Kế%20hoạch%20thực%20hiện%20Tuần%206.md) | [02_pyspark_gigo/Hướng dẫn tối ưu Spark và lát cắt.md](./02_pyspark_gigo/Hướng%20dẫn%20tối%20ưu%20Spark%20và%20lát%20cắt.md) | [03_benchmarks_similarity/knn_lsh_faiss_prelim_log.md](./03_benchmarks_similarity/knn_lsh_faiss_prelim_log.md)  
> **Trọng tâm Tuần 7:** Hợp nhất dứt điểm PR làm sạch GIGO (`[T4]`, `[T5]`, `[T6]`, `[T7]`) đang mở từ Tuần 5–6; chạy mẻ đo chính thức **Exact KNN vs. Spark LSH vs. FAISS HNSW** ở quy mô triệu vector (`--stride 1`: `6,28M` vector `METR-LA` và `16,92M` vector `PEMS-BAY`); nâng cấp **Web Dashboard (`[D4]`)** bổ sung tab kết quả LSH/ANN và lớp thời tiết `Open-Meteo`; và hoàn thành toàn văn **Chương 3 ($> 13$ trang)** nạp vào file Word chính thức.

---

## I. TÌNH TRẠNG BÀN GIAO TỪ TUẦN 6 & CẬP NHẬT TUẦN 7 (`04/12/2026`)

1. **Những hạng mục đã hoàn thành và hợp nhất vào `main` (`PR #7` – `PR #10`):**
   * **Khang (`[K3]`, `[K4]`, `[K5]`, `[K6]` sơ bộ):** Hoàn thiện vectorizer cửa sổ trượt, script đối chứng `benchmark_knn_lsh_faiss.py`, cấu hình tinh chỉnh `spark_tuning.py` (48 partitions + AQE + Kryo), chuyển `windows_to_numpy()` qua Parquet trung gian (chạy thông `16,92M` vector trên driver `2g`), bản thảo Chương 2 mục Spark/LSH (`draft_c2_spark_lsh_math.md`) và nhật ký sơ bộ `10K → 1,41M` vector (`knn_lsh_faiss_prelim_log.md`).
   * **Duy (`[D4]`, `[D5]`, `[D6]` — hoàn tất `PR #8` & `PR #10` ngày `04/12`):** Hoàn thành phân tích sâu Kịch bản 2 (`05_report_slides/draft_c3_benchmark_analysis.md`) và nâng cấp ứng dụng Streamlit `04_hcm_dashboard/app.py` lên **4 trang hoàn chỉnh** (Tổng quan pipeline, GIS Hàng Xanh & METR-LA kèm tab **Bối cảnh thời tiết Open-Meteo**, Benchmark Explorer 1M–17M dòng, và **LSH/ANN Explorer** sẵn sàng tự nhận kết quả lặp `[K7]`).
   * **Hôn (`[H9]`, `[H11]`):** Chuẩn hóa thống nhất số liệu Hàng Xanh (`20 nút, 37 cạnh`, $\sigma = 626{,}83\text{ m}$), lập báo cáo kiểm chứng thực địa `hang_xanh_field_verification.md`, tổng biên tập toàn văn Chương 2 (`Bản thảo Toàn văn Chương 2.md`), dựng khung mở rộng Chương 3 (`51` trang Word tại `2fcfe0c`), xuất bộ Slide tiến độ Buổi 8 (`7a53296`) và review/fix hợp nhất `PR #10`.
2. **Điểm nghẽn cần giải quyết gấp (`04/12 – 05/12`):**
   * **GitHub Issue `#5` vẫn `OPEN`:** Nhánh code GIGO (`[T4]`, `[T5]`), bản thảo GIGO (`[T6]`) và thiết kế Case Study TP.HCM (`[T7]`) của **Phạm Thành Trung** chưa được nộp PR/merge vào `main` (đến hạn `23:59 04/12/2026`). Mẻ chạy chính thức `[K7]` trên dữ liệu sạch `metr_la_cleaned.parquet/` và phần Kịch bản 1 sau làm sạch trong Chương 3 phụ thuộc trực tiếp vào nút thắt này.

---

## II. SƠ ĐỒ PHỤ THUỘC ĐẦU VIỆC TUẦN 7

```mermaid
flowchart LR
    subgraph SPRINT_UNBLOCK["MICRO-SPRINT 1: CHỐT GIGO & MỞ KHÓA DỮ LIỆU SẠCH (03/12 - 04/12)"]
        T_GIGO["[T4/T5/T6] Trung: Nộp PR gigo_clean_pipeline.py, metr_la_cleaned.parquet & draft_c2_gigo_imputation.md"]
        H_MERGE["[H11a] Hôn: Review, chạy kiểm tra Data Contract & Merge PR GIGO; đóng Issue #5"]
    end

    subgraph SPRINT_EXP["MICRO-SPRINT 2: THỰC NGHIỆM TRIỆU VECTOR & CASE STUDY (04/12 - 06/12)"]
        K7["[K7 / K6 chính thức] Khang: Chạy lặp ≥ 3 lần KNN vs LSH vs HNSW (--stride 1: 6,28M & 16,92M vector) + dữ liệu sạch"]
        T8["[T7 / T8] Trung + Hôn: Chốt Case Study Hàng Xanh + Open-Meteo (khớp kỳ nếu có tốc độ nội địa, hoặc bối cảnh GIS)"]
        D6["[D6] Duy: Nâng cấp Streamlit Dashboard (thêm trang LSH/ANN & lớp thời tiết Open-Meteo) + vẽ biểu đồ Trade-off"]
    end

    subgraph SPRINT_C3["MICRO-SPRINT 3: HOÀN THIỆN CHƯƠNG 3 (> 13 TRANG) & SYNC (06/12 - 08/12)"]
        D_C3["[D5/D7] Duy + Khang + Trung: Viết phân tích KB1, KB2, KB3, KB4 chuẩn học thuật"]
        H11B["[H11b] Hôn: Tổng biên tập toàn văn Chương 3 (> 13 trang) vào file Word, xuất Báo cáo Tuần 7 & chốt Tuần 8"]
    end

    T_GIGO --> H_MERGE
    H_MERGE --> K7
    H_MERGE --> T8
    K7 --> D6
    K7 --> D_C3
    T8 --> D6
    T8 --> D_C3
    D6 --> H11B
    D_C3 --> H11B
```

---

## III. MA TRẬN PHỤ THUỘC GIỮA 4 THÀNH VIÊN TRONG TUẦN 7

| Thành viên | MSSV | Đầu việc làm được NGAY (`03/12 – 04/12`) | Đầu việc PHẢI CHỜ & Phối hợp | Hạn chót PR |
| :--- | :---: | :--- | :--- | :---: |
| **Trần Hoàng Hôn** *(Trưởng nhóm / PM & Đồ thị TP.HCM)* | `26410046` | • Rà soát xong Chương 2 (> 13 trang) trong Word, xuất Báo cáo Tuần 6 & Kế hoạch Tuần 7.<br>• Hoàn thiện khung Chương 3 các phần đã có số liệu (Hạ tầng, Audit thô, Benchmark 1M–17M, GIS Hàng Xanh). | • `[H11a]` Chờ PR GIGO của Trung để merge và đóng Issue `#5`.<br>• `[H11b]` Chờ số liệu `[K7]`, `[T8]`, `[D6]` để khóa 100% Chương 3 cuối tuần. | Liên tục trong tuần (`08/12`) |
| **Phạm Thành Trung** *(Kỹ sư Dữ liệu & GIGO)* | `26410141` | • **Ưu tiên số 1:** Đẩy ngay PR `[T4]/[T5]` (`02_pyspark_gigo/gigo_clean_pipeline.py`, bảng thống kê sau làm sạch) và `[T6]` (`draft_c2_gigo_imputation.md`).<br>• Soạn thiết kế Case Study TP.HCM (`04_hcm_dashboard/case_study_hcm_design.md`). | • Phối hợp với Hôn kiểm tra nguyên tắc ghép OLS (tuyệt đối không ghép chéo Open-Meteo TP.HCM với California). | **Trước `23:59` `04/12/2026`** |
| **Nguyễn Duy Khang** *(Kỹ sư PySpark & Thuật toán LSH/ANN)* | `26410055` | • Chạy trước kiểm tra `smoke_test_lsh_faiss.py` với `build_tuned_spark` mới và chuẩn bị script vẽ đường cong `Recall@10` – `Latency` (`efConstruction ∈ {100, 200}`). | • `[K7]` Chờ PR `[T5]` được merge (hoặc chạy song song với `--keep-zero` khi test trên `metr_la_cleaned.parquet`) để xuất `knn_lsh_faiss_results.csv` bản chính thức lặp $\ge 3$ lần. | **Trước `23:59` `06/12/2026`** |
| **Vũ Văn Duy** *(Kỹ sư Benchmark & Dashboard)* | `26410031` | • **Đã xong (`PR #10`, `04/12`):** `[D5]` phân tích Kịch bản 2 (`draft_c3_benchmark_analysis.md`) & `[D6]` nâng cấp Dashboard Streamlit **4 trang** (thêm trang LSH/ANN Explorer + tab Open-Meteo). | • Sau khi `[K7]` cập nhật `knn_lsh_faiss_results.csv` bản chính thức, kiểm tra hiển thị Dashboard (tự động nhận `run_id` mới, không cần sửa code) và phối hợp hoàn thiện Slide cuối kỳ. | **Đã xong `PR #10` (`04/12`)** |

---

## IV. CHECKLIST NGHIỆM THU TUẦN 7 (`DEFINITION OF DONE`)

- [ ] **Đóng tồn đọng GIGO (`[T4]`, `[T5]`, `[T6]`, `[H11a]`):** Merge PR GIGO vào `main`, xác nhận tỷ lệ `0.0` sau làm sạch giảm từ `8,11%` xuống `0%` mà không gãy lưới thời gian 5 phút; đóng GitHub Issue `#5`.
- [ ] **Mẻ đo chính thức KNN vs. LSH vs. FAISS HNSW (`[K7]`):** Có số liệu lặp $\ge 3$ lần (trung vị) ở quy mô `--stride 1` (`6,28M` vector `METR-LA`, `16,92M` vector `PEMS-BAY` trên VM 16 GB), đối chiếu dữ liệu trước & sau làm sạch GIGO, kèm biểu đồ đường cong `Recall@10` – `Query Latency`.
- [x] **Web Dashboard nâng cấp (`[D6]` — `PR #10`, `04/12/2026`):** Dashboard `04_hcm_dashboard/app.py` đã hiển thị đủ 4 trang (**Tổng quan**, **GIS Hàng Xanh, METR-LA & Bối cảnh thời tiết Open-Meteo**, **Benchmark Pandas vs. Spark**, **LSH/ANN Explorer**) và tự hỗ trợ mẻ lặp `[K7]`. *(Phần tài liệu thiết kế Case Study `[T7]` của Trung vẫn đang chờ cùng Issue `#5`.)*
- [ ] **Toàn văn Chương 3 $> 13$ trang (`[H11b]`, `[D5]`):** Đã xong `[D5]` (`draft_c3_benchmark_analysis.md`, `PR #10`) và nạp khung + hình Chương 3 đạt `51` trang Word; còn chờ ghép nốt kết quả `[T4/T5]` & `[K7]` vào `Khung Báo cáo Đồ án Phân tích dữ liệu lớn.docx`.
- [ ] **Báo cáo Tuần 7 & Đồng bộ Excel:** Họp sync tối Thứ Hai `07/12` (đã cập nhật tiến độ Tuần 7 lên `55%` trong `Kế hoạch thực hiện Đồ án Phân tích dữ liệu lớn.xlsx`), xuất `Báo cáo Tuần 7 Phân tích dữ liệu lớn.docx`.
