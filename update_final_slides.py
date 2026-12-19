"""Tạo bộ slide báo cáo 15 trang từ deck nguồn 26 slide (Nhóm 11).

Chạy lặp lại từ deck nguồn trong `05_report_slides/source/`:
- Giữ nguyên theme UIT và cập nhật tiêu đề, nội dung, số liệu, bảng, hình minh họa
  và ghi chú trình bày (Speaker Notes) đồng bộ với bản nộp cuối kỳ.
- Mặc định chọn 15 slide (`KEEP_SLIDES`); có thể gọi `main(selected_slides=..., output_path=...)`
  để xuất bộ slide tùy chọn mà không ghi đè tệp mặc định.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = Path(__file__).resolve().parent
PPTX_PATH = BASE_DIR / "Khung Slide Báo cáo Phân tích dữ liệu lớn.pptx"
SOURCE_PPTX_PATH = BASE_DIR / "05_report_slides/source/Khung Slide Báo cáo Phân tích dữ liệu lớn 26 slide.pptx"
KEEP_SLIDES = (1, 3, 7, 8, 9, 15, 17, 18, 19, 20, 21, 23, 24, 25, 26)

FIG_1_1 = BASE_DIR / "05_report_slides/figures/fig_1_1_pipeline_architecture.png"
FIG_2_1 = BASE_DIR / "05_report_slides/figures/fig_2_1_hang_xanh_gaussian_graph.png"
FIG_3_1 = BASE_DIR / "05_report_slides/figures/fig_3_1_gigo_and_weather_context.png"
FIG_3_5 = BASE_DIR / "05_report_slides/figures/fig_3_5_spark_tuning_scaling.png"
FIG_KB2_TIME = BASE_DIR / "03_benchmarks_similarity/figures/benchmark_pems_bay_wall_time.png"
FIG_KB3_K7 = BASE_DIR / "03_benchmarks_similarity/figures/knn_lsh_faiss_recall_latency.png"
FIG_DASH_1 = BASE_DIR / "04_hcm_dashboard/nghiem_thu_anh/01_tong_quan.png"
FIG_DASH_2 = BASE_DIR / "04_hcm_dashboard/nghiem_thu_anh/03_benchmark.png"

FOOTER_TEXT = "Trường Đại học Công nghệ Thông tin, ĐHQG-HCM | Nhóm 11 - Phân tích dữ liệu lớn"
TAG_FIG_PREFIX = "N11_FIG_"
TAG_FOOTER = "N11_FOOTER"
TAG_SLIDENUM = "N11_SLIDENUM"
TAG_CUSTOM_PREFIX = "N11_"

REFS_COL1 = [
    ("[1]", " Li, Yu, Shahabi & Liu (2018), Diffusion Convolutional Recurrent Neural Network: Data-Driven Traffic Forecasting, ICLR."),
    ("[2]", " Zaharia et al. (2016), Apache Spark: A Unified Engine for Big Data Processing, Communications of the ACM, 59(11)."),
    ("[3]", " Indyk & Motwani (1998), Approximate Nearest Neighbors: Towards Removing the Curse of Dimensionality, STOC."),
    ("[4]", " Johnson, Douze & Jégou (2021), Billion-Scale Similarity Search with GPUs, IEEE Trans. Big Data, 7(3)."),
    ("[5]", " Boeing (2017), OSMnx: New Methods for Acquiring, Constructing, Analyzing, and Visualizing Complex Street Networks, CEUS, 65."),
    ("[6]", " Dean & Ghemawat (2008), MapReduce: Simplified Data Processing on Large Clusters, Communications of the ACM, 51(1)."),
    ("[7]", " Zaharia et al. (2012), Resilient Distributed Datasets: A Fault-Tolerant Abstraction for In-Memory Cluster Computing, NSDI."),
    ("[8]", " Armbrust et al. (2015), Spark SQL: Relational Data Processing in Spark, SIGMOD."),
]

REFS_COL2 = [
    ("[9]", " Neumann (2011), Efficiently Compiling Efficient Query Plans for Modern Hardware, PVLDB, 4(9)."),
    ("[10]", " Melnik et al. (2010), Dremel: Interactive Analysis of Web-Scale Datasets, PVLDB, 3(1–2)."),
    ("[11]", " Gionis, Indyk & Motwani (1999), Similarity Search in High Dimensions via Hashing, VLDB."),
    ("[12]", " Datar, Immorlica, Indyk & Mirrokni (2004), Locality-Sensitive Hashing Scheme Based on p-Stable Distributions, SoCG."),
    ("[13]", " Charikar (2002), Similarity Estimation Techniques from Rounding Algorithms, STOC."),
    ("[14]", " Malkov & Yashunin (2020), Efficient and Robust ANN Search Using Hierarchical Navigable Small World Graphs, IEEE TPAMI, 42(4)."),
    ("[15]", " Aumüller, Bernhardsson & Faithfull (2020), ANN-Benchmarks: A Benchmarking Tool for ANN Algorithms, Information Systems, 87."),
]

SLIDE_15_TABLE = {
    "headers": ["Nguồn dữ liệu", "Quy mô & Tần suất", "Lưu trữ / Nén", "Đặc điểm chính & Vai trò"],
    "rows": [
        [
            "METR-LA\n(Los Angeles, 2012)",
            "207 cảm biến × 34.272 mốc\n= 7.094.304 dòng (5 phút)",
            "69,43 MiB CSV →\n9,77 MiB Parquet (7,11×)",
            "8,11% giá trị 0.0 (mất tín hiệu);\nphục vụ KB1 (GIGO) & KB3 (6,28M vec)",
        ],
        [
            "PEMS-BAY\n(San Francisco, 2017)",
            "325 cảm biến × 52.116 mốc\n= 16.937.700 dòng (5 phút)",
            "81,75 MiB CSV →\n25,39 MiB Parquet (3,22×)",
            "99,99% hợp lệ, 868 > 80 mph, 1h DST;\nphục vụ KB1, KB2 (1M–17M) & KB3",
        ],
        [
            "Đồ thị Hàng Xanh\n(OSMnx, TP.HCM)",
            "20 nút giao (HX_01–HX_20)\n37 cung (9 cung 1 chiều)",
            "CSV / GraphML\n(UTM 48N, σ = 626,83 m)",
            "Tổng dài 12.706,71 m, ma trận W\n33,8% khác 0; phục vụ KB4 & GIS",
        ],
        [
            "Open-Meteo\n(Hàng Xanh, 2026)",
            "90 ngày × 24 giờ\n= 2.160 bản ghi (UTC+7)",
            "CSV 4 biến khí tượng\n(mưa, nhiệt, ẩm, gió)",
            "TB 27,81°C, ẩm 82,51%, mưa 696,5 mm;\nlớp bối cảnh GIS (không ghép OLS Mỹ)",
        ],
    ],
    "col_widths": [2.35, 2.90, 2.45, 3.95],
    "note": "Nguyên tắc đồng bộ: Tập benchmark Mỹ (2012/2017, TIMESTAMP_NTZ) được tách bạch hoàn toàn với bối cảnh TP.HCM (2026, UTC+7).",
}

SLIDE_UPDATES: dict[int, dict] = {
    1: {
        "notes_only": True,
        "notes": "Trình bày: Trần Hoàng Hôn (00:00 - 00:15). Giới thiệu tên đề tài, GVHD và 4 thành viên Nhóm 11.",
    },
    3: {
        "title": "1. Đặt vấn đề và Lý do chọn đề tài",
        "bullets": [
            "Cảm biến giao thông ghi nhận tốc độ mỗi 5 phút, tạo ra hàng chục triệu bản ghi trên mạng lưới đường đô thị.",
            "Ba vấn đề cần giải quyết: nhiễu mất tín hiệu 0.0 (8,11% trên METR-LA), tràn bộ nhớ khi xử lý bằng Pandas ở 16,94 triệu dòng, và độ trễ Exact KNN tăng tuyến tính (81,67 ms ở 16,92 triệu vector).",
            "Đề tài không huấn luyện mô hình dự báo; trọng tâm là pipeline tiền xử lý dữ liệu lớn bằng PySpark và tìm kiếm cửa sổ giao thông tương đồng (Exact KNN, Spark LSH, FAISS HNSW).",
            "Sử dụng METR-LA và PEMS-BAY cho đánh giá quy mô lớn, tách biệt với trường hợp nghiên cứu GIS tại Ngã tư Hàng Xanh (TP.HCM).",
        ],
        "font_pt": 17.5,
        "notes": "Trình bày: Trần Hoàng Hôn (00:15 - 01:00).",
    },
    4: {
        "bullets": [
            "Pipeline phân tán Apache Spark 3.5 + lưu trữ cột Parquet phân vùng year_month (nén Snappy, giảm 3,22 đến 7,11 lần dung lượng).",
            "Kiểm tra chất lượng GIGO 24,03 triệu ô và làm sạch PySpark; đối chứng Pandas vs. PySpark (1M đến 16,94M dòng) và Exact KNN vs. Spark LSH vs. FAISS HNSW (đến 16,92M vector).",
            "Trực quan hóa GIS Hàng Xanh (19/20 chỉ tiêu PASS) và Open-Meteo (2.160 giờ) trên Web Dashboard Streamlit 4 trang, không ghép OLS chéo khu vực.",
        ],
    },
    5: {
        "bullets": [
            "Volume & Velocity: PEMS-BAY (16.937.700 dòng, 325 nút) và METR-LA (7.094.304 dòng, 207 nút) theo lưới 5 phút.",
            "Variety: Chuỗi thời gian CSV / Parquet TIMESTAMP_NTZ, đồ thị có hướng G=(V,E,W) (OSMnx/GraphML), chuỗi khí tượng Open-Meteo (JSON/CSV).",
            "Veracity & Value: Xử lý 575.302 ô 0.0 (METR-LA) và 1.389 điểm bất thường (PEMS-BAY); truy vấn FAISS HNSW đạt 0,204 đến 0,516 ms trên 6,28M đến 16,92M vector.",
        ],
    },
    7: {
        "title": "2. Khoảng trống nghiên cứu và Kiến trúc hệ thống",
        "title_font_pt": 22.0,
        "bullets": [
            "Tầng 1 - Thu thập & Parquet: Chuẩn hóa METR-LA/PEMS-BAY (Snappy, phân vùng year_month, TIMESTAMP_NTZ).",
            "Tầng 2 - Làm sạch GIGO (PySpark): Kiểm tra 0.0 / > 80 mph và nội suy tuyến tính có chặn (≤ 3 bước, giữ lưới 5 phút).",
            "Tầng 3A - Đối chứng thuật toán: Benchmark Pandas vs. PySpark (1M–17M dòng) và Exact KNN vs. Spark LSH vs. FAISS HNSW.",
            "Tầng 3B - Case Study TP.HCM: Đồ thị Hàng Xanh (20 nút, 37 cung) + thời tiết Open-Meteo trên Dashboard 4 trang (không ghép OLS Mỹ).",
        ],
        "bold_prefix": True,
        "font_pt": 13.0,
        "body_box": (0.85, 0.98, 11.65, 1.65),
        "figure": FIG_1_1,
        "fig_box": (2.85, 11.4, 4.02),
        "fig_tag": "N11_FIG_S03_ARCH",
        "notes": "Trình bày: Trần Hoàng Hôn (01:00 - 01:45).",
    },
    8: {
        "title": "3. Kiến trúc lưu trữ Parquet và Apache Spark",
        "bullets": [
            "Định dạng cột Parquet nén Snappy, phân vùng theo year_month và chuẩn TIMESTAMP_NTZ giúp giảm 3,22 đến 7,11 lần dung lượng.",
            "Spark SQL tối ưu truy vấn qua Catalyst, AQE và sinh mã Tungsten, hạn chế đọc ghi đĩa trung gian.",
            "Cấu hình 48 phân vùng shuffle, AQE 16 MiB và Kryo rút ngắn 25% thời gian xuất cửa sổ (47,75 s xuống 36,00 s) và giảm 34% RAM (5.273 xuống 3.504 MB).",
        ],
        "figure": FIG_3_5,
        "notes": "Trình bày: Nguyễn Duy Khang (01:45 - 03:00).",
    },
    9: {
        "title": "4. Nguyên tắc kiểm tra và làm sạch dữ liệu GIGO",
        "bullets": [
            "Xác định dữ liệu lỗi trên PySpark gồm giá trị 0.0 (mất tín hiệu cảm biến), giá trị khuyết (null/NaN) và ngoài khoảng hợp lệ (0, 80] mph.",
            "Chỉ nội suy tuyến tính theo thời gian với khoảng khuyết ngắn tối đa 3 điểm liên tiếp (hai mốc neo cách nhau không quá 20 phút).",
            "Loại bỏ các đoạn mất tín hiệu dài thay vì nội suy bắc cầu qua khoảng trống hoặc thời điểm đổi giờ mùa hè (DST).",
            "Các điểm tốc độ thấp bất thường theo quy tắc IQR được giữ lại để tránh xóa nhầm tình huống ùn tắc thực tế; đơn vị mph được giữ nguyên khi đối chiếu thuật toán.",
        ],
        "font_pt": 17.0,
        "notes": "Trình bày: Phạm Thành Trung (03:00 - 03:40).",
    },
    11: {
        "bullets": [
            "Đồ thị có hướng G=(V,E,W) chuẩn UTM 48N: Hàng Xanh 20 nút (HX_01–HX_20), 37 cung (28 hai chiều + 9 một chiều, tổng dài 12.706,71 m).",
            "Trọng số Gaussian W_ij = exp(−dist_Dijkstra² / σ²) với 343 đường đi hữu hạn (μ = 1.257,44 m, σ = 626,83 m), κ = 1.000 m, ε = 0,1 cho 135/400 ô khác 0 (33,8%).",
            "Làm khung không gian cho truy vấn tương đồng và chuẩn bị ma trận Laplacian chuẩn hóa L = I − D^(−1/2)WD^(−1/2).",
        ],
        "figure": FIG_2_1,
    },
    14: {
        "bullets": [
            "IVF (Inverted File Index): Phân vùng không gian Voronoi, chỉ quét nprobe cụm gần nhất.",
            "PQ (Product Quantization): Nén vector con thành mã lượng tử giúp giảm bộ nhớ cho tập vector quy mô lớn.",
            "HNSW (Hierarchical Navigable Small World): Đồ thị đa tầng (IndexHNSWFlat, M=16/32, efConstruction=40/100/200, efSearch=16..128) đạt Recall@10 > 0,97 và độ trễ dưới 1 ms.",
        ],
    },
    15: {
        "title": "5. Tổng quan bốn nguồn dữ liệu thực nghiệm",
        "table": SLIDE_15_TABLE,
        "notes": "Trình bày: Phạm Thành Trung (03:40 - 04:05).",
    },
    16: {
        "bullets": [
            "Hạ tầng đo kiểm: (1) Linux aarch64 (4 vCPU, 3,82 GiB RAM) cho benchmark Pandas vs. PySpark; (2) VM Ubuntu 24.04 x86_64 (6 vCPU, 7,75–15,6 GiB RAM) cho tinh chỉnh Spark và LSH/FAISS; (3) WSL/Linux & Python 3.10–3.11 cho GIGO và Dashboard.",
            "Chỉ số hệ thống: Wall-clock Time (s, trung vị nhiều lần lặp), Peak RSS toàn cây tiến trình (MiB/MB), Speedup và trạng thái giới hạn bộ nhớ (mem_limit / OOM).",
            "Chỉ số truy vấn: Recall@10 (chuẩn khoảng cách float64), tỷ lệ ứng viên (%), độ trễ mean / p50 / p95 (ms), QPS và dung lượng chỉ mục (index_mb).",
        ],
    },
    17: {
        "title": "6. Kết quả kiểm tra và làm sạch dữ liệu (Kịch bản 1)",
        "bullets": [
            "Dữ liệu thô METR-LA có 575.302 ô bằng 0.0 (8,11%; 34 cảm biến từ 10% trở lên); PEMS-BAY có 521 ô 0.0 và 868 điểm vượt 80 mph.",
            "Sau làm sạch PySpark: METR-LA còn 6.543.256 dòng (24.254 nội suy, 551.048 loại bỏ); PEMS-BAY còn 16.937.179 dòng (868 nội suy, 521 loại bỏ).",
            "Dữ liệu sạch vẫn còn khoảng gián đoạn (11.016 đoạn trên METR-LA; 393 đoạn gồm 3.900 mốc DST trên PEMS-BAY), nên mỗi cửa sổ 12 bước bắt buộc thỏa span đúng 55 phút.",
        ],
        "figure": FIG_3_1,
        "notes": "Trình bày: Phạm Thành Trung (04:05 - 04:50). Kiểm chứng độc lập trên toàn bộ 532 cảm biến khớp số hàng và cửa sổ (+150.886 METR-LA, +5.006 PEMS-BAY).",
    },
    18: {
        "title": "7. So sánh hiệu năng Pandas và PySpark (Kịch bản 2)",
        "bullets": [
            "Đo độc lập thời gian thực thi và đỉnh bộ nhớ RAM trên PEMS-BAY ở bốn quy mô: 1M, 5M, 10M và 16,94M dòng.",
            "Ở mốc 1M dòng, Pandas nhanh hơn do Spark mất thời gian khởi động JVM (trung vị 3,08 s); từ mốc 10M dòng, PySpark vượt lên ở cả GroupBy (1,40 lần) và Rolling.",
            "Tại 16,94M dòng (tác vụ Rolling 60 phút), Pandas chạm giới hạn bộ nhớ (> 3.217 MiB) và không hoàn tất, trong khi PySpark chạy xong trong 4,179 s với 2.185 MiB RAM.",
        ],
        "figure": FIG_KB2_TIME,
        "notes": "Trình bày: Vũ Văn Duy (04:50 - 05:35).",
    },
    19: {
        "title": "8. So sánh Exact KNN, Spark LSH và FAISS HNSW (Kịch bản 3)",
        "bullets": [
            "Dữ liệu thô (stride = 1, k = 10, 200 truy vấn): trên METR-LA 6,28M vector, HNSW (M = 32, efS = 64) đạt 0,204 ms và Recall@10 = 0,9965 (nhanh hơn Exact KNN 113 lần); trên PEMS-BAY 16,92M đạt 0,516 ms và Recall@10 = 0,9740 (nhanh hơn 158 lần).",
            "Spark BRP-LSH chỉ đo được ở stride = 12 (1,41M vector) do độ trễ 485 đến 493 ms, tỷ lệ ứng viên 82% đến 97% và chạm trần RAM driver 8 GB khi tăng L = 32.",
            "Trên Parquet đã làm sạch GIGO, HNSW giữ ổn định chất lượng truy vấn: METR-LA (6,43M) đạt Recall@10 = 0,998 (0,213 ms) và PEMS-BAY (16,93M) đạt 0,990 (0,490 ms).",
        ],
        "figure": FIG_KB3_K7,
        "notes": (
            "Trình bày: Nguyễn Duy Khang (05:35 - 06:50). Lưu ý mẫu 200 truy vấn giữa bản thô và sạch được lấy độc lập; "
            "đối chứng cùng truy vấn nằm ở thí nghiệm ghép cặp 10.000 vector. Lưu ý phương pháp luận: "
            "(1) Ở stride=1 với chia ngẫu nhiên, các cửa sổ liền kề cùng cảm biến chồng lấn 11/12 bước (55/60 phút), "
            "nên kết quả 6,28M–16,92M đóng vai trò bài kiểm tra chịu tải (stress-test) chỉ mục ANN ở mật độ cao; "
            "(2) Ngưỡng approxSimilarityJoin dùng phân vị 0,95 của true_kth như cận trên oracle "
            "(mã nguồn đã hỗ trợ --calib-queries tách tập hiệu chỉnh)."
        ),
    },
    20: {
        "title": "9. Trường hợp nghiên cứu TP.HCM: Ngã tư Hàng Xanh (Kịch bản 4)",
        "bullets": [
            "Đồ thị OSMnx gồm 20 nút (HX_01 đến HX_20) và 37 cung (9 một chiều, 28 hai chiều), bán kính 1.000 m, độ lệch chuẩn khoảng cách 626,83 m.",
            "Kiểm định GIS tự động đạt 19/20 tiêu chí (14/15 tiêu chí Hàng Xanh, 1 cảnh báo ở nút biên HX_20 và 5/5 tiêu chí cảm biến METR-LA, không có lỗi).",
            "Chuỗi mưa Open-Meteo 90 ngày (898/2.160 giờ có mưa, đỉnh 10,4 mm/h) đóng vai trò lớp bối cảnh bản đồ; chưa chạy OLS do chưa có dữ liệu tốc độ thực địa cùng kỳ.",
        ],
        "figure": FIG_2_1,
        "fig_box": (3.50, 11.4, 3.30),
        "fig_tag": "N11_FIG_S10_1",
        "notes": "Trình bày: Phạm Thành Trung (06:50 - 07:30).",
    },
    21: {
        "title": "10. Ứng dụng Web Dashboard trực quan hóa kết quả",
        "bullets": [
            "Xây dựng bằng Streamlit và Folium gồm 4 trang: Tổng quan pipeline, Bản đồ GIS và thời tiết, Benchmark Pandas/Spark, và Đối chiếu LSH/ANN.",
            "Toàn bộ biểu đồ nạp trực tiếp từ các tệp CSV kết quả thực nghiệm, hiển thị rõ cả các trường hợp chạm trần RAM hoặc bỏ qua.",
            "Đã kiểm thử tự động cả 4 trang và đối chiếu thống nhất toàn bộ số liệu hiển thị với báo cáo.",
        ],
        "font_pt": 15.0,
        "figures_pair": (FIG_DASH_1, FIG_DASH_2),
        "notes": "Trình bày: Vũ Văn Duy (07:30 - 08:00). Lưu ý ảnh chụp trong môi trường cục bộ không Internet nên khung bản đồ không có lớp nền OpenStreetMap.",
    },
    22: {
        "bullets": [
            "Phần 1 (00:00–03:30): Cấu trúc mã nguồn, quy ước lược đồ Parquet (csv_to_partitioned_parquet.py), làm sạch GIGO PySpark (gigo_cleaning.py) và kiểm chứng tính toàn vẹn dữ liệu.",
            "Phần 2 (03:30–08:30): Trình diễn benchmark Pandas vs. PySpark (benchmark_scaling_pandas_vs_spark.py) và đối chứng Exact KNN / Spark LSH / FAISS HNSW (benchmark_knn_lsh_faiss.py).",
            "Phần 3 (08:30–12:00): Kiểm định GIS (build_gis_inspection_map.py) và thao tác trực tiếp trên Web Dashboard Streamlit 4 trang (streamlit run 04_hcm_dashboard/app.py).",
            "Phần 4 (12:00–13:00): Kiểm chứng khả năng tái lập qua bộ unit test tự động trên toàn bộ phân hệ.",
        ],
    },
    23: {
        "title": "11. Kết luận chính của đồ án",
        "bullets": [
            "Xây dựng hoàn chỉnh quy trình xử lý dữ liệu giao thông lớn từ định dạng cột Parquet, làm sạch GIGO trên PySpark đến trực quan hóa trên 24,03 triệu bản ghi.",
            "Xác định rõ điểm đảo chiều ở 10M dòng và ưu thế bộ nhớ của PySpark tại 16,94M dòng (4,179 s và 2.185 MiB RAM) khi Pandas chạm ngưỡng bộ nhớ.",
            "Chứng minh FAISS HNSW đạt độ trễ dưới 0,6 ms với Recall@10 từ 0,974 đến 0,998 (tăng tốc 113 đến 158 lần so với Exact KNN), đồng thời làm rõ giới hạn của Spark BRP-LSH.",
            "Hoàn thiện đồ thị thực địa Ngã tư Hàng Xanh (20 nút, 37 cung) cùng Web Dashboard 4 trang đồng nhất nguồn dữ liệu.",
        ],
        "font_pt": 17.0,
        "notes": "Trình bày: Vũ Văn Duy (08:00 - 08:45).",
    },
    24: {
        "title": "12. Hạn chế hiện tại và Hướng phát triển",
        "bullets": [
            "Spark mới chạy ở chế độ cục bộ đa lõi (local[*]) trên một máy, chưa đánh giá chi phí truyền mạng trên cụm nhiều máy chủ.",
            "Spark BRP-LSH chưa hiệu quả trên vector vận tốc 12 chiều có mật độ cao khi mở rộng lên hàng chục triệu bản ghi.",
            "Khu vực Hàng Xanh hiện chưa có bộ dữ liệu tốc độ xe 5 phút công khai cùng giai đoạn để định lượng tác động của mưa bằng hồi quy OLS.",
            "Hướng mở rộng: triển khai cụm Spark đa nút kết hợp Kafka Streaming, thu thập dữ liệu giao thông thực địa TP.HCM và kết nối đầu ra Parquet sạch với các mô hình dự báo đồ thị (ST-GNN).",
        ],
        "font_pt": 17.0,
        "notes": "Trình bày: Trần Hoàng Hôn (08:45 - 09:25).",
    },
    25: {
        "title": "Tài liệu tham khảo",
        "refs_two_col": (REFS_COL1, REFS_COL2),
        "notes": "Trình bày: Trần Hoàng Hôn (09:25 - 09:35).",
    },
    26: {
        "notes_only": True,
        "notes": "Trình bày: Vũ Văn Duy (09:35 - 10:00). Cảm ơn giảng viên và mời đặt câu hỏi.",
    },
}


def find_title_and_body(slide):
    text_shapes = [
        sh for sh in slide.shapes
        if sh.has_text_frame and not sh.name.startswith(TAG_CUSTOM_PREFIX)
    ]
    main_shapes = [sh for sh in text_shapes if sh.top < Inches(6.8)]
    main_shapes.sort(key=lambda s: s.top)
    if len(main_shapes) < 2:
        return (main_shapes[0], None) if main_shapes else (None, None)
    return main_shapes[0], main_shapes[1]


def remove_tagged_shapes(slide):
    for sh in list(slide.shapes):
        if sh.name.startswith(TAG_CUSTOM_PREFIX):
            sh._element.getparent().remove(sh._element)


def ensure_footer(slide, slide_num: int):
    for sh in slide.shapes:
        if sh.has_text_frame and sh.top >= Inches(6.8) and "Nhóm 11" in sh.text_frame.text:
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    if "Nhóm 11 – Phân tích Dữ liệu lớn" in r.text:
                        r.text = r.text.replace("Nhóm 11 – Phân tích Dữ liệu lớn", "Nhóm 11 - Phân tích dữ liệu lớn")
                    elif "Nhóm 11 – Phân tích dữ liệu lớn" in r.text:
                        r.text = r.text.replace("Nhóm 11 – Phân tích dữ liệu lớn", "Nhóm 11 - Phân tích dữ liệu lớn")

    has_footer = any(
        sh.has_text_frame and sh.top >= Inches(6.8) and "Công nghệ Thông tin" in sh.text_frame.text
        for sh in slide.shapes
    )
    if not has_footer and slide_num not in (1, 2, 25, 26):
        tb = slide.shapes.add_textbox(Inches(0.85), Inches(7.08), Inches(9.5), Inches(0.28))
        tb.name = TAG_FOOTER
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = FOOTER_TEXT
        run.font.size = Pt(10)
        run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    has_num = any(
        sh.has_text_frame and sh.top >= Inches(6.8) and sh.width < Inches(0.8)
        for sh in slide.shapes
    )
    if not has_num and slide_num not in (1, 2, 25, 26):
        nb = slide.shapes.add_textbox(Inches(0.06), Inches(7.14), Inches(0.38), Inches(0.34))
        nb.name = TAG_SLIDENUM
        tf = nb.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = str(slide_num)
        r.font.size = Pt(10)
        r.font.color.rgb = RGBColor(0x55, 0x55, 0x55)


def keep_presentation_slides(prs, selected_slides=KEEP_SLIDES):
    for original_num in range(len(prs.slides), 0, -1):
        if original_num in selected_slides:
            continue
        slide_id = prs.slides._sldIdLst[original_num - 1]
        relationship_id = slide_id.rId
        prs.slides._sldIdLst.remove(slide_id)
        prs.part.drop_rel(relationship_id)

    for slide_num, slide in enumerate(prs.slides, 1):
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            text = shape.text_frame.text.strip()
            if shape.name == TAG_SLIDENUM or text == "‹#›":
                shape.text_frame.text = str(slide_num)


def set_title_text(title_sh, title_text: str, font_pt: float):
    tf = title_sh.text_frame
    p = tf.paragraphs[0]
    if p.runs:
        p.runs[0].text = title_text
        p.runs[0].font.size = Pt(font_pt)
        for r in p.runs[1:]:
            r.text = ""
    else:
        r = p.add_run()
        r.text = title_text
        r.font.size = Pt(font_pt)


def set_bullets(body_shape, bullets: list[str], font_pt: float, space_after_pt: float, bold_prefix: bool = False):
    tf = body_shape.text_frame
    tf.clear()
    tf.word_wrap = True
    for i, text in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after_pt)
        p.line_spacing = 1.12
        if bold_prefix and ":" in text:
            head, tail = text.split(":", 1)
            r1 = p.add_run()
            r1.text = head + ":"
            r1.font.name = "Arial"
            r1.font.bold = True
            r1.font.size = Pt(font_pt)
            r2 = p.add_run()
            r2.text = tail
            r2.font.name = "Arial"
            r2.font.bold = False
            r2.font.size = Pt(font_pt)
        else:
            run = p.add_run()
            run.text = text
            run.font.name = "Arial"
            run.font.bold = False
            run.font.size = Pt(font_pt)


def add_centered_figure(slide, fig_path: Path, top_in: float, max_w_in: float, max_h_in: float, tag: str):
    if not fig_path.is_file():
        raise FileNotFoundError(f"Thiếu hình minh họa: {fig_path}")
    with Image.open(fig_path) as im:
        w_px, h_px = im.size
    ratio = w_px / h_px
    width_in = max_w_in
    height_in = width_in / ratio
    if height_in > max_h_in:
        height_in = max_h_in
        width_in = height_in * ratio
    left_in = (13.333 - width_in) / 2.0
    pic = slide.shapes.add_picture(
        str(fig_path),
        Inches(left_in),
        Inches(top_in),
        width=Inches(width_in),
        height=Inches(height_in),
    )
    pic.name = tag


def add_pair_figures(slide, fig_paths: tuple[Path, Path], top_in: float = 3.50, max_h_in: float = 3.30):
    dims = []
    for p in fig_paths:
        if not p.is_file():
            raise FileNotFoundError(f"Thiếu hình minh họa: {p}")
        with Image.open(p) as im:
            w_px, h_px = im.size
        dims.append((p, max_h_in * (w_px / h_px), max_h_in))
    gap_in = 0.35
    total_w = dims[0][1] + gap_in + dims[1][1]
    left_in = (13.333 - total_w) / 2.0
    for idx, (p, w_in, h_in) in enumerate(dims, 1):
        pic = slide.shapes.add_picture(str(p), Inches(left_in), Inches(top_in), width=Inches(w_in), height=Inches(h_in))
        pic.name = f"N11_FIG_S11_{idx}"
        left_in += w_in + gap_in


def add_data_table(slide, body_sh, spec: dict):
    if body_sh is not None:
        body_sh._element.getparent().remove(body_sh._element)
    headers = spec["headers"]
    rows = spec["rows"]
    tbl_shape = slide.shapes.add_table(
        len(rows) + 1, len(headers), Inches(0.85), Inches(1.42), Inches(11.65), Inches(4.74)
    )
    tbl_shape.name = "N11_TBL_S06"
    tbl = tbl_shape.table
    for ci, w_in in enumerate(spec["col_widths"]):
        tbl.columns[ci].width = Inches(w_in)

    for ci, text in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor(0x1B, 0x36, 0x5D)
        p = cell.text_frame.paragraphs[0]
        r = p.add_run()
        r.text = text
        r.font.name = "Arial"
        r.font.size = Pt(13.5)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for ri, row_vals in enumerate(rows, 1):
        bg = RGBColor(0xF5, 0xF7, 0xFA) if ri % 2 == 1 else RGBColor(0xFF, 0xFF, 0xFF)
        for ci, val in enumerate(row_vals):
            cell = tbl.cell(ri, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = val
            r.font.name = "Arial"
            r.font.size = Pt(12.5)
            r.font.bold = (ci == 0)
            r.font.color.rgb = RGBColor(0x22, 0x22, 0x22)

    note_box = slide.shapes.add_textbox(Inches(0.85), Inches(6.32), Inches(11.65), Inches(0.45))
    note_box.name = "N11_NOTE_S06"
    tf = note_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = spec["note"]
    r.font.name = "Arial"
    r.font.size = Pt(12.0)
    r.font.italic = True
    r.font.color.rgb = RGBColor(0x44, 0x44, 0x44)


def add_two_col_refs(slide, body_sh, cols: tuple[list, list]):
    if body_sh is not None:
        body_sh._element.getparent().remove(body_sh._element)
    for col_idx, (items, left_in) in enumerate(((cols[0], 0.85), (cols[1], 6.80)), 1):
        tb = slide.shapes.add_textbox(Inches(left_in), Inches(1.18), Inches(5.65), Inches(5.65))
        tb.name = f"N11_REF_COL{col_idx}"
        tf = tb.text_frame
        tf.word_wrap = True
        for i, (tag, body) in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(5.0)
            p.line_spacing = 1.12
            r1 = p.add_run()
            r1.text = tag
            r1.font.name = "Arial"
            r1.font.bold = True
            r1.font.size = Pt(11.5)
            r2 = p.add_run()
            r2.text = body
            r2.font.name = "Arial"
            r2.font.bold = False
            r2.font.size = Pt(11.5)


def main(*, selected_slides=KEEP_SLIDES, output_path=PPTX_PATH) -> int:
    if not SOURCE_PPTX_PATH.is_file():
        raise FileNotFoundError(f"Thiếu deck nguồn 26 slide: {SOURCE_PPTX_PATH}")
    prs = Presentation(str(SOURCE_PPTX_PATH))
    if len(prs.slides) != 26:
        raise RuntimeError(f"Kỳ vọng deck nguồn 26 slide nhưng đọc thấy {len(prs.slides)} slide.")
    if not selected_slides or tuple(sorted(set(selected_slides))) != tuple(selected_slides):
        raise ValueError("Danh sách slide phải không rỗng, không trùng và theo thứ tự tăng dần.")
    if selected_slides[0] < 1 or selected_slides[-1] > len(prs.slides):
        raise ValueError("Số slide được chọn nằm ngoài deck nguồn.")

    prs.core_properties.author = "Nhóm 11"
    prs.core_properties.last_modified_by = "Nhóm 11"

    updated = 0
    for slide_num, slide in enumerate(prs.slides, 1):
        remove_tagged_shapes(slide)
        ensure_footer(slide, slide_num)

        spec = SLIDE_UPDATES.get(slide_num)
        if not spec:
            if slide_num in (6, 10, 12, 13):
                _, body_sh = find_title_and_body(slide)
                if body_sh is not None:
                    for p in body_sh.text_frame.paragraphs:
                        if p.runs and p.runs[0].text.startswith("• "):
                            p.runs[0].text = p.runs[0].text[2:]
                        for r in p.runs:
                            if "Cân bằng băng số bảng băm" in r.text:
                                r.text = r.text.replace("Cân bằng băng số bảng băm", "Cân bằng số bảng băm")
            continue

        if spec.get("notes_only"):
            if "notes" in spec:
                slide.notes_slide.notes_text_frame.text = spec["notes"]
            updated += 1
            continue

        title_sh, body_sh = find_title_and_body(slide)
        if title_sh is None:
            raise RuntimeError(f"Không tìm thấy tiêu đề trên Slide {slide_num}")

        if "table" in spec:
            title_sh.left, title_sh.top, title_sh.width, title_sh.height = (
                Inches(0.85), Inches(0.24), Inches(11.57), Inches(0.95)
            )
            set_title_text(title_sh, spec["title"], 24.0)
            add_data_table(slide, body_sh, spec["table"])
        elif "refs_two_col" in spec:
            title_sh.left, title_sh.top, title_sh.width, title_sh.height = (
                Inches(0.85), Inches(0.22), Inches(11.57), Inches(0.75)
            )
            set_title_text(title_sh, spec["title"], 24.0)
            add_two_col_refs(slide, body_sh, spec["refs_two_col"])
        else:
            if body_sh is None:
                raise RuntimeError(f"Không tìm thấy khung nội dung trên Slide {slide_num}")
            has_fig = bool(spec.get("figure")) or bool(spec.get("figures_pair"))
            if has_fig:
                title_h = 0.75 if spec.get("body_box") else 0.80
                title_sh.left, title_sh.top, title_sh.width, title_sh.height = (
                    Inches(0.85), Inches(0.22), Inches(11.57), Inches(title_h)
                )
                if "title" in spec:
                    set_title_text(title_sh, spec["title"], spec.get("title_font_pt", 24.0))
                else:
                    for p in title_sh.text_frame.paragraphs:
                        for r in p.runs:
                            r.font.size = Pt(22)

                bx, by, bw, bh = spec.get("body_box", (0.85, 1.10, 11.65, 2.30))
                body_sh.left, body_sh.top, body_sh.width, body_sh.height = (
                    Inches(bx), Inches(by), Inches(bw), Inches(bh)
                )
                set_bullets(
                    body_sh,
                    spec["bullets"],
                    font_pt=spec.get("font_pt", 13.5),
                    space_after_pt=4.5,
                    bold_prefix=spec.get("bold_prefix", False),
                )
                if "figures_pair" in spec:
                    add_pair_figures(slide, spec["figures_pair"])
                else:
                    top_in, max_w_in, max_h_in = spec.get("fig_box", (3.48, 11.4, 3.36))
                    add_centered_figure(
                        slide,
                        spec["figure"],
                        top_in=top_in,
                        max_w_in=max_w_in,
                        max_h_in=max_h_in,
                        tag=spec.get("fig_tag", f"{TAG_FIG_PREFIX}S{slide_num:02d}"),
                    )
            else:
                title_sh.left, title_sh.top, title_sh.width, title_sh.height = (
                    Inches(0.85), Inches(0.24), Inches(11.57), Inches(0.95)
                )
                if "title" in spec:
                    set_title_text(title_sh, spec["title"], 24.0)
                body_sh.left, body_sh.top, body_sh.width, body_sh.height = (
                    Inches(0.85), Inches(1.40), Inches(11.65), Inches(5.30)
                )
                font_pt = spec.get("font_pt", 16.0 if len(spec["bullets"]) >= 4 else 17.0)
                set_bullets(body_sh, spec["bullets"], font_pt=font_pt, space_after_pt=10.0)

        if "notes" in spec:
            slide.notes_slide.notes_text_frame.text = spec["notes"]

        updated += 1

    keep_presentation_slides(prs, selected_slides)
    if len(prs.slides) != len(selected_slides):
        raise RuntimeError(f"Kỳ vọng {len(selected_slides)} slide nhưng đọc thấy {len(prs.slides)} slide.")
    prs.save(str(output_path))
    print(f"UPDATED {updated} source slides and saved {output_path.name} (total={len(prs.slides)} slides).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
