import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import altair as alt  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

import dashboard_data as data  # noqa: E402

INK_2, MUTED, GRID = "#52514e", "#898781", "#e1e0d9"
ENGINE_DOMAIN = [data.ENGINE_LABELS[e] for e in ("pandas", "spark")]
ENGINE_RANGE = [data.ENGINE_COLORS[e] for e in ("pandas", "spark")]
METRICS = {
    "Thời gian (s)": ("wall_med", "Thời gian (s), median"),
    "Đỉnh RAM (MB)": ("rss_med", "Đỉnh RAM cây tiến trình (MB), median"),
    "Speedup Pandas / PySpark": ("speedup", "Speedup = Pandas / PySpark"),
}


def styled(chart: alt.Chart) -> alt.Chart:
    return (chart.configure_axis(gridColor=GRID, domainColor="#c3c2b7", tickColor="#c3c2b7",
                                 labelColor=INK_2, titleColor=INK_2, labelFontSize=11, titleFontSize=11)
            .configure_view(strokeWidth=0)
            .configure_legend(labelColor=INK_2, titleColor=INK_2, orient="top"))


def engine_chart(summary: pd.DataFrame, task: str, field: str, title: str, x_max: float) -> alt.Chart:
    part = summary[summary["task"] == task].copy()
    part["Số dòng (triệu)"] = part["rows"] / 1e6
    part["Engine"] = part["engine"].map(data.ENGINE_LABELS)
    ok = part[part["status"] == "ok"]
    fail = part[part["status"].isin(data.FAIL_STATUSES)].copy()
    color = alt.Color("Engine:N", scale=alt.Scale(domain=ENGINE_DOMAIN, range=ENGINE_RANGE), title=None, legend=None)
    x = alt.X("Số dòng (triệu):Q", scale=alt.Scale(domain=[0, x_max * 1.08]))
    tooltip = [alt.Tooltip("Engine:N"), alt.Tooltip("rows:Q", title="Số dòng", format=","),
               alt.Tooltip("wall_med:Q", title="Thời gian median (s)", format=".3f"),
               alt.Tooltip("wall_min:Q", title="min (s)", format=".3f"),
               alt.Tooltip("wall_max:Q", title="max (s)", format=".3f"),
               alt.Tooltip("rss_med:Q", title="Đỉnh RAM (MB)", format=",.0f"),
               alt.Tooltip("n:Q", title="Số lần đo")]
    lines = alt.Chart(ok).mark_line(strokeWidth=2).encode(x=x, y=alt.Y(f"{field}:Q", title=title), color=color)
    points = alt.Chart(ok).mark_point(filled=True, size=70, stroke="white", strokeWidth=1.2, opacity=1).encode(
        x=x, y=f"{field}:Q", color=color, tooltip=tooltip)
    layers = [lines, points]
    if field == "wall_med":
        layers.insert(0, alt.Chart(ok).mark_rule(strokeWidth=1, opacity=0.6).encode(
            x=x, y="wall_min:Q", y2="wall_max:Q", color=color))
    if not fail.empty:
        top = max(ok[field].max() if not ok.empty else 0, fail["rss_med"].max() if field == "rss_med" else 0) * 1.15
        fail["y"] = fail["rss_med"] if field == "rss_med" else top
        fail["Nhãn"] = fail["status"] + (" (không có số đo)" if field == "wall_med" else "")
        fail_tip = [alt.Tooltip("Engine:N"), alt.Tooltip("rows:Q", title="Số dòng", format=","),
                    alt.Tooltip("status:N", title="Trạng thái"),
                    alt.Tooltip("rss_med:Q", title="RSS lúc dừng (MB)", format=",.0f")]
        layers += [
            alt.Chart(fail).mark_point(shape="cross", angle=45, filled=True, size=160, stroke="#0b0b0b", strokeWidth=0.8)
            .encode(x=x, y="y:Q", color=color, tooltip=fail_tip),
            alt.Chart(fail).mark_text(align="right", dx=-10, fontSize=11, color="#0b0b0b")
            .encode(x=x, y="y:Q", text="Nhãn:N"),
        ]
    return alt.layer(*layers).properties(title=data.TASK_LABELS[task], height=300)


def speedup_chart(sp: pd.DataFrame, x_max: float) -> alt.Chart:
    sp = sp.copy()
    sp["Số dòng (triệu)"] = sp["rows"] / 1e6
    sp["Tác vụ"] = sp["task"].map(data.TASK_LABELS)
    domain = [data.TASK_LABELS[t] for t in data.TASKS]
    color = alt.Color("Tác vụ:N", scale=alt.Scale(domain=domain, range=list(data.scaling.TASK_COLORS.values())),
                      title=None)
    x = alt.X("Số dòng (triệu):Q", scale=alt.Scale(domain=[0, x_max * 1.08]))
    y = alt.Y("speedup:Q", title=METRICS["Speedup Pandas / PySpark"][1])
    tip = [alt.Tooltip("Tác vụ:N"), alt.Tooltip("rows:Q", title="Số dòng", format=","),
           alt.Tooltip("speedup:Q", title="Speedup", format=".2f"),
           alt.Tooltip("pandas:Q", title="Pandas (s)", format=".3f"),
           alt.Tooltip("spark:Q", title="PySpark (s)", format=".3f")]
    rule = alt.Chart(pd.DataFrame({"y": [1.0]})).mark_rule(strokeDash=[4, 4], color=MUTED).encode(y="y:Q")
    label = alt.Chart(pd.DataFrame({"y": [1.0], "x": [0.0], "t": ["hòa (speedup = 1)"]})).mark_text(
        align="left", dx=4, dy=-8, color=MUTED, fontSize=11).encode(x="x:Q", y="y:Q", text="t:N")
    lines = alt.Chart(sp).mark_line(strokeWidth=2).encode(x=x, y=y, color=color)
    points = alt.Chart(sp).mark_point(filled=True, size=70, stroke="white", strokeWidth=1.2, opacity=1).encode(
        x=x, y=y, color=color, tooltip=tip)
    return alt.layer(rule, label, lines, points).properties(height=360)


def summary_table(summary: pd.DataFrame, sp: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for size in sorted(summary["rows"].unique()):
        for task in data.TASKS:
            rec = {"Số dòng": data.fmt_int(size), "Tác vụ": data.TASK_LABELS[task]}
            for engine in ("pandas", "spark"):
                hit = summary[(summary["rows"] == size) & (summary["task"] == task) & (summary["engine"] == engine)]
                label = data.ENGINE_LABELS[engine]
                if hit.empty:
                    rec[f"{label} (s)"], rec[f"{label} RAM (MB)"] = "—", "—"
                elif hit.iloc[0]["status"] == "ok":
                    rec[f"{label} (s)"] = data.fmt_float(hit.iloc[0]["wall_med"])
                    rec[f"{label} RAM (MB)"] = data.fmt_int(hit.iloc[0]["rss_med"])
                else:
                    rec[f"{label} (s)"] = hit.iloc[0]["status"]
                    rss = hit.iloc[0]["rss_med"]
                    rec[f"{label} RAM (MB)"] = f"> {data.fmt_int(rss)}" if rss == rss else "—"
            s = sp[(sp["rows"] == size) & (sp["task"] == task)] if not sp.empty else sp
            rec["Speedup"] = data.fmt_float(s.iloc[0]["speedup"], 2) if not s.empty else "—"
            rows.append(rec)
    return pd.DataFrame(rows)


st.title("Benchmark Explorer: Pandas vs PySpark")

source_label = st.radio("Nguồn kết quả", list(data.BENCH_SOURCES), horizontal=True)
source = data.BENCH_SOURCES[source_label]
if not source.exists():
    st.warning(f"Chưa có `{source.relative_to(data.PROJECT)}`. Chạy benchmark trước.")
    st.stop()
results = data.benchmark_results(str(source))
runs = data.run_options(results)
run_id = st.selectbox("Lần chạy", runs, format_func=lambda r: data.run_label(results, r))
run = results[results["run_id"] == run_id]

c1, c2 = st.columns([2, 3])
metric = c1.radio("Chỉ số", list(METRICS), horizontal=True)
tasks = c2.multiselect("Tác vụ", data.TASKS, default=list(data.TASKS), format_func=data.TASK_LABELS.get)

summary = data.summarise(run)
sp = data.speedups(summary)
x_max = summary["rows"].max() / 1e6
env = run.iloc[0]
startup = run[(run["task"] == "spark_startup") & (run["status"] == "ok")]["wall_s"]
st.caption(
    f"{env['dataset']} · {env['machine']}, {int(env['cpu_logical'])} CPU, {env['total_ram_gb']} GB RAM · "
    f"pandas {env['pandas']}, PySpark {env['pyspark']} · khởi động SparkSession median "
    f"{data.fmt_float(startup.median(), 2) if not startup.empty else '—'} s (không tính vào thời gian tác vụ) · "
    f"{int(summary['n'].max()) if summary['n'].notna().any() else 0} lần đo mỗi ô"
)

if not tasks:
    st.info("Chọn ít nhất một tác vụ.")
elif metric.startswith("Speedup"):
    view = sp[sp["task"].isin(tasks)] if not sp.empty else sp
    if view.empty:
        st.info("Lần chạy này không có mốc nào cả hai engine cùng chạy xong.")
    else:
        st.altair_chart(styled(speedup_chart(view, x_max)), width="stretch")
        st.caption("Speedup > 1 nghĩa là PySpark nhanh hơn Pandas.")
else:
    field, title = METRICS[metric]
    st.markdown(" &nbsp; ".join(f'<span style="color:{c};font-size:18px">●</span> {n}'
                                for n, c in zip(ENGINE_DOMAIN, ENGINE_RANGE)), unsafe_allow_html=True)
    cols = st.columns(len(tasks))
    for col, task in zip(cols, tasks):
        col.altair_chart(styled(engine_chart(summary, task, field, title, x_max)), width="stretch")
    st.caption("Điểm là median, vạch dọc là min–max giữa các lần đo. Dấu ✕ là lần chạy bị dừng "
               "(`mem_limit`, `killed`, `oom`, `timeout`). Đỉnh RAM của PySpark gồm cả JVM driver.")

fails = run[run["status"] != "ok"]
if not fails.empty:
    st.subheader("Lần chạy không hoàn tất")
    st.dataframe(pd.DataFrame({
        "Engine": fails["engine"].map(data.ENGINE_LABELS), "Số dòng": fails["rows"].map(data.fmt_int),
        "Tác vụ": fails["task"].map(lambda t: data.TASK_LABELS.get(t, t if isinstance(t, str) else "—")),
        "Trạng thái": fails["status"],
        "RSS lúc dừng (MB)": fails["peak_rss_mb"].map(lambda v: data.fmt_int(v) if v == v else "—"),
        "Chi tiết": fails["error"].fillna(""),
    }), hide_index=True, width="stretch")

st.subheader("Bảng tổng hợp")
st.dataframe(summary_table(summary, sp), hide_index=True, width="stretch")

with st.expander("Dữ liệu thô của lần chạy"):
    st.dataframe(run, hide_index=True, width="stretch")
    st.download_button("Tải CSV", run.to_csv(index=False), file_name=f"benchmark_{run_id}.csv", mime="text/csv")

figures = sorted((data.BENCH / "figures").glob("*.png"))
if figures:
    with st.expander("Biểu đồ tĩnh dùng trong báo cáo"):
        for fig in figures:
            st.image(str(fig), caption=fig.name, width="stretch")
