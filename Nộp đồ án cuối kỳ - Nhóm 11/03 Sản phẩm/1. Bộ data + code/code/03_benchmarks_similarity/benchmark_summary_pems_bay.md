# Kết quả benchmark Pandas vs PySpark (pems_bay)

Sinh tự động bởi `03_benchmarks_similarity/benchmark_scaling_pandas_vs_spark.py`, run `d05ebc49` (2026-12-19T03:03:43+00:00).

- Máy: x86_64, 16 CPU logic, 7.6 GB RAM, Python 3.12.3, pandas 2.3.3, pyarrow 26.0.1, PySpark 3.5.10.
- Spark: `local[*]`, driver `3g`, khởi động SparkSession median 5.18 s (không tính vào thời gian tác vụ).
- Mỗi ô là median của 3 lần đo sau 1 lần khởi động. RAM là đỉnh RSS cả cây tiến trình (Python + JVM với Spark).

| Số dòng | Tác vụ | Pandas (s) | PySpark (s) | Speedup | Pandas RAM (MB) | PySpark RAM (MB) |
|---:|---|---:|---:|---:|---:|---:|
| 1,000,000 | Đọc + quét | 0.022 | 0.205 | 0.11 | 320 | 597 |
| 1,000,000 | GroupBy cảm biến × giờ | 0.092 | 0.334 | 0.28 | 482 | 687 |
| 1,000,000 | Rolling mean 60 phút | 0.186 | 0.601 | 0.31 | 561 | 1291 |
| 5,000,000 | Đọc + quét | 0.093 | 0.241 | 0.38 | 680 | 879 |
| 5,000,000 | GroupBy cảm biến × giờ | 0.477 | 0.464 | 1.03 | 925 | 1596 |
| 5,000,000 | Rolling mean 60 phút | 1.186 | 1.925 | 0.62 | 1202 | 2222 |
| 10,000,000 | Đọc + quét | 0.157 | 0.256 | 0.61 | 948 | 654 |
| 10,000,000 | GroupBy cảm biến × giờ | 0.891 | 0.614 | 1.45 | 1620 | 1507 |
| 10,000,000 | Rolling mean 60 phút | 2.451 | 3.031 | 0.81 | 2113 | 2799 |
| 16,937,700 | Đọc + quét | 0.302 | 0.273 | 1.11 | 1418 | 842 |
| 16,937,700 | GroupBy cảm biến × giờ | 1.776 | 0.779 | 2.28 | 2613 | 1590 |
| 16,937,700 | Rolling mean 60 phút | 3.854 | 4.941 | 0.78 | 3320 | 3619 |

Speedup = Pandas / PySpark, > 1 nghĩa là PySpark nhanh hơn. Trạng thái khác `ok`: `mem_limit` vượt ngân sách RAM đặt bằng `--mem-limit-mb`, `killed` bị hệ điều hành dừng (OOM killer), `oom` MemoryError/OutOfMemoryError, `timeout` quá `--timeout-s`, `skipped` không chạy vì đã lỗi ở mốc nhỏ hơn.

Biểu đồ:

- `figures/benchmark_pems_bay_wall_time.png`
- `figures/benchmark_pems_bay_peak_ram.png`
- `figures/benchmark_pems_bay_speedup.png`
