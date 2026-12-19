# Kế hoạch chỉnh sửa sau rà soát (19/12/2026)

> **Căn cứ:** kết quả rà soát toàn bộ đồ án theo [AGENTS.md](./AGENTS.md). Mỗi mục dưới đây có bằng chứng (tệp, dòng) lấy từ lượt rà soát. Chưa có mục nào được sửa.
> **Nguyên tắc khi làm:** chỉ sửa trong vùng của người phụ trách (§3); việc thuộc vùng khác thì đề xuất và chờ xác nhận. Số liệu đi theo chuỗi nguồn, script/báo cáo, slide, kịch bản, README/Checklist (§4). Không tự commit hay push.

## Bước 0. Chốt các quyết định trước khi sửa

| Mã | Câu hỏi | Vì sao phải chốt | Người quyết |
| :-- | :-- | :-- | :-- |
| D1 | Bản nộp (`.docx`, `.pptx`) sửa tay trực tiếp hay sinh lại từ script? | §4 của `AGENTS.md` cấm sửa tay sản phẩm, nhưng `Kiem_tra_trich_dan_tai_lieu_tham_khao.md` ghi bản nộp đã chỉnh tay và không được sinh lại từ `update_final_slides.py`. Hai quy định mâu thuẫn. | Trưởng nhóm |
| D2 | Thời gian chạy GIGO chuẩn là bản nào? Quyển và Checklist ghi `34,871 s` và `57,131 s`; JSON sinh lại lúc 18:24–18:26 ngày 19/12 ghi `37,717 s` và `70,112 s`. | Theo §2, nguồn gốc là JSON, nhưng cần xác nhận JSON mới có phải lượt chạy chính thức không. | Phạm Thành Trung |
| D3 | Mục [16]–[20] (dữ liệu, tài liệu kỹ thuật) không có trong `Tham khảo/` hay `literature_survey_notes.md`. Giữ làm ngoại lệ hay bổ sung vào ghi chú khảo sát? | §9 chỉ cho trích hai nguồn đó. | Trưởng nhóm |
| D4 | Quyển và deck có cần gắn nhãn `[OK-MAIN]`/`[OK-LOCAL]`/`[PENDING]` không, hay chỉ Checklist dùng nhãn? | Bản nộp hiện không có nhãn nào; §2 mục 4 yêu cầu gắn nhãn "trong báo cáo/slide". | Trưởng nhóm |

- [x] D1 đã chốt: sinh lại `.docx`/`.pptx` từ script (không sửa tay).
- [x] D2 đã chốt: lấy theo JSON (`37,717 s`, `70,112 s`). Đã đối chiếu: `elapsed_seconds` trong `data/interim/*_gigo_report.json` và bản sao trong thư mục nộp khớp nhau; Checklist dòng 34 và `populate_report_docx.py:1371` đã dùng số này.
- [x] D3 đã chốt: bổ sung mục [16]–[20] vào `literature_survey_notes.md`.
- [x] D4 đã chốt: chỉ dùng nhãn `[OK-*]`/`[PENDING]` trong Checklist, không gắn vào quyển và slide.

## Bước 1. Đồng bộ số liệu cũ trong tài liệu nội bộ (ưu tiên cao)

Cấm dùng lại `52/52`, `61/61`, `28/28`, `27/27`, `65 trang`, `10–15 slide`, `50–70 trang` (§11). Số chuẩn: 69/69 (`01`–`04`), 81/81 (kèm `05`), 0 skip, PDF 64 trang, 26 slide.

| # | Tệp | Dòng | Sửa thành | Người phụ trách |
| :-- | :-- | :-- | :-- | :-- |
| 1.1 | `06_phan_cong_thanh_vien/01_Tran_Hoang_Hon.md` | 10 | `28/28` thành số hiện hành | Hôn |
| 1.2 | `06_phan_cong_thanh_vien/02_Nguyen_Duy_Khang.md` | 10 | `28/28` thành số hiện hành | Khang |
| 1.3 | `06_phan_cong_thanh_vien/04_Vu_Van_Duy.md` | 8 | `28/28` thành số hiện hành | Duy |
| 1.4 | `06_phan_cong_thanh_vien/README.md` | đầu tệp | Ngày "13/12/2026" và tiêu đề "Tuần 9" thành trạng thái 19/12 | Hôn |
| 1.5 | `05_report_slides/Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md` | 4, 69–73, 97 | Ngày rà soát, `27/27`, `28/28`, `10–15 slide` thành số chuẩn (dòng 44 đang giải thích đây là số cũ, giữ) | Hôn (có đề xuất cho Duy) |
| 1.6 | `05_report_slides/Bản thảo Chương 3 Khung thực nghiệm.md` | 6 | `28/28` và mốc 13/12 | Hôn |
| 1.7 | `Đánh giá tình trạng đồ án.md` | 28, 49, 73 | Tệp cũ: đánh dấu lưu trữ ở đầu tệp, hoặc chuyển khỏi luồng làm việc | Hôn |
| 1.8 | `README.md` | mục 1 | "biên tập Báo cáo `50–70` trang" thành "trên 40 trang"; "Chương 2 (`> 13` trang)" thành số trang thực tế trong PDF 62 trang | Hôn |
| 1.9 | `README.md` | 38 | `28/28` của Báo cáo Tuần 8: giữ nếu ghi rõ là mốc lưu trữ có ngày | Hôn |

**Kiểm tra sau bước 1:** `Select-String -Path *.md -Pattern '28/28|27/27|52/52|61/61|65 trang|10[–-]15 slide|50[–-]70'` chỉ còn các dòng lưu trữ có ghi ngày.

## Bước 2. Sửa số liệu trong quyển và slide (theo D1, D2)

Làm theo chuỗi: nguồn, quyển, slide, kịch bản, Checklist. Mỗi lần sửa, mở lại PDF/deck để đối chiếu.

| # | Nội dung | Hiện tại | Đúng theo nguồn | Nơi sửa |
| :-- | :-- | :-- | :-- | :-- |
| 2.1 | Làm tròn nửa lên (§9) | `0,015`, `0,124`, `4,179` | `0,016`, `0,125`, `4,180` (từ `benchmark_results.csv`, lượt `2befd6f5`, các giá trị hòa `0,0155`, `0,1245`, `4,1795`) | Bảng benchmark trong quyển (bảng thứ 17 trong tệp, mục 3.3), slide 18, Chương 3 bản thảo dòng 88, script slide |
| 2.2 | Ô Pandas vượt RAM | `> 3.217` | CSV ghi `mem_limit` ở `3.216,8`. Viết "`≥ 3.216,8`" hoặc "đỉnh ghi nhận `3.216,8`" | Quyển, slide 18, Chương 3 bản thảo dòng 88 và 93 |
| 2.3 | Thời gian chạy GIGO | `34,871 s`, `57,131 s` | Theo D2 (JSON hiện có `37,717 s`, `70,112 s`) | Quyển (bảng 3.7), Checklist dòng 34, Chương 3 bản thảo |
| 2.4 | Slide 25, mục [16] | "Li, Yu, Shahabi & Liu (2021)" | "S. Kwak (2020), PEMS-BAY and METR-LA in csv, Zenodo" (khớp quyển; Zenodo ghi tác giả Kwak, Semin, xuất bản 2020-11-09) | `update_final_slides.py:79` và deck nộp (theo D1) |
| 2.5 | Công thức `Recall@k` (mục 2.4.3 quyển) | Công thức dạng cộng `+ ε` đặt dưới câu "chuẩn ANN-Benchmarks [15]" | Tách rõ: ngưỡng hòa khoảng cách lấy từ [15], `ε = 10⁻³` dạng cộng là dung sai dấu phẩy động theo cài đặt `ann-benchmarks` | Quyển, `Bản thảo Toàn văn Chương 2.md`, `draft_c2_spark_lsh_math.md` (Khang) |
| 2.6 | Lượt KNN làm chuẩn | Quyển dùng `0,204 ms`, `113×` (METR-LA) và `0,516 ms`, `158×` (PEMS-BAY); cùng cấu hình còn có lượt `0,1992 ms` (`…153918Z`) | Ghi rõ `run_id` làm chuẩn trong Checklist | Checklist (Khang xác nhận) |

**Trạng thái bước 2 (đối chiếu 19/12):** `[x]` 2.1–2.6 đã có trong `populate_report_docx.py`, `update_final_slides.py`, Checklist; `.docx`/`.pptx` nộp (sinh lúc 20:51) chứa `37,717 s`, `70,112 s`, `4,180`, `≥ 3.216,8`, `8,2×`, mục `[16]` Kwak; không còn `34,871`, `57,131`, `0,015`, `4,179`.

**Kiểm tra sau bước 2:** chạy lại script đối chiếu bảng benchmark với CSV, kết quả mong đợi là 60/60 ô khớp. Chạy `verify_submission_package.py` (xem Bước 8).

## Bước 3. Mâu thuẫn dữ liệu trong khảo sát tài liệu

| # | Tệp | Dòng | Vấn đề | Sửa |
| :-- | :-- | :-- | :-- | :-- |
| 3.1 | `05_report_slides/literature_survey_notes.md` | 160 | Viết Spark "vượt trội về Wall-clock Time lẫn Peak RAM", nhưng ở `1M`–`5M` dòng Spark chậm hơn Pandas (speedup `0,12`–`0,78`) | Viết theo số: Spark nhanh hơn từ `10M` dòng ở phép GroupBy (`1,40×`), Pandas hết RAM ở `16,94M` dòng |
| 3.2 | Cùng dòng | 160 | `69.4`, `9.8`, `7.1` dùng dấu chấm | `69,4 MiB`, `9,8 MiB`, `7,1×` (kiểm tra đơn vị với bảng quyển) |

**Trạng thái bước 3 (19/12):** `[x]` 3.1 và 3.2. Dòng 160 đã viết theo số benchmark (Spark chậm ở `1M`–`5M`, nhanh từ `10M`, Pandas hết RAM ở `16,94M`). Đã đổi `7.1M` thành `7{,}1M` ở dòng 159. Mục [16]–[20] (D3) đã có trong mục V của `literature_survey_notes.md`.

## Bước 4. Văn phong §9.1

**Trạng thái bước 4 (19/12):** 4.1–4.4 và 4.5–4.9 đã sạch (grep không còn cụm trong bản thảo `.md`, `populate_report_docx.py`, `update_final_slides.py`). Đã thêm sửa ở dòng 58 `Bản thảo Mở đầu và Chương 1.md` ("không chỉ… mà"). 4C: đã đổi "—" trong câu văn và nhãn của 3 bản thảo chính; còn `Kich_ban_bao_cao_26_slide.md`, `Kich_Ban_2_Video_Tuan_9.md`, `Checklist`, `README.md`, dòng đầu (tác giả, đơn vị) và ô bảng giữ nguyên.

Mỗi câu xóa đi mà nội dung không mất thì xóa; giữ số liệu, thuật ngữ, trích dẫn và thứ tự slide nguyên vẹn.

**4A. Bản thảo `.md` (sửa trực tiếp)**

| # | Tệp | Dòng | Cụm cần viết lại |
| :-- | :-- | :-- | :-- |
| 4.1 | `Bản thảo Mở đầu và Chương 1.md` | 89 | "không chỉ… mà còn" |
| 4.2 | `Bản thảo Mở đầu và Chương 1.md` | 151 | "đối chứng định lượng toàn diện" |
| 4.3 | `Bản thảo Toàn văn Chương 2.md` | 80 | "then chốt" |
| 4.4 | `Bản thảo Chương 3 Khung thực nghiệm.md` | 93 | "Lưu ý rằng" |

**4B. Bản nộp (theo D1): các cụm sau xuất hiện trong quyển/deck**

| # | Vị trí | Cụm | Gợi ý |
| :-- | :-- | :-- | :-- |
| 4.5 | Quyển, mở đầu (`populate_report_docx.py:736`) | "ngày càng lớn" | Nêu số liệu cụ thể hoặc bỏ cụm |
| 4.6 | Quyển, mục 3.1 (`populate_report_docx.py:1129`) | "Dưới đây là khối trích xuất…" | "Bảng 3.x trích 5 nút trung tâm đầu tiên của ma trận W." |
| 4.7 | Quyển, mục 3.4 (`populate_report_docx.py:1566`) | "Lưu ý rằng" | Bỏ cụm dẫn, nêu thẳng ý |
| 4.8 | Quyển (`:1129`, `:1712`), slide 10 và 19 | "đóng vai trò" | "là", "dùng làm" |
| 4.9 | Quyển (`:773`, `:1712`) | "bắt đầu vượt trội" | Giữ được (có số `10M`, `1,40×`), nhưng nên viết "nhanh hơn từ mốc 10 triệu dòng" |

**4C. Dấu "—" dùng như dấu ngắt hơi.** Số dòng chứa "—": `Kich_ban_bao_cao_26_slide.md` 36, `Bản thảo Mở đầu và Chương 1.md` 20, `Bản thảo Toàn văn Chương 2.md` 15, `Checklist` 14, `Bản thảo Chương 3` 13, `Kich_Ban_2_Video_Tuan_9.md` 9, `README.md` 4. Chỉ sửa trong lời thoại, câu văn và tiêu đề; giữ dấu "—" trong ô bảng làm giá trị trống (ví dụ `nghiem_thu_dashboard.md` dòng 77). Đổi bằng dấu phẩy, dấu chấm hoặc dấu hai chấm tùy câu. Bản nộp chỉ có 1 dấu "—" trong quyển, 0 trong deck.

**Kiểm tra sau bước 4:** chạy lại quét các cụm trong §9.1 trên cả `.md`, quyển và deck; đọc thử thành tiếng đoạn lời thoại vừa sửa.

## Bước 5. Xuất lại `.docx` kịch bản

`Kich_Ban_2_Video_Tuan_9.md` và `Kich_ban_bao_cao_26_slide.md` (sửa 19:59) mới hơn `.docx` (xuất 17:57 và 17:06).

- [x] Hoàn tất mọi sửa `.md` ở Bước 2 và 4 trước (`.md` sửa lần cuối 20:48 và 20:49).
- [x] Xuất lại cả hai `.docx` từ `.md` (pandoc, theo Checklist dòng 92); không sửa tay.
- [x] So lại mtime (19/12): cả hai `.docx` ghi 20:54, mới hơn `.md`. Văn bản trong `.docx` chứa `4,180` và `3.216,8` như `.md`, không còn `34,871`, `57,131`, `0,015`, `4,179`, `28/28`, `27/27`.
- [x] Đối chiếu với deck nộp (26 slide): tiêu đề slide 1, 9, 18, 22, 25, 26 trong kịch bản khớp deck; số liệu slide 18 (`1,40×`, `4,180 s`) khớp.

Người phụ trách: Duy (slide, kịch bản).

## Bước 6. Môi trường và lệnh test (§7)

| # | Tệp | Sửa |
| :-- | :-- | :-- |
| 6.1 | `AGENTS.md` mục 7, `README.md` | Thêm `$env:PYTHONUTF8='1'` (hoặc `PYTHONIOENCODING=utf-8`) trước lệnh test, vì ở console Windows mặc định `03` lỗi 2 test, `05` lỗi 3 test và `verify_submission_package.py` báo `UnicodeEncodeError` |
| 6.2 | `README.md` | Lệnh test `05` dùng `discover -s 05_report_slides -p "test_*.py"` thay vì chạy từng tệp `test_build_ch3_figures.py` |

## Bước 7. Quy ước Git (§8)

- [x] Các commit sau sai định dạng `feat|fix|docs|chore(<phạm vi>): …` hoặc gộp nhiều chủ đề: `f83c219`, `8f9c64b`, `410c24a`. Không viết lại lịch sử; từ nay dùng đúng quy ước. Nếu muốn dọn lịch sử thì hỏi trưởng nhóm trước.
- [x] Đã chốt theo dõi `AGENTS.md`, `CLAUDE.md`, `.github/`, commit riêng `0463c34`.
- [x] Đã tạo 8 commit local theo chủ đề (`0463c34`, `7b67074`, `ab02e37`, `d76c562`, `8e7ae80`, `72f6e97`, `a589411`, `c8c609b`), có trailer Co-authored-by.
- [x] Chưa push. Mục 6.1, 6.2 (Bước 6) và Bước 8 vẫn chưa làm.

## Bước 8. Kiểm tra cuối và cập nhật hồ sơ (§5)

Chạy từ thư mục `Đồ án/` bằng `.venv` của dự án:

```powershell
$env:PYTHONUTF8 = '1'
$py = '.\.venv\Scripts\python.exe'
foreach ($d in @('01_data_ingestion','02_pyspark_gigo','03_benchmarks_similarity','04_hcm_dashboard','05_report_slides')) {
  & $py -B -m unittest discover -s $d -p "test_*.py"
}
& $py -B 05_report_slides\verify_submission_package.py
```

Kết quả mong đợi: 81/81 OK, 0 skip; verifier 0 FAIL (2 mục PENDING về video `.mp4` còn lại cho đến khi quay xong). Ghi số thật, không ghi số mong đợi.

**Kết quả chạy 19/12:** `01` 10, `02` 23, `03` 27, `04` 9, `05` 12 test, tổng 81/81 OK, 0 skip. `verify_submission_package.py`: 7 PASS, 0 WARN, 2 PENDING (hai video `.mp4`), 0 FAIL; SHA-256 khớp 89 tệp, PDF 62 trang, 44 bookmark hợp lệ, deck 26 slide.

- [x] Cập nhật dòng tương ứng trong `Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md` (dòng 4, 44, 88–89).
- [x] Số trang PDF (62) và số slide (26) được verifier xác nhận trên gói nộp; các số đã sửa ở Bước 2 đã đối chiếu trong `.docx`/`.pptx`.
- [x] `06_phan_cong_thanh_vien/`: không đổi, trạng thái `[DONE]/[TODO]/[BLOCKED]` không thay đổi sau lượt kiểm tra này.
- [x] `README.md` mục 4: không đổi, trạng thái tổng thể không đổi (còn 2 video PENDING).

## Ngoài phạm vi kế hoạch này (còn thiếu theo §11)

- Hai video `.mp4` (trình bày 20–30 phút, demo 10–15 phút) chưa có; verifier ghi PENDING.
- Chưa đối chiếu số liệu Dashboard, đồ thị Hàng Xanh và OLS với nguồn; nên làm ở lượt rà soát sau.

## Việc còn tồn đọng (bổ sung 19/12)

Tổng hợp từ các bước chưa có dấu `[x]` hoặc mới làm một phần. Làm tuần tự từ R1 đến R6; mỗi bước xong thì tick và chạy phần "Kiểm tra" của bước đó.

### R1. Chốt quyết định còn treo (trưởng nhóm)

- [x] R1.1 Đã chốt: **sửa** dấu "—" trong lời thoại, câu văn, tiêu đề của `Kich_ban_bao_cao_26_slide.md` (36 dòng), `Kich_Ban_2_Video_Tuan_9.md` (9), `Checklist` (14), `README.md` (4); giữ "—" làm ô trống trong bảng. Thực hiện ở R4.
- [x] R1.2 Đã chốt (19/12): **không dọn** lịch sử Git. Ba commit sai định dạng (`f83c219`, `8f9c64b`, `410c24a`) đã nằm trên `origin/main`; dọn phải rebase và force-push, làm lệch nhánh/PR của cả nhóm. Từ nay dùng đúng định dạng commit; 9 commit local đã đúng định dạng.

### R2. Hoàn tất Bước 1: số cũ trong tài liệu nội bộ (Hôn, Khang, Duy)

- [x] R2.1 Đã chạy grep của Bước 1 (19/12): các dòng còn lại đều là mốc lưu trữ có ghi ngày hoặc dòng giải thích số cũ (Checklist 4, 44, 69–73; README 38; Bản thảo Chương 3 dòng 6; `Đánh giá tình trạng đồ án.md`; `archive/`; `AGENTS.md:156`).
- [x] R2.2 Mục 1.1–1.4: `06_phan_cong_thanh_vien/` đã dùng `69/69`, `81/81`, ngày 19/12; README đã đổi tiêu đề và ngày.
- [x] R2.3 Mục 1.5–1.6: Checklist và Bản thảo Chương 3 đã ghi rõ `27/27`, `28/28` là mốc lưu trữ cùng số hiện hành.
- [x] R2.4 Mục 1.7 (tệp lưu trữ có chú thích dòng 8) và 1.8 (README: "trên `40` trang", Chương 2 `12` trang; dòng 98 đổi `> 13 trang` thành `12` trang trong PDF nộp), 1.9 (README dòng 38 giữ, có ngày 13/12).
- [x] R2.5 Mục 1.1–1.9 hoàn tất.
- Kiểm tra: grep chỉ còn các dòng lưu trữ có ghi ngày.

### R3. Bước 6: môi trường và lệnh test (Hôn)

- [x] R3.1 6.1: `$env:PYTHONUTF8='1'` đã có trong `AGENTS.md` mục 7 và `README.md` dòng 78.
- [x] R3.2 6.2: lệnh test `05` trong `README.md` dòng 84 đã dùng `discover -s 05_report_slides -p "test_*.py"`.
- Kiểm tra (19/12): chạy `03` (OK) và `05` (12 test, OK, exit 0) với `PYTHONUTF8=1`, không lỗi mã hóa.

### R4. Hoàn tất Bước 4C: dấu "—" (theo R1.1)

- [x] R4.1 Đã đổi "—" trong lời thoại, câu văn, tiêu đề, nhãn slide của `Kich_ban_bao_cao_26_slide.md` (0 dấu còn lại), `Kich_Ban_2_Video_Tuan_9.md` (0) và `Checklist` (0 dòng văn còn "—"; dòng 3 tác giả đã đổi dấu phẩy). `README.md` gốc không còn "—". Giữ "—" làm ô trống trong bảng.
- [x] R4.2 Đã xuất lại hai `.docx` bằng pandoc (19/12, 21:23), mới hơn `.md`.
- [x] R4.3 Không áp dụng (19/12): gói nộp chỉ có Quyển (docx/pdf), Slide (pptx) và code; hai `.docx` kịch bản không thuộc danh sách `verify_submission_package.py` (`check_parity`) nên không cần chép.
- [x] R4.4 Đã đổi nhãn slide 18 từ `1M–17M` thành `1M–16,94M` (khớp deck: hình 1M–16,94M) và xuất lại `Kich_ban_bao_cao_26_slide.docx` bằng pypandoc (21:25), mới hơn `.md`.
- [x] R4.5 Đã sửa (19/12): `README.md` trong gói nộp (`code/`, dòng 3) đổi "— Nhóm 11" thành ", Nhóm 11" theo quyết định của trưởng nhóm; tệp này không còn "—".
- Lưu ý: pandoc chưa cài ở cấp hệ thống; `.venv` có `pypandoc_binary` 1.17 (cài 19/12, không nằm trong `requirements.txt`) và dùng nó để xuất `.docx` (`pypandoc.convert_file`).
- Kiểm tra: số dòng chứa "—" giảm đúng phạm vi đã chốt; `.docx` mới hơn `.md`.
- R1.1 đã chọn sửa nên không bỏ qua R4.

### R5. Kiểm tra cuối (sau R2–R4)

- [x] R5.1 Đã chạy lại (19/12): `01` 10, `02` 23, `03` 27, `04` 9, `05` 12 test, 81/81 OK, 0 skip; verifier 7 PASS, 0 WARN, 2 PENDING, 0 FAIL.
- [x] R5.2 Đã ghi vào Checklist (mục 9); `README.md` dòng 2 và 101 đã đúng số (69/69, 81/81, 62 trang, 26 slide), không cần đổi.
- [x] R5.3 Đã commit local (19/12): `7c736e8`, `bbc533f` và commit `docs(checklist)` cuối cùng, đúng định dạng, có trailer Co-authored-by. Chưa push.

### R6. Việc ngoài phạm vi kế hoạch (làm sau)

- [ ] R6.1 Quay hai video `.mp4` (trình bày 20–30 phút, demo 10–15 phút); sau đó cập nhật verifier (đang 2 PENDING), Checklist, `README.md` mục 4.
- [x] R6.2 Đã đối chiếu (19/12) với nguồn bằng cách tính lại từ CSV, kết quả khớp Chương 3 bản thảo (dòng 20, 21, 239, 242, 245):
  - Đồ thị Hàng Xanh (`hang_xanh_nodes.csv`, `hang_xanh_edges.csv`): `20` nút, `37` cung, tổng `12,707 km`, `9` cung một chiều (`E_05, E_08, E_13, E_19, E_21, E_27, E_31, E_35, E_36`), `28` cung thuộc `14` cặp hai chiều; $\sigma = 626{,}83$ m (std ddof=0 của `343` khoảng cách Dijkstra hữu hạn khác 0); nút xa tâm nhất `1.117,4 m`.
  - Open-Meteo (`open_meteo_hcm_sample.csv`): `2.160` dòng, `16/08–13/11/2026`; `898` giờ mưa (`41,57%`, bản thảo ghi `41,6%`); `88/90` ngày mưa; tổng `696,5 mm`; ngày cao nhất `41,6 mm` (`22/09`); cực đại giờ `10,4 mm/h` (`18/08 11:00`); `111` giờ `≥ 2,0 mm/h`, 16h `18` lần, 17h `11` lần; nhiệt độ TB `27,81` (`24,2–34,7`), ẩm TB `82,51`, gió TB `7,37`.
  - Dashboard: `gis.haversine_m` từ ô lưới `(10,790861; 106,71088)` đến tâm `(10,8012; 106,7114)` cho `1.151,0 m`, khớp "1.151 m"; `EXTRACT_RADIUS_M = 1000`.
  - OLS: chủ ý không chạy (biên bản thầy Tân 16/11, `AGENTS.md` mục 5); `draft_ket_luan_tac_dong_mua.md` còn ô `[ ]` là hướng phát triển, không có số OLS nào cần đối chiếu.
  - Chưa đối chiếu lại: 18/20 ô của L5 (Benchmark Explorer, lấy trung vị 9 lần đo); giữ theo biên bản nghiệm thu 14/12 và ảnh chụp 19/12.
- Còn lại của R6: chỉ R6.1 (quay hai video `.mp4`), việc này phải do nhóm thực hiện.

## Thứ tự thực hiện đề xuất

1. Bước 0 (chốt D1–D4), rồi Bước 1 (số cũ trong tài liệu nội bộ).
2. Bước 3 và Bước 4A (sửa `.md` nguồn).
3. Bước 2 và Bước 4B (sửa quyển/slide, theo D1).
4. Bước 5 (xuất lại `.docx`), Bước 6, Bước 7.
5. Bước 8 (kiểm tra cuối, cập nhật Checklist và hồ sơ).
