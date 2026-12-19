# CHECKLIST KIỂM TRA ĐỒ ÁN CUỐI KỲ — PHÂN TÍCH DỮ LIỆU LỚN

> **Giảng viên:** Thầy Hà Minh Tân  
> **Nguồn tổng hợp:** Ảnh bảng yêu cầu nộp đồ án cuối kỳ và 9 tài liệu buổi học từ Tuần 1 đến Tuần 9 ([Tuần 1](Week%201/Tong_Hop_Tuan_1_Phan_Tich_Du_Lieu_Lon.md), [Buổi 2](Week%202/Buoi%202_%20Khai%20pha%20va%20xu%20ly%20du%20lieu%2026-10-2026.vtt), [Buổi 3](Week%203/Buoi%203_%20Phan%20Tich%20du%20lieu%20va%20cac%20phuong%20phap%20hoc%20co%20giam%20sat.vtt), [Buổi 4](Week%204/Buoi%204_%20Hadoop,%20Spark%20co%20so%20h%E1%BA%A1%20tang%20Bigdata.vtt), [Buổi 5](Week%205/Buoi%205_%20Hadoop,%20Spark%20co%20so%20h%E1%BA%A1%20tang%20Bigdata%20(tt).vtt), [Buổi 6](Week%206/buoi%206%20phan%20tich%20du%20lieu%20hoc%20may.vtt), [Buổi 7](Week%207/Buoi%207%20Cac%20thu%20vien%20hoc%20may%20cho%20du%20lieu.vtt), [Buổi 8](Week%208/Buoi%208_%20Bao%20cao%20tien%20do%20de%20tai%20cuoi%20ky.vtt), [Buổi 9](Week%209/Buoi%209_%20Bao%20cao%20tien%20do,%20cac%20thu%20vien%20hoc%20may,%20hoc%20sau.vtt)).

> **CẢNH BÁO — Cơ chế chấm bài đặc biệt (Buổi 8 `[02:11:36]`–`[02:12:46]`):**  
> Giảng viên thông báo sẽ dùng **4–5 AI Agent chấm chéo cùng giảng viên** trên toàn bộ gói bài nộp (quyển báo cáo, slide, sản phẩm và **video trình bày**). Nếu phát hiện sai lệch, mâu thuẫn hoặc phần làm sơ sài, giảng viên sẽ gọi **vấn đáp riêng từng nhóm**. Do đó, mọi số liệu, phương pháp và kết quả phải **đồng nhất 100%** giữa Word, PDF, Slide, Video và Source Code.

---

## I. TỔNG QUAN GÓI NỘP BÀI & TIÊU CHÍ CỐT LÕI

| Hạng mục | Thành phần bắt buộc | Yêu cầu định lượng / Quy cách | Nguồn dẫn chứng |
| :--- | :--- | :--- | :--- |
| **01 Quyển** | File Word (`.docx`) + File PDF (`.pdf`) | 2 file **giống hệt nhau**, độ dài **trên 40 trang/quyển** (Chương 2 > 13 trang, Chương 3 > 13 trang, Kết luận 2–3 trang) | Ảnh yêu cầu, Tuần 1 |
| **02 Trình bày** | Slide (`.ppt`/`.pptx`) + Video trình bày đồ án | **25 – 30 slide**; **100% thành viên bắt buộc phải trình bày** (vắng/không nói bị trừ điểm trực tiếp) | Ảnh yêu cầu, Tuần 1 |
| **03 Sản phẩm** | 1. Bộ Data + Source Code phân tích<br>2. Video demo sản phẩm | Video demo **10 – 15 phút** (demo chạy code phân tích dữ liệu + trình bày giải thích demo); gói Data + Code chạy kiểm chứng được ngay | Ảnh yêu cầu, Tuần 1, Buổi 2 `[02:01:49]`–`[02:02:31]` |
| **Hạn & Quy tắc nộp** | Nộp trọn gói vào **Tuần 10** lên link Drive của thầy | Link khóa **sau 2 tuần kể từ khi môn học kết thúc**; khi cập nhật **chỉ giữ DUY NHẤT 1 phiên bản cuối cùng**; đặt tên thư mục có đúng **STT nhóm** | Tuần 1, Buổi 8 `[02:11:16]`, `[02:13:46]`–`[02:14:22]`, Buổi 9 `[01:09:16]` |

**4 trụ cột chấm điểm chuyên môn được giảng viên nhấn mạnh xuyên suốt:**
1. **Tính triển khai thực tế & độ khó kỹ thuật:** Chạy thực tế được trên phần cứng sẵn có và có hàm lượng kỹ thuật / độ khó thuật toán cao (Buổi 7 `[01:49:32]`–`[01:49:52]`).
2. **Phân tích kỹ dữ liệu:** Quy trình thu thập, làm sạch, kiểm định chất lượng và khám phá đặc trưng bài bản (Buổi 2 `[00:22:19]`, Buổi 6 `[00:46:52]`, Buổi 9 `[00:32:00]`).
3. **Phân tích kỹ thuật toán & tìm ra điểm hay/sáng tạo (insight):** Hiểu sâu bản chất, không chỉ chạy khảo sát bề mặt (survey/observation) (Buổi 8 `[00:06:34]`, `[00:09:12]`, Buổi 9 `[00:32:00]`).
4. **Hệ thống hoàn chỉnh & đo hiệu năng thực thi:** Có sơ đồ kiến trúc rõ ràng, so sánh đa phương pháp/mô hình, đo thời gian chạy và đánh giá định lượng đáng tin cậy (Buổi 8 `[00:07:12]`, Buổi 9 `[00:32:00]`–`[00:32:16]`).

---

## II. CHECKLIST CHI TIẾT KIỂM TRA ĐỒ ÁN

### 1. Kiểm tra Hành chính, Đóng gói & Nộp bài (Cổng kiểm soát bắt buộc)
- [ ] **Đủ 3 thư mục/hạng mục theo cấu trúc chuẩn:** `01 Quyển`, `02 Trình bày`, `03 Sản phẩm` (Ảnh yêu cầu).
- [ ] **Đặt tên thư mục/file rõ ràng, đúng STT nhóm** (tránh nhầm thứ tự nhóm như lỗi bị nhắc tại Tuần 1 và Buổi 9 `[01:09:16]`).
- [ ] **01 Quyển — Đồng nhất Word & PDF:** Xuất PDF trực tiếp từ bản Word cuối cùng; rà soát không bị vỡ bố cục, lệch trang, mất công thức hoặc mất hình ảnh giữa 2 file (Ảnh yêu cầu, Tuần 1).
- [ ] **01 Quyển — Đạt ngưỡng số trang:** Tổng độ dài **> 40 trang**, trong đó **Chương 2 > 13 trang** và **Chương 3 > 13 trang** (Ảnh yêu cầu, Tuần 1).
- [ ] **Chỉ giữ DUY NHẤT 1 phiên bản cuối cùng** trên link Google Drive khi cập nhật; xóa sạch các bản nháp cũ để tránh giảng viên/AI Agent chấm nhầm bản (Buổi 8 `[02:14:19]`–`[02:14:22]`).
- [ ] **Hoàn tất trước mốc khóa link:** Nộp gói đầu tiên vào Tuần 10 và chốt bản cuối cùng trước khi khóa link (2 tuần sau khi kết thúc môn học) (Buổi 8 `[02:11:16]`, `[02:14:09]`).

---

### 2. Kiểm tra Cấu trúc & Nội dung Quyển báo cáo (`01 Quyển`)

#### A. Tên đề tài & Phần Mở đầu
- [ ] **Tên đề tài khớp (`map`) 100% với nội dung & dữ liệu thực tế:** Không đặt tên sai thuật ngữ (ví dụ nhầm "thông báo" thay vì "dự báo/dự đoán") hoặc đặt tên rộng hơn phạm vi thực làm (Tuần 1, Buổi 9 `[00:27:29]`, `[00:39:07]`–`[00:39:50]`).
- [ ] **Giá trị thực tiễn & Động lực:** Làm rõ bài toán mang lại giá trị gì, tiềm năng áp dụng thực tế ra sao, động lực lựa chọn đề tài (Ảnh yêu cầu, Tuần 1).
- [ ] **Phạm vi thực hiện:** Xác định rõ ranh giới bài toán, phạm vi dữ liệu và những gì nằm trong/ngoài đồ án (Ảnh yêu cầu, Tuần 1).

#### B. Chương 1 — Tổng quan
- [ ] **Đặt bài toán phân tích dữ liệu rõ ràng:** Xác định rõ dữ liệu đầu vào, mục tiêu phân tích và đầu ra kỳ vọng (Ảnh yêu cầu, Buổi 8 `[00:06:18]`).
- [ ] **Tổng quan công trình & công nghệ liên quan (Literature Review):** Có trích dẫn khoa học chuẩn và liên kết đến các bài báo/nghiên cứu nền tảng (Ảnh yêu cầu, Tuần 1, Buổi 7 `[01:17:09]`, `[01:46:07]`).
- [ ] **Chỉ rõ Khoảng trống nghiên cứu (Research Gap):** Trình bày tường minh các phương pháp hiện có đã giải quyết được gì và khoảng trống/chức năng nào nhóm tập trung giải quyết (Ảnh yêu cầu, Tuần 1).
- [ ] **Có Sơ đồ cấu trúc / kiến trúc tổng thể hệ thống:** Trực quan hóa luồng end-to-end (`Dữ liệu đầu vào -> Hạ tầng lưu trữ/xử lý Big Data -> Thuật toán/Mô hình phân tích -> Đầu ra & Đánh giá`) thay vì chỉ mô tả bằng chữ (Buổi 8 `[00:07:12]`, Buổi 9 `[00:05:05]`–`[00:05:19]`).

#### C. Chương 2 — Phương pháp áp dụng (Trọng tâm lý thuyết, > 13 trang)
- [ ] **Độ sâu kỹ thuật & độ dài > 13 trang:** Trình bày bài bản bản chất lý thuyết, công thức toán học, kiến trúc kỹ thuật và cơ chế hoạt động của từng phương pháp; không viết chung chung hay lan man thiếu trọng tâm (Ảnh yêu cầu, Tuần 1, Buổi 8 `[00:06:34]`).
- [ ] **Tách bạch hạ tầng Big Data và tầng Thuật toán/Mô hình:** Phân định rõ công cụ lưu trữ/xử lý phân tán (như Apache Spark, PySpark, Parquet) với phương pháp/mô hình phân tích dữ liệu (Buổi 9 `[00:04:10]`–`[00:04:24]`).
- [ ] **Lý giải khoa học cho mọi lựa chọn phương pháp:** Trả lời rõ *"Tại sao chọn phương pháp/mô hình này dựa trên đặc trưng dữ liệu?"* kèm trích dẫn nền tảng — tuyệt đối không chọn theo cảm tính hay nói *"AI gợi ý"* (Buổi 6 `[00:46:52]`, Buổi 7 `[01:16:03]`, Buổi 8 `[00:07:58]`, Buổi 9 `[00:30:34]`, `[00:51:05]`).
- [ ] **Minh bạch Đầu vào – Đầu ra & Kiến trúc chi tiết từng thành phần:** Ghi rõ định dạng đầu vào, cấu trúc nội tại (số lớp, siêu tham số, cấu trúc chỉ mục/đồ thị), đầu ra trung gian (nhãn, xác suất, vector, khoảng cách...) và cách nối ghép (nối tiếp hay song song, cơ chế fusion nếu là mô hình lai) (Buổi 7 `[01:28:37]`, `[01:41:25]`, Buổi 8 `[00:04:45]`–`[00:06:11]`, `[01:22:20]`).
- [ ] **Làm nổi bật điểm mới / độ khó kỹ thuật:** Chỉ rõ giá trị cốt lõi hoặc cơ chế tối ưu tạo nên sự khác biệt so với việc chạy mặc định một mô hình đơn lẻ (Buổi 7 `[01:49:32]`, Buổi 8 `[00:09:12]`, Buổi 9 `[00:21:37]`).

#### D. Chương 3 — Thực hiện / Thực nghiệm & Đánh giá (Trọng tâm thực thi, > 13 trang)

**1. Mô tả dữ liệu & Tiền xử lý (EDA & Cleaning)**
- [ ] **Minh bạch nguồn & quy mô dữ liệu:** Ghi rõ nguồn thu thập công khai có thể kiểm chứng, số lượng mẫu (rows/vectors), số đặc trưng (`attributes`), định dạng lưu trữ (CSV, Parquet...), số lớp đầu ra (đếm đủ cả lớp bình thường/âm tính nếu là phân loại) (Ảnh yêu cầu, Tuần 1, Buổi 2 `[00:33:31]`, Buổi 8 `[00:01:49]`, `[01:37:17]`).
- [ ] **Đối chiếu với bộ dữ liệu chuẩn/tương đương:** Chứng minh tính phù hợp và độ tin cậy của bộ dữ liệu đang dùng (Buổi 9 `[00:05:28]`–`[00:05:47]`).
- [ ] **Kiểm định 4 chiều chất lượng dữ liệu:** Đánh giá đầy đủ (1) Cấu trúc, (2) Tính đầy đủ (tỷ lệ missing theo dòng & cột), (3) Tính đồng nhất (đơn vị đo, định dạng), (4) Tính toàn vẹn/xác thực (giá trị phi thực tế, mâu thuẫn logic) (Buổi 2 `[01:09:32]`–`[01:14:24]`, Buổi 8 `[01:59:25]`–`[01:59:48]`).
- [ ] **Quy trình làm sạch 5 bước & chống rò rỉ dữ liệu:**
  - Xử lý dòng lỗi/rỗng, trùng lặp (duplicate), giá trị thiếu (ghi rõ điều kiện xóa/nội suy và kiểm định lại phân bố sau xử lý) (Buổi 2 `[01:15:57]`–`[01:29:06]`).
  - Phân biệt rõ **Noise (nhiễu)** và **Outlier (ngoại lai)** trước khi quyết định lọc hay giữ lại (Buổi 2 `[01:23:03]`–`[01:26:51]`).
  - Nếu chuẩn hóa (Normalization/Standardization) hoặc điền thiếu cho bài toán học máy: **xác định tham số trên tập train** rồi áp dụng nhất quán cho val/test để tránh data leakage (Buổi 2 `[01:22:06]`, `[01:33:12]`).
- [ ] **Phân tích khám phá (EDA) trực quan:** Có thống kê mô tả (min, max, mean, std, phân phối), trực quan hóa dữ liệu trước khi chạy mô hình, ma trận tương quan (nếu phù hợp), phân tích xu hướng/mùa vụ (nếu là chuỗi thời gian) (Buổi 3 `[01:22:24]`, Buổi 7 `[00:36:17]`, Buổi 8 `[01:59:52]`–`[02:00:04]`).

**2. Thiết kế Kịch bản Thực nghiệm & So sánh**
- [ ] **Kịch bản thực nghiệm cụ thể (Use cases / Test cases):** Mô tả rõ cấu hình phần cứng/môi trường chạy, bộ tham số và kịch bản kiểm thử (Ảnh yêu cầu, Tuần 1, Buổi 8 `[00:56:55]`).
- [ ] **Chia tập dữ liệu hợp lý (nếu có huấn luyện mô hình):**
  - Với dữ liệu **chuỗi thời gian (Time Series)**: KHÔNG xáo trộn ngẫu nhiên (vì vi phạm giả định i.i.d.), bắt buộc chia theo trình tự thời gian (ví dụ walk-forward), nêu rõ cửa sổ quá khứ (lookback) và tầm dự báo (horizon: `t+1`, `t+k`...) (Buổi 3 `[00:10:07]`, Buổi 8 `[01:11:04]`, `[02:00:23]`, Buổi 9 `[00:17:58]`).
  - Đánh giá qua **nhiều mốc/nhiều lần lặp rồi lấy trung bình** để tránh kết luận phiến diện theo 1 tập test đơn lẻ (Buổi 6 `[00:52:32]`, Buổi 8 `[00:11:30]`–`[00:12:24]`).
- [ ] **So sánh đa phương pháp/mô hình (có Baseline):** Huấn luyện/thực nghiệm và so sánh từ **2–3 phương pháp trở lên**; không chỉ dùng 1 mô hình duy nhất hoặc chỉ dùng mô hình quá đơn giản (như Linear/Logistic Regression) làm mô hình chính (Buổi 3 `[00:31:10]`, Buổi 7 `[01:17:27]`, Buổi 8 `[01:58:56]`, Buổi 9 `[00:04:42]`, `[00:21:22]`).
- [ ] **Chiều sâu huấn luyện / tối ưu hóa:** Nếu dùng mô hình ML/DL, phải thực sự huấn luyện/tinh chỉnh (không chỉ chạy pretrained mặc định), có chiến lược tối ưu siêu tham số và chứng minh độ hội tụ (learning curve, số epoch hợp lý, phát hiện overfitting/underfitting) (Buổi 3 `[01:12:19]`, Buổi 6 `[00:52:32]`, Buổi 8 `[00:40:17]`, `[01:10:55]`, Buổi 9 `[01:37:09]`).
- [ ] **Có Ablation Study / Khảo sát độ nhạy tham số & Đo hiệu năng thực thi:** Thử nghiệm tác động của từng thành phần/tham số và đo thời gian thực thi (latency/runtime), bộ nhớ hoặc thông lượng xử lý (Buổi 8 `[02:00:59]`, Buổi 9 `[00:32:00]`–`[00:32:16]`).
- [ ] **Độ đo đánh giá (Metrics) đầy đủ & đúng loại bài toán:**
  - *Hồi quy / Dự báo:* MAE, MSE, RMSE, MAPE, $R^2$ / Adjusted $R^2$ (Buổi 6 `[00:49:23]`–`[00:52:05]`, Buổi 9 `[00:29:53]`).
  - *Phân loại:* Confusion Matrix, Accuracy, Precision, Recall, Specificity, F1 (Micro/Macro nếu đa lớp) — lưu ý không chỉ dựa vào Accuracy khi dữ liệu mất cân bằng (Buổi 6 `[00:36:10]`–`[00:45:41]`, Buổi 7 `[01:25:53]`).
  - *Big Data / Tìm kiếm tương tự:* Thời gian xử lý theo quy mô dữ liệu, bộ nhớ, độ chính xác truy hồi (Recall@K), độ trễ (latency) (Buổi 8 `[01:02:10]`–`[01:03:18]`, Buổi 9 `[00:32:10]`).
- [ ] **Phân tích nguyên nhân & đối chiếu bên ngoài:** Diễn giải sâu *tại sao* phương pháp A hơn/kém B trên từng kịch bản, trình bày biểu đồ trực quan, và đối chiếu kết quả với các nghiên cứu/benchmark liên quan nếu có dữ liệu chung (Buổi 8 `[00:09:12]`, `[00:56:29]`, Buổi 9 `[00:41:11]`–`[00:41:48]`).
- [ ] **Giải thích đúng bản chất Big Data (nếu so sánh Spark vs. Pandas trên máy đơn):** Làm rõ giới hạn RAM máy đơn vs. chi phí phân tán/overhead của Spark ở quy mô nhỏ, tránh kết luận cảm tính một chiều (Buổi 4 `[00:29:07]`, Buổi 5 `[01:55:27]`, Buổi 8 `[00:12:27]`–`[00:15:26]`).

#### E. Phần Kết luận & Tài liệu tham khảo
- [ ] **Kết luận (2 – 3 trang):** Tóm tắt kết quả và đóng góp chính; chỉ rõ **hạn chế thực tế** (dữ liệu offline vs. real-time, giới hạn phần cứng, khả năng tổng quát hóa) và **hướng phát triển tiếp theo** (Ảnh yêu cầu, Tuần 1, Buổi 8 `[00:10:44]`, `[02:01:53]`, Buổi 9 `[01:39:43]`).
- [ ] **Tài liệu tham khảo chuẩn học thuật (IEEE/ACM):** Đầy đủ mọi công trình, bài báo, thư viện và nguồn dữ liệu đã trích dẫn trong báo cáo; không trích dẫn ảo hoặc thiếu nguồn (Ảnh yêu cầu, Tuần 1, Buổi 7 `[01:17:09]`).

---

### 3. Kiểm tra Slide & Video Trình bày (`02 Trình bày`)
- [ ] **Độ dài Slide đúng quy định:** **25 – 30 slide** (`.ppt` hoặc `.pptx`) (Ảnh yêu cầu).
- [ ] **Nội dung Slide cô đọng, trực quan:** Có đủ tên đề tài chính xác, bài toán, sơ đồ kiến trúc hệ thống, mô tả bộ dữ liệu, phương pháp, chỉ số đánh giá (metrics), bảng/biểu đồ so sánh và kết luận (Buổi 8 `[00:07:12]`, Buổi 9 `[00:05:05]`, `[00:29:53]`).
- [ ] **Mọi ký hiệu trên sơ đồ/slide đều rõ ràng và giải thích được:** Không để ký hiệu thừa, tên mục khó hiểu hoặc thông số chưa kiểm chứng (Buổi 8 `[01:10:19]`–`[01:10:46]`).
- [ ] **100% thành viên tham gia trình bày trong video:** Phân chia rõ phần trình bày cho từng thành viên; đảm bảo mọi thành viên đều hiểu rõ kiến trúc, đầu vào/đầu ra và số liệu mình nói (không để lộ cảm giác đọc slide do AI soạn mà không hiểu bản chất) (Ảnh yêu cầu, Tuần 1, Buổi 8 `[00:04:36]`–`[00:06:11]`).
- [ ] **Chất lượng Video trình bày:** Âm thanh rõ, hình ảnh slide sắc nét, trình bày mạch lạc, số liệu đọc trong video khớp 100% với Slide và Quyển báo cáo (đáp ứng chấm chéo AI Agent + Giảng viên tại Buổi 8 `[02:11:36]`–`[02:12:19]`).

---

### 4. Kiểm tra Source Code, Dataset & Video Demo (`03 Sản phẩm`)
- [ ] **Gói Data + Code đầy đủ, có tính tái lập:** Đóng gói đầy đủ dữ liệu (hoặc mẫu/liên kết tải rõ ràng nếu dung lượng quá lớn) cùng toàn bộ notebook/script phân tích sao cho giảng viên mở lên chạy kiểm chứng được (Ảnh yêu cầu, Buổi 2 `[02:01:49]`–`[02:02:31]`).
- [ ] **Môi trường chạy sạch & có hướng dẫn:** Có file liệt kê thư viện/phiên bản (`requirements.txt` hoặc hướng dẫn cài đặt trên virtual environment / Google Colab) để tránh xung đột thư viện (Buổi 2 `[00:41:36]`, Buổi 8 `[00:16:10]`–`[00:16:54]`).
- [ ] **Notebook/Code rõ ràng, có diễn giải:** Các bước theo đúng pipeline chuẩn (load data -> EDA/visualize -> tiền xử lý -> thực thi phương pháp/so sánh -> đánh giá), có ghi chú giải thích kết quả ngay trong text cell (Buổi 3 `[01:22:24]`, Buổi 7 `[00:39:06]`, Buổi 9 `[01:46:26]`).
- [ ] **Video Demo đúng thời lượng (10 – 15 phút):** Quay trực tiếp màn hình chạy demo code phân tích dữ liệu (và dashboard nếu có), vừa chạy vừa giải thích luồng xử lý, dữ liệu đầu vào, tham số và kết quả đầu ra (Ảnh yêu cầu, Buổi 7 `[01:16:50]`, `[01:49:32]`).

---

## III. BẢNG CÁC LỖI PHỔ BIẾN BỊ GIẢNG VIÊN PHÊ BÌNH (CẦN RÀ SOÁT TRƯỚC KHI NỘP)

| STT | Lỗi bị giảng viên phê bình trong Buổi 7–9 | Nguồn tham chiếu | Hạng mục cần kiểm tra lại |
| :---: | :--- | :--- | :--- |
| 1 | Nhờ AI soạn slide/báo cáo nhưng không hiểu bản chất đầu vào – đầu ra từng mô hình | Buổi 8 `[00:04:36]`–`[00:06:11]` | Toàn bộ thành viên đọc kỹ và tự giải thích được sơ đồ kiến trúc |
| 2 | Trả lời *"AI gợi ý thuật toán"* hoặc không gọi tên/không biết số lớp kiến trúc mình chạy | Buổi 8 `[01:22:20]`, Buổi 9 `[00:51:05]`, `[01:01:17]` | Bổ sung cơ sở lý thuyết, trích dẫn và cấu trúc chi tiết mọi thành phần |
| 3 | Chỉ chạy khảo sát bề mặt vài mô hình có sẵn, không train/tối ưu và không có điểm sáng tạo | Buổi 8 `[00:09:12]`, `[00:40:17]`, `[01:10:55]` | Bổ sung tối ưu tham số, Ablation Study và phân tích nguyên nhân sâu |
| 4 | Nhầm công cụ xử lý Big Data (PySpark) với mô hình phân tích dữ liệu | Buổi 9 `[00:04:10]`–`[00:04:24]` | Tách rõ 2 tầng trong Chương 2, Chương 3 và Slide |
| 5 | Thiếu sơ đồ kiến trúc hệ thống hoặc vẽ sơ đồ có ký hiệu không giải thích được | Buổi 8 `[01:10:19]`, Buổi 9 `[00:05:05]` | Kiểm tra mọi khối, mũi tên và ký hiệu trên sơ đồ |
| 6 | Chỉ dùng 1 mô hình đơn lẻ hoặc mô hình quá đơn giản (Linear/Logistic Regression) | Buổi 8 `[01:58:56]`, Buổi 9 `[00:04:42]`, `[00:21:22]` | Đảm bảo so sánh đa phương pháp (có baseline + phương pháp mạnh) |
| 7 | Thiếu chỉ số đánh giá định lượng (metrics) hoặc không đối chiếu nghiên cứu bên ngoài | Buổi 9 `[00:29:53]`, `[00:41:11]` | Đưa đủ bảng metrics rõ ràng + mục đối chiếu tài liệu liên quan |
| 8 | Đếm sai số lớp đầu ra hoặc kết luận quá đà trên duy nhất 1 bộ test | Buổi 8 `[00:56:55]`, `[01:37:17]` | Kiểm tra kỹ định nghĩa nhãn/đầu ra và phạm vi kết luận thực nghiệm |
| 9 | Nộp chồng 2–3 phiên bản lên Drive hoặc sai STT nhóm | Buổi 8 `[02:14:19]`, Buổi 9 `[01:09:16]` | Chỉ giữ duy nhất 1 bản cuối cùng, kiểm tra đúng STT nhóm |
| 10 | Số liệu mâu thuẫn giữa Quyển Word, PDF, Slide, Video và Code | Buổi 8 `[02:11:36]`–`[02:12:19]` | Đối chiếu chéo toàn bộ bảng số liệu và biểu đồ trước khi xuất bản |

---

## IV. LƯU Ý KIỂM TRA ĐẶC THÙ DÀNH RIÊNG CHO NHÓM 11

> **Phân biệt đề tài thực tế của Nhóm 11 với đề tài ví dụ trong ảnh yêu cầu:**  
> - Dòng bôi vàng trong ảnh (`- Xây Dựng Mô Hình Lai Liên Kết Cho Dự Đoán Giá Cổ Phiếu Của Vietnam Index`) là **tên đề tài ví dụ** trong bảng yêu cầu mẫu của giảng viên.  
> - Theo [Tuần 1](Week%201/Tong_Hop_Tuan_1_Phan_Tich_Du_Lieu_Lon.md) (nhóm hiện tại gồm 4 thành viên: Trần Hoàng Hôn, Nguyễn Duy Khang, Phạm Thành Trung, Vũ Văn Duy), [Buổi 7](Week%207/Buoi%207%20Cac%20thu%20vien%20hoc%20may%20cho%20du%20lieu.vtt) (`[01:33:35]`–`[01:34:43]`) và phần trình bày + duyệt đề tài trực tiếp tại [Buổi 8](Week%208/Buoi%208_%20Bao%20cao%20tien%20do%20de%20tai%20cuoi%20ky.vtt) (`[00:59:35]`–`[01:06:29]`), đề tài thực tế của **Nhóm 11** là **"Xử lý dữ liệu giao thông bằng Apache Spark và thử nghiệm tìm kiếm dữ liệu tương tự"** (sử dụng METR-LA, PEMS-BAY; so sánh Pandas vs. PySpark; so sánh Exact kNN, FAISS IVF, HNSW; và minh họa độc lập đồ thị Hàng Xanh từ OpenStreetMap + thời tiết TP.HCM từ Open-Meteo).

Dựa trên phần hỏi đáp trực tiếp của Thầy Tân với Nhóm 11 tại Buổi 8 (`[01:04:03]`–`[01:06:29]`) kết hợp với cơ chế chấm chéo AI Agent, Nhóm 11 cần rà soát kỹ thêm 5 điểm sau:

- [ ] **1. Làm rõ phạm vi "Xử lý Big Data + Tìm kiếm tương tự" (không huấn luyện mô hình dự báo sâu):** Ghi rõ ngay từ Phần Mở đầu & Chương 1 giống như đã báo cáo và được thầy đồng ý (`[01:05:05]`–`[01:06:23]` Buổi 8) để AI Agent chấm bài không hiểu nhầm là "thiếu bước huấn luyện mô hình dự báo".
- [ ] **2. Bảo đảm chiều sâu kỹ thuật cho Chương 2 (>13 trang) & Chương 3 (>13 trang):** Phân tích sâu kiến trúc PySpark/Parquet (partitioning, cơ chế tính toán phân tán, quản lý bộ nhớ khi xuất vector) và cấu trúc toán học/thuật toán của **Exact kNN**, **IVF**, **HNSW**; kèm kịch bản khảo sát siêu tham số (Ablation Study) đánh đổi giữa **Recall@K**, **độ trễ truy vấn (latency)** và **bộ nhớ**.
- [ ] **3. Minh bạch tuyệt đối ranh giới dữ liệu Mỹ (METR-LA, PEMS-BAY) vs. TP.HCM (Hàng Xanh OSM, thời tiết Open-Meteo):** Nêu rõ ở mọi nơi (Quyển, Slide, Video, Dashboard) rằng hai nhóm dữ liệu này được dùng **tách biệt độc lập** cho mục đích minh họa bối cảnh trực quan, **không ghép nối để suy diễn tác động của thời tiết TP.HCM lên ùn tắc giao thông Mỹ** (khớp cam kết của nhóm ở Buổi 8 `[01:00:36]`–`[01:00:46]` và `[01:04:41]`–`[01:04:52]`).
- [ ] **4. Giải thích tường minh quy trình làm sạch 8,11% giá trị 0 / mất tín hiệu & tạo vector 1 giờ:** Trình bày rõ ngưỡng điều kiện nội suy các đoạn thiếu ngắn, tiêu chí loại bỏ các đoạn không khôi phục được khỏi tập sạch, tác động lên phân bố dữ liệu và quy trình gom 12 bước (khung 5 phút) của từng cảm biến thành vector 1 giờ (Buổi 8 `[01:01:07]`–`[01:01:54]`).
- [ ] **5. Diễn giải khách quan kết quả benchmark Pandas vs. PySpark:** Khẳng định kết quả phụ thuộc vào quy mô dữ liệu và cấu hình phần cứng (mốc nhỏ Pandas nhanh hơn trên 1 máy đơn do in-memory; PySpark phát huy lợi thế ở tác vụ/quy mô dữ liệu lớn và kiến trúc phân tán), khớp hoàn toàn với phân tích của Thầy Tân tại Buổi 8 (`[00:12:27]`–`[00:15:26]`) và phần trình bày của nhóm (`[01:02:10]`–`[01:02:33]`).
