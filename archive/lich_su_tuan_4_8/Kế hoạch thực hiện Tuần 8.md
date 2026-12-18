# KẾ HOẠCH THỰC HIỆN ĐỒ ÁN TUẦN 8 (09/12 – 15/12/2026)
## MÔN: PHÂN TÍCH DỮ LIỆU LỚN (`BIG DATA ANALYTICS`) — NHÓM 11

> **Bàn giao của Trung — 11/12/2026:** Đã kiểm chứng Cổng A trên toàn bộ Parquet nguồn/sạch; số hàng, nội suy, gap/DST và số cửa sổ khớp tuyệt đối. [Báo cáo và bằng chứng](02_pyspark_gigo/Xac_nhan_Cong_A_2026-12-11.md). Các nhãn chờ Trung bên dưới là trạng thái điều phối trước bàn giao; Hôn nghiệm thu và cập nhật tiến độ tổng thể tại Issue #14. Phép ghép cặp 10K cục bộ ngày 06/12 không thuộc lượt chạy xác nhận này.

> **Trạng thái:** Đang thực hiện Tuần 8 (cập nhật mốc **`13/12/2026`**, đạt **`80%`** kế hoạch tuần; đã mở Issue `#14`, đã hợp nhất **PR #15** hoàn thành **Cổng B**, **PR #16** hoàn thành **Cổng A** và bản rà soát hậu kiểm `fix/post-merge-review-pr15-16`; còn chờ Duy nghiệm thu/chụp ảnh Dashboard `12–13/12`, khóa Chương 3 `14/12` và review chéo cả nhóm `15/12`).
> **Mốc xuất phát:** tiến độ chốt cuối Tuần 7 (`08/12/2026`) tại [Kế hoạch Tuần 7](<./Kế hoạch thực hiện Tuần 7.md>) trên nhánh `main` (đã hợp nhất `fix/post-merge-review-pr10-13`, bộ script audit lưới thời gian & ghép cặp 10K, và đồng bộ Báo cáo Word chính).
> **Tiến độ đã đạt trong `09–13/12/2026`:**
> - **Hardening & Kiểm thử (`10–13/12`):** Commit `48f5357` (URI Parquet Unicode, `gap_origin_audit.py`, gom trung vị `dashboard_data.py`, lọc hình `build_ch3_figures.py`), thêm cờ `--datasets` & bố cục 2×2 có chừa lề cho `plot_recall_latency.py`, vá tương thích Python 3.10+/biên DST/Data Contract 6 cột/non-finite cho `verify_gate_a.py`, lọc expander Dashboard theo dataset đang chọn, sửa phần cứng Slide 16 & thống nhất làm tròn Bảng 3.13. Ngày `13/12` thêm test AppTest đa trang và chạy lại **28/28 unit test PASS**; AppTest đi qua đủ 4 view, không ngoại lệ.
> - **Cổng A — Kiểm chứng độc lập GIGO, lưới 5 phút & cửa sổ K7 (`11/12`, Trung — PR #16 đã merge):** Xác nhận khớp tuyệt đối `100%` trên toàn bộ `24,03M` hàng / `532` cảm biến (`02_pyspark_gigo/verify_gate_a.py`, lưu CSV & SHA-256 tại `02_pyspark_gigo/evidence_gate_a/`): `METR-LA` (`11.016` gap, `+150.886` cửa sổ), `PEMS-BAY` (`393` gap gồm `3.900` DST + `521` `>80 mph`, nội suy `521` zero + `347` `>80 mph`, `+5.006` cửa sổ); xác nhận điều kiện `12` mốc trong `55` phút không nối qua gap/DST.
> - **Cổng B — Đối chứng K7 quy mô lớn trên tập sạch (`10–11/12`, Khang — PR #15 đã merge):** Bổ sung `75` dòng `status=ok` (`6 run_id` ngày `09/12`) vào `knn_lsh_faiss_results.csv` và phân tích Chương 3 §3.4.2(d) (HNSW `efS=64`: `0,998 / 0,213 ms` trên `6,43M` METR-LA sạch; `0,990 / 0,490 ms` trên `16,93M` PEMS-BAY sạch).
> - **Hồ sơ báo cáo & chuẩn bị Tuần 9 (`10–11/12`, Hôn):** Mở Issue `#14`; đồng bộ Cổng A (PR #16) + Cổng B (PR #15, Bảng 3.13) vào Quyển Báo cáo Word (`populate_report_docx.py`) + TOC; đồng bộ `18/26` slide cuối kỳ + 5 hình (`update_final_slides.py`); soạn sẵn [Kich_Ban_2_Video_Tuan_9.md](05_report_slides/Kich_Ban_2_Video_Tuan_9.md), bản nháp Báo cáo Tuần 8 (`build_week_8_report.py`) và cập nhật Excel kế hoạch (`70%`).
> **Hạn cuối đồ án:** `20/12/2026`. Tuần 9 dành cho xuất Word/PDF đồng nhất, quay 2 video, rà soát rubric và nộp sản phẩm cuối.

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

## III. ĐẦU VIỆC CHI TIẾT THEO THÀNH VIÊN — ĐỀ XUẤT CHỜ XÁC NHẬN

Các đầu việc dưới đây chia theo vai trò chuyên trách đã ghi trong README và các phần còn thiếu tại mốc đầu tuần. Đây **chưa phải xác nhận đã nhận việc**; nhóm cần thống nhất người phụ trách, thời lượng và ưu tiên tại sync `09/12`. Nếu một cổng kiểm tra không đạt, người phụ trách báo trạng thái và bằng chứng thay vì chạy tiếp trên dữ liệu không hợp lệ.

### 1. Phạm Thành Trung — dữ liệu và GIGO

| Thời điểm | Việc cần thực hiện | Bàn giao / tiêu chí hoàn thành |
| :--- | :--- | :--- |
| **09/12** | Xác nhận nguồn Parquet đầu vào và Parquet sạch, phiên bản script/cấu hình đã dùng, schema, tổng số hàng và các báo cáo JSON tương ứng. Chạy lại chỉ khi dữ liệu hoặc môi trường hiện có không khớp báo cáo đã merge. | Bảng đối chiếu `input_rows`, `imputed_count`, `unresolved_count`, `output_rows`, số cảm biến và nguồn tệp; chênh lệch phải được giải thích, không ghi đè báo cáo nguồn một cách im lặng. |
| **09–10/12** | Kiểm tra từng cảm biến trên lưới 5 phút: đếm timestamp trùng/thiếu, phân loại đoạn liên tục và gap sau khi loại điểm chưa khôi phục; rà riêng khoảng DST của PEMS-BAY. Phân biệt rõ nội suy các giá trị tại timestamp tồn tại với việc mất cả hàng/timestamp. | Báo cáo/bảng audit có cách tính, số liệu theo tập và theo cảm biến, một số kiểm tra đối chiếu; kết luận được gap nào ngăn cửa sổ hợp lệ. Không khẳng định dữ liệu liên tục chỉ dựa trên số hàng hoặc kiểm tra null. |
| **10–11/12** | Phối hợp Khang chốt quy tắc cửa sổ hợp lệ trên dữ liệu sạch; xác nhận không tạo cửa sổ đi qua gap/DST không hợp lệ. Chuẩn bị hướng dẫn tái lập đường dẫn và lệnh chạy trên máy benchmark. | Cung cấp đầu vào, schema và quy tắc cửa sổ đã xác nhận cho Khang; bàn giao đúng trước khi bắt đầu benchmark. |
| **12–15/12** | Trả lời câu hỏi kỹ thuật về phương pháp GIGO, giới hạn nội suy và dữ liệu bị loại; rà phần mô tả GIGO trong Chương 3 và các con số trong báo cáo tuần. | Nội dung phương pháp khớp code/JSON; mọi giới hạn và quyết định xử lý gap được ghi lại để trích dẫn trong báo cáo. |

### 2. Nguyễn Duy Khang — benchmark K7 và tính tái lập

| Thời điểm | Việc cần thực hiện | Bàn giao / tiêu chí hoàn thành |
| :--- | :--- | :--- |
| **09/12** | Rà CSV/log K7 raw đã merge: `run_id`, dataset, stride, số cửa sổ, số vector chỉ mục, số truy vấn, seed, thuật toán, tham số, trạng thái và môi trường. Xác nhận baseline Chương 3 khớp CSV; không đổi kết quả raw cũ. | Danh sách kiểm tra các mốc kết quả dùng trong báo cáo và ghi nhận các cấu hình bị bỏ qua. Nêu rõ LSH stride=1 quy mô đầy đủ không được chạy. |
| **09–10/12** | Phối hợp Trung chốt điều kiện timestamp/cửa sổ cho raw và clean. Chọn các mốc chung khả thi, tập truy vấn có thể so sánh, `k=10`, seed, cấu hình HNSW và chính sách đo thời gian/bộ nhớ trước khi chạy. | Cấu hình thử nghiệm được ghi trong log trước khi đo; chỉ bắt đầu sau khi Trung bàn giao điều kiện dữ liệu đạt Cổng A. Nếu không có điểm so sánh tương đương, báo lý do và đề xuất thu hẹp phạm vi, không tự trình bày thành đối chứng. |
| **10–12/12** | Chạy Exact KNN/FAISS HNSW trên raw/clean tại các mốc chung đã chọn, trong giới hạn máy; lặp đủ theo thiết kế đã thống nhất hoặc ghi rõ số lần chạy thực tế. Không chạy lại Spark LSH quy mô đầy đủ mặc định nếu chưa có quyết định tài nguyên/phạm vi của nhóm. | CSV/log có `run_id` duy nhất, nguồn dữ liệu, `n_windows`, `n_base`, `n_queries`, tham số, recall, latency, build/index memory, nền tảng và status; failed/skipped được giữ nhãn rõ. Không tổng hợp median khi số lần lặp không đáp ứng điều kiện đã chốt. |
| **12–13/12** | Cập nhật hoặc sinh lại biểu đồ chỉ từ các dòng benchmark hợp lệ; rà nhãn dataset, số vector, đơn vị và chú thích cấu hình. | Biểu đồ có liên kết tới CSV đầu vào; không gộp raw/clean hoặc khác cấu hình thành một đường cong thiếu chú thích. |
| **14/12** | Bàn giao bảng số liệu và giải thích thiết kế thí nghiệm/giới hạn thuật toán cho Hôn cập nhật Chương 3. | Các con số trong bản thảo truy ngược được tới dòng CSV/log và không mâu thuẫn với kết quả PR #11. |

### 3. Vũ Văn Duy — Dashboard, biểu đồ và trình bày

| Thời điểm | Việc cần thực hiện | Bàn giao / tiêu chí hoàn thành |
| :--- | :--- | :--- |
| **09/12** | Xác định các tệp dữ liệu Dashboard đang đọc, schema CSV và trạng thái cache; xác nhận luồng 4 trang sau PR #10/PR #13. | Ghi đường dẫn nguồn, lệnh chạy và môi trường kiểm thử; lỗi khởi động hoặc thiếu dữ liệu phải được ghi lại, không thay bằng dữ liệu giả. |
| **12–13/12** | Kiểm thử lần lượt Tổng quan, GIS/thời tiết, Benchmark Explorer và LSH/ANN Explorer. Đối chiếu bộ lọc, tiêu đề, đơn vị, nguồn dữ liệu, `run_id`, số vector, Recall@10 và latency với tệp nguồn. Kiểm tra hiển thị khi chưa có benchmark clean và khi có trạng thái `skipped`. | Checklist theo trang với PASS/FAIL, bước tái hiện lỗi và ảnh minh chứng. Raw và clean phải phân biệt rõ; trạng thái thiếu kết quả không được hiển thị như số 0 hoặc thành công giả. |
| **13–14/12** | Sửa lỗi hiển thị có thể khắc phục trong phạm vi tuần; kiểm tra lại sau sửa. Chuẩn bị hình/ảnh Dashboard phù hợp cho báo cáo hoặc slide, nếu nhóm thống nhất sử dụng. | Diff nhỏ có kiểm tra lại; ảnh được chụp từ phiên bản và dữ liệu được ghi nguồn, không làm thay đổi số liệu benchmark. |
| **15/12** | Tham gia review chéo phần trực quan, xác nhận sản phẩm Dashboard cần hoàn thiện trong Tuần 9 và các phụ thuộc dữ liệu. | Danh sách tồn đọng giao diện có mức ưu tiên, chủ sở hữu và hạn dự kiến. |

### 4. Trần Hoàng Hôn — điều phối, tích hợp báo cáo và kiểm soát nộp bài

| Thời điểm | Việc cần thực hiện | Bàn giao / tiêu chí hoàn thành |
| :--- | :--- | :--- |
| **09/12** | Chủ trì sync đầu tuần; chốt phân công thực tế, người dự phòng, thời lượng/môi trường, nơi lưu bằng chứng và cổng dừng khi audit chưa đạt. Xác nhận các đầu việc tuần có thể hoàn thành trước hạn cuối `20/12`. | Biên bản ngắn ghi quyết định, người nhận, hạn, phụ thuộc; cập nhật trạng thái kế hoạch từ “đề xuất” chỉ sau khi cả nhóm xác nhận. |
| **08–09/12** | Rà nguồn Chương 3 hiện có; lập danh sách tuyên bố/số liệu cần đối chiếu với CSV, JSON, Dashboard và kết quả đã merge. Giữ ranh giới giữa đã đo, đã merge nhưng chưa nghiệm thu, và còn chờ. | Checklist số liệu có nguồn (đã lập bản đầu ngày `08/12` tại [Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md](05_report_slides/Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md), đang tiếp tục cập nhật khi có Cổng A/B); không ghi bản thảo là Word/PDF cuối nếu chưa tích hợp và nghiệm thu. |
| **12–14/12** | Tích hợp kết quả GIGO từ Trung và benchmark từ Khang vào Chương 3; cập nhật giới hạn Spark LSH, kiểm tra lưới thời gian và điều kiện so sánh raw/clean. Rà sự thống nhất giữa văn bản, bảng, hình và đơn vị. | Bản Chương 3 có truy vết nguồn cho từng số liệu và mô tả phương pháp khớp với log; mục chưa chạy được gắn rõ pending/limitation. |
| **14–15/12** | Chủ trì review chéo; lập danh sách sửa và chốt phạm vi Tuần 9: báo cáo Word/PDF, slide, video demo/thuyết trình, phân công người chịu trách nhiệm và lịch review. | Biên bản chốt nội dung, checklist nghiệm thu, chủ sở hữu và hạn từng sản phẩm; chưa đánh dấu sản phẩm cuối hoàn tất nếu chưa có file và review. |

### 5. Cả nhóm — đồng bộ và nghiệm thu

- **09/12:** xác nhận phân công ở trên hoặc điều chỉnh theo thống nhất nhóm; thống nhất quy tắc gap/window, tập truy vấn benchmark và nơi lưu log.
- **10/12:** cổng kiểm tra A — xem xét kết quả audit. Nếu quy tắc cửa sổ chưa an toàn hoặc đầu vào chưa tái lập được thì tạm dừng benchmark clean, thống nhất xử lý trước.
- **12/12:** cổng kiểm tra B — xem số liệu benchmark, số lần lặp và trạng thái từng cấu hình; quyết định nội dung nào đủ điều kiện đưa vào biểu đồ/báo cáo.
- **15/12:** review chéo kết quả, Chương 3, Dashboard và kế hoạch nộp. Mỗi thành viên xác nhận phần mình đã kiểm tra và các việc còn tồn.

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

## V. DEFINITION OF DONE — TUẦN 8 (Cập nhật `11/12/2026`)

- [x] Audit GIGO có số liệu theo cảm biến và kiểm tra được khoảng thời gian; kết luận rõ lưới dữ liệu nào liên tục/không liên tục *(**PR #16**, `11/12`: Trung xác nhận độc lập trên `532` cảm biến bằng `verify_gate_a.py`, lưu CSV & SHA-256 tại `02_pyspark_gigo/evidence_gate_a/`, khớp 100% `gap_origin_audit.py` và kiểm toán phục hồi cửa sổ `+150.886`/`+5.006`)*.
- [x] Bộ sinh cửa sổ áp dụng điều kiện thời gian đã thống nhất (`end_ts − start_ts == 55 phút`); số cửa sổ raw/clean được tính từ dữ liệu thực tế (`6.275.355 → 6.426.241` METR-LA và `16.924.298 → 16.929.304` PEMS-BAY), đã xác nhận không nối qua gap/DST tại Cổng A (PR #16).
- [x] Có kết quả đối chứng raw/clean hợp lệ (**PR #15**, `+75` dòng `status=ok`, `6 run_id` ngày `09/12`, lặp 3 lần trên cùng VM) kèm ghi rõ giới hạn khoa học (mẫu truy vấn bốc riêng, cách nhau 6 ngày; phép ghép cặp 10K giữ nguồn cục bộ `06/12`).
- [ ] Dashboard được kiểm thử trên đúng dữ liệu hiện có, có checklist và lỗi được ghi nhận; mọi nhãn/đơn vị/nguồn hiển thị nhất quán *(đã PASS tự động `Streamlit AppTest` 4/4 trang cả raw & sạch ngày `11/12`; **đang chờ Duy hoàn tất checklist giao diện + ảnh chụp màn hình** `12–13/12`)*.
- [ ] Chương 3 phản ánh trạng thái đã merge và kết quả kiểm chứng; mọi số liệu truy ngược được tới CSV, JSON hoặc log nguồn *(đã tích hợp PR #15 Cổng B & PR #16 Cổng A vào bản thảo Chương 3, Quyển Word, deck nguồn 26 slide và `Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md`; chờ chốt cuối sau khi chèn ảnh Dashboard)*.
- [ ] Nhóm review và thống nhất phạm vi nộp Tuần 9 trước khi khóa tuần *(lịch `15/12`)*.

### Sản phẩm cuối kỳ chuyển tiếp sang Tuần 9

- Báo cáo Word/PDF đạt `50–70 trang`; slide báo cáo `10–15 slide`; video demo theo yêu cầu đã xác nhận; thuyết trình đủ 4 thành viên trong `10 phút` theo [kịch bản thuyết trình](05_report_slides/Kich_Ban_Thuyet_Trinh_10_Phut.md).
- Rà soát checklist/rubric, đường dẫn dữ liệu, hình, bảng, trích dẫn và khả năng tái lập; nộp trước `20/12/2026`.

**Không tự đánh dấu hoàn thành các sản phẩm Tuần 9 trong kế hoạch này.** Kế hoạch và phân công chỉ là đề xuất cho đến khi nhóm xác nhận.
