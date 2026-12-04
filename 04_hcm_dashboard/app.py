"""[D4] Web Dashboard Streamlit — Nhóm 11, Phân tích dữ liệu lớn.

Chạy từ thư mục gốc repo:
    streamlit run 04_hcm_dashboard/app.py
"""
from pathlib import Path

import streamlit as st

VIEWS = Path(__file__).resolve().parent / "views"

st.set_page_config(page_title="Nhóm 11 · Big Data giao thông", page_icon=":material/traffic:", layout="wide")

navigation = st.navigation([
    st.Page(VIEWS / "overview.py", title="Tổng quan pipeline", icon=":material/hub:", default=True),
    st.Page(VIEWS / "gis.py", title="GIS Hàng Xanh, METR-LA & thời tiết", icon=":material/map:"),
    st.Page(VIEWS / "benchmark.py", title="Benchmark Explorer", icon=":material/speed:"),
    st.Page(VIEWS / "similarity.py", title="LSH/ANN Explorer", icon=":material/scatter_plot:"),
])
st.sidebar.caption("Nhóm 11 · DS200 Phân tích dữ liệu lớn · UIT")
navigation.run()
