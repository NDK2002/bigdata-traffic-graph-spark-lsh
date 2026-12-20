# AGENTS.md — Quy tắc dùng chung cho mọi AI (Đồ án Phân tích dữ liệu lớn, Nhóm 11)

> Áp dụng cho mọi công cụ AI (Copilot, Claude, Cursor, ...). `CLAUDE.md` và `.github/copilot-instructions.md` chỉ trỏ về tệp này. Khi quy tắc xung đột với yêu cầu tức thời của người dùng, hỏi lại thay vì tự chọn.

## 1. Bối cảnh

- Môn *Phân tích dữ liệu lớn*, UIT-ĐHQG-HCM, GVHD TS. Hà Minh Tân. Nhóm 11, 4 thành viên. Hạn nộp `20/12/2026`.
- Đề tài: pipeline PySpark/Parquet, làm sạch GIGO, benchmark Pandas vs. PySpark, tìm kiếm tương đồng Exact KNN vs. Spark LSH vs. FAISS trên METR-LA/PEMS-BAY, case study Hàng Xanh (TP.HCM) và Dashboard Streamlit.
- Tổng quan, vai trò, kiến trúc: [README.md](./README.md). Không chép lại số liệu từ README sang nơi khác.

## 2. Nguyên tắc cốt lõi (chống ảo giác và lệch số liệu)

1. **Không bịa.** Không tự đặt số liệu, tham số, tên thư viện, tên tệp, trích dẫn. Thiếu dữ liệu thì dừng và hỏi.
2. **Số liệu chỉ lấy từ nguồn gốc**, theo thứ tự ưu tiên:
   1. Tệp kết quả sinh bởi mã (`*.csv`, `*.json` trong `02_pyspark_gigo/`, `03_benchmarks_similarity/`, `data/interim/*_report.json`, `evidence_gate_a/`);
   2. Mã nguồn/cấu hình (`spark_tuning.py`, `parquet_schema_contract.md`);
   3. [05_report_slides/Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md](./05_report_slides/Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md) (bảng truy vết);
   4. Văn bản (README, báo cáo, slide, kịch bản) chỉ là **bản phái sinh**, không dùng làm nguồn để sửa văn bản khác.
   Khi hai nơi mâu thuẫn, tin mục 1–2 và báo lại chỗ lệch. Không "sửa cho khớp" bằng cách chép số từ bản phái sinh khác.
3. **Không khẳng định "xong/đạt" khi chưa chạy.** Phải chạy lệnh thật và dán kết quả thật (số test, đường dẫn tệp). Không điền "kỳ vọng" thay cho "kết quả".
4. **Gắn nhãn bằng chứng** khi nêu kết quả trong báo cáo/slide: `[OK-MAIN]` (có tệp nguồn trên `main`), `[OK-LOCAL]` (chạy cục bộ, tệp bị `.gitignore`, nêu rõ giới hạn), `[PENDING]` (chưa có bằng chứng, không ghi là hoàn thành).
5. **Giữ phạm vi nhân quả.** Không ghép thời tiết Hàng Xanh (TP.HCM, Open-Meteo) với METR-LA/PEMS-BAY (California) để kết luận ảnh hưởng của mưa. OLS chỉ dùng dữ liệu cùng địa điểm, thời gian, múi giờ, tần suất. Không huấn luyện mô hình dự báo sâu (STGNN/LSTM): ngoài phạm vi đề tài.
6. **Phân biệt kết quả sơ bộ và chính thức** (ví dụ `stride=12` sơ bộ, `stride=1` `[K7]` chính thức; mẫu `10K` cục bộ không khái quát thành benchmark lớn).

## 3. Phân vai và ranh giới chỉnh sửa

| Thành viên | Phụ trách chính (theo [README.md](./README.md)) | Vùng mã/tài liệu chính |
| :-- | :-- | :-- |
| Trần Hoàng Hôn (trưởng nhóm) | Đồ thị `OSMnx`, Mở đầu + Chương 1, biên tập báo cáo | `05_report_slides/` (bản thảo), `01_data_ingestion/` phần đồ thị |
| Nguyễn Duy Khang | PySpark/Parquet, Exact KNN vs. LSH vs. FAISS, Chương 2 | `02_pyspark_gigo/` (Spark/Parquet), `03_benchmarks_similarity/` (tìm kiếm tương đồng) |
| Phạm Thành Trung | Dữ liệu METR-LA/PEMS-BAY/Open-Meteo, GIGO, OLS | `01_data_ingestion/`, `02_pyspark_gigo/` (GIGO) |
| Vũ Văn Duy | Benchmark Pandas vs. PySpark, Dashboard, slide/video | `03_benchmarks_similarity/` (benchmark), `04_hcm_dashboard/`, slide/kịch bản |

Quy tắc:
- Chỉ sửa trong vùng của người đang yêu cầu. Cần sửa vùng của người khác thì **đề xuất** (nêu tệp, lý do, diff dự kiến) rồi chờ xác nhận.
- Phân công theo tuần nằm ở [06_phan_cong_thanh_vien/](./06_phan_cong_thanh_vien/README.md) (`[DONE]`/`[TODO]`/`[BLOCKED]`). Khi làm xong việc, cập nhật đúng mục của mình, không đổi trạng thái việc của người khác.
- Không tự gán việc cho thành viên; không suy luận ai đã làm gì từ commit.

## 4. Tệp sinh tự động: sửa nguồn, không sửa sản phẩm

| Sản phẩm | Sửa ở đâu | Không làm |
| :-- | :-- | :-- |
| Quyển báo cáo `.docx`/`.pdf` | [populate_report_docx.py](./populate_report_docx.py) rồi chạy lại | Sửa tay `.docx` rồi quên script (lần sinh sau sẽ ghi đè) |
| Deck slide `.pptx` | [update_final_slides.py](./update_final_slides.py) và deck nguồn trong `05_report_slides/source/` | Sửa tay `.pptx` đã sinh |
| Hình chương 3 | `05_report_slides/build_ch3_figures.py` | Chép ảnh thủ công |
| `.pdf` cuối | Xuất từ Word sau khi cập nhật field/mục lục | Kết luận số trang khi chưa mở PDF |

Mọi thay đổi số liệu phải đi theo chuỗi: **nguồn → script/báo cáo → slide → kịch bản → README/checklist**, trong cùng một lượt làm việc.

## 5. Quy trình bắt buộc sau mỗi thay đổi

1. Chạy kiểm thử liên quan (mục 7). Ghi số test thật.
2. Nếu chạm số liệu: cập nhật dòng tương ứng trong `Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md` (nguồn, nhãn trạng thái, ngày).
3. Nếu chạm báo cáo/slide: đồng bộ số liệu giữa báo cáo, slide, `Kich_ban_bao_cao_26_slide.md`, `Kich_Ban_2_Video_Tuan_9.md`.
4. Cập nhật `[DONE]/[TODO]/[BLOCKED]` trong `06_phan_cong_thanh_vien/` cho phần việc của mình.
5. Cập nhật `README.md` chỉ khi trạng thái tổng thể đổi; dùng số đã kiểm, ghi ngày.
6. Commit nhỏ, một chủ đề, đúng quy ước mục 8. **Không tự commit/push nếu người dùng chưa yêu cầu.**

## 6. Quy tắc khi AI review

AI review có xu hướng đưa ra lỗi "ảo" (tình huống chưa xảy ra) và càng sửa càng lệch.
- Mỗi phát hiện phải kèm **bằng chứng tái hiện**: tệp, dòng, lệnh, đầu ra thật. Không có bằng chứng thì ghi là "giả thuyết", không sửa.
- Với mỗi lỗi: kiểm tra có thật không, rồi mới sửa; sửa xong chạy lại đúng kiểm thử đã phát hiện lỗi.
- Một lượt review chỉ nêu lỗi mới. Không lặp lại lỗi đã xử lý, không đảo ngược quyết định đã chốt (xem mục 10) khi chưa có người dùng đồng ý.
- Không tái cấu trúc, đổi tên, đổi định dạng hàng loạt dưới danh nghĩa review.

## 7. Môi trường và lệnh kiểm thử

- Python `3.10+` (`requirements.txt`). Chạy từ thư mục gốc `Đồ án/`, bằng `.venv\Scripts\python.exe` (Python hệ thống thiếu PySpark/`faiss-cpu` sẽ làm skip test).
- Không quét thư mục nặng (`data/`, `.venv/`, `archive/`, `Nộp đồ án cuối kỳ - Nhóm 11/`) trừ khi được yêu cầu.

```powershell
$env:PYTHONUTF8 = '1'   # console Windows mặc định gây lỗi mã hóa ở test 03, 05 và verify_submission_package.py
$py = '.\.venv\Scripts\python.exe'
foreach ($d in '01_data_ingestion','02_pyspark_gigo','03_benchmarks_similarity','04_hcm_dashboard','05_report_slides') {
  & $py -B -m unittest discover -s $d -p "test_*.py"
}
& $py -m streamlit run 04_hcm_dashboard/app.py
& $py 05_report_slides/verify_submission_package.py   # trước khi nộp
```

Kết quả kỳ vọng: 10 + 23 + 27 + 9 + 12 = 81 test, 0 skip (xem mục 11).

## 8. Quy ước mã, dữ liệu, Git

- Python: `snake_case` cho tệp/hàm/biến, `PascalCase` cho lớp, `UPPER_SNAKE_CASE` cho hằng.
- Đường dẫn dữ liệu dùng `default_data_dir()`; **không hard-code đường dẫn tuyệt đối**.
- Spark và benchmark phải tái lập: ghi `run_id`, cấu hình, seed (nếu có ngẫu nhiên), môi trường chạy. Không ghi đè kết quả cũ, thêm dòng mới kèm `run_id`.
- Tính khoảng cách/đáp án chuẩn bằng `float64`; không dùng `float32` cho ground truth.
- Parquet theo [Data Contract](./02_pyspark_gigo/parquet_schema_contract.md); không đổi schema/cột nếu chưa cập nhật hợp đồng và test.
- Không commit: `data/raw/*`, `data/interim/*` (trừ hai bộ Parquet sạch và `*_gigo_report.json` đã được `.gitignore` cho phép), `*.parquet`, `*.pkl`, `.env`, `.venv/`, tệp Office tạm `~$*`.
- Tài liệu cá nhân dùng đuôi `.local.md` (đã bị `.gitignore`). Không đưa nội dung nhạy cảm hoặc nhận xét cá nhân vào tệp được commit.
- Commit: `feat|fix|docs|chore(<phạm vi>): <mô tả ngắn>`, một chủ đề mỗi commit. Mỗi người làm trên nhánh riêng và hợp nhất qua PR; không sửa trực tiếp `main`.

## 9. Quy tắc viết báo cáo, slide, kịch bản

- Tiếng Việt học thuật, khách quan, ngắn gọn; giữ thuật ngữ tiếng Anh chuẩn (Parquet, GIGO, recall, wall-clock). Văn phong là của sinh viên bình thường, không phải của AI (chi tiết ở mục 9.1).
- Số thập phân dùng dấu phẩy (`7,11×`), phân tách hàng nghìn bằng dấu chấm (`7.094.304`). Làm tròn nửa lên, thống nhất số chữ số thập phân trong cùng bảng. Ghi đơn vị (`MiB`, `ms`, `mph`).
- Trích dẫn IEEE; chỉ trích công trình có trong `Tham khảo/` hoặc `literature_survey_notes.md`. Kiểm tra bằng [Kiem_tra_trich_dan_tai_lieu_tham_khao.md](./Kiem_tra_trich_dan_tai_lieu_tham_khao.md).
- **Phân biệt ba loại văn bản, không trộn lẫn:**
  - *Kịch bản* = cấu trúc, thứ tự slide/thao tác, mốc thời gian.
  - *Lời thoại* = câu chữ đọc thành tiếng, giọng sinh viên, tự nhiên, đọc được thành tiếng; thuật ngữ khó có phiên âm ở lần đầu (xem quy ước trong `Kich_Ban_2_Video_Tuan_9.md`).
  - *Ghi chú kỹ thuật* = dành cho đồng đội, không đưa vào lời thoại.
- Lời thoại chỉ đọc con số đang hiện trên màn hình/slide; số trong lời thoại phải khớp slide.
- **Thứ tự và số thứ tự slide trong kịch bản phải khớp deck thật.** Khi thêm/bớt/đảo slide, cập nhật kịch bản cùng lượt.
- **Hai video riêng, hai thư mục riêng** theo bố cục của thầy: (1) Video trình bày 4 thành viên (`02 Trình bày/`), (2) Video demo sản phẩm (`03 Sản phẩm/2. Video demo sản phẩm/`). Video trình bày chỉ dẫn qua demo, không nối liền clip demo.
- Kịch bản demo mô tả theo thao tác: mở cây thư mục → thư mục `data` → chạy lệnh → chỉ vào kết quả. Người demo không phải người viết mã, nên không yêu cầu giải thích mã.

### 9.1. Văn phong sinh viên, loại bỏ dấu hiệu AI

Áp dụng cho mọi nội dung AI viết hoặc sửa: báo cáo, slide, speaker notes, lời thoại, README, tin nhắn commit/PR. Mục tiêu: người đọc thấy đây là bài của sinh viên năm cuối viết cẩn thận, không phải văn bản máy sinh.

**Cách viết**
- Viết như sinh viên giải thích cho thầy cô: câu ngắn đến vừa, một ý một câu, nói thẳng việc nhóm đã làm, đo gì, được bao nhiêu. Dùng "nhóm", "chúng em" (lời thoại) hoặc câu bị động vừa phải (báo cáo); không dùng giọng quảng cáo hay giọng giảng giải thuyết phục.
- Câu mở đầu nêu ngay nội dung; không có câu dạo đầu hay câu tổng kết lặp lại điều vừa nói.
- Nêu số cụ thể kèm nguồn thay cho tính từ. Viết "Recall@10 đạt <giá trị lấy từ CSV> trong lượt `<run_id>`" thay vì "đạt hiệu quả vượt trội".
- Nêu hạn chế thẳng, ngắn, không bào chữa. Không khẳng định chắc chắn điều chưa đo.
- Giữ thuật ngữ tiếng Anh khi tiếng Việt không thông dụng; không dịch gượng, không chèn tiếng Anh cho "sang".
- Chấp nhận chỗ chưa trơn tru nhưng đúng. Không chau chuốt tới mức mất giọng của nhóm; không làm văn bản đều đặn một cách máy móc (mọi đoạn cùng độ dài, cùng cấu trúc).

**Dấu hiệu AI phải loại bỏ**
- Từ/cụm khoa trương hoặc sáo rỗng: "vượt trội", "đột phá", "toàn diện", "mạnh mẽ", "tối ưu hóa tối đa", "đóng vai trò then chốt", "không chỉ... mà còn...", "góp phần nâng cao", "mở ra hướng đi mới", "trong bối cảnh... ngày càng...", "Tóm lại," "Nhìn chung," "Có thể thấy rằng".
- Cấu trúc lặp: ba ý song song cho đủ bộ ("nhanh, chính xác và hiệu quả"), mỗi đoạn kết bằng một câu khái quát, câu hỏi tu từ, lời hứa hẹn tương lai không có bằng chứng.
- Định dạng thừa: in đậm rải rác, gạch đầu dòng cho thứ nên viết thành câu, tiêu đề phụ cho đoạn hai ba câu, biểu tượng cảm xúc, dấu gạch ngang dài (—) dùng như dấu ngắt hơi, cặp ngoặc kép nhấn mạnh tùy tiện.
- Slide: không nhồi chữ; mỗi slide một thông điệp, vài ý chính, số liệu và hình đặt đúng chỗ. Không chép nguyên đoạn báo cáo lên slide.
- Lời thoại: không đọc nguyên văn tiêu đề/gạch đầu dòng trên slide; không dùng ngôn ngữ viết (vế phụ lồng nhau, từ Hán Việt nặng) mà người nói không đọc trôi được. Đọc thử thành tiếng; chỗ nào vấp thì viết lại.
- Nội dung rỗng: đoạn "ý nghĩa", "tầm quan trọng" không gắn với số liệu hay kết quả của nhóm; mô tả công nghệ chung chung mà báo cáo không dùng.
- Lời của trợ lý trong tài liệu: "Dưới đây là...", "Hy vọng điều này giúp ích", "Lưu ý rằng", lời xin lỗi, lời khen.

**Cách kiểm tra trước khi giao**
- Rà từng đoạn: bỏ câu nào xóa đi mà nội dung không mất. Mỗi câu phải mang thông tin (số liệu, kết quả, quyết định, hạn chế).
- Tìm lại các cụm trong danh sách trên và viết lại bằng câu cụ thể.
- Khi sửa văn phong, không được đổi số liệu, thuật ngữ, trích dẫn hay thứ tự slide; chạy lại quy trình mục 5 nếu có chạm vào chúng.
- Khi không chắc một câu có "giọng AI" hay không, giữ phiên bản ngắn và cụ thể hơn, rồi báo người phụ trách chọn.

## 10. Các điểm đã chốt (không tự đảo ngược)

- Hướng đề tài độc lập "Hướng 3"; chỉ trình bày kết quả đã có bằng chứng; hạn chế thiết bị/mô hình nhỏ được nêu thẳng là hạn chế.
- Dữ liệu sạch GIGO: nội suy tuyến tính khi khoảng thiếu tối đa 3 bước và hai mốc neo cách nhau không quá 20 phút; hàng chưa khôi phục được thì loại khỏi bảng sạch; ngoại lai IQR chỉ đánh dấu, giữ mặc định; cửa sổ trượt phải đủ 12 điểm trải đúng 55 phút, không bắc qua khoảng thiếu hay DST.
- Số liệu báo cáo lấy từ CSV (ví dụ RAM đỉnh lấy `build_peak_rss_mb` trong CSV, không lấy từ mô tả PR).
- Hai kết quả thuộc loại `[OK-LOCAL]` (ghép cặp `10K`, Dashboard nghiệm thu trực quan) luôn nêu rõ giới hạn.

## 11. Số liệu chuẩn đã kiểm chứng (ngày `19/12/2026`)

Kiểm chứng bằng cách chạy test với `.venv` của dự án, đếm trang PDF, đếm slide và đọc sheet `YeuCau` của `Final_Project.xlsx`. Các tài liệu `.md` đã được đồng bộ theo bảng này.

| Mục | Số chuẩn |
| :-- | :-- |
| Số trang PDF nộp (xuất chuẩn Word 20/12) | **64** (`01 Quyển/Báo cáo Đồ án - Nhóm 11.pdf`); yêu cầu "trên 40 trang" |
| Số slide | **26** (`.pptx` nộp); yêu cầu `25–30` |
| Thời lượng video | Trình bày **20–30 phút**; demo **10–15 phút** (theo `YeuCau`) |
| Unit test `01`–`04` (repo gốc và gói nộp) | **69/69 PASS, 0 skip** = 10 + 23 + 27 + 9 |
| Unit test thêm `05_report_slides` | **81/81 PASS** (69 + 12) |

Quy tắc đi kèm:
- `52/52`, `61/61`, `28/28`, `65 trang`, `10–15 slide`, `10 phút` là số cũ; không dùng lại.
- Test chỉ chạy bằng `.venv` của dự án. Python hệ thống thiếu PySpark/`faiss-cpu` sẽ skip 4 test (3 + 1) và cho số sai; khi nêu số test phải ghi rõ số skip.
- Log test Spark trên Windows có thể in `ERROR ShutdownHookManager` (không xóa được thư mục tạm) sau dòng `OK`; đây là nhiễu, không phải test lỗi.
- Số trang chỉ lấy từ PDF cuối; `Range.Information` và `ComputeStatistics` của Word COM không phải căn cứ.
- `Kich_Ban_2_Video_Tuan_9.docx` và `Kich_ban_bao_cao_26_slide.docx` là bản xuất từ `.md`; sau khi sửa `.md` phải xuất lại, không sửa tay.

## 12. Khi không chắc

Dừng, nêu rõ thiếu gì (tệp nào, số nào, quyết định nào), đề xuất tối đa 2 phương án, chờ người dùng chọn. Không đoán để "làm cho trơn tru".
