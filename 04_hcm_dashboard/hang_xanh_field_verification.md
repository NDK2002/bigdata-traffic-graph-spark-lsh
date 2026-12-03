# [H9] Kiểm chứng Thực địa & Giải trình GIS Đồ thị Hàng Xanh (20 nút, 37 cạnh)

> **Người phụ trách:** Trần Hoàng Hôn (`26410046`) — Trưởng nhóm / Phụ trách đồ thị `OSMnx` TP.HCM  
> **Ngày rà soát:** `03/12/2026` (Đầu Tuần 7)  
> **Dữ liệu đối chiếu:** [hang_xanh_nodes.csv](../01_data_ingestion/hang_xanh_nodes.csv) | [hang_xanh_edges.csv](../01_data_ingestion/hang_xanh_edges.csv) | [hang_xanh_adjacency_gaussian.csv](../01_data_ingestion/hang_xanh_adjacency_gaussian.csv) | [gis_inspection_notes.md](./gis_inspection_notes.md)

---

## 1. Kết luận Kiểm định Cấu trúc Tổng thể

Kiểm định tự động từ [build_gis_inspection_map.py](./build_gis_inspection_map.py) (`[D2]`) ghi nhận **14/15 tiêu chí đạt `PASS`**, **0 `FAIL`**, và **1 cảnh báo `WARN` duy nhất** tại nút biên `HX_20`. Đồ thị đạt chuẩn đưa vào Chương 2, Chương 3 và Case Study TP.HCM:

| Thông số đồ thị $G_{\text{HX}}$ | Giá trị thực tế trong repo | Ghi chú đồng bộ tài liệu |
| :--- | :---: | :--- |
| Số đỉnh rút gọn (`nodes`) | **20 nút** (`HX_01`–`HX_20`) | Sửa các bản thảo cũ ghi "25 nút" (ước lượng trước rút gọn) về đúng **20 nút** |
| Số cung có hướng (`edges`) | **37 cạnh** (`E_01`–`E_37`) | 28 cung thuộc 14 cặp hai chiều (`bidirectional_pair=True`), 9 cung một chiều (`False`) |
| Số đường đi Dijkstra hữu hạn ($i \neq j$) | **343 cặp** | Trung bình $\mu_{\text{dist}} = 1.257{,}44\text{ m}$; độ lệch chuẩn $\sigma = 626{,}83\text{ m}$ |
| Ma trận Gaussian $W$ ($\epsilon = 0{,}1$) | **135 / 400 ô khác 0** ($33{,}8\%$) | 20 ô đường chéo $W_{ii}=1{,}0$; 115 liên kết khác 0 ngoài đường chéo; 265 ô bằng $0{,}0$ |
| Sai lệch khoảng cách tâm lớn nhất | **4,9 m** (`PASS ≤ 25 m`) | Hệ tọa độ UTM Zone 48N (`EPSG:32648`) và WGS-84 khớp nhất quán |

---

## 2. Giải trình Cảnh báo `WARN` của Nút biên `HX_20`

* **Hiện tượng:** Kiểm định tại [gis_inspection_notes.md](./gis_inspection_notes.md) báo `WARN` cho nút `HX_20` (`dist_center_m = 1.117,4 m` trong `hang_xanh_nodes.csv`, `1.122 m` theo Haversine) vượt ngưỡng bán kính $1.000\text{ m}$ từ tâm Hàng Xanh `(10.8012, 106.7114)`.
* **Nguyên nhân kỹ thuật:** Khi `OSMnx` truy vấn mạng lưới `network_type='drive'` với bán kính $1.000\text{ m}$, các đoạn đường có đầu mút nằm trong vùng $1.000\text{ m}$ (như `HX_17` tại `938,2 m` trên trục Xô Viết Nghệ Tĩnh) vẫn kéo theo nút cuối đoạn tiếp giáp (`HX_20` ở hướng Cầu Thị Nghè) qua cung `E_35` (`HX_17 → HX_20`, dài `200,51 m`).
* **Quyết định xử lý:** **Giữ nguyên `HX_20` (20 nút)** thay vì cắt bỏ để bảo toàn tính liên thông biên Nam của trục Xô Viết Nghệ Tĩnh và không làm thay đổi ma trận $W$ kích thước $20 \times 20$ đã tích hợp trong Dashboard `[D4]`; đồng thời ghi chú rõ `HX_20` là nút biên mở rộng (`1.117,4 m`) trong Chương 2 và Chương 3.

---

## 3. Kiểm chứng Luồng Một chiều & Cặp nút Đô thị Trọng điểm

### 3.1. Nhóm 9 cung một chiều (`bidirectional_pair = False`)
Đối chiếu trên [hang_xanh_gis_check.html](./hang_xanh_gis_check.html) và tổ chức giao thông thực tế khu vực Bình Thạnh:

| `edge_id` | Chiều cung | Tuyến đường (OSM) | Độ dài (m) | Cấp đường / Làn | Đánh giá hợp lý thực địa & vai trò đồ thị |
| :---: | :---: | :--- | :---: | :---: | :--- |
| `E_05` | `HX_01 → HX_11` | Cầu Sơn / Xô Viết Nghệ Tĩnh | `577,99` | `primary` · 3 làn | Hợp lý: nhánh Xô Viết Nghệ Tĩnh một chiều đi lên hướng Cầu Sơn / Ung Văn Khiêm |
| `E_27` | `HX_11 → HX_18` | Xô Viết Nghệ Tĩnh | `314,10` | `primary` · 3 làn | Hợp lý: nối tiếp dòng một chiều hướng ra Ung Văn Khiêm / Thanh Đa |
| `E_31` | `HX_14 → HX_04` | Đinh Bộ Lĩnh / Cầu Đinh Bộ Lĩnh | `594,79` | `primary` · 4 làn | Hợp lý: trục Đinh Bộ Lĩnh một chiều từ Cầu Đinh Bộ Lĩnh vào Hàng Xanh (`HX_14` có `in=0, out=1`) |
| `E_13` | `HX_04 → HX_03` | Đinh Bộ Lĩnh | `201,51` | `primary` · 4 làn | Hợp lý: tiếp nối từ ngã tư Bạch Đằng – Đinh Bộ Lĩnh về nút Điện Biên Phủ |
| `E_36` | `HX_18 → HX_15` | Ung Văn Khiêm | `491,21` | `secondary` · 2 làn | Phản ánh nút rẽ nhánh nối trục XVNT sang Nguyễn Gia Trí (D2) trên bản đồ rút gọn |
| `E_08` | `HX_02 → HX_08` | Điện Biên Phủ | `312,33` | `trunk` · 4 làn | Nhánh tách hướng Đông ra Cầu Văn Thánh 1 (phía trước giao cắt Nguyễn Gia Trí `HX_07`) |
| `E_19` | `HX_07 → HX_02` | Điện Biên Phủ | `214,70` | `trunk` · 4 làn | Luồng ngược hướng Tây từ nút Nguyễn Gia Trí về chân Cầu vượt Hàng Xanh |
| `E_21` | `HX_08 → HX_07` | Điện Biên Phủ | `81,64` | `trunk` · 4 làn | Đoạn nối ngắn dọc dải phân cách cứng từ khu vực Cầu Văn Thánh về nút Nguyễn Gia Trí |
| `E_35` | `HX_17 → HX_20` | Xô Viết Nghệ Tĩnh | `200,51` | `primary` · 2 làn | Hợp lý: nhánh một chiều trên XVNT hướng từ Hàng Xanh ra Thị Nghè (`HX_20` có `in=1, out=0`) |

### 3.2. Nhóm 14 cặp cung hai chiều (`bidirectional_pair = True`, 28 cung)
* **Đại lộ Điện Biên Phủ & Cầu vượt Hàng Xanh:** `HX_01 ↔ HX_02` (`204,86 / 229,88 m`), `HX_01 ↔ HX_03` (`238,66 / 242,43 m`), `HX_02 ↔ HX_03` (`506,84 / 487,20 m` trên cầu vượt), `HX_03 ↔ HX_16` (`704,41 / 725,01 m`), `HX_08 ↔ HX_09` (`119,18 / 121,25 m`), `HX_09 ↔ HX_19` (`405,50 / 376,26 m`).
* **Trục Bạch Đằng:** `HX_01 ↔ HX_04` (`358,33 / 358,57 m`), `HX_04 ↔ HX_06` (`113,98 / 114,17 m`), `HX_06 ↔ HX_13` (`404,66 / 404,80 m`).
* **Trục Xô Viết Nghệ Tĩnh (đoạn Nam Hàng Xanh):** `HX_01 ↔ HX_05` (`432,29 / 433,00 m`), `HX_05 ↔ HX_12` (`304,39 / 309,15 m`), `HX_12 ↔ HX_17` (`311,99 / 313,02 m`).
* **Trục Nguyễn Gia Trí (D2):** `HX_07 ↔ HX_10` (`378,60 / 378,60 m`, `oneway=False`), `HX_10 ↔ HX_15` (`370,31 / 370,59 m`, `oneway=False`).

> **Ghi chú kỹ thuật cho Case Study Chương 3:** Cạnh trong `hang_xanh_edges.csv` thể hiện kết nối rút gọn giữa trọng tâm cụm giao lộ nên hiển thị đường thẳng trên Folium; trong cặp nút `HX_02–HX_07–HX_08`, thực tế đoạn Điện Biên Phủ cho phép lưu thông hai chiều theo hai dải đường tách biệt có điểm quay đầu, dẫn tới chiều đi ra (`E_08`) đi thẳng từ `HX_02 → HX_08` còn chiều về (`E_21 → E_19`) đi qua nút giao Nguyễn Gia Trí `HX_07`. Đây là minh họa trực quan cho tính bất đối xứng $W_{ij} \neq W_{ji}$ của đồ thị có hướng.
