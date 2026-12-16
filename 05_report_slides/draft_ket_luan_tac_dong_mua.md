# Nháp — Kết luận tác động của mưa lên giao thông (Case Study Hàng Xanh)

*Nháp của Duy cho mục Kết luận / KB4, chờ nhóm duyệt. Lấp khoảng trống mà nhóm tự nêu ở buổi báo cáo tiến độ 07/12:
"chưa có kết luận tác động của mưa lên giao thông". Ô `[ ]` là số **chưa có dữ liệu**, để trống, không ước lượng.*

## 1. Ranh giới phương pháp (bắt buộc giữ)

- Theo góp ý của thầy Tân ngày 16/11 ([Biên bản](Biên%20bản%20góp%20ý%20Thầy%20Tân%2016-11.md), mục 4): **không** hồi quy OLS
  giữa mưa TP.HCM (Open-Meteo) và tốc độ California (`METR-LA`/`PEMS-BAY`). Chỉ phân tích tương quan mưa–vận tốc
  khi có dữ liệu giao thông nội địa **cùng địa điểm và cùng kỳ**.
- Đến ngày viết nháp, nhóm **chưa có** chuỗi tốc độ Hàng Xanh cùng kỳ 16/08–13/11/2026 (Chương 3, mục Hạn chế).
  Vì vậy mọi câu dưới đây chỉ mô tả **phơi nhiễm mưa** của khu vực, không phải tác động đo được lên tốc độ.

## 2. Số liệu đã có (kiểm lại từ `01_data_ingestion/open_meteo_hcm_sample.csv`, 2.160 dòng)

| Chỉ số | Giá trị | Ghi chú |
| :--- | :--- | :--- |
| Kỳ quan sát | 16/08–13/11/2026, 90 ngày × 24 h = 2.160 giờ | Múi giờ `Asia/Ho_Chi_Minh` |
| Giờ có mưa (`precipitation > 0`) | 898 / 2.160 (41,6%) | |
| Ngày có mưa | 88 / 90 | |
| Tổng lượng mưa | 696,5 mm | |
| Ngày mưa nhiều nhất | 41,6 mm (22/09/2026) | |
| Cường độ giờ lớn nhất | 10,4 mm/h (18/08/2026 11:00) | |
| Giờ mưa vừa–lớn (≥ 2,0 mm/h) | 111 giờ | |
| Phân bố 111 giờ đó theo khung | 13:00–17:59 (5 khung giờ 13h, 14h, 15h, 16h, 17h = 9 + 9 + 10 + 18 + 11): 57 / 111 (51,4%); nếu chỉ tính 13:00–16:59 thì 46 / 111 (41,4%) | Buổi chiều, chạm đầu giờ tan tầm |
| Vị trí ô lưới Open-Meteo | tâm ô (10,7909; 106,7109) cách điểm yêu cầu (10,8012; 106,7114) ≈ 1,15 km | Dữ liệu đại diện cả ô lưới, không phải đúng ngã tư |
| Đồ thị Hàng Xanh | 20 nút, 37 cung có hướng (9 cung một chiều); GIS 19/20 PASS, 0 FAIL | Chương 3, mục 3.5.1 |

## 3. Số liệu còn thiếu (để trống)

| Chỉ số cần cho kết luận định lượng | Giá trị | Nguồn cần có |
| :--- | :--- | :--- |
| Số cặp (giờ, nút) tốc độ–mưa ghép đúng chỗ, đúng giờ | `[ ]` | Chuỗi tốc độ Hàng Xanh cùng kỳ (camera / GPS / API giao thông) |
| Tốc độ TB giờ không mưa (km/h) | `[ ]` | như trên |
| Tốc độ TB giờ mưa ≥ 2 mm/h (km/h) | `[ ]` | như trên |
| Mức giảm tốc độ khi mưa (%) | `[ ]` | như trên |
| Hệ số OLS β (km/h trên 1 mm/h) | `[ ]` | như trên |
| R² / p-value | `[ ]` / `[ ]` | như trên |
| Độ trễ lan truyền chậm qua cung một chiều (phút) | `[ ]` | như trên + đồ thị Hàng Xanh |

## 4. Đoạn kết luận đề xuất (dùng cho báo cáo và video)

> Trong 90 ngày quan sát mùa mưa 2026, khu vực Hàng Xanh có mưa ở 41,6% số giờ và 88/90 ngày. Hơn một nửa số giờ
> mưa vừa–lớn (57/111 giờ ≥ 2 mm/h) rơi vào khung 13:00–17:59, chồng lên đầu giờ tan tầm buổi chiều. Điều này cho thấy mưa là
> yếu tố **cần đưa vào** khi phân tích ùn tắc tại Hàng Xanh. Ảnh hưởng của các cung một chiều đến khả năng đi vòng cần được kiểm chứng bằng phân tích mạng lưới và dữ liệu giao thông.
>
> Tuy nhiên, nhóm **chưa định lượng được tác động của mưa lên tốc độ xe**, vì chưa có chuỗi tốc độ Hàng Xanh cùng
> địa điểm, cùng kỳ. Theo nguyên tắc đã thống nhất với giảng viên, nhóm không ghép thời tiết TP.HCM với dữ liệu
> METR-LA/PEMS-BAY. Mức giảm tốc độ khi mưa: `[ ]`; hệ số OLS: `[ ]` — để lại cho hướng phát triển khi có dữ liệu
> giao thông nội địa.

## 5. Hướng phát triển (một câu cho slide)

Thu chuỗi tốc độ 5 phút tại 20 nút Hàng Xanh cùng kỳ với Open-Meteo, ghép theo `(nút, giờ)`, rồi mới chạy OLS và
so tốc độ giờ mưa / không mưa; pipeline PySpark + Parquet hiện có dùng lại được cho bước ghép này.

## 6. Việc nhóm cần chốt

- [x] Trung (KB4), 16/12: tính lại từ CSV và đối chiếu phần KB4 hiện có; các số khớp. [Xác nhận và bằng chứng](../06_phan_cong_thanh_vien/03_Trung_Xac_nhan_cuoi_Tuan_9.md). Kiểm tra lại nếu bản Chương 3 đổi sau lượt rà.
- [ ] Hôn chọn chèn đoạn mục 4 vào Kết luận báo cáo Word và slide kết luận (vị trí: `[ ]`).
- [ ] Nếu có nguồn tốc độ Hàng Xanh trước 20/12 thì điền mục 3; nếu không, giữ nguyên ô trống và câu giới hạn.
