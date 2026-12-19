# Xác nhận Cổng A — Phạm Thành Trung, 11/12/2026

Đối chiếu độc lập trên toàn bộ hai Parquet nguồn `[T1]` và hai Parquet sạch đã bàn giao trong PR #12, sau khi đồng bộ `origin/main` tại `6ceecbd`. Kết quả: **đạt Cổng A về dữ liệu, nguồn gốc khoảng thiếu và điều kiện cửa sổ K7**. Không cần chạy lại pipeline làm sạch hoặc benchmark của Khang.

## Kết quả đối chiếu

| Chỉ tiêu | METR-LA | PEMS-BAY |
| :--- | ---: | ---: |
| Hàng nguồn | 7.094.304 | 16.937.700 |
| Hàng sạch | 6.543.256 | 16.937.179 |
| Cảm biến | 207 | 325 |
| Nội suy | 24.254 số 0 | 521 số 0 + 347 điểm >80 mph |
| Bị loại | 551.048 số 0 | 521 điểm >80 mph |
| Timestamp trùng / lệch lưới | 0 / 0 | 0 / 0 |
| Khoảng hở trong chuỗi sạch | 11.016 | 393 |
| Mốc thiếu nội bộ | 549.235 | 4.421 |
| Hàng bị loại ngoài biên chuỗi sạch | 1.813 | 0 |
| Mốc đã thiếu ở nguồn trong biên sạch | 0 | 3.900 do DST |
| Cửa sổ raw hợp lệ, stride=1 | 6.275.355 | 16.924.298 |
| Cửa sổ sạch hợp lệ, stride=1 | 6.426.241 | 16.929.304 |
| Phục hồi / mất so với raw hợp lệ | +150.886 / 0 | +6.252 / −1.246 |
| Thay đổi ròng | +150.886 | +5.006 |

Các tổng số hàng, cảm biến, nội suy và bị loại khớp hai báo cáo `*_cleaned_gigo_report.json`. Với METR-LA: `549.235 + 1.813 = 551.048`. Với PEMS-BAY: `3.900 + 521 = 4.421`; toàn bộ 3.900 mốc thiếu gốc nằm trong `12/03/2017 02:00–02:55` (12 mốc × 325 cảm biến). Đây là nhãn thời gian nguồn, không đổi múi giờ.

## Cách kiểm chứng và điều kiện bàn giao

Script [verify_gate_a.py](verify_gate_a.py) đọc các cột `sensor_id`, `timestamp`, `speed`; kiểm tra timestamp microsecond không gắn múi giờ, khóa duy nhất và từng timestamp nằm trên lưới 5 phút. Theo từng cảm biến, script đối chiếu lại hàm `update_sensor` của [gap_origin_audit.py](gap_origin_audit.py), đồng thời tự tính mốc neo hợp lệ và kết quả nội suy tuyến tính. Toàn bộ hàng giữ/loại phải khớp chính sách tối đa ba bước thiếu, hai mốc neo cách nhau tối đa 20 phút; tốc độ sau nội suy phải khớp trong sai số tuyệt đối `1e-9`. Không có hàng hợp lệ bị thay giá trị hoặc timestamp mới được tạo.

Đếm cửa sổ theo **12 hàng trên cùng cảm biến**, loại cửa sổ có null/NaN hoặc số 0 như K7. Script kiểm tra từng bước thời gian trong cửa sổ và đối chiếu với điều kiện `end_ts − start_ts == 55 phút` trong `sliding_windows`. Hai cách cho cùng kết quả trên toàn bộ dữ liệu. Kết luận này dựa trên việc đã xác nhận không trùng và không lệch lưới; chỉ kiểm tra hai đầu sẽ không đủ cho đầu vào tùy ý chưa qua các kiểm tra đó.

Do đó, **không có cửa sổ hợp lệ nào bắc qua gap hoặc DST**. Bản sạch vẫn có khoảng hở; không mô tả là chuỗi đầy đủ liên tục. Raw mặc định chỉ loại null/NaN/số 0 ở bước tạo cửa sổ; không tự bổ sung ngưỡng >80 mph cho raw vì sẽ làm đổi baseline đã đo của Khang.

## Bằng chứng và tái lập

- [summary.json](evidence_gate_a/summary.json): tổng hợp và SHA-256 của từng Parquet nguồn, part-file sạch và báo cáo GIGO.
- [metr_la_per_sensor.csv](evidence_gate_a/metr_la_per_sensor.csv): 207 cảm biến.
- [pems_bay_per_sensor.csv](evidence_gate_a/pems_bay_per_sensor.csv): 325 cảm biến.

Chạy từ gốc repo bằng Python 3.11, có `pandas`, `numpy`, `pyarrow`; không cần Spark/Java. Parquet sạch có trên Git; nguồn `[T1]` tạo bằng `01_data_ingestion/convert_traffic_to_parquet.py` từ CSV cùng nguồn đã mô tả trong `GIGO.md`. Đối chiếu SHA-256 nếu dùng lại bản nguồn khác máy.

```powershell
python -m unittest discover -s 02_pyspark_gigo -p test_verify_gate_a.py -v
python -m unittest discover -s 02_pyspark_gigo -p test_gap_origin_audit.py -v
python 02_pyspark_gigo/verify_gate_a.py --output-dir data/interim/gate_a_recheck
```

Thư mục đầu ra phải chưa tồn tại. Lượt kiểm chứng gốc của Trung dùng Python 3.11.9, pandas 3.1.2, NumPy 2.4.6, PyArrow 26.0.1 trên Windows. Sau bản vá hậu-merge PR #16 (`11–12/12/2026`), `verify_gate_a.py` tương thích Python 3.10+ (thay `hashlib.file_digest`), giữ nguyên mọi kiểm tra bất biến kể cả dưới `python -O`, bổ sung cờ `--metr-raw`/`--pems-raw` (hỗ trợ tái lập trực tiếp từ Parquet `[K2]`), sửa biên kiểm tra DST theo `[ct[0], ct[-1]]`, kiểm chứng đủ 6 cột Data Contract (`hour`, `day_of_week`, `year_month`) và chặn giá trị `±Inf` không bị đếm vào ngoại lai vật lý, đạt 9/9 unit test (`test_verify_gate_a.py`) cùng 3/3 unit test (`test_gap_origin_audit.py`).

Phạm vi xác nhận là dữ liệu GIGO và tính hợp lệ/số lượng cửa sổ đầu vào K7. Không chạy lại đo latency/recall quy mô lớn hoặc phép ghép cặp 10K ngày 06/12; các kết quả đó giữ nguồn và giới hạn đã ghi trong Chương 3. Nhóm vẫn cần nghiệm thu Dashboard, review chung 14–15/12 và chuẩn bị video Tuần 9.
