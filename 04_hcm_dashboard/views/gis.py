import sys
from pathlib import Path

_DASH_DIR = str(Path(__file__).resolve().parents[1])
if _DASH_DIR not in sys.path:
    sys.path.insert(0, _DASH_DIR)

import streamlit as st  # noqa: E402

import dashboard_data as data  # noqa: E402

STATUS_ICON = {"PASS": "✅ PASS", "WARN": "⚠️ WARN", "FAIL": "❌ FAIL"}


def embed_map(html: str, height: int = 620) -> None:
    """Bản đồ Folium do chính repo sinh ra. st.iframe có từ Streamlit 1.5x, bản cũ hơn dùng components.html."""
    if hasattr(st, "iframe"):
        st.iframe(html, height=height)
    else:
        import streamlit.components.v1 as components

        components.html(html, height=height)


def show_checks(checks) -> None:
    counts = checks["Kết quả"].value_counts()
    st.caption(" · ".join(f"{STATUS_ICON[s]}: {counts.get(s, 0)}" for s in ("PASS", "WARN", "FAIL")))
    st.dataframe(checks.assign(**{"Kết quả": checks["Kết quả"].map(STATUS_ICON)}),
                 hide_index=True, width="stretch")


st.title("GIS kiểm chứng")
st.caption("Bản đồ dựng lại trực tiếp từ CSV trong `01_data_ingestion/` bằng cùng code với "
           "`04_hcm_dashboard/build_gis_inspection_map.py`.")

tab_hx, tab_la = st.tabs(["Đồ thị Hàng Xanh", "Cảm biến METR-LA"])

with tab_hx:
    nodes, edges, checks = data.hang_xanh()
    oneway = int((~edges["has_reverse"]).sum())
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Nút giao", len(nodes))
    c2.metric("Cạnh có hướng", len(edges))
    c3.metric("Cạnh một chiều", oneway)
    c4.metric("Tổng độ dài cạnh có hướng", f"{data.fmt_float(edges['length'].sum() / 1000, 2)} km",
              help=f"Cộng độ dài của cả {len(edges)} cạnh có hướng, đoạn đường hai chiều được tính hai lần.")
    html = data.map_html("hang_xanh")
    embed_map(html)
    st.caption("Nét đứt có mũi tên: cạnh chỉ có một chiều. Cạnh vẽ thẳng giữa hai nút vì bảng cạnh không mang geometry.")
    st.download_button("Tải bản đồ HTML", html, file_name="hang_xanh_gis_check.html", mime="text/html")
    st.subheader("Kết quả kiểm tra")
    show_checks(checks)
    with st.expander("Bảng nút và cạnh"):
        st.dataframe(nodes, hide_index=True, width="stretch")
        st.dataframe(edges.drop(columns=["has_reverse", "straight_m", "length_ratio"], errors="ignore"),
                     hide_index=True, width="stretch")

with tab_la:
    sensors, audit, checks = data.metr_la()
    c1, c2, c3 = st.columns(3)
    c1.metric("Cảm biến", len(sensors))
    if audit is not None:
        c2.metric("Tỷ lệ giá trị 0 nhỏ nhất", f"{data.fmt_float(audit['zero_pct'].min(), 2)}%")
        c3.metric("Cảm biến có giá trị 0 ≥ 15%", int((audit["zero_pct"] >= 15).sum()))
    html = data.map_html("metr_la")
    embed_map(html)
    st.caption("Màu điểm theo tỷ lệ giá trị 0 của từng cảm biến. Mọi cảm biến đều có tối thiểu khoảng 6,3% giá trị 0, "
               "phần này đến từ các mốc cả 207 cảm biến cùng báo 0 (mất tín hiệu toàn mạng).")
    st.download_button("Tải bản đồ HTML", html, file_name="metr_la_sensors_map.html", mime="text/html")
    st.subheader("Kết quả kiểm tra")
    show_checks(checks)
    if audit is not None:
        with st.expander("Bảng audit theo cảm biến"):
            st.dataframe(audit, hide_index=True, width="stretch")
