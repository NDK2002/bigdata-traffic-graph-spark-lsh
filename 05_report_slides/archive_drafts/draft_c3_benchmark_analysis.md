# BẢN THẢO MỤC 3.3 – KỊCH BẢN 2: SO SÁNH HIỆU NĂNG PANDAS VÀ PYSPARK (1M → 17M DÒNG)

> **Phụ trách:** Vũ Văn Duy (`26410031`) · `[D5]`
> **Số liệu:** [`benchmark_results.csv`](../03_benchmarks_similarity/benchmark_results.csv), lần chạy `2befd6f5` (25/11/2026), tóm tắt trong [`benchmark_summary_pems_bay.md`](../03_benchmarks_similarity/benchmark_summary_pems_bay.md)
> **Mã nguồn:** [`benchmark_scaling_pandas_vs_spark.py`](../03_benchmarks_similarity/benchmark_scaling_pandas_vs_spark.py) `[D3]`, [`smoke_test_pandas_vs_spark.py`](../03_benchmarks_similarity/smoke_test_pandas_vs_spark.py) và [`benchmark_profiler.py`](../03_benchmarks_similarity/benchmark_profiler.py) `[D1]`
> **Ghi chú cho tổng biên tập:** phần này bổ sung phân tích cho Mục 3.3 hiện có. Số bảng và hình để dạng `3.x` để đánh lại khi ghép vào file Word. Số thập phân dùng dấu phẩy; dung lượng file Parquet tính theo MB (10⁶ byte), còn số đo RAM từ `psutil` dùng hệ nhị phân (1 MiB = 1024² byte, 1 GiB = 1024³ byte; viết gọn là MB/GB theo tên cột CSV).

---

## 3.3. Kịch bản 2: So sánh hiệu năng Pandas và PySpark

### 3.3.1. Mục đích

Kịch bản này kiểm tra ba điều:

1. Với lượng dữ liệu bao nhiêu thì PySpark bắt đầu chạy nhanh hơn Pandas?
2. Khi số dòng tăng, RAM của mỗi công cụ tăng như thế nào?
3. Nếu chỉ có một lượng RAM cố định, Pandas có chạy hết được toàn bộ dữ liệu không?

### 3.3.2. Cách thực hiện

**Dữ liệu.** Thực nghiệm dùng PEMS-BAY ở dạng Parquet do bước `[K2]` tạo ra: 325 cảm biến, mỗi cảm biến có 52.116 mốc đo 5 phút (01/01 – 30/06/2017), tổng cộng 16.937.700 dòng. Dữ liệu còn ở dạng thô, chưa qua bước làm sạch GIGO.

Từ bộ dữ liệu này cắt ra 4 lát cắt. Mỗi lát cắt lấy N dòng đầu tiên theo thời gian, nên là một khoảng thời gian liên tục của cả 325 cảm biến.

**Bảng 3.x – Các lát cắt dữ liệu**

| Lát cắt | Số dòng | Khoảng thời gian tương ứng | Dung lượng file Parquet |
|---|---:|---:|---:|
| 1M | 1.000.000 | khoảng 10,7 ngày | 1,55 MB |
| 5M | 5.000.000 | khoảng 53,4 ngày | 7,81 MB |
| 10M | 10.000.000 | khoảng 106,8 ngày | 15,67 MB |
| ~17M | 16.937.700 (toàn bộ) | 181 ngày | 26,63 MB |

**Ba tác vụ đo.** Mỗi tác vụ được tính thời gian từ lúc đọc file Parquet đến khi có kết quả.

- **Đọc + quét:** đọc dữ liệu, đếm số dòng và cộng tổng cột tốc độ `speed`.
- **GroupBy cảm biến × giờ:** bỏ các giá trị 0 (cảm biến mất tín hiệu), rồi tính tốc độ trung bình cho từng cảm biến theo từng giờ trong ngày. Kết quả luôn có 325 × 24 = 7.800 nhóm.
- **Rolling mean 60 phút:** với mỗi cảm biến, tính trung bình của 12 mốc gần nhất (12 × 5 phút = 60 phút), bỏ qua các giá trị 0. Tác vụ này phải chia dữ liệu theo cảm biến rồi sắp xếp theo thời gian, nên nặng nhất trong ba tác vụ.

Spark chỉ thực sự tính toán khi có lệnh yêu cầu kết quả. Vì vậy cuối mỗi tác vụ đều tính tổng số dòng và tổng giá trị kết quả. Hai con số này cũng được dùng để kiểm tra Pandas và PySpark có ra cùng kết quả hay không.

**Môi trường chạy.**

- Máy ảo Linux 4 CPU, 3,82 GB RAM.
- Python 3.10.12, pandas 2.3.3, PyArrow 25.0.1, PySpark 3.5.9, Java 11.
- PySpark chạy chế độ `local[*]`, tức chạy trên 1 máy và dùng cả 4 CPU, bộ nhớ driver 2 GB, cấu hình chung của nhóm `[K1]`.

**Cách đo.**

- Mỗi công cụ ở mỗi lát cắt chạy trong một tiến trình riêng, để bộ nhớ của lần trước không ảnh hưởng lần sau.
- Mỗi tác vụ chạy thử 1 lần (không tính), sau đó đo 5 lần và lấy giá trị ở giữa (trung vị).
- Thời gian khởi động Spark (trung bình khoảng 3,08 s) được đo riêng và không cộng vào thời gian tác vụ.
- RAM được đo bằng thư viện `psutil`, lấy mẫu mỗi 20 ms. Với PySpark, số RAM gồm cả tiến trình Python và tiến trình Java (JVM) của Spark.
- Mỗi lần chạy được phép dùng tối đa 3.200 MB RAM. Vượt mức này thì dừng và ghi trạng thái `mem_limit`.

### 3.3.3. Kết quả

Ở tất cả các lần đo, Pandas và PySpark cho cùng kết quả: số dòng và số nhóm giống hệt nhau, tổng giá trị chỉ lệch ở khoảng chữ số thứ 13 do làm tròn số thực. Vì vậy phần so sánh dưới đây chỉ xét thời gian và RAM.

**Bảng 3.x – Thời gian chạy (giây, trung vị của 5 lần đo)**

| Số dòng | Tác vụ | Pandas | PySpark | Speedup (Pandas / PySpark) |
|---:|---|---:|---:|---:|
| 1.000.000 | Đọc + quét | 0,016 | 0,127 | 0,12 |
| 1.000.000 | GroupBy cảm biến × giờ | 0,049 | 0,192 | 0,26 |
| 1.000.000 | Rolling mean 60 phút | 0,206 | 0,374 | 0,55 |
| 5.000.000 | Đọc + quét | 0,065 | 0,123 | 0,53 |
| 5.000.000 | GroupBy cảm biến × giờ | 0,210 | 0,269 | 0,78 |
| 5.000.000 | Rolling mean 60 phút | 1,134 | 1,450 | 0,78 |
| 10.000.000 | Đọc + quét | 0,125 | 0,126 | 0,99 |
| 10.000.000 | GroupBy cảm biến × giờ | 0,417 | 0,298 | 1,40 |
| 10.000.000 | Rolling mean 60 phút | 2,506 | 2,435 | 1,03 |
| 16.937.700 | Đọc + quét | 0,199 | 0,155 | 1,29 |
| 16.937.700 | GroupBy cảm biến × giờ | 0,837 | 0,498 | 1,68 |
| 16.937.700 | Rolling mean 60 phút | dừng (`mem_limit`) | 4,180 | — |

Speedup lớn hơn 1 nghĩa là PySpark nhanh hơn Pandas.

**Bảng 3.x – RAM cao nhất khi chạy (MB, trung vị của 5 lần đo)**

| Số dòng | Tác vụ | Pandas | PySpark |
|---:|---|---:|---:|
| 1.000.000 | Đọc + quét | 228 | 527 |
| 1.000.000 | GroupBy cảm biến × giờ | 292 | 655 |
| 1.000.000 | Rolling mean 60 phút | 386 | 827 |
| 5.000.000 | Đọc + quét | 576 | 527 |
| 5.000.000 | GroupBy cảm biến × giờ | 773 | 893 |
| 5.000.000 | Rolling mean 60 phút | 1.123 | 1.161 |
| 10.000.000 | Đọc + quét | 839 | 549 |
| 10.000.000 | GroupBy cảm biến × giờ | 1.371 | 993 |
| 10.000.000 | Rolling mean 60 phút | 2.154 | 1.638 |
| 16.937.700 | Đọc + quét | 1.343 | 566 |
| 16.937.700 | GroupBy cảm biến × giờ | 2.450 | 1.153 |
| 16.937.700 | Rolling mean 60 phút | ≥ 3.216,8 (bị dừng) | 2.185 |

![Hình 3.x – Thời gian chạy theo số dòng](../03_benchmarks_similarity/figures/benchmark_pems_bay_wall_time.png)

*Hình 3.x – Thời gian chạy theo số dòng. Vạch dọc là khoảng chênh giữa lần nhanh nhất và chậm nhất trong 5 lần đo. Dấu ✕ là lần chạy bị dừng.*

![Hình 3.x – RAM cao nhất theo số dòng](../03_benchmarks_similarity/figures/benchmark_pems_bay_peak_ram.png)

*Hình 3.x – RAM cao nhất theo số dòng. Đường nét đứt là mức giới hạn 3.200 MB.*

![Hình 3.x – Speedup của PySpark so với Pandas](../03_benchmarks_similarity/figures/benchmark_pems_bay_speedup.png)

*Hình 3.x – Speedup của PySpark so với Pandas theo số dòng.*

### 3.3.4. Nhận xét

**a) Dữ liệu nhỏ thì Pandas nhanh hơn.**
Ở 1M dòng, Pandas nhanh hơn PySpark khoảng 2 đến 8 lần tùy tác vụ. Điều đáng chú ý là thời gian đọc + quét của PySpark gần như không đổi, chỉ từ 0,12 đến 0,16 s dù dữ liệu tăng từ 1M lên 17M dòng. Phần lớn khoảng thời gian này là chi phí cố định mỗi lần Spark chạy một lệnh: lập kế hoạch thực thi, chia việc cho các CPU và đọc thông tin file. Khi dữ liệu nhỏ, chi phí cố định này lớn hơn chính phần tính toán, nên Spark chậm hơn. Điều này khớp với phần lý thuyết về Stage và Task ở Mục 2.1.2.

**b) Khoảng 10M dòng thì hai công cụ gần ngang nhau.**
Ở 5M dòng, Pandas vẫn nhanh hơn ở cả ba tác vụ. Đến 10M dòng, đọc + quét và rolling gần như hòa (speedup 0,99 và 1,03), còn GroupBy thì PySpark đã nhanh hơn 1,40 lần. Như vậy điểm hai công cụ ngang nhau nằm trong khoảng 5M đến 10M dòng, tùy tác vụ.

**c) Ở ~17M dòng, PySpark nhanh hơn nhưng không chênh nhiều.**
PySpark nhanh hơn 1,29 lần ở đọc + quét và 1,68 lần ở GroupBy. Một lý do là PySpark dùng cả 4 CPU, còn các phép tính của Pandas (GroupBy, sắp xếp, rolling) chỉ chạy đơn luồng trên 1 CPU. Mức chênh này chưa lớn vì thực nghiệm chỉ chạy trên một máy 4 CPU. Ưu điểm chạy trên nhiều máy của Spark chưa được thể hiện ở đây.

**d) Với rolling ở ~17M dòng, Pandas hết RAM.**
Đây là kết quả quan trọng nhất của kịch bản. RAM của Pandas khi chạy rolling tăng khá đều theo số dòng: 386 MB ở 1M, 1.123 MB ở 5M, 2.154 MB ở 10M, tức khoảng 200 MB cho mỗi triệu dòng. Nếu tiếp tục tăng theo nhịp đó thì ở 17M dòng sẽ cần khoảng 3,5 GB, vượt mức giới hạn 3,2 GB. Thực tế Pandas bị dừng khi RAM lên tới 3.216,8 MB. Ở lần chạy trước (`53585bbd`) trên cùng máy, tác vụ này cũng bị hệ điều hành tự dừng ở khoảng 3,1 GB, nên kết quả có thể lặp lại.

Nguyên nhân là Pandas phải giữ toàn bộ dữ liệu trong RAM, cộng thêm bản sao khi sắp xếp và cột kết quả mới. PySpark xử lý dữ liệu theo từng phần (partition), và bộ nhớ Java bị giới hạn ở 2 GB theo cấu hình, nên RAM tăng chậm hơn nhiều. PySpark vẫn chạy xong trong 4,180 s và dùng 2.185 MB.

Cũng cần nói rõ: về thời gian, rolling của hai công cụ ở 10M dòng gần bằng nhau (2,51 s và 2,44 s). Vậy ở ~17M dòng, Pandas thua vì không đủ RAM chứ không phải vì chạy chậm hơn.

**e) RAM của PySpark tăng chậm hơn Pandas.**
Ở 1M dòng, PySpark tốn RAM hơn Pandas khoảng 2 lần, vì ngay sau khi khởi động, Spark (gồm cả Java) đã chiếm khoảng 420–440 MB. Nhưng RAM của Pandas tăng nhanh hơn nhiều theo số dòng. Đến ~17M dòng, Pandas cần nhiều RAM hơn PySpark khoảng 2,1 đến 2,4 lần ở hai tác vụ mà cả hai cùng chạy xong.

Riêng với đọc + quét, phép so sánh RAM chưa thật sự cân bằng. PySpark chỉ đọc đúng cột `speed` cần dùng: định dạng Parquet lưu theo cột nên Spark bỏ qua được các cột không dùng. Còn script Pandas đọc cả 3 cột rồi mới cộng. Vì vậy RAM đọc + quét của PySpark gần như không đổi (527–566 MB), còn Pandas tăng theo số dòng. Lần chạy sau nên cho Pandas đọc riêng cột `speed` để so sánh công bằng hơn.

**f) Kết quả đo có dao động.**
Với những tác vụ chạy dưới 0,5 s, thời gian của PySpark giữa 5 lần đo chênh nhau khá nhiều, có trường hợp tới 57%. Với rolling từ 10M dòng trở lên, mức chênh chỉ còn khoảng 15% với PySpark và 5% với Pandas. Vì vậy ở dữ liệu nhỏ nên xem xu hướng chung hơn là từng con số.

**g) Ảnh hưởng của việc tinh chỉnh Spark.**
Theo khảo sát `[K4]` của Khang ([Hướng dẫn tối ưu Spark và lát cắt](../02_pyspark_gigo/Hướng%20dẫn%20tối%20ưu%20Spark%20và%20lát%20cắt.md), mục 3), cấu hình Spark đã tinh chỉnh chỉ làm thời gian GroupBy và rolling thay đổi khoảng 0,92 đến 1,18 lần so với cấu hình dùng ở đây. Vì vậy các nhận xét trên không thay đổi.

### 3.3.5. Hạn chế

- Chỉ chạy trên một máy 4 CPU, chưa thử Spark trên nhiều máy.
- Mức giới hạn 3.200 MB phụ thuộc máy thử nghiệm. Máy có nhiều RAM hơn thì Pandas sẽ chạy được dữ liệu lớn hơn. Tuy vậy RAM của Pandas tăng theo số dòng, nên với dữ liệu đủ lớn vẫn sẽ gặp giới hạn.
- Thời gian khởi động Spark (khoảng 3,08 s) không được tính. Nếu chỉ chạy một lệnh duy nhất rồi tắt, cộng thêm thời gian này thì PySpark chậm hơn Pandas ở mọi tác vụ đã chạy xong. Spark chỉ có lợi khi chạy nhiều lệnh trong cùng một phiên, hoặc khi dữ liệu quá lớn so với RAM.
- RAM của Pandas có thể bị tính cao hơn thực tế một chút. Các lần đo chạy nối tiếp trong cùng một tiến trình, và Python không phải lúc nào cũng trả lại RAM ngay sau mỗi lần.
- Ở tác vụ đọc + quét, Pandas đọc cả 3 cột còn PySpark chỉ đọc cột `speed` (xem mục e).
- Dữ liệu chưa qua làm sạch GIGO, và mới đo 3 tác vụ, chưa có phép nối (join) bảng.

### 3.3.6. Tóm tắt

- Đến 5M dòng: Pandas nhanh hơn vì Spark mất chi phí cố định khoảng 0,12 s cho mỗi lệnh.
- Khoảng 5M đến 10M dòng: hai công cụ gần ngang nhau. Ở ~17M dòng, PySpark nhanh hơn 1,29 lần (đọc) và 1,68 lần (GroupBy).
- Khác biệt rõ nhất là RAM. Pandas tăng khoảng 200 MB cho mỗi triệu dòng ở tác vụ rolling và bị dừng ở ~17M dòng, còn PySpark chạy xong với 2.185 MB.
- Hai công cụ luôn cho cùng kết quả. Với dữ liệu giao thông của đề tài, PySpark phù hợp hơn khi dữ liệu lớn hơn RAM máy, còn với dữ liệu nhỏ thì Pandas đơn giản và nhanh hơn.
