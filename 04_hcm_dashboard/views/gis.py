import sys
from pathlib import Path

_DASH_DIR = str(Path(__file__).resolve().parents[1])
if _DASH_DIR not in sys.path:
    sys.path.insert(0, _DASH_DIR)

import altair as alt  # noqa: E402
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

tab_hx, tab_la, tab_wx = st.tabs(["Đồ thị Hàng Xanh", "Cảm biến METR-LA", "Bối cảnh thời tiết Open-Meteo"])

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

with tab_wx:
    w = data.weather()
    if w.empty:
        st.warning(f"Chưa có `{data.WEATHER_CSV.relative_to(data.PROJECT)}`. Chạy `01_data_ingestion/fetch_open_meteo.py`.")
    else:
        sm = data.weather_summary(w)
        st.caption(f"Open-Meteo Historical Weather API, giờ địa phương Asia/Ho_Chi_Minh · "
                   f"{sm['start']:%d/%m/%Y} – {sm['end']:%d/%m/%Y} · {data.fmt_int(sm['hours'])} giờ, {sm['days']} ngày.")
        st.info("Đây là dữ liệu khí tượng tại Hàng Xanh, **không** phải tốc độ giao thông Hàng Xanh. Không ghép với "
                "METR-LA / PEMS-BAY (California, khác kỳ quan sát) để chạy hồi quy mưa–tốc độ. Ở đây thời tiết chỉ "
                "đóng vai trò bối cảnh cho đồ thị Hàng Xanh.")
        m = st.columns(4)
        m[0].metric("Giờ có mưa", f"{data.fmt_int(sm['rain_hours'])} / {data.fmt_int(sm['hours'])}",
                    help=f"{data.fmt_float(100 * sm['rain_hours'] / sm['hours'], 1)}% số giờ có lượng mưa > 0")
        m[1].metric("Ngày có mưa", f"{sm['rain_days']} / {sm['days']}")
        m[2].metric("Tổng lượng mưa", f"{data.fmt_float(sm['total_mm'], 1)} mm",
                    help=f"Ngày mưa nhiều nhất {sm['max_day']:%d/%m/%Y}: {data.fmt_float(sm['max_day_mm'], 1)} mm")
        m[3].metric("Cường độ giờ cực đại", f"{data.fmt_float(sm['max_hour_mm'], 1)} mm/h",
                    help=f"Lúc {sm['max_hour']:%H:%M %d/%m/%Y}")
        m = st.columns(4)
        m[0].metric(f"Giờ mưa ≥ {data.fmt_float(data.HEAVY_RAIN_MM, 1)} mm/h", data.fmt_int(sm["heavy_hours"]))
        m[1].metric("Nhiệt độ trung bình", f"{data.fmt_float(sm['temp_mean'], 1)} °C",
                    help=f"Thấp nhất {data.fmt_float(sm['temp_min'], 1)} °C, cao nhất {data.fmt_float(sm['temp_max'], 1)} °C")
        m[2].metric("Độ ẩm trung bình", f"{data.fmt_float(sm['humidity_mean'], 1)}%")
        m[3].metric("Gió trung bình (10 m)", f"{data.fmt_float(sm['wind_mean'], 1)} km/h")

        st.subheader("Lượng mưa theo ngày")
        daily = w.groupby("date", as_index=False)["precipitation"].sum()
        st.altair_chart(
            alt.Chart(daily).mark_bar(color="#2a78d6", cornerRadiusTopLeft=2, cornerRadiusTopRight=2).encode(
                x=alt.X("date:T", title="Ngày", axis=alt.Axis(format="%d/%m")),
                y=alt.Y("precipitation:Q", title="Lượng mưa ngày (mm)"),
                tooltip=[alt.Tooltip("date:T", title="Ngày", format="%d/%m/%Y"),
                         alt.Tooltip("precipitation:Q", title="Lượng mưa (mm)", format=".1f")],
            ).properties(height=260).configure_view(strokeWidth=0),
            width="stretch",
        )

        st.subheader(f"Số giờ mưa ≥ {data.fmt_float(data.HEAVY_RAIN_MM, 1)} mm/h theo giờ trong ngày")
        heavy = (w[w["precipitation"] >= data.HEAVY_RAIN_MM].groupby("hour").size()
                 .reindex(range(24), fill_value=0).rename("hours").reset_index())
        st.altair_chart(
            alt.Chart(heavy).mark_bar(color="#2a78d6", cornerRadiusTopLeft=2, cornerRadiusTopRight=2).encode(
                x=alt.X("hour:O", title="Giờ trong ngày (giờ địa phương)"),
                y=alt.Y("hours:Q", title="Số giờ"),
                tooltip=[alt.Tooltip("hour:O", title="Giờ"), alt.Tooltip("hours:Q", title="Số giờ")],
            ).properties(height=240).configure_view(strokeWidth=0),
            width="stretch",
        )
        st.caption("Dùng để đối chiếu với khung giờ cao điểm khi có dữ liệu tốc độ giao thông tại Hàng Xanh.")

        st.subheader("Vị trí điểm lấy thời tiết")
        embed_map(data.weather_map_html(sm), height=420)
        st.caption(
            f"API trả dữ liệu của ô lưới mô hình gần nhất ({sm['grid'][0]:.4f}, {sm['grid'][1]:.4f}), "
            f"cách tọa độ yêu cầu tại tâm Hàng Xanh khoảng {data.fmt_int(sm['grid_offset_m'])} m, tức nằm ngoài "
            f"bán kính {data.fmt_int(data.gis.EXTRACT_RADIUS_M)} m của đồ thị. Số liệu là giá trị đại diện cho cả ô lưới, "
            "không phải đo tại giao lộ."
        )
        with st.expander("Dữ liệu theo giờ"):
            st.dataframe(w.drop(columns=["time", "date", "hour"]), hide_index=True, width="stretch")
