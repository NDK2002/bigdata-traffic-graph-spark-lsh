"""Tạo bộ slide báo cáo ngắn 15 trang từ deck nguồn 26 slide (Nhóm 11).

Chạy lặp lại từ deck nguồn trong `05_report_slides/source/`:
- Giữ nguyên theme CITD/UIT và cập nhật nội dung/số liệu trên deck nguồn.
- Cập nhật nội dung các slide số liệu/thực nghiệm theo commit `48f5357` và
  `05_report_slides/Checklist_Doi_Chieu_So_Lieu_Bao_Cao.md`.
- Gắn các hình đã kiểm chứng (`N11_FIG_*`) và thống nhất footer (`N11_FOOTER`) cho các slide thực nghiệm.
- Ghi chú trạng thái Cổng A, Cổng B và nghiệm thu Dashboard trong Speaker Notes.
- Mặc định chọn 15 slide; có thể gọi main(selected_slides=..., output_path=...)
  để tạo bản đầy đủ mà không ghi đè deck ngắn.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

BASE_DIR = Path(__file__).resolve().parent
PPTX_PATH = BASE_DIR / "Khung Slide Báo cáo Phân tích dữ liệu lớn.pptx"
SOURCE_PPTX_PATH = BASE_DIR / "05_report_slides/source/Khung Slide Báo cáo Phân tích dữ liệu lớn 26 slide.pptx"
KEEP_SLIDES = (1, 3, 7, 8, 9, 15, 17, 18, 19, 20, 21, 23, 24, 25, 26)

FIG_2_1 = BASE_DIR / "05_report_slides/figures/fig_2_1_hang_xanh_gaussian_graph.png"
FIG_3_1 = BASE_DIR / "05_report_slides/figures/fig_3_1_gigo_and_weather_context.png"
FIG_3_5 = BASE_DIR / "05_report_slides/figures/fig_3_5_spark_tuning_scaling.png"
FIG_KB2_TIME = BASE_DIR / "03_benchmarks_similarity/figures/benchmark_pems_bay_wall_time.png"
FIG_KB3_K7 = BASE_DIR / "03_benchmarks_similarity/figures/knn_lsh_faiss_recall_latency.png"
FIG_KB3_K6 = BASE_DIR / "05_report_slides/figures/fig_3_6_knn_lsh_faiss_tradeoff.png"

FOOTER_TEXT = "Trường Đại học Công nghệ Thông tin, ĐHQG-HCM | Nhóm 11 – Phân tích Dữ liệu lớn"
TAG_FIG_PREFIX = "N11_FIG_"
TAG_FOOTER = "N11_FOOTER"
TAG_SLIDENUM = "N11_SLIDENUM"


SLIDE_UPDATES: dict[int, dict] = {
    3: {
        "bullets": [
            "Dữ liệu giao thông thông minh phát sinh mỗi 5 phút trên đồ thị không–thời gian quy mô hàng chục triệu bản ghi.",
            "Thách thức thực tế: METR-LA có 8,11% ô 0.0 mất tín hiệu; Pandas chạm trần bộ nhớ (> 3.217 MiB) ở 16,94M dòng; Exact KNN O(N·d) tăng tuyến tính (81,67 ms ở 16,92M vector).",
            "Hướng tiếp cận: Kết hợp chuẩn Big Data quốc tế (METR-LA / PEMS-BAY) làm xương sống đo kiểm và Case Study Hàng Xanh (20 nút, 37 cung) tại TP.HCM.",
        ],
    },
    4: {
        "bullets": [
            "Pipeline phân tán Apache Spark 3.5 + Columnar Parquet phân vùng year_month (nén Snappy, giảm 3,22× – 7,11× dung lượng lưu trữ).",
            "Kiểm toán GIGO 24,03 triệu ô & làm sạch PySpark; đối chứng Pandas vs. PySpark (1M – 16,94M dòng) và Exact KNN vs. Spark LSH vs. FAISS HNSW (đến 16,92M vector).",
            "Trực quan hóa GIS Hàng Xanh (19/20 chỉ tiêu PASS) + Open-Meteo (2.160 giờ) trên Web Dashboard Streamlit 4 trang; tuân thủ nguyên tắc không ghép OLS chéo vùng.",
        ],
    },
    5: {
        "bullets": [
            "Volume & Velocity: PEMS-BAY (16.937.700 dòng, 325 nút) và METR-LA (7.094.304 dòng, 207 nút) theo lưới 5 phút.",
            "Variety: Chuỗi thời gian CSV / Parquet TIMESTAMP_NTZ, đồ thị có hướng G=(V,E,W) (OSMnx/GraphML), chuỗi khí tượng Open-Meteo (JSON/CSV).",
            "Veracity & Value: Xử lý 575.302 ô 0.0 (METR-LA) & 1.389 điểm bất thường (PEMS-BAY); truy vấn FAISS HNSW chỉ 0,204 – 0,516 ms trên 6,28M – 16,92M vector.",
        ],
    },
    7: {
        "bullets": [
            "Gap 1 (Xử lý quy mô lớn): Pandas chạm trần bộ nhớ ở rolling 16,94M dòng (> 3.217 MiB) → PySpark 48 partitions + Parquet hoàn tất trong 4,179 s (2.185 MiB RAM).",
            "Gap 2 (Truy vấn tương đồng): Exact KNN chậm tuyến tính (23,002 ms / 81,670 ms ở 6,28M / 16,92M vector) → FAISS HNSW đạt 0,204 ms (113×, Recall@10=0,9965) và 0,516 ms (158×, Recall@10=0,9740); mốc sơ bộ 1,41M đạt 0,148 ms (35×).",
            "Gap 3 (Kiểm chứng thực địa VN): Đồ thị Hàng Xanh (20 nút, 37 cung, 19/20 tiêu chí GIS PASS gồm 14/15 Hàng Xanh + 5/5 METR-LA, 0 FAIL) + bối cảnh Open-Meteo trên Dashboard 4 trang.",
        ],
    },
    8: {
        "bullets": [
            "Tư duy phân tán HDFS & Columnar Parquet (nén Snappy, phân vùng year_month, TIMESTAMP_NTZ) giảm mạnh I/O đĩa.",
            "Spark DAG + Catalyst + AQE xử lý song song trong bộ nhớ, tránh ghi đĩa trung gian như MapReduce cổ điển.",
            "Tinh chỉnh [K4] (48 shuffle partitions, AQE 16 MiB, KryoSerializer, Arrow fallback=false): export_windows 16,94M giảm 25% thời gian (47,75 s → 36,00 s) và 34% RAM (5.273 → 3.504 MB).",
        ],
        "figure": FIG_3_5,
    },
    9: {
        "bullets": [
            "Nguyên lý GIGO trên PySpark: coi speed = 0.0 (sentinel mất tín hiệu), null/NaN hoặc ngoài (0, 80] mph là điểm cần khôi phục.",
            "Nội suy tuyến tính theo timestamp, giới hạn tối đa 3 điểm liên tiếp (2 mốc neo ≤ 20 phút) để không nối qua khoảng hở dài hay bước nhảy DST; điểm không khôi phục được bị loại khỏi bản sạch.",
            "Ứng viên ngoại lai IQR tính riêng theo cảm biến và mặc định giữ lại (tốc độ thấp có thể là ùn tắc thật); giữ nguyên đơn vị mph cho benchmark K7 (Min-Max/Z-score chỉ áp dụng khi đưa sang mô hình học sâu).",
        ],
    },
    11: {
        "bullets": [
            "Đồ thị có hướng G=(V,E,W) chuẩn UTM 48N: Hàng Xanh 20 nút (HX_01–HX_20), 37 cung (28 hai chiều + 9 một chiều, tổng dài 12.706,71 m).",
            "Trọng số Gaussian W_ij = exp(−dist_Dijkstra² / σ²) với 343 đường đi hữu hạn (μ = 1.257,44 m, σ = 626,83 m), κ = 1.000 m, ε = 0,1 → 135/400 ô khác 0 (33,8%).",
            "Làm khung không gian cho truy vấn tương đồng và chuẩn bị ma trận Laplacian chuẩn hóa L = I − D^(−1/2)WD^(−1/2).",
        ],
        "figure": FIG_2_1,
    },
    14: {
        "bullets": [
            "IVF (Inverted File Index): Phân vùng không gian Voronoi, chỉ quét nprobe cụm gần nhất (trình bày cơ sở lý thuyết ở Chương 2).",
            "PQ (Product Quantization): Nén vector con thành mã lượng tử giúp giảm mạnh bộ nhớ cho tập hàng trăm triệu đến hàng tỷ vector.",
            "HNSW (Hierarchical Navigable Small World — trọng tâm thực nghiệm): Đồ thị đa tầng (IndexHNSWFlat, M=16/32, efConstruction=40/100/200, efSearch=16..128) đạt Recall@10 > 0,97 và độ trễ dưới 1 ms.",
        ],
    },
    15: {
        "bullets": [
            "METR-LA: 207 cảm biến, 7.094.304 bản ghi (34.272 mốc 5 phút), CSV 69,43 MiB → Parquet 9,77 MiB (7,11×, 4 partitions).",
            "PEMS-BAY: 325 cảm biến, 16.937.700 bản ghi (52.116 mốc 5 phút), CSV 81,75 MiB → Parquet 25,39 MiB (3,22×, 6 partitions).",
            "Case Study TP.HCM: Đồ thị OSMnx Hàng Xanh (20 nút, 37 cung, 12.706,71 m) & chuỗi khí tượng Open-Meteo 90 ngày (2.160 giờ; nhiệt độ TB 27,81°C; tổng mưa 696,5 mm).",
        ],
    },
    16: {
        "bullets": [
            "Hạ tầng đo kiểm: (1) Linux aarch64 (4 vCPU, 3,82 GiB RAM) cho benchmark Pandas vs. PySpark [D1–D3]; (2) VM Ubuntu 24.04 x86_64 (6 vCPU, 7,75 GiB RAM cho Spark Tuning [K4] & sơ bộ [K6]; nâng lên 15,6 GiB RAM cho [K7] stride=1 raw/sạch); (3) WSL/Linux & Python 3.10–3.11 cho GIGO [T4–T5], Cổng A và Dashboard.",
            "Bộ chỉ số hệ thống: Wall-clock Time (s, trung vị nhiều lần lặp), Peak RSS toàn cây tiến trình (MiB/MB), Speedup và trạng thái giới hạn bộ nhớ (mem_limit / OOM).",
            "Bộ chỉ số truy vấn: Recall@10 (chuẩn khoảng cách float64), Candidate Fraction (%), độ trễ mean / p50 / p95 (ms), QPS và dung lượng chỉ mục (index_mb).",
        ],
    },
    17: {
        "bullets": [
            "Audit thô [T3]: METR-LA có 575.302 ô 0.0 (8,11%; 34 cảm biến ≥ 10%, đỉnh giờ 00:00 là 10,45%, top 718076 là 20,10%); PEMS-BAY có 521 ô 0.0 và 868 ngoại lai > 80 mph.",
            "Pipeline PySpark GIGO (PR #12): METR-LA 7.094.304 → 6.543.256 dòng (24.254 nội suy, 551.048 loại, 34,871 s); PEMS-BAY 16.937.700 → 16.937.179 dòng (868 nội suy, 521 loại, 57,131 s).",
            "Lưu ý lưới 5 phút: Bản sạch hết null/0/ngoại lai nhưng còn gap (11.016 gap ở METR-LA; 393 gap gồm 3.900 mốc chuyển DST 12/03/2017 ở PEMS-BAY) → bắt buộc kiểm tra end_ts − start_ts = 55 phút khi tạo cửa sổ.",
        ],
        "figure": FIG_3_1,
        "notes": "[Tuần 8 — Đã chốt Cổng A qua PR #16] @ptrungdev đã kiểm chứng độc lập trên toàn bộ 532 cảm biến bằng verify_gate_a.py (11/12, kèm CSV & SHA-256 tại 02_pyspark_gigo/evidence_gate_a/): khớp 100% số hàng, nguồn gốc gap/DST và số cửa sổ K7 (+150.886 METR-LA, +5.006 PEMS-BAY); quy tắc span=55 phút không nối qua gap.",
    },
    18: {
        "bullets": [
            "Đối chứng cùng tác vụ đọc/quét, GroupBy cảm biến×giờ và Rolling mean 60 phút trên lát cắt PEMS-BAY 1M → 5M → 10M → 16,94M dòng (Run 2befd6f5).",
            "Ở mốc 16,94M dòng tác vụ Rolling: Pandas chạm trần bộ nhớ (mem_limit > 3.217 MiB, không có số đo), trong khi PySpark hoàn tất trong 4,179 s với đỉnh RAM ổn định 2.185 MiB.",
            "Ở mốc nhỏ 1M dòng, Spark chịu chi phí khởi động JVM (startup median = 3,08 s), nhưng bứt tốc rõ rệt ở GroupBy/Rolling khi vượt ngưỡng > 5M–10M bản ghi.",
        ],
        "figure": FIG_KB2_TIME,
    },
    19: {
        "bullets": [
            "Chính thức [K7] (stride=1, k=10, 200 truy vấn, dữ liệu thô, trung vị lặp): METR-LA (6,28M) Exact 23,002 ms vs. HNSW (M=32, efC=40, efS=64) 0,204 ms (113×, Recall@10=0,9965, index 1.915,9 MiB); PEMS-BAY (16,92M) Exact 81,670 ms vs. HNSW 0,516 ms (158×, Recall@10=0,9740, index 5.166,9 MiB).",
            "Giới hạn Spark BRP-LSH: ở stride=12 (1,41M) chậm hơn Exact 94× (485–493 ms, lọc ứng viên 82–97%); join gặp giới hạn bộ nhớ driver 8g khi L=32. Chưa đo LSH stride=1 toàn tập.",
            "Đối chứng raw→sạch [K7] (PR #15 & Cổng A PR #16, 75 dòng ok): METR-LA (6,43M, +150.886 cửa sổ) HNSW efS=64 đạt 0,998 / 0,213 ms; PEMS-BAY (16,93M, +5.006 cửa sổ) đạt 0,990 / 0,490 ms — làm sạch giữ nguyên đánh đổi HNSW, không nối qua gap/DST.",
        ],
        "figure": FIG_KB3_K7,
        "notes": "[Tuần 8 — Đã chốt Cổng A (PR #16) & Cổng B (PR #15)] Đã tích hợp số liệu đối chứng raw→sạch (6 run_id ngày 09/12) và xác nhận độc lập 532 cảm biến (verify_gate_a.py ngày 11/12). Lưu ý: mẫu truy vấn raw và sạch bốc riêng nên phép so sánh cùng truy vấn vẫn là đối chứng ghép cặp 10K cục bộ (06/12).",
    },
    20: {
        "bullets": [
            "Đồ thị thực địa OSMnx Hàng Xanh: 20 nút (HX_01–HX_20), 37 cung (9 một chiều, 28 hai chiều), σ = 626,83 m; kiểm định --strict đạt 19/20 PASS (14/15 Hàng Xanh + 1 WARN HX_20 + 5/5 METR-LA, 0 FAIL).",
            "Bối cảnh khí tượng Open-Meteo (90 ngày, 2.160 giờ): nhiệt độ TB 27,81°C, ẩm 82,51%, gió 7,37 km/h; 898/2.160 giờ mưa (41,6%) trên 88/90 ngày, tổng 696,5 mm (đỉnh ngày 41,6 mm, đỉnh giờ 10,4 mm/h, 111 giờ ≥ 2,0 mm/h).",
            "Kỷ luật khoa học: Trình bày thời tiết như bối cảnh GIS TP.HCM trên Dashboard; chưa chạy OLS mưa–tốc độ do chưa có chuỗi vận tốc cảm biến Hàng Xanh cùng kỳ.",
        ],
        "figure": FIG_KB3_K6,
        "skip_figure": True,
    },
    21: {
        "bullets": [
            "Ứng dụng Streamlit 4 trang (04_hcm_dashboard/app.py, PR #10 + bản vá 48f5357): (1) Tổng quan pipeline, (2) GIS Hàng Xanh / METR-LA & thời tiết Open-Meteo, (3) Benchmark Explorer, (4) LSH/ANN Explorer.",
            "Số liệu nạp trực tiếp từ các tệp CSV đã commit trong repo (không nhập tay); trang LSH/ANN mặc định gộp trung vị các lần lặp K7 theo (stride, k, cấu hình máy) và có nút tắt gộp để soi từng run_id.",
            "Giữ minh bạch trạng thái thực nghiệm: phân biệt rõ nguồn dữ liệu, hiển thị riêng danh sách cấu hình bị dừng/bỏ qua (mem_limit, skipped, oom) thay vì biến thành số 0 giả.",
            "AppTest 4/4 trang ngày 13/12; kiểm tra trực quan 24 mục ngày 14/12, có 8 ảnh minh chứng; mục L5 PASS có điều kiện.",
            "Hai ô độ trễ Exact KNN raw khác do Dashboard gộp 9 lần đo, còn bảng đối chứng raw–clean dùng 3 lần cùng mẻ.",
        ],
        "notes": "[Cập nhật 14/12] Biên bản nghiệm thu và tám ảnh tại 04_hcm_dashboard/nghiem_thu_dashboard.md và nghiem_thu_anh/. Đối chiếu 18/20 ô khớp trực tiếp; hai ô Exact KNN raw dùng 9 lần đo trên Dashboard so với 3 lần cùng mẻ efConstruction=40 ở bảng đối chứng. Ảnh GIS được chụp khi không có Internet nên không có nền OSM.",
    },
    22: {
        "bullets": [
            "Phần 1 (00:00–03:30): Kiến trúc repo, Data Contract Parquet (csv_to_partitioned_parquet.py), kết quả GIGO PySpark (gigo_cleaning.py + JSON) và kiểm chứng độc lập Cổng A (verify_gate_a.py).",
            "Phần 2 (03:30–08:30): Trình diễn benchmark Pandas vs. PySpark (benchmark_scaling_pandas_vs_spark.py) và đối chứng Exact KNN / Spark LSH / FAISS HNSW raw/sạch (benchmark_knn_lsh_faiss.py, plot_recall_latency.py).",
            "Phần 3 (08:30–12:00): Kiểm định GIS --strict (build_gis_inspection_map.py) và thao tác trực tiếp trên Web Dashboard Streamlit 4 trang (streamlit run 04_hcm_dashboard/app.py).",
            "Phần 4 (12:00–13:00): Kiểm chứng khả năng tái lập qua bộ unit test (34/34 PASS ngày 15/12, gồm verify_gate_a.py và AppTest 4 view) và đối chiếu Checklist truy vết số liệu Chương 3; chạy lại trước khi quay.",
        ],
    },
    23: {
        "bullets": [
            "Hoàn thiện pipeline Big Data từ thu thập, chuẩn hóa Parquet NTZ (nén 3,22×–7,11×) đến làm sạch GIGO PySpark trên 24,03 triệu bản ghi METR-LA & PEMS-BAY.",
            "Chứng minh định lượng hai ưu thế cốt lõi: PySpark vượt ngưỡng tràn RAM của Pandas tại 16,94M dòng (4,179 s / 2.185 MiB) và FAISS HNSW tăng tốc 113×–158× so với Exact KNN (0,204–0,516 ms, Recall@10 = 0,974–0,997).",
            "Hoàn chỉnh Case Study TP.HCM (Hàng Xanh 20 nút / 37 cung, 19/20 chỉ tiêu GIS PASS) cùng Web Dashboard Streamlit 4 trang nhất quán nguồn CSV.",
            "Hồ sơ cuối gồm báo cáo Word/PDF, slide, dữ liệu, mã nguồn và hai video; bản nộp còn cần review và kiểm tra định dạng.",
        ],
    },
    24: {
        "bullets": [
            "Hạn chế 1 (Hạ tầng): Cụm Spark chạy chế độ local[*] trên máy đơn/VM nên chưa đo chi phí truyền mạng cụm đa node; bộ dữ liệu sạch GIGO có khoảng trống lưới 5 phút đòi hỏi lọc thời gian chặt chẽ.",
            "Hạn chế 2 (Thuật toán & Dữ liệu VN): Spark BRP-LSH không phù hợp vector vận tốc 12 chiều mật độ cao; nút giao Hàng Xanh chưa có chuỗi đo tốc độ cảm biến 24/7 cùng kỳ để chạy hồi quy OLS.",
            "Hướng phát triển: Triển khai cụm Spark đa node + Apache Kafka Structured Streaming theo thời gian thực, kết nối dữ liệu camera/GPS ITS TP.HCM và nối thẳng bộ Parquet sạch sang mô hình dự báo ST-GNN / GraphRAG.",
        ],
    },
}


def find_title_and_body(slide):
    text_shapes = [
        sh for sh in slide.shapes
        if sh.has_text_frame and sh.name not in (TAG_FOOTER, TAG_SLIDENUM)
    ]
    # Lọc bỏ footer và số trang ở cuối slide (top >= 6.8 in)
    main_shapes = [sh for sh in text_shapes if sh.top < Inches(6.8)]
    main_shapes.sort(key=lambda s: s.top)
    if len(main_shapes) < 2:
        return None, None
    return main_shapes[0], main_shapes[1]


def remove_tagged_shapes(slide):
    for sh in list(slide.shapes):
        if sh.name.startswith(TAG_FIG_PREFIX) or sh.name in (TAG_FOOTER, TAG_SLIDENUM):
            sh._element.getparent().remove(sh._element)


def ensure_footer(slide, slide_num: int):
    # Các slide 3–11 và 25 đã có sẵn footer của template Google Slides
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
        from pptx.enum.text import PP_ALIGN

        nb = slide.shapes.add_textbox(Inches(0.05), Inches(7.17), Inches(0.40), Inches(0.28))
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


def set_bullets(body_shape, bullets: list[str], font_pt: float, space_after_pt: float):
    tf = body_shape.text_frame
    tf.clear()
    tf.word_wrap = True
    for i, text in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after_pt)
        p.line_spacing = 1.12
        run = p.add_run()
        # Placeholder đã có bullet mặc định của slide layout, không thêm ký tự "• " trùng lặp
        run.text = text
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

    updated = 0
    for slide_num, slide in enumerate(prs.slides, 1):
        remove_tagged_shapes(slide)
        ensure_footer(slide, slide_num)

        spec = SLIDE_UPDATES.get(slide_num)
        if not spec:
            # Gỡ ký tự "• " trùng lặp (nếu có) và sửa lỗi chính tả nhỏ ở các slide lý thuyết giữ nguyên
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

        title_sh, body_sh = find_title_and_body(slide)
        if title_sh is None or body_sh is None:
            raise RuntimeError(f"Không tìm thấy title/body trên Slide {slide_num}")

        has_fig = bool(spec.get("figure")) and not spec.get("skip_figure", False)
        if has_fig:
            # Luôn gán đủ cả 4 tọa độ (left, top, width, height) để tránh lỗi placeholder mất width trong python-pptx
            title_sh.left = Inches(0.85)
            title_sh.top = Inches(0.22)
            title_sh.width = Inches(11.57)
            title_sh.height = Inches(0.82)
            for p in title_sh.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(22)
            body_sh.left = Inches(0.85)
            body_sh.top = Inches(1.12)
            body_sh.width = Inches(11.65)
            body_sh.height = Inches(2.25)
            set_bullets(body_sh, spec["bullets"], font_pt=13.5, space_after_pt=4.5)
            add_centered_figure(
                slide,
                spec["figure"],
                top_in=3.48,
                max_w_in=11.4,
                max_h_in=3.36,
                tag=f"{TAG_FIG_PREFIX}S{slide_num:02d}",
            )
        else:
            title_sh.left = Inches(0.85)
            title_sh.top = Inches(0.24)
            title_sh.width = Inches(11.57)
            title_sh.height = Inches(1.02)
            body_sh.left = Inches(0.85)
            body_sh.top = Inches(1.42)
            body_sh.width = Inches(11.65)
            body_sh.height = Inches(5.35)
            font_pt = 16.0 if len(spec["bullets"]) >= 4 else 17.0
            set_bullets(body_sh, spec["bullets"], font_pt=font_pt, space_after_pt=10.0)

        if "notes" in spec:
            notes_tf = slide.notes_slide.notes_text_frame
            notes_tf.text = spec["notes"]

        updated += 1

    keep_presentation_slides(prs, selected_slides)
    if len(prs.slides) != len(selected_slides):
        raise RuntimeError(f"Kỳ vọng {len(selected_slides)} slide nhưng đọc thấy {len(prs.slides)} slide.")
    prs.save(str(output_path))
    print(f"UPDATED {updated} source slides and saved {output_path.name} (total={len(prs.slides)} slides).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
