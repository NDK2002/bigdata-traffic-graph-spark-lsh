# Pipeline làm sạch GIGO bằng PySpark

Script `gigo_cleaning.py` nhận Parquet long-format theo [Data Contract K2](parquet_schema_contract.md), làm sạch trên Spark và ghi Parquet phân vùng theo tháng. Mặc định đầu vào là `data/interim/metr_la_sample.parquet`; đầu ra là `data/interim/metr_la_cleaned.parquet` để vectorizer K3/K7 tự ưu tiên sử dụng.

## Quy tắc làm sạch

| Trường hợp | Xử lý |
|---|---|
| `speed` bằng 0 | Xem là sentinel mất tín hiệu theo audit GIGO, chuyển thành giá trị thiếu. |
| `speed` null/NaN hoặc ngoài khoảng vật lý `(0, 80] mph` | Chuyển thành giá trị thiếu. |
| Khoảng thiếu nằm giữa hai mốc hợp lệ | Nội suy tuyến tính theo timestamp, chỉ khi có tối đa 3 điểm thiếu liên tiếp trên lưới 5 phút (hai mốc neo cách nhau tối đa 20 phút). |
| Khoảng thiếu ở đầu/cuối chuỗi, quá dài, hoặc đi qua chỗ hở DST | Không nội suy; loại hàng chưa khôi phục được khỏi bản sạch và ghi số lượng vào báo cáo JSON. |
| Ứng viên ngoại lai IQR | Tính riêng theo cảm biến và ghi số lượng. Mặc định giữ lại vì tốc độ thấp có thể là ùn tắc thật; dùng `--iqr-action interpolate` để coi các ứng viên này là thiếu và nội suy khi có đủ mốc neo. |

Quy tắc giới hạn nội suy ngăn việc nối hai điểm qua giờ bị thiếu 65 phút của PEMS-BAY khi chuyển DST. Timestamp giữ nguyên nhãn thời gian nguồn, kiểu `TIMESTAMP_NTZ`; script không gắn múi giờ hoặc dịch giờ.

## Chạy

Chạy tại thư mục gốc repo, trong môi trường đã cài các dependency ở `requirements.txt` và Java phù hợp với Spark:

> Trên Windows, Hadoop cần `winutils.exe` tương thích để Spark ghi Parquet. Nếu máy chưa cấu hình Hadoop native, chạy lệnh trong WSL/Linux hoặc Google Colab.

```powershell
python 02_pyspark_gigo/gigo_cleaning.py

python 02_pyspark_gigo/gigo_cleaning.py `
  --input data/interim/pems_bay_sample.parquet `
  --output data/interim/pems_bay_cleaned.parquet
```

Để nội suy cả ứng viên IQR:

```powershell
python 02_pyspark_gigo/gigo_cleaning.py `
  --input data/interim/metr_la_sample.parquet `
  --output data/interim/metr_la_cleaned_iqr_interpolated.parquet `
  --iqr-action interpolate
```

Parquet đầu ra giữ sáu cột Data Contract (`timestamp`, `sensor_id`, `speed`, `hour`, `day_of_week`, `year_month`), nén Snappy, timestamp microsecond và partition `year_month`. Script xác nhận schema và không còn speed null/NaN, bằng 0/âm hoặc vượt 80 mph. Báo cáo JSON ghi số hàng nguồn, sentinel, ngoại lai, ứng viên IQR, số điểm nội suy, số hàng bị loại, số hàng đầu ra và thời gian chạy.

Mặc định dùng số đo `speed` theo mph, không chuẩn hóa Min-Max/Z-score trong bản Parquet chuẩn này để giữ đơn vị vật lý và khoảng cách của benchmark K7 có thể diễn giải trực tiếp. Nếu cần scale cho mô hình khác, tạo đặc trưng riêng sau khi chốt cách so sánh giữa cảm biến.

## Dữ liệu sạch bàn giao trên Git

Hai bộ Parquet sạch `data/interim/metr_la_cleaned.parquet/` và `data/interim/pems_bay_cleaned.parquet/` được lưu trực tiếp trên Git cùng báo cáo `*_cleaned_gigo_report.json`. Sau khi lấy nhánh PR hoặc pull bản đã merge, Khang có thể dùng ngay cho K7. Tổng dung lượng Parquet khoảng 37,5 MB; các file CRC và `_SUCCESS` của Spark không cần đưa lên Git.

Để tái tạo từ nguồn, chạy K2 rồi pipeline GIGO; ví dụ METR-LA:

```powershell
python 01_data_ingestion/download_traffic_datasets.py
python 02_pyspark_gigo/csv_to_partitioned_parquet.py
python 02_pyspark_gigo/gigo_cleaning.py
```

Dữ liệu CSV thô, Parquet trung gian và các lần xuất thử khác vẫn nằm trong `.gitignore`; chỉ hai bản sạch bàn giao ở trên được cho phép lưu trong Git.
