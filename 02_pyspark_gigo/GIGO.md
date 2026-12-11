# Pipeline làm sạch GIGO bằng PySpark

Script `gigo_cleaning.py` nhận Parquet long-format có `timestamp` kiểu `TIMESTAMP_NTZ` (bản 6 cột theo [Data Contract K2](parquet_schema_contract.md) hoặc bản 3 cột của `[T1]`), làm sạch trên Spark và ghi Parquet phân vùng theo tháng. Mặc định đầu vào là `data/interim/metr_la_sample.parquet`; đầu ra là `data/interim/metr_la_cleaned.parquet` để vectorizer K3/K7 tự ưu tiên sử dụng. Nguồn có `timestamp` kiểu khác bị từ chối *trước* khi ghi, nên không ghi đè `--output`.

## Quy tắc làm sạch

| Trường hợp | Xử lý |
|---|---|
| `speed` bằng 0 | Xem là sentinel mất tín hiệu theo audit GIGO, chuyển thành giá trị thiếu. |
| `speed` null/NaN hoặc ngoài khoảng vật lý `(0, 80] mph` | Chuyển thành giá trị thiếu. |
| Khoảng thiếu nằm giữa hai mốc hợp lệ | Nội suy tuyến tính theo timestamp, chỉ khi có tối đa 3 điểm thiếu liên tiếp trên lưới 5 phút (hai mốc neo cách nhau tối đa 20 phút). |
| Khoảng thiếu ở đầu/cuối chuỗi, quá dài, hoặc đi qua chỗ hở DST | Không nội suy; loại hàng chưa khôi phục được khỏi bản sạch và ghi số lượng vào báo cáo JSON. |
| Ứng viên ngoại lai IQR | Tính riêng theo cảm biến và ghi số lượng. Mặc định giữ lại vì tốc độ thấp có thể là ùn tắc thật; dùng `--iqr-action interpolate` để coi các ứng viên này là thiếu và nội suy khi có đủ mốc neo. |

Quy tắc giới hạn nội suy ngăn việc nối hai điểm qua giờ bị thiếu 65 phút của PEMS-BAY khi chuyển DST. Timestamp giữ nguyên nhãn thời gian nguồn, kiểu `TIMESTAMP_NTZ`; script không gắn múi giờ hoặc dịch giờ.

> **Lưu ý: bản sạch không còn lưới 5 phút liên tục.** Các hàng không nội suy được bị *loại* (không giữ `speed = null`), nên mỗi cảm biến có thể có chỗ hở. Bước sau không được giả định "N hàng liên tiếp = N × 5 phút": vectorizer `[K3]` đã kiểm tra `end_ts − start_ts = (window − 1) × 5 phút` nên vẫn đúng; phép đếm hoặc nối theo bước chỉ số cần tự kiểm tra khoảng cách timestamp.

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

Parquet đầu ra giữ sáu cột Data Contract (`timestamp`, `sensor_id`, `speed`, `hour`, `day_of_week`, `year_month`), nén Snappy, timestamp microsecond và partition `year_month`. Script xác nhận schema và không còn speed null/NaN, bằng 0/âm hoặc vượt 80 mph. Báo cáo JSON ghi số hàng nguồn, sentinel, ngoại lai, ứng viên IQR, số điểm nội suy, số hàng bị loại, số hàng đầu ra và thời gian chạy. Đường dẫn trong báo cáo ghi tương đối với gốc repo (không lộ thư mục máy cá nhân).

Các kiểm tra an toàn trước khi ghi (`write.mode("overwrite")` xóa thư mục đích trước khi ghi):

- `--output` không được trùng hoặc nằm trong `--input`, và `--input` không được nằm trong `--output` (vd `--output data/interim` sẽ xóa luôn nguồn);
- `--report` không được nằm trong `--input` hay `--output`;
- `--output` là URI từ xa (`hdfs://`, `s3a://`) thì phải truyền `--report` là đường dẫn JSON cục bộ.

Mặc định dùng số đo `speed` theo mph, không chuẩn hóa Min-Max/Z-score trong bản Parquet chuẩn này để giữ đơn vị vật lý và khoảng cách của benchmark K7 có thể diễn giải trực tiếp. Nếu cần scale cho mô hình khác, tạo đặc trưng riêng sau khi chốt cách so sánh giữa cảm biến.

## Dữ liệu sạch bàn giao trên Git

Hai bộ Parquet sạch `data/interim/metr_la_cleaned.parquet/` và `data/interim/pems_bay_cleaned.parquet/` được lưu trực tiếp trên Git cùng báo cáo `*_cleaned_gigo_report.json`. Đây là **ngoại lệ có chủ đích** của quy tắc 6 trong Data Contract (không commit Parquet), để K7 dùng ngay mà không phải cài Spark/Hadoop. Tổng dung lượng Parquet `37,55 MB` (`35,81 MiB`: METR-LA 4 file, PEMS-BAY 6 file); các file CRC và `_SUCCESS` của Spark không đưa lên Git. Chạy lại pipeline sẽ sinh tên part-file mới; khi cập nhật bản bàn giao cần xóa part-file cũ khỏi Git (`git rm -r --cached data/interim/*_cleaned.parquet`) rồi thêm lại.

Hai bản bàn giao hiện tại được tạo từ Parquet 3 cột của `[T1]` (`data/interim/metr-la.parquet`, `data/interim/pems-bay.parquet`, sinh bằng [convert_traffic_to_parquet.py](../01_data_ingestion/convert_traffic_to_parquet.py)), cùng giá trị `speed` và nhãn thời gian với Parquet `[K2]`; đầu ra vẫn đủ 6 cột Data Contract.

| Bộ dữ liệu | Hàng nguồn | Sentinel `0` | Ngoại lai vật lý | Bất thường | Nội suy được | Bị loại | Hàng đầu ra |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| METR-LA | `7.094.304` | `575.302` | `0` | `575.302` | `24.254` | `551.048` | `6.543.256` |
| PEMS-BAY | `16.937.700` | `521` | `868` | `1.389` | `868` | `521` | `16.937.179` |

Với PEMS-BAY, số điểm nội suy được (`868`) và bị loại (`521`) cộng lại đúng bằng `1.389` điểm bất thường. [Kiểm chứng Cổng A ngày 11/12](Xac_nhan_Cong_A_2026-12-11.md) đối chiếu trực tiếp nguồn/sạch xác nhận: nội suy toàn bộ `521` sentinel và `347` điểm `>80 mph`; loại `521` điểm `>80 mph` còn lại. JSON GIGO ban đầu chỉ ghi tổng, bảng theo cảm biến và mã SHA-256 nằm trong báo cáo Cổng A.

Để tái tạo từ nguồn, chạy K2 rồi pipeline GIGO; ví dụ METR-LA:

```powershell
python 01_data_ingestion/download_traffic_datasets.py
python 02_pyspark_gigo/csv_to_partitioned_parquet.py
python 02_pyspark_gigo/gigo_cleaning.py
```

Dữ liệu CSV thô, Parquet trung gian và các lần xuất thử khác vẫn nằm trong `.gitignore`; chỉ hai bản sạch bàn giao ở trên được cho phép lưu trong Git.
