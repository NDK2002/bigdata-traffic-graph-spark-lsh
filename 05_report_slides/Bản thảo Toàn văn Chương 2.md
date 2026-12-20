# CHƯƠNG 2. PHƯƠNG PHÁP ÁP DỤNG CHO BÀI TOÁN
## HẠ TẦNG PHÂN TÁN SPARK–PARQUET, TIỀN XỬ LÝ GIGO, ĐỒ THỊ $G=(V,E,W)$, TÌM KIẾM LÁNG GIỀNG LSH/ANN VÀ HỒI QUY OLS

> **Tổng biên tập Chương 2 (`[H9b]`):** Trần Hoàng Hôn (`26410046`)  
> **Đóng góp thành phần:**  
> • Mục **2.1 & 2.4:** Nguyễn Duy Khang (`26410055`, từ [draft_c2_spark_lsh_math.md](./draft_c2_spark_lsh_math.md) `[K5]`, bổ sung phần IVF/PQ)  
> • Mục **2.3:** Trần Hoàng Hôn (`26410046`, từ [Bản thảo Chương 2 Đồ thị G V E W.md](./Bản%20thảo%20Chương%202%20Đồ%20thị%20G%20V%20E%20W.md), đồng bộ 20 nút Hàng Xanh)  
> • Mục **2.2 & 2.5:** Trần Hoàng Hôn (`26410046`) — khung toán học GIGO & OLS (sẵn sàng cập nhật bổ sung thống kê sau làm sạch từ `[T6]`)  
> **Mục tiêu dung lượng:** $> 13$ trang khi nạp vào [Khung Báo cáo Đồ án Phân tích dữ liệu lớn.docx](../Khung%20Báo%20cáo%20Đồ%20án%20Phân%20tích%20dữ%20liệu%20lớn.docx).

---

Chương 2 trình bày toàn bộ cơ sở lý thuyết, kiến trúc kỹ thuật và mô hình toán học làm nền tảng cho pipeline xử lý dữ liệu lớn giao thông đồ thị không–thời gian của đề tài, gồm 5 trụ cột liên hoàn: (1) kiến trúc lưu trữ cột và tính toán phân tán **Apache Spark – Parquet**; (2) nguyên lý **GIGO** và các phép toán tiền xử lý chuỗi thời gian; (3) biểu diễn mạng lưới đường bộ dạng **đồ thị có hướng trọng số Gaussian** $G=(V,E,W)$; (4) cơ sở toán học bài toán **tìm kiếm láng giềng quy mô lớn** (**Exact KNN vs. LSH vs. ANN FAISS**); và (5) mô hình **hồi quy tuyến tính OLS** kèm nguyên tắc đồng bộ không–thời gian.

---

## 2.1. KIẾN TRÚC TÍNH TOÁN PHÂN TÁN APACHE SPARK VÀ ĐỊNH DẠNG LƯU TRỮ CỘT PARQUET

### 2.1.1. Từ mô hình MapReduce đến mô hình tính toán trong bộ nhớ

Mô hình **MapReduce** (Dean & Ghemawat [6]) biểu diễn một phép tính phân tán thành hai hàm do người dùng định nghĩa:

$$\text{map}: (k_1, v_1) \rightarrow \text{list}(k_2, v_2), \qquad \text{reduce}: (k_2, \text{list}(v_2)) \rightarrow \text{list}(v_3)$$

Giữa hai pha là bước **Shuffle & Sort**: mọi cặp trung gian có cùng khóa $k_2$ được băm về cùng một tác vụ *reduce*. Hệ thống lưu trữ đi kèm, **HDFS**, chia tệp thành các khối cố định (mặc định $128\ \text{MB}$), nhân bản mỗi khối $3$ lần trên các *DataNode* và để *NameNode* quản lý siêu dữ liệu; bộ lập lịch ưu tiên chạy tác vụ *map* ngay trên nút đang giữ khối dữ liệu (*data locality*).

Hạn chế cốt lõi của MapReduce đối với bài toán của đề tài là **mọi kết quả trung gian giữa hai job đều được ghi xuống đĩa phân tán**. Một pipeline gồm nhiều bước nối tiếp — đọc dữ liệu thô, xoay trục (*unpivot*) ma trận thời gian × cảm biến, làm sạch GIGO, tính cửa sổ trượt, băm LSH, sẽ trở thành một chuỗi job, mỗi job trả giá một lần ghi và một lần đọc lại toàn bộ dữ liệu. Với các thuật toán lặp hoặc truy vấn tương tác, chi phí I/O này áp đảo chi phí tính toán.

**Apache Spark** (Zaharia et al. [2], [7]) giải quyết hạn chế trên bằng trừu tượng **RDD** (*Resilient Distributed Dataset*): một tập hợp bất biến, được phân hoạch thành các *partition* trên nhiều nút, và có thể được giữ lại trong bộ nhớ để tái sử dụng giữa các phép tính. Một RDD không lưu bản sao dữ liệu để chịu lỗi; thay vào đó nó ghi nhớ **dòng dõi** (*lineage*), tức chuỗi phép biến đổi đã tạo ra nó. Khi một partition bị mất, Spark chỉ tính lại đúng partition đó từ dòng dõi.

### 2.1.2. Đồ thị thực thi DAG, phụ thuộc hẹp/rộng và ranh giới Stage

Các phép toán Spark chia thành hai nhóm:
* **Biến đổi** (*transformations*: `select`, `where`, `groupBy`, `join`, …) chỉ được ghi nhận, không thực thi ngay, theo cơ chế **đánh giá lười** (*lazy evaluation*).
* **Hành động** (*actions*: `count`, `collect`, `write`, …) kích hoạt việc thực thi toàn bộ chuỗi biến đổi phía trước.

Khi một hành động được gọi, *DAGScheduler* dựng **đồ thị có hướng không chu trình** (*Directed Acyclic Graph – DAG*) của các RDD và phân loại từng cạnh phụ thuộc:
* **Phụ thuộc hẹp** (*narrow dependency*): mỗi partition cha được dùng bởi tối đa một partition con (ví dụ `map`, `filter`). Các phép này được **gộp ống** (*pipelining*) trong cùng một tác vụ, không cần trao đổi dữ liệu qua mạng.
* **Phụ thuộc rộng** (*wide dependency*): một partition con cần dữ liệu từ nhiều partition cha (ví dụ `groupByKey`, `join` không đồng phân hoạch, `Window.partitionBy`). Đây là điểm phải **shuffle**.

DAG được cắt thành các **Stage** tại mỗi ranh giới shuffle; mỗi Stage gồm $P$ tác vụ (*task*) song song, với $P$ là số partition. Nếu bỏ qua chi phí lập lịch, thời gian của một Stage được chặn bởi tác vụ chậm nhất:

$$T_{\text{stage}} \approx \max_{1 \le p \le P} \left( T_{\text{read}}^{(p)} + T_{\text{compute}}^{(p)} + T_{\text{write}}^{(p)} \right)$$

Biểu thức này giải thích hai hiện tượng quan sát được trong thực nghiệm của đề tài: (i) với dữ liệu nhỏ, chi phí khởi động JVM và lập lịch tác vụ chiếm phần lớn thời gian nên Spark chậm hơn Pandas; (ii) khi dữ liệu bị **lệch** (*data skew*) — một partition lớn hơn hẳn các partition khác — thời gian Stage tăng theo partition lớn nhất chứ không theo trung bình.

**Áp dụng trong đề tài: vectorizer cửa sổ trượt.** Phép tính cửa sổ trượt của `[K3]` dùng hàm cửa sổ Spark SQL:

```python
w = Window.partitionBy("sensor_id").orderBy("timestamp").rowsBetween(-11, 0)
F.collect_list("speed").over(w)
```

`partitionBy("sensor_id")` sinh **một** lần shuffle băm theo mã cảm biến (phụ thuộc rộng), sau đó mỗi partition được sắp xếp cục bộ theo `timestamp` và khung $12$ dòng được trượt tuần tự (phụ thuộc hẹp). Vì `METR-LA` có $207$ cảm biến với số mốc bằng nhau ($34.272$ mốc), dữ liệu sau shuffle phân bố đều giữa các partition, tránh được hiện tượng lệch.

### 2.1.3. Spark SQL, DataFrame và bộ tối ưu hóa Catalyst

Từ Spark 2.x, giao diện chính là **DataFrame** — tập dữ liệu phân tán có lược đồ (*schema*), được tối ưu bởi **Catalyst** (Armbrust et al. [8]). Catalyst biểu diễn truy vấn dưới dạng cây và áp dụng các quy tắc biến đổi cây qua bốn pha:
1. **Phân tích** (*Analysis*): phân giải tên cột, kiểu dữ liệu dựa trên *catalog*, tạo kế hoạch logic đã phân giải.
2. **Tối ưu kế hoạch logic** (*Logical Optimization*): các quy tắc dựa trên luật như **đẩy vị từ xuống** (*predicate pushdown*), **cắt tỉa cột** (*column pruning*), gộp hằng số (*constant folding*), rút gọn biểu thức boolean.
3. **Lập kế hoạch vật lý** (*Physical Planning*): sinh nhiều kế hoạch vật lý và chọn theo mô hình chi phí, ví dụ chọn *Broadcast Hash Join* khi một bảng nhỏ hơn ngưỡng `spark.sql.autoBroadcastJoinThreshold`, ngược lại dùng *Sort-Merge Join*.
4. **Sinh mã** (*Code Generation*): biên dịch kế hoạch vật lý thành bytecode JVM.

Trong pipeline của đề tài, truy vấn đọc một tháng dữ liệu `spark.read.parquet(".../metr_la_sample.parquet").where("year_month = '2012-05'").select("sensor_id", "speed")` được Catalyst chuyển thành kế hoạch vật lý có `PartitionFilters: [year_month = 2012-05]` (chỉ mở thư mục của tháng 5) và `ReadSchema` chỉ gồm hai cột `sensor_id`, `speed` (bỏ qua các cột còn lại ngay ở tầng đọc tệp). Ngoài ra, từ Spark 3.x, cơ chế **Adaptive Query Execution (AQE)** tự động thu thập thống kê kích thước thực tế sau mỗi shuffle để gộp các partition nhỏ (`coalescePartitions`) dựa trên ngưỡng `advisoryPartitionSizeInBytes` (`16m` trong cấu hình tinh chỉnh `[K4]`).

### 2.1.4. Động cơ thực thi Tungsten và truyền tải Apache Arrow

**Tungsten** là tầng thực thi của Spark SQL, tập trung vào hiệu quả sử dụng CPU và bộ nhớ thay vì I/O:
* **Quản lý bộ nhớ nhị phân tường minh:** các bản ghi được lưu ở định dạng nhị phân nhỏ gọn (`UnsafeRow`) trong vùng nhớ do Spark tự quản lý (có thể ngoài heap JVM), tránh chi phí đối tượng Java và áp lực bộ gom rác (*garbage collector*).
* **Tính toán thân thiện bộ nhớ đệm** (*cache-aware computation*): cấu trúc dữ liệu cho sắp xếp và băm được thiết kế để truy cập tuần tự, tận dụng bộ nhớ đệm CPU.
* **Sinh mã toàn Stage** (*Whole-Stage Code Generation*): theo mô hình *produce/consume* của Neumann [9], chuỗi toán tử liền nhau trong một Stage (ví dụ `Scan → Filter → Project → HashAggregate`) được gộp thành **một hàm Java duy nhất** với vòng lặp chặt, loại bỏ lời gọi hàm ảo giữa các toán tử của mô hình *Volcano iterator* truyền thống.
* **Đọc Parquet vector hóa:** bộ đọc Parquet trả về các lô cột (*ColumnarBatch*) thay vì từng dòng, phù hợp với cách Parquet lưu dữ liệu.

**Arrow và ranh giới Python–JVM.** Khi dữ liệu đi qua ranh giới giữa JVM và Python (`toPandas`, `createDataFrame` từ Pandas), Spark dùng định dạng cột **Apache Arrow** để chuyển theo lô, tránh tuần tự hóa từng dòng bằng `pickle`. Cấu hình môi trường của đề tài (`[K1]`, `[K4]`) bật Arrow và **tắt cơ chế tự quay về đường chậm** (`spark.sql.execution.arrow.pyspark.fallback.enabled=false`) để mọi lỗi tương thích Arrow lộ ra ngay thay vì âm thầm làm chậm pipeline; đồng thời chuyển dữ liệu quy mô triệu vector về Python qua **Parquet trung gian** nhằm tách mức tiêu thụ RAM khỏi heap JVM (giảm đỉnh RAM cả cây từ `6.265 MB` xuống `3.422 MB` trên `METR-LA` 6,28M vector và giúp xuất thành công 16,92M vector `PEMS-BAY` mà `toPandas()` bị `OutOfMemoryError`).

### 2.1.5. Định dạng lưu trữ cột Parquet và nén Snappy

**Parquet** là định dạng lưu trữ cột lai (*hybrid columnar*) kế thừa mô hình mã hóa dữ liệu lồng nhau của Dremel [10]. Một tệp Parquet được tổ chức theo cấu trúc: *Row Group* (thường 128 MB) $\to$ *Column Chunk* theo từng cột $\to$ *Page* dữ liệu + *Footer* lưu lược đồ và thống kê `min/max/null_count`.

Parquet có năm đặc tính phù hợp với bài toán chuỗi thời gian giao thông:
1. **Cắt tỉa cột (*Column Pruning*):** truy vấn chỉ cần $p$ trong $C$ cột thì chỉ đọc các *column chunk* tương ứng, giảm I/O theo tỷ lệ $\approx p/C$ so với định dạng dòng (CSV).
2. **Bỏ qua nhóm dòng (*Row-group Skipping*):** vị từ `speed > 60` được đối chiếu với cặp $(\min, \max)$ ở footer để bỏ qua cả khối dữ liệu không thỏa mãn mà không giải nén.
3. **Phân vùng thư mục kiểu Hive (*Partition Pruning*):** lưu theo thư mục `year_month=YYYY-MM/` cho phép loại bỏ các tháng không nằm trong truy vấn ngay từ bước lập kế hoạch.
4. **Mã hóa theo cột:** các giá trị cùng kiểu và miền nằm liền kề giúp **mã hóa từ điển** (*dictionary encoding*), **mã hóa độ dài loạt** (*Run-Length Encoding – RLE*) và đóng gói bit (*bit-packing*) đạt tỷ lệ nén cao. Cột `sensor_id` của `METR-LA` chỉ có $207$ giá trị phân biệt nên chỉ tốn $\lceil \log_2 207 \rceil = 8\text{ bit}$ cho mỗi mã từ điển.
5. **Nén Snappy:** thuộc họ LZ77, ưu tiên tốc độ giải nén rất nhanh hơn là tỷ lệ nén cực đại, phù hợp cho workload phân tích đọc nhiều lần.

**Liên hệ Data Contract của đề tài (`[K2]`).** Dữ liệu dạng dài (*long-format*) gồm 6 cột (`timestamp`, `sensor_id`, `speed`, `hour`, `day_of_week`, `year_month`) được sắp xếp theo thứ tự $(\text{timestamp}, \text{sensor\_id})$: mỗi mốc thời gian lặp lại thành một loạt $207$ dòng liên tiếp nên RLE nén cột `timestamp` cực kỳ hiệu quả. Thực nghiệm đo được `METR-LA` giảm từ CSV $69{,}4\ \text{MB}$ xuống Parquet $9{,}8\ \text{MB}$ (**$7{,}1\times$**), `PEMS-BAY` từ $81{,}7\ \text{MB}$ xuống $25{,}4\ \text{MB}$ (**$3{,}2\times$**). Phép thử đảo thứ tự sắp xếp thành $(\text{sensor\_id}, \text{timestamp})$ làm tệp `METR-LA` phình lên $20{,}9\ \text{MB}$, xác nhận tầm quan trọng của thứ tự dòng đối với mã hóa cột. Ngoài ra, cột thời gian bắt buộc lưu chuẩn `TIMESTAMP(MICROS, isAdjustedToUTC=false)` (`TIMESTAMP_NTZ`) vì Spark 3.5 không đọc được `TIMESTAMP(NANOS)` mặc định của PyArrow và không được tự ý dịch múi giờ nhãn nguồn.

---

## 2.2. NGUYÊN LÝ GIGO VÀ CƠ SỞ TOÁN HỌC TIỀN XỬ LÝ CHUỖI THỜI GIAN GIAO THÔNG

### 2.2.1. Bài toán dữ liệu rác trong cảm biến giao thông và nguyên lý GIGO

Theo nguyên lý **GIGO (*Garbage In, Garbage Out*)**, mọi phân tích thống kê, thước đo khoảng cách hay thuật toán tìm kiếm láng giềng sẽ cho kết quả sai lệch nghiêm trọng nếu dữ liệu đầu vào còn chứa sai số hệ thống. Trong mạng lưới cảm biến giao thông vòng từ (*loop detectors*), dữ liệu thô $s_i(t)$ thường gặp ba loại khuyết tật điển hình:

1. **Giá trị `0.0` giả mạo (*Zero Sentinel*):** Khi trạm thu phát mất điện, đứt đường truyền hoặc bảo trì đồng bộ, phần cứng ghi giá trị mặc định `0.0` thay vì `NaN`. Kiểm toán của nhóm tại [gigo_audit_report.md](../01_data_ingestion/gigo_audit_report.md) chỉ ra trên `METR-LA` ($7.094.304$ ô) có tới **$575.302$ ô mang giá trị `0.0` (chiếm $8{,}1094\%$)**, trong đó có những thời điểm toàn bộ $207$ cảm biến cùng báo `0.0` và các cảm biến lỗi cục bộ như mã `718076` lên tới $20{,}10\%$ giá trị `0.0`. Trong khi đó, `PEMS-BAY` ($16.937.700$ ô) sạch hơn nhiều với chỉ **$521$ ô `0.0` ($0{,}0031\%$)**.
2. **Giá trị khuyết thực (`NaN` / `±Inf`) và lỗi lưới thời gian:** Dù số lượng `NaN` trong các tệp CSV nguồn bằng `0`, việc dịch giờ mùa hè (DST) trên `PEMS-BAY` tạo ra các khoảng hở trên lưới thời gian $\Delta = 5\text{ phút}$ cần được phát hiện rõ khi trích xuất cửa sổ trượt.
3. **Ngoại lai vật lý (*Physical Outliers*) và ngoại lai phân bố:** Giá trị âm ($s < 0$) hoặc vượt ngưỡng vật lý tối đa của đường cao tốc ($s > 80\text{ mph}$). Trên `PEMS-BAY`, kiểm toán phát hiện **$868$ quan sát vượt ngưỡng vật lý ($0{,}0051\%$)**, trong khi `METR-LA` có $0$ ngoại lai vật lý.

### 2.2.2. Nội suy tuyến tính có chặn và kiểm soát khoảng thiếu

Với chuỗi thời gian trên lưới $\Delta = 5\text{ phút}$, xóa hàng có thể tạo khoảng hở. Bộ sinh cửa sổ phải kiểm tra **12 mốc cùng cảm biến, không trùng/lệch lưới và hai đầu cách nhau 55 phút**; chỉ lấy 12 hàng kề nhau theo chỉ số có thể tạo cửa sổ bắc qua gap.

Pipeline GIGO đánh dấu `0.0`, null/NaN và tốc độ ngoài `(0, 80] mph` thành thiếu, sau đó nội suy tuyến tính theo timestamp riêng cho từng `sensor_id`. Chỉ khôi phục khi có đủ hai mốc neo hợp lệ, khoảng neo là bội số của 5 phút và không quá 20 phút, tương ứng tối đa ba điểm thiếu. Timestamp giữ nguyên nhãn nguồn; không tự tạo thêm hàng.

Giả sử cảm biến $v_i$ có hai giá trị quan sát hợp lệ gần nhất tại hai mốc $t_a < t < t_b$ với độ dài khoảng khuyết $m = \frac{t_b - t_a}{\Delta} - 1$. Khi $m \le M_{\max}$ (giới hạn cửa sổ nội suy nhằm tránh suy diễn đường thẳng qua đoạn mất tín hiệu dài hàng giờ), giá trị nội suy tại mốc $t$ là:

$$\hat{s}_i(t) = s_i(t_a) + \frac{t - t_a}{t_b - t_a}\big(s_i(t_b) - s_i(t_a)\big)$$

Đặt $M_{\max}=3$. Hàng không khôi phục được ở đầu/cuối hoặc khoảng dài bị loại và được ghi vào `unresolved_count`; không điền tiến/lùi hoặc trung vị. Bước nhảy DST `01:55 → 03:00` của PEMS-BAY dài 65 phút không đủ điều kiện nội suy. Bản sạch vẫn có gap; bước vector hóa kiểm tra thời gian để loại cửa sổ bắc qua gap/DST. [Cổng A](../02_pyspark_gigo/Xac_nhan_Cong_A_2026-12-11.md) xác nhận cách xử lý này trên toàn bộ dữ liệu.

### 2.2.3. Phát hiện ngoại lai bằng ngưỡng vật lý và Khoảng tứ phân vị (IQR)

Để tách biệt **nhiễu cảm biến** khỏi **hiện tượng ùn tắc thật**, quy trình GIGO phân biệt hai tầng kiểm tra:

* **Tầng 1, ngưỡng vật lý tuyệt đối:** Mọi quan sát vi phạm $0 < s_i(t) \le s_{\max}$ (với $s_{\max} = 80\text{ mph} \approx 128{,}7\text{ km/h}$ trên cao tốc Mỹ) chắc chắn là lỗi đo lường hoặc sentinel và phải bị loại khỏi phân bố tham chiếu trước khi tính thống kê.
* **Tầng 2, hàng rào IQR (*Interquartile Range*):** Trên tập vận tốc hữu hạn hợp lệ $(0, 80]\text{ mph}$, tính tứ phân vị thứ nhất $Q_1$, thứ ba $Q_3$ và độ trải giữa $\text{IQR} = Q_3 - Q_1$:

$$\text{Fence}_{\text{low}} = Q_1 - 1{,}5 \cdot \text{IQR}, \qquad \text{Fence}_{\text{high}} = Q_3 + 1{,}5 \cdot \text{IQR}$$

Kiểm toán mô tả `[T3]` tính IQR **gộp toàn tập**. Trên `METR-LA`, $Q_1 = 57{,}125\text{ mph}$, $Q_3 = 66{,}500\text{ mph}$, $\text{IQR} = 9{,}375\text{ mph}$, hàng rào $[43{,}0625;\ 80{,}5625]\text{ mph}$, có $781.075$ ứng viên ($11{,}98\%$ quan sát hợp lệ). Trên `PEMS-BAY`, $Q_1 = 62{,}1\text{ mph}$, $Q_3 = 67{,}5\text{ mph}$, hàng rào $[54{,}0;\ 75{,}6]\text{ mph}$, có $1.536.246$ ứng viên ($9{,}07\%$). Pipeline GIGO dùng `percentile_approx` để tính phân vị **riêng từng cảm biến trước nội suy**. Hai báo cáo JSON ghi `595.057` ứng viên trên METR-LA và `1.632.935` trên PEMS-BAY `[OK-MAIN]`. Chế độ `flag` giữ các quan sát này.

**Nguyên tắc bảo toàn tín hiệu ùn tắc:** Trong dữ liệu giao thông, các điểm có $0 < s_i(t) < Q_1 - 1{,}5\cdot\text{IQR}$ (chẳng hạn kẹt xe còn $10\text{–}30\text{ mph}$) **không phải lúc nào cũng là rác** mà phần lớn phản ánh chính trạng thái tắc đường giờ cao điểm, là đối tượng trọng tâm cần truy vấn tương đồng. Vì vậy, cờ IQR được dùng như **cảnh báo kiểm toán** để rà soát đột biến bất thường chứ **không xóa tự động** dữ liệu ùn tắc thật.

### 2.2.4. Chuẩn hóa thang đo đa biến (Min-Max Scaling & Z-score Standardization)

Khi đưa vào các mô hình so sánh khoảng cách hoặc kết hợp nhiều biến khác đơn vị (vận tốc mph, lượng mưa mm/h, độ ẩm \%), cần chuẩn hóa thang đo để tránh biến có biên độ lớn lấn át hàm khoảng cách:

* **Min-Max Scaling:** Ánh xạ về đoạn $[0, 1]$, bảo toàn hình dạng phân phối gốc nhưng nhạy cảm với ngoại lai cực trị:
  $$x' = \frac{x - x_{\min}}{x_{\max} - x_{\min}}$$
* **Z-score Standardization:** Đưa biến về kỳ vọng $0$ và phương sai đơn vị, phù hợp cho phân tích hồi quy và đối chiếu độ lệch chuẩn:
  $$z = \frac{x - \mu}{\sigma}$$

Lưu ý: Đối với bài toán đối chứng tìm kiếm tương đồng ở Mục 2.4 trên một đại lượng đồng nhất là vận tốc 12 chiều (mph), nhóm giữ nguyên thang đo vật lý gốc (chỉ trừ vector trung bình $\boldsymbol{\mu}$ trước khi lập chỉ mục FAISS để ổn định số học `float32`, không thay đổi khoảng cách Euclid giữa các cặp vector).

---

## 2.3. BIỂU DIỄN ĐỒ THỊ KHÔNG–THỜI GIAN $G = (V, E, W)$ VÀ MA TRẬN TRỌNG SỐ GAUSSIAN

### 2.3.1. Bối cảnh và động lực toán học

Trong các hệ thống phân tích dữ liệu giao thông thông minh, dữ liệu tốc độ không tồn tại độc lập ở các điểm rời rạc trên không gian Euclid mà bị ràng buộc chặt chẽ bởi cấu trúc liên kết vật lý của mạng lưới đường bộ (*road network topology*). Nếu bỏ qua cấu trúc topo này, phân tích chuỗi thời gian đơn biến sẽ bỏ sót ba quy luật vật lý:
1. **Tính định hướng và bất đối xứng (*Directed Asymmetry*):** Đường một chiều và dải phân cách cứng khiến ùn tắc ở hạ lưu lan ngược về thượng lưu nhưng không nhất thiết tác động sang chiều ngược lại.
2. **Khoảng cách mạng lưới so với đường chim bay:** Hai vị trí gần nhau theo khoảng cách Haversine (ví dụ hai bên kênh rạch hoặc chân cầu vượt) có thể đòi hỏi quãng đường vòng rất xa mới kết nối được bằng phương tiện.
3. **Phân rã tương quan theo không gian (*Spatial Correlation Decay*):** Theo Định luật thứ nhất của Địa lý học Tobler, mức độ ảnh hưởng giữa hai nút giao giảm nhanh theo khoảng cách di chuyển trên mạng lưới.

### 2.3.2. Định nghĩa đồ thị $G = (V, E, W)$ và khoảng cách Dijkstra

Mạng lưới giao thông đô thị được mô hình hóa thành **đồ thị có hướng có trọng số** $G = (V, E, W)$:
* **Tập đỉnh $V = \{v_1, \dots, v_N\}$:** Với `METR-LA` gồm $N = 207$ cảm biến; với `PEMS-BAY` gồm $N = 325$ cảm biến; với Case Study cụm Ngã tư Hàng Xanh (TP.HCM) gồm **$N = 20$ nút giao trọng điểm (`HX_01`–`HX_20`)**.
* **Tập cung có hướng $E \subseteq V \times V$:** Cung $e_{ij} = (v_i, v_j) \in E$ tồn tại khi có dòng xe lưu thông hợp pháp trực tiếp từ $v_i$ đến $v_j$. Tuyến hai chiều được biểu diễn bằng hai cung đối ngẫu $(v_i, v_j)$ và $(v_j, v_i)$. Trên cụm Hàng Xanh, đồ thị rút gọn có **$|E| = 37$ cung có hướng** (gồm $14$ cặp hai chiều tương ứng $28$ cung và $9$ cung một chiều).
* **Khoảng cách mạng lưới Dijkstra:** Khoảng cách di chuyển ngắn nhất từ $v_i$ đến $v_j$ được tính bằng giải thuật Dijkstra trên độ dài cạnh vật lý (mét) đã chiếu sang hệ tọa độ phẳng **UTM Zone 48N (`EPSG:32648`)**:

$$\text{dist}(v_i, v_j) = \begin{cases} \min\limits_{p \in \mathcal{P}(v_i, v_j)} \sum\limits_{e \in p} \text{length}(e), & \text{nếu tồn tại đường đi từ } v_i \to v_j \\ +\infty, & \text{nếu không liên thông} \end{cases}$$

Nhìn chung $\text{dist}(v_i, v_j) \neq \text{dist}(v_j, v_i)$ do ảnh hưởng của đường một chiều và phân luồng cầu vượt.

### 2.3.3. Thiết kế ma trận trọng số Gaussian với ngưỡng cắt ($\kappa, \epsilon$)

Kế thừa chuẩn mực của DCRNN (Li et al. [1]) và các kiến trúc đồ thị không–thời gian hiện đại, trọng số không gian $W_{ij}$ giữa hai nút $v_i, v_j$ được xác định qua hàm nhân Gaussian ngưỡng cắt:

$$W_{ij} = \begin{cases} 1{,}0, & \text{nếu } i = j \\ \exp\left(-\dfrac{\text{dist}(v_i, v_j)^2}{\sigma^2}\right), & \text{nếu } i \neq j,\ \text{dist}(v_i, v_j) \le \kappa \ \text{và}\ \exp\left(-\dfrac{\text{dist}(v_i, v_j)^2}{\sigma^2}\right) \ge \epsilon \\ 0{,}0, & \text{ngược lại} \end{cases}$$

Các siêu tham số được xác định khách quan như sau:
1. **Băng thông $\sigma$:** Là độ lệch chuẩn mẫu của tập tất cả các khoảng cách mạng lưới hữu hạn khác $0$, $P = \{(v_i, v_j) \in V \times V \mid i \neq j,\ \text{dist}(v_i, v_j) < \infty\}$:
   $$\sigma = \sqrt{\frac{1}{|P|} \sum_{(v_i, v_j) \in P} \big(\text{dist}(v_i, v_j) - \mu_{\text{dist}}\big)^2}$$
   Trên đồ thị Hàng Xanh, thống kê thực tế qua $|P| = 343$ cặp đường đi liên thông hữu hạn cho $\mu_{\text{dist}} = 1.257{,}44\text{ m}$ và **$\sigma = 626{,}83\text{ m}$**.
2. **Bán kính cắt vật lý $\kappa = 1.000\text{ m}$** và **ngưỡng thưa hóa $\epsilon = 0{,}1$:** Loại bỏ các liên kết quá yếu ($< 0{,}1$) để chuyển $W$ thành ma trận thưa, giảm bộ nhớ và triệt tiêu nhiễu tương quan xa.

### 2.3.4. Kết quả trích xuất thực địa cụm Ngã tư Hàng Xanh (TP.HCM)

Bằng script [extract_hang_xanh_graph.py](../01_data_ingestion/extract_hang_xanh_graph.py) sử dụng thư viện `OSMnx` (Boeing [5]), nhóm quét quanh tâm Ngã tư Hàng Xanh `(10.8012, 106.7114)` với bán kính $1.000\text{ m}$ bao phủ $6$ trục đường huyết mạch (*Xô Viết Nghệ Tĩnh, Đinh Bộ Lĩnh, Bạch Đằng, Điện Biên Phủ, Nguyễn Gia Trí, Ung Văn Khiêm*) cùng các cầu vượt/cầu nối (*Cầu vượt Hàng Xanh, Cầu Đinh Bộ Lĩnh, Cầu Sơn, Cầu Văn Thánh 1*). Sau bước lọc cấp đường chính, gộp cụm giao lộ (`tolerance=30m`, `merge_dist=65m`) và rút gọn cạnh tách đôi, đồ thị thu được gồm **20 nút (`HX_01`–`HX_20`) và 37 cạnh (`E_01`–`E_37`)** (Bảng 2.1). Lưu ý riêng nút biên `HX_20` trên trục Xô Viết Nghệ Tĩnh nằm ở khoảng cách `1.117,4 m` do kéo theo từ nút cuối đoạn `HX_17 → HX_20` (`E_35`), được giữ nguyên để bảo toàn tính liên thông hành lang phía Nam.

*Bảng 2.1: Danh mục 20 nút giao trọng điểm cụm Hàng Xanh trích xuất từ [hang_xanh_nodes.csv](../01_data_ingestion/hang_xanh_nodes.csv).*

| Mã nút | Tọa độ (Vĩ độ, Kinh độ) | Các trục đường giao cắt chính | Bậc (`in/out`) | Khoảng cách tâm (m) |
| :---: | :---: | :--- | :---: | :---: |
| `HX_01` | `10.801603, 106.711366` | Điện Biên Phủ \| Bạch Đằng \| XVNT \| Cầu Sơn | $4 / 5$ | `44,7` |
| `HX_02` | `10.801380, 106.713300` | Cầu vượt Hàng Xanh \| Điện Biên Phủ | $3 / 3$ | `208,8` |
| `HX_03` | `10.801059, 106.709259` | Đinh Bộ Lĩnh \| Điện Biên Phủ \| Cầu vượt Hàng Xanh | $4 / 3$ | `234,7` |
| `HX_04` | `10.802984, 106.709374` | Đinh Bộ Lĩnh / Cầu Đinh Bộ Lĩnh \| Bạch Đằng | $3 / 3$ | `296,7` |
| `HX_05` | `10.797919, 106.710895` | Xô Viết Nghệ Tĩnh | $2 / 2$ | `367,1` |
| `HX_06` | `10.803061, 106.708427` | Bạch Đằng | $2 / 2$ | `384,8` |
| `HX_07` | `10.801015, 106.715132` | Nguyễn Gia Trí \| Điện Biên Phủ | $2 / 2$ | `408,7` |
| `HX_08` | `10.800665, 106.715680` | Điện Biên Phủ \| Cầu Văn Thánh 1 | $2 / 2$ | `471,8` |
| `HX_09` | `10.800225, 106.716685` | Điện Biên Phủ \| Cầu Văn Thánh 1 | $2 / 2$ | `588,0` |
| `HX_10` | `10.804326, 106.715886` | Nguyễn Gia Trí | $2 / 2$ | `600,2` |
| `HX_11` | `10.806824, 106.711564` | Cầu Sơn / Xô Viết Nghệ Tĩnh | $1 / 1$ | `622,4` |
| `HX_12` | `10.795451, 106.709931` | Xô Viết Nghệ Tĩnh | $2 / 2$ | `655,9` |
| `HX_13` | `10.803327, 106.704822` | Bạch Đằng | $1 / 1$ | `756,9` |
| `HX_14` | `10.808347, 106.709284` | Đinh Bộ Lĩnh / Cầu Đinh Bộ Lĩnh *(cửa ngõ đi vào)* | $0 / 1$ | `823,8` |
| `HX_15` | `10.807596, 106.716359` | Nguyễn Gia Trí \| Ung Văn Khiêm | $2 / 1$ | `891,5` |
| `HX_16` | `10.797312, 106.704242` | Điện Biên Phủ | $1 / 1$ | `893,1` |
| `HX_17` | `10.793405, 106.708020` | Xô Viết Nghệ Tĩnh | $1 / 2$ | `938,2` |
| `HX_18` | `10.809741, 106.712401` | Xô Viết Nghệ Tĩnh \| Ung Văn Khiêm | $1 / 1$ | `951,1` |
| `HX_19` | `10.798529, 106.719770` | Điện Biên Phủ | $1 / 1$ | `961,9` |
| `HX_20` | `10.792216, 106.706729` | Xô Viết Nghệ Tĩnh *(nút biên hướng Thị Nghè)* | $1 / 0$ | `1117,4` |

Ma trận trọng số $W \in [0, 1]^{20 \times 20}$ xuất tại [hang_xanh_adjacency_gaussian.csv](../01_data_ingestion/hang_xanh_adjacency_gaussian.csv) có **135/400 ô khác 0** (mật độ $33{,}8\%$, độ thưa $66{,}2\%$), đường chéo $W_{ii} = 1{,}0$ và thể hiện rõ tính bất đối xứng: chẳng hạn $W_{\text{HX\_01}, \text{HX\_02}} = 0{,}8987$ khác $W_{\text{HX\_02}, \text{HX\_01}} = 0{,}8742$ do chênh lệch độ dài hai chiều đường quanh vòng xoay Hàng Xanh. Ma trận $W$ cũng là cơ sở tính toán **Laplacian đồ thị chuẩn hóa** $L = I_N - D^{-1/2}WD^{-1/2}$ ($D_{ii} = \sum_j W_{ij}$) cho các bài toán khuếch tán không gian và làm bộ lọc ràng buộc không gian cho tìm kiếm tương đồng.

---

## 2.4. CƠ SỞ TOÁN HỌC CỦA BÀI TOÁN TÌM KIẾM LÁNG GIỀNG GẦN NHẤT: KNN VÉT CẠN, LSH VÀ ANN FAISS

### 2.4.1. Phát biểu bài toán trên vector cửa sổ trượt

Gọi $s_i(t)$ là vận tốc trung bình $5$ phút (mph) của cảm biến $v_i \in V$ tại mốc $t$, với bước lưới $\Delta = 5$ phút. **Vector cửa sổ trượt** độ dài $w$ kết thúc tại $t$ được định nghĩa:

$$\mathbf{x}_{i,t} = \big( s_i(t - (w-1)\Delta),\ \dots,\ s_i(t - \Delta),\ s_i(t) \big) \in \mathbb{R}^{w}$$

Đề tài chọn $w = 12$ (một giờ quan sát), tức $d = 12$ chiều. Một cửa sổ chỉ hợp lệ khi đủ $w$ giá trị không rỗng, trải đúng $(w-1)\Delta = 55$ phút (loại cửa sổ đi qua chỗ hở thời gian, ví dụ giờ DST bị thiếu của `PEMS-BAY`) và, khi dùng dữ liệu chưa làm sạch, không chứa giá trị cảm biến mất tín hiệu $0{,}0$. Cửa sổ được lấy theo bước $\text{stride}$ mốc: với $\text{stride} = w$ các cửa sổ không chồng lấn (`523.899` vector trên `METR-LA`, `1.410.954` vector trên `PEMS-BAY`), còn với $\text{stride} = 1$ thu được quy mô triệu vector (`6.275.355` vector trên `METR-LA`, `16.924.298` vector trên `PEMS-BAY`).

Cho tập dữ liệu $\mathcal{D} = \{\mathbf{x}_1, \dots, \mathbf{x}_N\} \subset \mathbb{R}^d$ và vector truy vấn $\mathbf{q}$, bài toán **$k$ láng giềng gần nhất** (*k-Nearest Neighbors – KNN*) tìm tập $\mathcal{N}_k(\mathbf{q}) \subset \mathcal{D}$ gồm $k$ phần tử có khoảng cách Euclid nhỏ nhất $\|\mathbf{x} - \mathbf{q}\|_2 = \sqrt{\sum_{j=1}^{d} (x_j - q_j)^2}$. Đề tài dùng Euclid trên vận tốc thô vì **mức** vận tốc (ùn tắc $20\text{ mph}$ khác hẳn thông thoáng $65\text{ mph}$) mang thông tin nghiệp vụ, trong khi Cosine ($\|\hat{\mathbf{x}} - \hat{\mathbf{q}}\|_2^2 = 2 - 2\cos\theta$) chỉ so sánh hình dạng chuỗi.

### 2.4.2. Exact KNN vét cạn: độ phức tạp và lưu ý số học

Thuật toán vét cạn tính khoảng cách từ $\mathbf{q}$ tới mọi $\mathbf{x} \in \mathcal{D}$ rồi chọn $k$ giá trị nhỏ nhất bằng hàng đợi ưu tiên:

$$T_{\text{exact}}(N, d, k) = \mathcal{O}(N \cdot d + N \log k), \qquad M_{\text{exact}} = \mathcal{O}(N \cdot d)$$

Khi áp dụng cho toàn bộ tập dữ liệu theo cặp (*all-pairs*), độ phức tạp tăng thành $\mathcal{O}(N^2 \cdot d)$, tạo nút thắt tính toán không thể đáp ứng truy vấn trực tuyến. Ngoài ra, trong phép nhân ma trận BLAS của `IndexFlatL2` (`float32`), khai triển $\|\mathbf{x} - \mathbf{q}\|^2 = \|\mathbf{x}\|^2 + \|\mathbf{q}\|^2 - 2\,\mathbf{x}^{\top}\mathbf{q}$ gây **triệt tiêu số học** (*catastrophic cancellation*): với vận tốc $\approx 58\text{ mph}$ × $12$ chiều ($\|\mathbf{x}\|^2 \approx 4\times 10^4$), sai số bình phương khoảng cách cỡ $\delta \approx 2{,}4\times 10^{-3}\text{ mph}^2$, đủ đảo thứ tự các láng giềng sát nhau (chẳng hạn `IndexFlatL2` trên `PEMS-BAY` 1,41M chỉ đạt recall@10 $= 0{,}995$). Đề tài khắc phục triệt để bằng cách: (i) tính *ground truth* bằng vét cạn `float64`; (ii) trừ vector trung bình $\boldsymbol{\mu}$ trước khi lập chỉ mục FAISS; và (iii) lấy $4k$ ứng viên từ `IndexFlatL2` rồi tính lại bằng `float64` (`refine_fp64`).

### 2.4.3. Băm nhạy cảm vị trí (LSH): định nghĩa và định lý khuếch đại

**Định nghĩa (Indyk & Motwani [3]).** Họ hàm băm $\mathcal{H} = \{h: \mathbb{R}^d \to U\}$ là **$(r_1, r_2, p_1, p_2)$-nhạy cảm** với $r_1 < r_2$ và $p_1 > p_2$ nếu với mọi $\mathbf{x}, \mathbf{y} \in \mathbb{R}^d$:

$$\|\mathbf{x} - \mathbf{y}\| \le r_1 \ \Rightarrow\ \Pr_{h \in \mathcal{H}}[h(\mathbf{x}) = h(\mathbf{y})] \ge p_1; \qquad \|\mathbf{x} - \mathbf{y}\| \ge r_2 \ \Rightarrow\ \Pr_{h \in \mathcal{H}}[h(\mathbf{x}) = h(\mathbf{y})] \le p_2$$

Để nới rộng khoảng cách giữa $p_1$ và $p_2$, LSH kết hợp **khuếch đại AND** ($K$ hàm băm ghép thành một khóa, xác suất đụng độ $p^K$) và **khuếch đại OR** ($L$ bảng băm độc lập, xác suất trở thành ứng viên là $P_{\text{cand}}(p) = 1 - (1 - p^K)^L$, Gionis et al. [11]). Theo định lý Indyk & Motwani [3], đặt $\rho = \frac{\ln(1/p_1)}{\ln(1/p_2)} < 1$, $K = \log_{1/p_2} N$ và $L = N^\rho$, độ phức tạp truy vấn giảm xuống **dưới tuyến tính** $\mathcal{O}(d \cdot N^\rho \log_{1/p_2} N)$ với họ chiếu ngẫu nhiên $p$-ổn định.

### 2.4.4. Họ hàm băm $p$-ổn định, SimHash và đặc tả Spark `BucketedRandomProjectionLSH`

* **Chiếu ngẫu nhiên $p$-ổn định cho $L_2$ (Datar et al. [12]):** Chọn $\mathbf{a} \sim \mathcal{N}(0, I_d)$, độ rộng thùng $r > 0$ và $b \sim \mathcal{U}[0, r)$:
  $$h_{\mathbf{a}, b}(\mathbf{x}) = \left\lfloor \frac{\mathbf{a}^{\top}\mathbf{x} + b}{r} \right\rfloor$$
  Xác suất đụng độ giảm đơn điệu theo khoảng cách $D = \|\mathbf{x} - \mathbf{y}\|$:
  $$p(D) = 1 - 2\,\Phi\!\left(-\frac{r}{D}\right) - \frac{2}{\sqrt{2\pi}\,(r/D)}\left(1 - e^{-\frac{(r/D)^2}{2}}\right)$$
* **Siêu phẳng ngẫu nhiên cho Cosine (SimHash, Charikar [13]):** $h_{\mathbf{a}}(\mathbf{x}) = \operatorname{sign}(\mathbf{a}^{\top}\mathbf{x})$ cho $\Pr[h_{\mathbf{a}}(\mathbf{x}) = h_{\mathbf{a}}(\mathbf{y})] = 1 - \theta(\mathbf{x}, \mathbf{y})/\pi$.
* **Cài đặt `BucketedRandomProjectionLSH` của Spark MLlib:** Spark chuẩn hóa vector chiếu $\mathbf{v}_j = \mathbf{g}_j / \|\mathbf{g}_j\|$, bỏ độ lệch $b$, và **chỉ dùng khuếch đại OR ($K=1$)** với $L$ bảng (`numHashTables`). Do không có khuếch đại AND, ở không gian số chiều thấp ($d=12$), xác suất ứng viên $P_{\text{cand}}(D) = 1 - (1-p(D))^L$ tăng nhanh cho cả điểm gần lẫn điểm xa; đồng thời `approxNearestNeighbors` khởi chạy một Spark job quét bảng cho từng truy vấn nên phù hợp xử lý theo lô (`approxSimilarityJoin`) hơn là tra cứu đơn lẻ độ trễ thấp.

### 2.4.5. Kiến trúc ANN trong thư viện FAISS: IVF-PQ và HNSW

Thư viện **FAISS** (Johnson et al. [4]) cung cấp hai hướng lập chỉ mục bổ trợ cho nhau ở quy mô triệu đến tỷ vector:

1. **Phân vùng Voronoi (`IVF`) và Nén lượng tử tích (`Product Quantization – PQ`):**
   * **IVF (*Inverted File*):** Dùng $k$-means phân chia $\mathbb{R}^d$ thành $n_{\text{list}}$ ô Voronoi với các tâm $\{\mathbf{c}_1, \dots, \mathbf{c}_{n_{\text{list}}}\}$. Khi truy vấn $\mathbf{q}$, thuật toán chỉ quét $n_{\text{probe}} \ll n_{\text{list}}$ ô có tâm gần $\mathbf{q}$ nhất, thu hẹp tập ứng viên còn khoảng $\frac{n_{\text{probe}}}{n_{\text{list}}} N$.
   * **PQ (*Product Quantization*):** Tách vector $d$ chiều thành $m$ vector con $d/m$ chiều, lượng tử hóa mỗi vector con bằng một từ điển gồm $k^* = 2^b$ tâm (thường $b=8$ bit $\Rightarrow 256$ tâm). Mỗi vector được nén thành $m$ byte, giúp tiết kiệm RAM gấp nhiều lần (khi $d=12$, ví dụ $m=4$ hoặc $m=6$ nén từ $48$ byte xuống $4\text{–}6$ byte/vector) và tính khoảng cách xấp xỉ qua bảng tra (*Asymmetric Distance Computation – ADC*).
2. **Đồ thị thế giới nhỏ phân cấp (`HNSW`, Malkov & Yashunin [14]):**
   * Tổ chức các điểm thành tháp đồ thị lồng nhau $G_0 \supseteq G_1 \supseteq \dots \supseteq G_{\ell_{\max}}$, tầng tối đa của mỗi điểm lấy theo phân phối mũ $\ell = \lfloor -\ln(U) / \ln M \rfloor$ ($U \sim \mathcal{U}(0,1)$). Tìm kiếm tham lam từ tầng đỉnh có cạnh nhảy xa xuống tầng đáy $G_0$ rồi dùng *beam search* độ rộng $ef_{\text{search}} \ge k$.
   * Độ phức tạp truy vấn thực nghiệm đạt $\approx \mathcal{O}(\log N)$, lập chỉ mục $\mathcal{O}(N\log N)$, dung lượng chỉ mục tầng $0$ xấp xỉ $M_{\text{HNSW}} \approx N(4d + 8M)$ byte (với $d=12, M=32$ tốn $304\text{ byte/vector}$ ở tầng 0, cộng ~5% tầng trên). So sánh tổng hợp lý thuyết ba nhóm thuật toán được trình bày ở Bảng 2.2.

*Bảng 2.2: Đối chiếu lý thuyết giữa Exact KNN, Spark BRP-LSH và FAISS ANN (IVF-PQ / HNSW).*

| Tiêu chí | Exact KNN (vét cạn) | Spark BRP-LSH | FAISS IVF-PQ | FAISS HNSW |
| :--- | :--- | :--- | :--- | :--- |
| **Thời gian truy vấn** | $\mathcal{O}(N d)$ | $\mathcal{O}(\gamma N d)$ + chi phí job Spark ($\mathcal{O}(N^\rho d)$ nếu có AND) | $\mathcal{O}\big((n_{\text{list}} + \frac{n_{\text{probe}}}{n_{\text{list}}}N) m\big)$ | $\approx \mathcal{O}(\log N)$ (thực nghiệm) |
| **Bộ nhớ chỉ mục** | $4Nd$ byte | Vector + $L$ giá trị băm (phân tán) | $\approx N \cdot m$ byte (nén lượng tử) | $\approx N(4d + 8M)$ byte |
| **Bảo đảm chất lượng** | Chính xác tuyệt đối | Có cận xác suất lý thuyết | Không có cận; phụ thuộc sai số lượng tử | Không có cận; recall rất cao thực nghiệm |
| **Vai trò trong đề tài** | Chuẩn *ground truth* | Kết nối tương đồng theo lô phân tán | Tham chiếu nén RAM quy mô cực lớn | Tra cứu trực tuyến độ trễ $\approx 0{,}1\text{ ms}$ |

---

## 2.5. HỒI QUY TUYẾN TÍNH ĐA BIẾN (OLS) VÀ NGUYÊN TẮC ĐỒNG BỘ KHÔNG–THỜI GIAN

### 2.5.1. Cơ sở toán học hồi quy OLS

Để đánh giá định lượng mối quan hệ giữa các yếu tố ngoại sinh (như vũ lượng mưa $\text{mm/h}$, độ ẩm $\%$, tốc độ gió $\text{km/h}$ và chỉ số khung giờ cao điểm) với vận tốc dòng xe $y$, mô hình **Hồi quy tuyến tính bình phương tối thiểu thông thường (*Ordinary Least Squares – OLS*)** giả định quan hệ tuyến tính:

$$\mathbf{y} = \mathbf{X}\boldsymbol{\beta} + \boldsymbol{\varepsilon}$$

Trong đó $\mathbf{y} \in \mathbb{R}^{n}$ là vector biến phụ thuộc (vận tốc), $\mathbf{X} \in \mathbb{R}^{n \times (p+1)}$ là ma trận thiết kế gồm cột hệ số chặn $1$ và $p$ biến giải thích đã chuẩn hóa, $\boldsymbol{\beta} \in \mathbb{R}^{p+1}$ là vector hệ số hồi quy và $\boldsymbol{\varepsilon}$ là nhiễu ngẫu nhiên có kỳ vọng $0$. OLS xác định ước lượng $\hat{\boldsymbol{\beta}}$ bằng cách cực tiểu hóa tổng bình phương phần dư (*Sum of Squared Errors*):

$$\hat{\boldsymbol{\beta}} = \arg\min_{\boldsymbol{\beta}} \|\mathbf{y} - \mathbf{X}\boldsymbol{\beta}\|_2^2 = (\mathbf{X}^{\top}\mathbf{X})^{-1}\mathbf{X}^{\top}\mathbf{y} \quad (\text{khi } \mathbf{X}^{\top}\mathbf{X} \text{ khả nghịch})$$

Chất lượng giải thích của mô hình được đo bằng **hệ số xác định $R^2$** và **$R^2$ hiệu chỉnh** (*Adjusted $R^2$* nhằm tránh tăng giả tạo khi thêm biến):

$$R^2 = 1 - \frac{\sum_{i=1}^n (y_i - \hat{y}_i)^2}{\sum_{i=1}^n (y_i - \bar{y})^2}, \qquad R^2_{\text{adj}} = 1 - (1 - R^2)\frac{n - 1}{n - p - 1}$$

### 2.5.2. Nguyên tắc phương pháp luận: Điều kiện ghép dữ liệu Giao thông – Thời tiết

Theo chỉ đạo phương pháp luận của GVHD TS. Hà Minh Tân tại [biên bản góp ý 16/11](../05_report_slides/Biên%20bản%20góp%20ý%20Thầy%20Tân%2016-11.md), một mô hình OLS kiểm định tác động mưa–vận tốc chỉ có giá trị khoa học khi thỏa mãn đồng thời **4 điều kiện đồng bộ**:
1. **Khớp không gian địa lý:** Chuỗi vận tốc và chuỗi khí tượng phải đo tại cùng khu vực hành lang giao thông.
2. **Khớp kỳ quan sát:** Cùng khoảng ngày–giờ thực tế.
3. **Đồng bộ nhãn thời gian & múi giờ:** `Open-Meteo` TP.HCM dùng `Asia/Ho_Chi_Minh (UTC+7)`. `METR-LA`/`PEMS-BAY` giữ nhãn nguồn dưới dạng `TIMESTAMP_NTZ`, không tự gán múi giờ; METR-LA có lưới đều qua giờ DST, còn PEMS-BAY có khoảng hở DST. Cần hiểu quy ước từng nguồn trước khi ghép dữ liệu.
4. **Khớp tần suất lấy mẫu:** Tần suất giao thông ($5$ phút) phải được tổng hợp đồng bộ sang lưới $1$ giờ của khí tượng (hoặc kiểm tra độ trễ $1\text{–}2$ giờ sau mưa).

Do `METR-LA` (Los Angeles, 03–06/2012) và `PEMS-BAY` (San Francisco Bay Area, 01–06/2017) khác hoàn toàn cả về không gian lẫn thời gian với dữ liệu khí tượng Hàng Xanh (TP.HCM, 08–11/2026), **đề tài tuyệt đối không ghép chéo thời tiết TP.HCM với vận tốc Mỹ để chạy OLS**. Trong trường hợp chưa có chuỗi đo vận tốc thực địa tại Hàng Xanh cùng kỳ quan sát, dữ liệu `Open-Meteo` chỉ đóng vai trò **bối cảnh khí tượng GIS** cho Case Study TP.HCM trên Web Dashboard.

---

## TÀI LIỆU THAM KHẢO CHƯƠNG 1 & CHƯƠNG 2 (CHUẨN IEEE)

[1] Y. Li, R. Yu, C. Shahabi, and Y. Liu, "Diffusion convolutional recurrent neural network: Data-driven traffic forecasting," in *Proc. Int. Conf. Learning Representations (ICLR)*, Vancouver, BC, Canada, 2018.  
[2] M. Zaharia, R. S. Xin, P. Wendell, T. Das, M. Armbrust, A. Dave, X. Meng, J. Rosen, S. Venkataraman, M. J. Franklin, A. Ghodsi, J. Gonzalez, S. Shenker, and I. Stoica, "Apache Spark: A unified engine for big data processing," *Communications of the ACM*, vol. 59, no. 11, pp. 56–65, Nov. 2016. DOI: `10.1145/2934664`.  
[3] P. Indyk and R. Motwani, "Approximate nearest neighbors: Towards removing the curse of dimensionality," in *Proc. 30th Annu. ACM Symp. Theory of Computing (STOC)*, Dallas, TX, USA, 1998, pp. 604–613. DOI: `10.1145/276698.276876`.  
[4] J. Johnson, M. Douze, and H. Jégou, "Billion-scale similarity search with GPUs," *IEEE Transactions on Big Data*, vol. 7, no. 3, pp. 535–547, Jul.–Sep. 2021. DOI: `10.1109/TBDATA.2019.2921572`.  
[5] G. Boeing, "OSMnx: New methods for acquiring, constructing, analyzing, and visualizing complex street networks," *Computers, Environment and Urban Systems*, vol. 65, pp. 126–139, Sep. 2017. DOI: `10.1016/j.compenvurbsys.2017.05.004`.  
[6] J. Dean and S. Ghemawat, "MapReduce: Simplified data processing on large clusters," *Communications of the ACM*, vol. 51, no. 1, pp. 107–113, Jan. 2008. DOI: `10.1145/1327452.1327492`.  
[7] M. Zaharia, M. Chowdhury, T. Das, A. Dave, J. Ma, M. McCauley, M. J. Franklin, S. Shenker, and I. Stoica, "Resilient distributed datasets: A fault-tolerant abstraction for in-memory cluster computing," in *Proc. 9th USENIX Symp. Networked Systems Design and Implementation (NSDI)*, San Jose, CA, USA, 2012, pp. 15–28.  
[8] M. Armbrust, R. S. Xin, C. Lian, Y. Huai, D. Liu, J. K. Bradley, X. Meng, T. Kaftan, M. J. Franklin, A. Ghodsi, and M. Zaharia, "Spark SQL: Relational data processing in Spark," in *Proc. ACM SIGMOD Int. Conf. Management of Data*, Melbourne, Australia, 2015, pp. 1383–1394. DOI: `10.1145/2723372.2742797`.  
[9] T. Neumann, "Efficiently compiling efficient query plans for modern hardware," *Proc. VLDB Endowment*, vol. 4, no. 9, pp. 539–550, 2011. DOI: `10.14778/2002938.2002940`.  
[10] S. Melnik, A. Gubarev, J. J. Long, G. Romer, S. Shivakumar, M. Tolton, and T. Vassilakis, "Dremel: Interactive analysis of web-scale datasets," *Proc. VLDB Endowment*, vol. 3, no. 1–2, pp. 330–339, 2010. DOI: `10.14778/1920841.1920886`.  
[11] A. Gionis, P. Indyk, and R. Motwani, "Similarity search in high dimensions via hashing," in *Proc. 25th Int. Conf. Very Large Data Bases (VLDB)*, Edinburgh, Scotland, 1999, pp. 518–529.  
[12] M. Datar, N. Immorlica, P. Indyk, and V. S. Mirrokni, "Locality-sensitive hashing scheme based on p-stable distributions," in *Proc. 20th Annu. Symp. Computational Geometry (SoCG)*, Brooklyn, NY, USA, 2004, pp. 253–262. DOI: `10.1145/997817.997857`.  
[13] M. S. Charikar, "Similarity estimation techniques from rounding algorithms," in *Proc. 34th Annu. ACM Symp. Theory of Computing (STOC)*, Montréal, Canada, 2002, pp. 380–388. DOI: `10.1145/509907.509965`.  
[14] Y. A. Malkov and D. A. Yashunin, "Efficient and robust approximate nearest neighbor search using hierarchical navigable small world graphs," *IEEE Transactions on Pattern Analysis and Machine Intelligence*, vol. 42, no. 4, pp. 824–836, Apr. 2020. DOI: `10.1109/TPAMI.2018.2889473`.  
[15] M. Aumüller, E. Bernhardsson, and A. Faithfull, "ANN-Benchmarks: A benchmarking tool for approximate nearest neighbor algorithms," *Information Systems*, vol. 87, Art. no. 101374, Jan. 2020. DOI: `10.1016/j.is.2019.02.006`.
