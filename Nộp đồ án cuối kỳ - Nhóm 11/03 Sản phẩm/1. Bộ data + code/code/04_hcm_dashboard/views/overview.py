import sys
from pathlib import Path

_DASH_DIR = str(Path(__file__).resolve().parents[1])
if _DASH_DIR not in sys.path:
    sys.path.insert(0, _DASH_DIR)

import streamlit as st  # noqa: E402

import dashboard_data as data  # noqa: E402

st.title("Pipeline dữ liệu lớn giao thông đồ thị không–thời gian")
st.caption("Apache Spark + Parquet + LSH/ANN · METR-LA / PEMS-BAY · Case study Hàng Xanh, TP.HCM")

sizes = data.dataset_sizes()
try:
    nodes, edges, _ = data.hang_xanh()
except FileNotFoundError:
    nodes, edges = None, None
try:
    sensors, _, _ = data.metr_la()
except FileNotFoundError:
    sensors = None

metrics = [
    (
        f"{row['Bộ dữ liệu']} · bản ghi",
        data.fmt_int(row["Tổng bản ghi"]),
        f"{data.fmt_int(row['Mốc thời gian (5 phút)'])} mốc × {row['Cảm biến']} cảm biến",
    )
    for _, row in sizes.iterrows()
]
metrics += [
    ("Đồ thị Hàng Xanh", f"{len(nodes)} nút · {len(edges)} cạnh" if nodes is not None and edges is not None else "Thiếu dữ liệu", None),
    ("Cảm biến METR-LA có tọa độ", f"{len(sensors)}" if sensors is not None else "Thiếu dữ liệu", None),
]
for col, (label, value, help_text) in zip(st.columns(len(metrics)), metrics):
    col.metric(label, value, help=help_text)

st.subheader("Luồng xử lý")
st.graphviz_chart("""
digraph pipeline {
  rankdir=LR; bgcolor="transparent";
  node [shape=box, style="rounded,filled", fillcolor="#f4f3ef", color="#c3c2b7", fontname="Helvetica", fontsize=11];
  edge [color="#898781"];
  src_la  [label="METR-LA / PEMS-BAY\\nCSV wide (Zenodo)"];
  src_osm [label="OSMnx\\nđồ thị Hàng Xanh"];
  src_met [label="Open-Meteo\\nthời tiết Hàng Xanh"];
  parquet [label="Parquet long-format\\npartition year_month"];
  gigo    [label="GIGO: zero sentinel,\\nIQR, nội suy"];
  bench   [label="Benchmark Pandas vs PySpark\\n1M → 17M dòng"];
  vec     [label="Vector cửa sổ trượt\\n12 bước = 60 phút"];
  knn     [label="Exact KNN · Spark LSH\\nFAISS (HNSW / IVF)"];
  gis     [label="GIS kiểm chứng\\nFolium"];
  dash    [label="Dashboard\\nStreamlit", fillcolor="#e7effa", color="#2a78d6"];
  src_la -> parquet -> gigo -> vec -> knn;
  knn -> dash;
  parquet -> bench -> dash;
  src_osm -> gis -> dash;
  src_met -> gis [style=dashed];
  src_met -> dash;
}
""", width="stretch")
st.caption("Nét liền: luồng đã kết nối trực tiếp lên bản dashboard này (gồm LSH/ANN và bối cảnh thời tiết Open-Meteo). "
           "Nét đứt: Open-Meteo chưa ghép định lượng lên đồ thị Hàng Xanh vì chưa có dữ liệu tốc độ thực địa.")

st.subheader("Dữ liệu nguồn")
if sizes.empty:
    st.info("Chưa có bảng audit GIGO (`01_data_ingestion/*_sensor_audit.csv`).")
else:
    st.dataframe(
        sizes.assign(**{c: sizes[c].map(data.fmt_int) for c in ("Mốc thời gian (5 phút)", "Tổng bản ghi")},
                     **{"Tỷ lệ giá trị 0 (%)": sizes["Tỷ lệ giá trị 0 (%)"].map(data.fmt_float)}),
        hide_index=True, width="stretch",
    )
    st.caption("Số bản ghi và tỷ lệ giá trị 0 tính từ bảng thống kê GIGO theo cảm biến "
               "(`01_data_ingestion/*_sensor_audit.csv`). Giá trị 0 là tín hiệu mất kết nối của cảm biến.")

st.subheader("Nguyên tắc ghép dữ liệu")
st.markdown(
    "- Thời tiết Hàng Xanh chỉ là bối cảnh GIS. Không ghép với METR-LA / PEMS-BAY vì khác khu vực và kỳ quan sát.\n"
    "- Hồi quy OLS mưa–tốc độ chỉ chạy khi có chuỗi giao thông và thời tiết cùng khu vực, cùng thời gian.\n"
    "- `timestamp` giữ nguyên nhãn thời gian nguồn, không gắn múi giờ (`TIMESTAMP_NTZ`, độ phân giải micro giây)."
)

st.subheader("Cấu trúc các module mã nguồn")
st.dataframe(
    [
        {"Thư mục": "01_data_ingestion", "Nội dung": "Tải dữ liệu, chuyển Parquet, đồ thị Hàng Xanh, audit GIGO"},
        {"Thư mục": "02_pyspark_gigo", "Nội dung": "Môi trường Spark, chuẩn hóa lược đồ Parquet, pipeline làm sạch"},
        {"Thư mục": "03_benchmarks_similarity", "Nội dung": "Benchmark Pandas vs PySpark, KNN / LSH / FAISS"},
        {"Thư mục": "04_hcm_dashboard", "Nội dung": "Bản đồ GIS kiểm chứng và dashboard này"},
    ],
    hide_index=True, width="stretch",
)
