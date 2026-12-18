# Báo cáo kiểm tra trích dẫn tài liệu tham khảo - Đồ án Nhóm 11

> **Phạm vi kiểm tra:** 15 file PDF trong `Đồ án/Tham khảo/` được đối chiếu với:
> - `Nộp đồ án cuối kỳ - Nhóm 11/01 Quyển/Báo cáo Đồ án - Nhóm 11.docx` (+ `.pdf`, 58 trang)
> - `Nộp đồ án cuối kỳ - Nhóm 11/02 Trình bày/Slide Báo cáo Đồ án - Nhóm 11.pptx` (15 slide)
> - `05_report_slides/Slide_Nhom_11_26_trang_ban_review.pptx` (26 slide)
> - Script sinh báo cáo `populate_report_docx.py`, `update_final_slides.py`
> - Bản thảo trong `05_report_slides/` (`literature_survey_notes.md`, `Bản thảo Mở đầu và Chương 1.md`, `Bản thảo Toàn văn Chương 2.md`, `draft_c2_spark_lsh_math.md`, `Bản thảo Chương 2 Đồ thị G V E W.md`)
>
> Siêu dữ liệu xuất bản (tập, số, trang, DOI) của [4], [7], [9], [10], [14], [15] đã được đối chiếu thêm với nguồn chính thức trên web.

## Tóm tắt

| Nhóm | Phạm vi | Số vấn đề | Mức độ |
|---|---|---|---|
| A | Quyển báo cáo (DOCX/PDF + `populate_report_docx.py`) | 6 | Cao: sai nội dung quy cho tài liệu |
| B | Slide trình bày (PPTX) | 1 | Trung bình: lệch số thứ tự [3]/[4] so với báo cáo |
| C | Bản thảo Markdown | 8 | Thấp - Trung bình: bản thảo nội bộ, nhưng lỗi có thể bị chép sang báo cáo |

Danh mục tham khảo [1]-[15] trong báo cáo **ghi đúng thông tin xuất bản** (tác giả, năm, tạp chí/hội nghị, DOI). Các lỗi chủ yếu nằm ở **phần nội dung được gán cho tài liệu** trong thân bài.

---

## Nhóm A - Quyển báo cáo

### A1. [4] Johnson, Douze & Jégou bị gán nhầm HNSW và SIMD/AVX2 (nhầm với [14])

- **Vị trí:** Mục 1.3 (đoạn khảo sát FAISS) và **Bảng 1.3**, cột `Johnson et al. (2021) [4]`, dòng *Lưu trữ* = `IVF-PQ / HNSW`, dòng *Tìm kiếm* = `IVF-PQ, HNSW`.
- **Nguồn gốc (`1702.08734v1.pdf`):** Bài báo chỉ trình bày k-selection trên GPU (`WarpSelect`), tìm kiếm chính xác bằng GEMM trên GPU và `IVFADC`/`IVF-PQ` trên GPU. **Không có** từ "HNSW" hay "AVX2" trong bài.
- **Thực tế:** HNSW là đóng góp của Malkov & Yashunin [14] (`1603.09320v4.pdf`), về sau mới được tích hợp vào thư viện FAISS (bản CPU).
- **Đề xuất sửa:** Ghi rõ [4] đề xuất `WarpSelect` và `IVF-PQ` trên GPU trong FAISS; HNSW trích từ [14]. Trong Bảng 1.3, đổi `IVF-PQ / HNSW` thành `IVF-PQ (GPU)` hoặc ghi `IVF-PQ [4]; HNSW [14]`.

### A2. [15] Aumüller et al. - công thức ngưỡng `Recall@k`

- **Vị trí:** Mục 2.4.3, công thức được trích dẫn ANN-Benchmarks [15]: `||x − q|| ≤ d*_k(q) + ε`, với `ε = 10⁻³` (dạng **cộng**).
- **Nguồn gốc (`1807.05614v2.pdf`, mục 2.1, tr. 4):** Recall theo khoảng cách (xử lý trường hợp hoà) dùng `dist(p, q) ≤ dist(p*_k, q)`; biến thể `recall_ε` dùng dạng **nhân** `(1 + ε) · dist(p*_k, q)`.
- **Ghi chú:** Mã nguồn Python của repo `ann-benchmarks` có dùng sai số cộng `1e-3` trong `knn_threshold` để chống lỗi dấu phẩy động, nhưng đó là chi tiết cài đặt, không phải công thức trong bài báo.
- **Đề xuất sửa:** Viết rằng ngưỡng hoà theo khoảng cách lấy từ [15] (`dist(x, q) ≤ d*_k(q)`), còn `ε = 10⁻³` dạng cộng là dung sai dấu phẩy động, giống cài đặt của `ann-benchmarks`. Số liệu benchmark và code **không cần đổi**.

### A3. [6] Dean & Ghemawat - kiểu hàm `reduce` và GFS/HDFS

- **Vị trí:** Mục 2.1.1: `reduce: (k₂, list(v₂)) → list(v₃)` ngay sau trích dẫn [6], tiếp theo là phần nói về block HDFS 128 MB.
- **Nguồn gốc (`1327452.1327492.pdf`, mục 2.2, tr. 108):** `reduce: (k₂, list(v₂)) → list(v₂)` (cùng miền giá trị). Kiểu `list(v₃)` là dạng tổng quát của Apache Hadoop. Bài báo dùng **GFS với block 64 MB** (mục 3.4, tr. 110), không phải HDFS.
- **Đề xuất sửa:** Ghi đúng `list(v₂)` theo [6], thêm chú thích rằng Hadoop tổng quát hoá thành `list(v₃)`. Nói rõ GFS (64 MB) là của Google trong [6], còn HDFS (mặc định 128 MB, NameNode/DataNode) thuộc hệ sinh thái Hadoop mã nguồn mở.

### A4. [2] Zaharia et al. bị gán Catalyst và Parquet (thuộc [8])

- **Vị trí:** Mục 1.3 và Bảng 1.3 (dòng Spark).
- **Nguồn gốc (`2934664.pdf`):** Không có từ "Catalyst" hay "Parquet". Hai khái niệm này đến từ bài Spark SQL của Armbrust et al. [8] (`2723372.2742797.pdf`).
- **Đề xuất sửa:** Trích `[2], [8]`, hoặc tách rõ: RDD/DAG thuộc [2]; DataFrame, Catalyst và tích hợp Parquet thuộc [8].

### A5. [1] Li et al. (DCRNN) - ngưỡng kernel Gaussian và Laplacian trên đồ thị có hướng

- **Vị trí 1 - Mục 2.3.2 (ma trận trọng số Gaussian):** Báo cáo dùng cặp ngưỡng `(κ, ε)` nhưng ghi như thể cả hai cùng lấy từ [1].
  - **Nguồn gốc (`1707.01926v3.pdf`, tr. 5, 13):** Bài báo chỉ định nghĩa ngưỡng cắt khoảng cách `dist(v_i, v_j) ≤ κ`. Ngưỡng thưa trọng số `ε = 0.1` và vòng tự thân `W_ii = 1` lấy từ repo DCRNN chính thức.
  - **Đề xuất sửa:** Ghi rõ `κ` theo bài báo [1], `ε = 0.1` theo cài đặt chính thức; nhóm kết hợp cả hai.
- **Vị trí 2 - Kết luận / Hướng phát triển:** Báo cáo viết Laplacian chuẩn hoá `L = I_N − D^(−1/2) W D^(−1/2)` làm đầu vào cho DCRNN hoặc Graph WaveNet.
  - **Nguồn gốc (mục 2.2, tr. 2-3; Phụ lục C, tr. 11):** `L` chỉ dùng cho GCN phổ trên đồ thị **vô hướng**. DCRNN trên đồ thị **có hướng** dùng hai ma trận chuyển bước ngẫu nhiên `D_O^(−1) W` và `D_I^(−1) W^T`.
  - **Đề xuất sửa:** Nêu `D_O^(−1) W`, `D_I^(−1) W^T` cho DCRNN/Graph WaveNet (đồ thị có hướng), và `L` cho GCN phổ.

### A6. [9] Neumann - LLVM mã máy và bytecode Java của Spark Tungsten

- **Vị trí:** Mục 2.1.3. Câu văn bị rút gọn khiến người đọc hiểu là Neumann [9] biên dịch thành một vòng lặp bytecode Java qua Whole-Stage Code Generation.
- **Nguồn gốc (`p539-neumann.pdf`):** Mô hình biên dịch hướng dữ liệu `produce/consume` của Neumann sinh **mã máy qua LLVM** trong HyPer, không phải bytecode Java.
- **Đề xuất sửa:** Viết giống `Bản thảo Toàn văn Chương 2.md` (dòng 71): Whole-Stage Code Generation của Spark Tungsten **kế thừa** mô hình `produce/consume` của [9] (vốn sinh mã máy qua LLVM trong HyPer) để sinh ra một vòng lặp bytecode Java hợp nhất.

---

## Nhóm B - Slide trình bày

### B1. Slide tài liệu tham khảo bị đảo [3] và [4] so với báo cáo

- **Vị trí:**
  - Slide 14 của bộ 15 slide: `Khung Slide Báo cáo Phân tích dữ liệu lớn.pptx` và `Nộp đồ án cuối kỳ - Nhóm 11/02 Trình bày/Slide Báo cáo Đồ án - Nhóm 11.pptx`.
  - Slide 25 của bộ 26 slide: `05_report_slides/source/Khung Slide Báo cáo Phân tích dữ liệu lớn 26 slide.pptx` và `05_report_slides/Slide_Nhom_11_26_trang_ban_review.pptx`.
- **Vấn đề:** Slide ghi `[3]` = Johnson et al. (2021), còn `[4]` gộp Indyk & Motwani (1998) với Malkov & Yashunin (2020). Trong báo cáo, `[3]` = Indyk & Motwani, `[4]` = Johnson et al., `[14]` = Malkov & Yashunin.
- **Đề xuất sửa:** Dùng đúng số thứ tự như báo cáo:
  - [1] Li et al. (2018)
  - [2] Zaharia et al. (2016); [8] Armbrust et al. (2015)
  - [3] Indyk & Motwani (1998)
  - [4] Johnson, Douze & Jégou (2021)
  - [5] Boeing (2017)
  - [14] Malkov & Yashunin (2020)

---

## Nhóm C - Bản thảo Markdown (`05_report_slides/`)

### C1. `literature_survey_notes.md` - [2] Zaharia et al.
- Sửa `Oct. 2016` thành **`Nov. 2016`** (Communications of the ACM, tập 59, số 11).
- Bỏ Catalyst/Parquet khỏi phần đóng góp của [2] (thuộc [8]).

### C2. `literature_survey_notes.md` - [1] Li et al.
- Kiểm tra lại ghi chú số trang `pp. 1–16` (bài ICLR không có số trang chính thức).
- Ghi rõ ngưỡng cắt Gaussian là `κ` (theo bài báo); `ε = 0.1` lấy từ repo.

### C3. `literature_survey_notes.md` - [3] Indyk & Motwani
- Sửa độ phức tạp `O(d · N^{1/(1+ε)})` thành **`Õ(d · N^{1/ε})` với `ε > 1`** theo bài gốc 1998. Dạng `O(d · N^{1/(1+ε)})` với `ε > 0` là của Gionis et al. 1999 [11].
- Bảng II: sửa "tiệm cận hằng số" thành **"dưới tuyến tính (sublinear)"**.

### C4. `literature_survey_notes.md` - [4] Johnson et al.
- Bỏ HNSW, `IndexHNSWFlat` và CPU AVX2 khỏi phần đóng góp của bài báo [4]. Tách riêng: bài báo [4], thư viện FAISS (phát triển về sau), và HNSW [14].

### C5. `literature_survey_notes.md` - [5] Boeing (2017)
- Bỏ câu nói "vận tốc thiết kế, số làn xe" là thuộc tính mặc định đã chuẩn hoá trong OSMnx theo [5]. Bài báo không khẳng định như vậy; đây là tag OSM có thể thiếu.

### C6. `Bản thảo Mở đầu và Chương 1.md`
- Mục 1.2 và Bảng 1.1 lặp lại các lỗi C3 (độ phức tạp [3]), A1 (HNSW/AVX2 gán cho [4]) và A4 (Catalyst/Parquet gán cho [2]). Sửa giống như trên.

### C7. `Bản thảo Toàn văn Chương 2.md` và `draft_c2_spark_lsh_math.md`
- Sửa kiểu hàm `reduce` của [6] (xem A3).
- Sửa phần diễn giải công thức `Recall@k` theo [15] (xem A2).

### C8. `Bản thảo Chương 2 Đồ thị G V E W.md`
- Thêm ghi chú về nguồn của `(κ, ε)` trong kernel Gaussian [1] (xem A5).

---

## Lưu ý khi chỉnh sửa

> [!IMPORTANT]
> - Có **hai phiên bản DOCX**. `populate_report_docx.py` sinh ra `Khung Báo cáo Đồ án Phân tích dữ liệu lớn.docx` (còn tag nội bộ như `[K1]`, `[T3]`, `PR #12`). Bản nộp `Nộp đồ án cuối kỳ - Nhóm 11/01 Quyển/Báo cáo Đồ án - Nhóm 11.docx` đã được làm sạch. **Không chép đè** bản Khung lên bản nộp; phải sửa trực tiếp từng đoạn/ô bảng trong bản nộp, rồi cập nhật mục lục và xuất lại PDF bằng Word.
> - Bản slide nộp `Slide Báo cáo Đồ án - Nhóm 11.pptx` đã được chỉnh tay. **Không sinh lại** bằng `update_final_slides.py`; chỉ sửa khung chữ của Slide 14.
> - `06_phan_cong_thanh_vien/verify_trung_week9.py` kiểm tra 4 đoạn GIGO và các Slide 5, 6, 7, 10. Các chỉnh sửa trên không đụng tới những phần đó, nhưng cần chạy lại để cập nhật mã băm SHA-256.
> - Không cần thay 15 file PDF trong `Tham khảo/`: danh mục tham khảo đã trích dẫn đúng bản xuất bản chính thức.
