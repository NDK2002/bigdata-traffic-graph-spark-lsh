# KẾ HOẠCH THỰC HIỆN ĐỒ ÁN TUẦN 8 (09/12 – 15/12/2026)
## MÔN: PHÂN TÍCH DỮ LIỆU LỚN (`BIG DATA ANALYTICS`) — NHÓM 11

> **Trạng thái:** Kế hoạch đề xuất, cần nhóm thống nhất người phụ trách và mốc thực hiện tại buổi sync đầu tuần.
> **Mốc xuất phát:** tiến độ giữa Tuần 7 tại [Kế hoạch Tuần 7](<./Kế hoạch thực hiện Tuần 7.md>) và bằng chứng đã merge trên `main` đến `06/12/2026`.
> **Hạn cuối đồ án:** `20/12/2026`. Tuần 8 tập trung khóa bằng chứng thực nghiệm và nội dung báo cáo; Tuần 9 dành cho tích hợp, rà soát và nộp sản phẩm cuối.

---

## I. MỤC TIÊU VÀ PHẠM VI

Đến hết `15/12`, nhóm hướng tới:

1. Kiểm tra tác động của GIGO lên **tính liên tục của lưới 5 phút**, theo cảm biến; xác định rõ khoảng nào đã nội suy, bị loại hoặc còn gián đoạn.
2. Tạo đối chứng K7 raw/clean có thể tái lập nếu dữ liệu sạch đáp ứng điều kiện tạo cửa sổ. Nếu bị giới hạn bởi khoảng thiếu hoặc tài nguyên, ghi nhận rõ giới hạn và không trình bày như một kết quả đã hoàn thành.
3. Nghiệm thu Dashboard với đúng dữ liệu và cấu hình benchmark hiện có, phân biệt được raw/clean và tránh trộn các `run_id`.
4. Cập nhật Chương 3 bằng số liệu đã kiểm tra, khóa danh sách kết quả còn thiếu và chốt phạm vi báo cáo, slide, video cho Tuần 9.

**Ngoài phạm vi mặc định của tuần:** chạy lại toàn bộ thí nghiệm Pandas/Spark nhiều quy mô; tuyên bố Spark LSH đã đo ở quy mô stride=1 đầy đủ; hoặc tạo báo cáo/video cuối kỳ mà chưa được nhóm nghiệm thu.

---

## II. KẾ HOẠCH THEO MỐC THỜI GIAN

| Thời gian đề xuất | Công việc | Bàn giao / cổng kiểm tra |
| :--- | :--- | :--- |
| **09/12 (T4)** | Sync khởi động; xác nhận phân công, môi trường chạy, nguồn Parquet/CSV, cấu hình benchmark và nơi lưu kết quả. Rà soát báo cáo GIGO đã merge. | Biên bản quyết định ngắn; mỗi đầu việc có người nhận, đường dẫn đầu ra và điều kiện hoàn thành. |
| **09–10/12** | Audit GIGO theo cảm biến: đối chiếu số hàng đầu vào/đầu ra; thống kê khoảng thời gian thiếu, phân biệt nội suy với hàng bị loại; kiểm tra timestamp liên tiếp trước khi sinh cửa sổ. Rà riêng bước nhảy DST của PEMS-BAY. | Bảng audit có phương pháp, số liệu và kết luận. **Cổng A:** nếu còn khoảng không hợp lệ, phải xác định cách loại cửa sổ/đoạn đó trước benchmark; không tự nối qua gap. |
| **10–12/12** | Chuẩn bị đối chứng K7 trên raw/clean: dùng cùng quy tắc cửa sổ và điều kiện khoảng thời gian; cố định cấu hình, `k`, seed/cách lấy truy vấn và máy chạy. Chạy Exact/FAISS HNSW ở các mốc chung phù hợp tài nguyên, ưu tiên các mốc có thể so sánh; ghi cấu hình thực chạy và trạng thái skipped/failed. | Các dòng kết quả bổ sung vào log/CSV theo schema hiện hành, có `run_id`, nguồn dữ liệu, số vector, số truy vấn, cấu hình và trạng thái. Lưu ý tập dữ liệu raw hiện có K7 stride=1 Exact/FAISS; không dùng mốc LSH đã skip như kết quả. **Cổng B:** chỉ chạy khi audit thời gian và bộ sinh cửa sổ cho kết quả hợp lệ. |
| **12–13/12** | Kiểm thử Dashboard 4 trang với các kết quả đã merge và, nếu có, kết quả clean mới. Kiểm tra bộ lọc, nhãn nguồn dữ liệu, đơn vị, cấu hình và nhất quán giữa bảng/biểu đồ với CSV. | Checklist test và ảnh minh chứng; ghi issue có bước tái hiện. Nếu không có dữ liệu clean hợp lệ, xác nhận Dashboard vẫn trình bày rõ raw và trạng thái clean chưa có. |
| **14/12 (T2)** | Tích hợp Chương 3: kết quả GIGO, giới hạn grid-gap, kết quả raw/clean (nếu đạt cổng B), phương pháp và giới hạn LSH. Đối chiếu từng số liệu trong văn bản với CSV/report nguồn. | Bản Chương 3 cập nhật, không còn trạng thái chờ PR GIGO; mọi kết quả chưa chạy được gắn nhãn pending/limitation thay vì suy diễn. |
| **15/12 (T3)** | Review chéo cả nhóm; thống nhất thông điệp kết luận, phạm vi còn lại, người dựng bản Word/PDF, slide và video trong Tuần 9. | Danh sách lỗi/việc cuối có người nhận và hạn; quyết định nội dung được nhóm xác nhận. |

---

## III. PHÂN CÔNG ĐỀ XUẤT — CHỜ NHÓM XÁC NHẬN

| Thành viên | Vai trò đề xuất trong Tuần 8 | Kết quả chịu trách nhiệm |
| :--- | :--- | :--- |
| **Phạm Thành Trung** | Audit GIGO và lưới timestamp; giải thích nội suy/loại hàng; bàn giao tập dữ liệu và hướng dẫn tái lập. | Báo cáo kiểm tra khoảng thiếu theo cảm biến, số liệu đối chiếu, kết luận giới hạn và điều kiện tạo cửa sổ. |
| **Nguyễn Duy Khang** | Benchmark K7 raw/clean sau khi qua Cổng A; quản lý cấu hình và log. | CSV/log có `run_id`, số vector thực tế, truy vấn, cấu hình và trạng thái; biểu đồ chỉ từ các hàng đã xác nhận. |
| **Vũ Văn Duy** | Kiểm thử Dashboard 4 trang; xác nhận cách hiển thị và bộ lọc cho dữ liệu benchmark. | Checklist, ảnh minh chứng và danh sách lỗi; không gộp raw/clean hoặc các cấu hình khác nhau. |
| **Trần Hoàng Hôn** | Điều phối mốc, tích hợp Chương 3/báo cáo; chủ trì review chéo và kế hoạch nộp Tuần 9. | Bản thảo cập nhật có nguồn số liệu, biên bản quyết định phạm vi và danh sách đầu việc cuối. |
| **Cả nhóm** | Sync đầu tuần, review ngày `15/12`, thống nhất kết luận, slide/video và kiểm tra rubric. | Xác nhận nội dung cuối và người phụ trách từng sản phẩm; các đề xuất ở bảng này chỉ thành phân công chính thức sau khi được nhóm đồng ý. |

---

## IV. PHỤ THUỘC VÀ QUY TẮC THỰC NGHIỆM

```text
Audit khoảng thiếu / lưới thời gian (Trung)
                  │
                  └──> Xác nhận cửa sổ hợp lệ
                               │
                               └──> Benchmark raw/clean và log (Khang)
                                               │
                                               ├──> Kiểm thử Dashboard (Duy)
                                               └──> Cập nhật Chương 3 (Hôn)
                                                               │
                                                               └──> Review chéo, khóa phạm vi Tuần 9
```

- Không tạo cửa sổ bắc qua khoảng thiếu hoặc bước nhảy thời gian không được phép; nêu rõ chính sách xử lý trong log.
- Đối chứng phải cố định cấu hình thuật toán, cách lấy truy vấn và điều kiện phần cứng; ghi số lượng mẫu thực tế. Nếu không giữ được cùng tập truy vấn giữa raw và clean, phải nêu cách chọn và giới hạn so sánh.
- Tách biệt dữ liệu sạch đã xử lý với bằng chứng rằng dữ liệu vẫn đầy đủ theo thời gian. Việc Parquet không còn speed null/NaN/out-of-range không chứng minh mọi timestamp đều liên tục.
- Chỉ dùng kết quả benchmark thành công trong biểu đồ/báo cáo; các hàng `skipped`, lỗi hoặc chạy không đủ cấu hình phải được ghi nhận nhưng không diễn giải như số đo hoàn chỉnh.
- Không dùng các phép đo đơn lẻ trên máy Windows ở quy mô 1 triệu dòng để thay cho đường cong benchmark nhiều quy mô Pandas/Spark đã có.

---

## V. DEFINITION OF DONE — TUẦN 8

- [ ] Audit GIGO có số liệu theo cảm biến và kiểm tra được khoảng thời gian; kết luận rõ lưới dữ liệu nào liên tục/không liên tục.
- [ ] Bộ sinh cửa sổ áp dụng điều kiện thời gian đã thống nhất; số cửa sổ raw/clean được tính từ dữ liệu thực tế, không ước lượng.
- [ ] Có kết quả đối chứng raw/clean hợp lệ **hoặc** có ghi nhận cụ thể lý do chưa thể chạy, giới hạn và việc cần quyết định tiếp; không để trạng thái mơ hồ.
- [ ] Dashboard được kiểm thử trên đúng dữ liệu hiện có, có checklist và lỗi được ghi nhận; mọi nhãn/đơn vị/nguồn hiển thị nhất quán.
- [ ] Chương 3 phản ánh trạng thái đã merge và kết quả kiểm chứng; mọi số liệu truy ngược được tới CSV, JSON hoặc log nguồn.
- [ ] Nhóm review và thống nhất phạm vi nộp Tuần 9 trước khi khóa tuần.

### Sản phẩm cuối kỳ chuyển tiếp sang Tuần 9

- Báo cáo Word và PDF đồng nhất, đạt yêu cầu trên 40 trang; slide theo ngưỡng 25–30 trang; video demo 10–15 phút; video thuyết trình đủ 4 thành viên, 20–30 phút.
- Rà soát checklist/rubric, đường dẫn dữ liệu, hình, bảng, trích dẫn và khả năng tái lập; nộp trước `20/12/2026`.

**Không tự đánh dấu hoàn thành các sản phẩm Tuần 9 trong kế hoạch này.** Kế hoạch và phân công chỉ là đề xuất cho đến khi nhóm xác nhận.
