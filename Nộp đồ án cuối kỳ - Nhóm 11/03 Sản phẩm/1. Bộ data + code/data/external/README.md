# Dữ liệu ngoài (External Data)

Các tệp dữ liệu ngoài phục vụ trực tiếp cho các script tiền xử lý và Web Dashboard đã được đặt đồng vị trí trong `../code/01_data_ingestion/` để đảm bảo tương thích với đường dẫn mặc định và không trùng lặp bản sao trong gói nộp:

- **Open-Meteo (thời tiết Hàng Xanh, 90 ngày):** `../code/01_data_ingestion/open_meteo_hcm_sample.csv`
- **OpenStreetMap / OSMnx (đồ thị Hàng Xanh 20 nút, 37 cạnh):** `../code/01_data_ingestion/hang_xanh.graphml`, `hang_xanh_nodes.csv`, `hang_xanh_edges.csv`, `hang_xanh_adjacency_binary.csv`, `hang_xanh_adjacency_gaussian.csv`
- **Tọa độ cảm biến METR-LA (DCRNN):** `../code/01_data_ingestion/graph_sensor_locations.csv`

Xem chi tiết nguồn, giấy phép và quy tắc ghép dữ liệu tại `../code/01_data_ingestion/data_sources.md`.
