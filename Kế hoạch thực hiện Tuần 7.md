# CẬP NHẬT TIẾN ĐỘ ĐỒ ÁN TUẦN 7 (02/12 – 08/12/2026)
## MÔN: PHÂN TÍCH DỮ LIỆU LỚN (`BIG DATA ANALYTICS`) — NHÓM 11

> **Mốc đối chiếu:** `06/12/2026`, nhánh `main` tại commit `a7c094e` (PR #13). Tuần 7 còn đến hết `08/12`; đây là cập nhật giữa tuần, không phải báo cáo nghiệm thu cuối tuần.
> **Giảng viên hướng dẫn:** TS. Hà Minh Tân.
> **Nguyên tắc ghi nhận:** Chỉ xem là hoàn thành khi có bằng chứng trong repository. Các nhiệm vụ Tuần 8 bên dưới là đề xuất để nhóm thống nhất, không xác nhận thành viên đã nhận việc.

---

## I. TIẾN ĐỘ ĐÃ CÓ BẰNG CHỨNG

| Hạng mục | Tình trạng tại `06/12` | Bằng chứng / giới hạn |
| :--- | :--- | :--- |
| **GIGO (`[T4]/[T5]`)** | **Đã merge — PR #12; Issue #5 đã đóng.** Pipeline, hướng dẫn, báo cáo JSON và hai bộ Parquet sạch đã có trên `main`. | METR-LA: `7.094.304` dòng đầu vào, `24.254` điểm nội suy, `551.048` dòng chưa khôi phục bị loại, còn `6.543.256`. PEMS-BAY: `16.937.700` đầu vào, `868` điểm nội suy, `521` dòng bị loại, còn `16.937.179`. Báo cáo ghi không còn speed null/NaN, không dương hoặc trên `80 mph`. Việc loại hàng chưa xác nhận lưới 5 phút vẫn liên tục. |
| **KNN/FAISS quy mô lớn (`[K7]`, dữ liệu thô)** | **Đã có kết quả stride=1 trên `main` — PR #11.** Exact KNN và FAISS HNSW được đo tại các lát cắt đến toàn bộ tập dữ liệu; cấu hình đầy đủ có ba lần chạy để tính trung vị. | METR-LA: `6.275.355` cửa sổ hợp lệ, `6.275.155` vector trong tập chỉ mục. PEMS-BAY: `16.924.298` cửa sổ hợp lệ, `16.924.098` vector trong tập chỉ mục. Tập truy vấn `200`; kết quả và đường cong nằm trong `knn_lsh_faiss_results.csv` và hình Recall@10–độ trễ. Đây là dữ liệu thô; Spark LSH không chạy ở các mốc stride=1 quy mô đầy đủ. |
| **Spark LSH** | Có kết quả ở các mẻ/lát cắt nhỏ hơn; chưa có đối chứng LSH quy mô stride=1 đầy đủ. | PR #11 tập trung Exact KNN và FAISS ở mốc lớn; lý do giới hạn LSH được giải thích trong Chương 3 và nhật ký benchmark. Không diễn giải là LSH đã được benchmark đầy đủ ở 6–17 triệu vector. |
| **Dashboard (`[D6]`)** | **Đã hoàn thành chức năng 4 trang qua PR #10:** Tổng quan, GIS/thời tiết, Benchmark Explorer, LSH/ANN Explorer. | PR #10 và PR #13 đã có trên `main`. Chưa thấy checklist nghiệm thu đối chiếu giao diện với dữ liệu K7 mới nhất, nhất là phân biệt kết quả raw/clean. |
| **Hồ sơ trình bày** | **Đã merge PR #13:** slide và kịch bản báo cáo tiến độ Buổi 8. | Đây là tài liệu báo cáo tiến độ, không phải bộ slide bảo vệ cuối kỳ hay video cuối kỳ. |
| **Chương 3 / báo cáo tuần** | Bản thảo Chương 3 có phần benchmark Pandas/Spark và phân tích K7 dữ liệu thô; phần đối chiếu GIGO raw/clean còn chờ. | Chưa có bằng chứng trong repo cho bản Word/PDF cuối đã khóa hoặc Báo cáo Tuần 7 chính thức. Không dùng số trang của khung báo cáo làm bằng chứng Chương 3 đã hoàn tất. |

### Các mốc GitHub đã hợp nhất

- [PR #11 — benchmark stride=1](https://github.com/mrkiss-it/bigdata-traffic-graph-spark-lsh/pull/11): kết quả Exact KNN/FAISS trên dữ liệu thô và biểu đồ Recall@10–độ trễ.
- [PR #12 — pipeline GIGO](https://github.com/mrkiss-it/bigdata-traffic-graph-spark-lsh/pull/12): pipeline, hướng dẫn, báo cáo và Parquet sạch; [Issue #5](https://github.com/mrkiss-it/bigdata-traffic-graph-spark-lsh/issues/5) đã đóng.
- [PR #13 — tài liệu Buổi 8](https://github.com/mrkiss-it/bigdata-traffic-graph-spark-lsh/pull/13): cập nhật slide và kịch bản.

---

## II. CHECKLIST NGHIỆM THU TUẦN 7

- [x] **Hợp nhất GIGO và đóng Issue #5:** pipeline và dữ liệu sạch đã có trên `main`.
- [ ] **Nghiệm thu GIGO theo lưới thời gian:** kiểm tra khoảng trống theo cảm biến sau khi loại hàng chưa khôi phục; xác định ảnh hưởng đến cửa sổ trượt. Không giả định dữ liệu vẫn đầy đủ chỉ vì Parquet không còn giá trị tốc độ lỗi.
- [x] **K7 dữ liệu thô:** có các mẻ stride=1 Exact KNN/FAISS HNSW, gồm quy mô đầy đủ và lặp lại; số liệu đã có trong CSV và phần phân tích Chương 3.
- [ ] **K7 dữ liệu sạch:** chưa có benchmark raw/clean có thể đối chiếu và tái lập. Cần ghi số vector thực tế sau làm sạch; không dùng lại số cửa sổ của dữ liệu thô.
- [x] **Dashboard 4 trang và slide/kịch bản Buổi 8:** chức năng/tài liệu đã merge.
- [ ] **Kiểm thử Dashboard với dữ liệu hiện tại:** đối chiếu nguồn, `run_id`, cấu hình, đơn vị và bộ lọc; ghi nhận kết quả và lỗi.
- [ ] **Chốt Chương 3 và Báo cáo Tuần 7:** tích hợp các kết quả đã kiểm chứng, nêu giới hạn benchmark và các hạng mục chuyển tiếp; xác nhận tại buổi sync `07/12` trước khi đóng tuần.

---

## III. CÔNG VIỆC CÒN LẠI ĐẾN `08/12`

Các phân công dưới đây là đề xuất để nhóm xác nhận tại buổi sync `07/12`.

| Phụ trách đề xuất | Việc cần làm | Tiêu chí bàn giao |
| :--- | :--- | :--- |
| **Phạm Thành Trung** | Đối chiếu báo cáo GIGO với đầu ra Parquet; thống kê khoảng thiếu theo cảm biến và mốc 5 phút; làm rõ các giới hạn của tập sạch. | Bảng kiểm có số liệu, cách kiểm tra, chênh lệch (nếu có) và kết luận riêng về tính liên tục thời gian. |
| **Nguyễn Duy Khang** | Xác nhận cấu hình, `run_id`, số vector và tính lặp lại của K7 trên raw; chuẩn bị đối chiếu clean cho Tuần 8 sau khi nhận kết quả kiểm tra khoảng thiếu. | CSV/log nguồn và ghi chú chính xác về những phương pháp/quy mô đã chạy, chưa chạy hoặc bị bỏ qua. |
| **Vũ Văn Duy** | Chạy checklist Dashboard với K7 đã merge; không trộn kết quả khác nguồn hoặc cấu hình. | Checklist/ảnh minh chứng; lỗi có bước tái hiện hoặc ghi rõ chưa kiểm thử được. |
| **Trần Hoàng Hôn** | Chủ trì sync `07/12`, tổng hợp quyết định, cập nhật báo cáo tiến độ và chuyển các việc còn thiếu sang kế hoạch Tuần 8. | Phạm vi và người nhận việc được nhóm xác nhận; không đánh dấu hoàn thành khi chưa có minh chứng. |

---

## IV. ĐIỀU KIỆN CHUYỂN SANG TUẦN 8

1. Dùng kết quả K7 trên dữ liệu thô làm baseline đã đo; không thay thế benchmark nhiều quy mô Pandas/Spark bằng phép đo một lần ở 1 triệu dòng trên máy khác.
2. Xem Parquet GIGO là đầu ra đã bàn giao, nhưng tiếp tục xác minh khoảng trống thời gian trước khi tạo vector hoặc đưa kết quả clean vào báo cáo.
3. Chỉ so sánh raw/clean khi cùng quy tắc cửa sổ, cấu hình thuật toán, cách lấy truy vấn và cách tính Recall@10; lưu nguồn dữ liệu, số vector và `run_id`.
4. Chương 3 phải phân biệt kết quả đã đo, giới hạn/không chạy và công việc còn chờ. Không ghép thời tiết Hàng Xanh với tốc độ METR-LA/PEMS-BAY để kết luận hồi quy.

Kế hoạch công việc tiếp nối: [Kế hoạch thực hiện Tuần 8.md](<./Kế hoạch thực hiện Tuần 8.md>).
