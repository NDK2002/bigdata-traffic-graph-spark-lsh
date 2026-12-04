import sys
from pathlib import Path

_DASH_DIR = str(Path(__file__).resolve().parents[1])
if _DASH_DIR not in sys.path:
    sys.path.insert(0, _DASH_DIR)

import altair as alt  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

import dashboard_data as data  # noqa: E402

METHOD_DOMAIN = [data.METHOD_LABELS[m] for m in data.METHOD_ORDER]
METHOD_RANGE = [data.METHOD_COLORS[m] for m in data.METHOD_ORDER]
SHAPE_RANGE = [data.METHOD_SHAPES[m] for m in data.METHOD_ORDER]


def styled(chart: alt.Chart) -> alt.Chart:
    return (chart.configure_axis(labelFontSize=11, titleFontSize=11)
            .configure_view(strokeWidth=0)
            .configure_legend(orient="top", title=None))


def method_encodings():
    color = alt.Color("method_label:N", scale=alt.Scale(domain=METHOD_DOMAIN, range=METHOD_RANGE), title=None)
    shape = alt.Shape("method_label:N", scale=alt.Scale(domain=METHOD_DOMAIN, range=SHAPE_RANGE), title=None)
    return color, shape


TOOLTIP = [
    alt.Tooltip("method_label:N", title="Phương pháp"), alt.Tooltip("config:N", title="Cấu hình"),
    alt.Tooltip("n_base:Q", title="Số vector chỉ mục", format=","),
    alt.Tooltip("recall_at_k:Q", title="Recall@10", format=".3f"),
    alt.Tooltip("lat_mean_ms:Q", title="Trễ TB (ms)", format=".3f"),
    alt.Tooltip("lat_p95_ms:Q", title="Trễ p95 (ms)", format=".3f"),
    alt.Tooltip("candidate_frac:Q", title="Tỷ lệ ứng viên", format=".2%"),
    alt.Tooltip("build_s:Q", title="Build (s)", format=".2f"),
    alt.Tooltip("index_mb:Q", title="Chỉ mục (MB)", format=",.1f"),
    alt.Tooltip("queries_timed:Q", title="Số truy vấn đo"),
]


def tradeoff_chart(view: pd.DataFrame) -> alt.Chart:
    color, shape = method_encodings()
    x = alt.X("lat_mean_ms:Q", title="Trễ trung bình mỗi truy vấn (ms, thang log)", scale=alt.Scale(type="log"))
    y = alt.Y("recall_at_k:Q", title="Recall@10", scale=alt.Scale(domain=[max(0.0, view["recall_at_k"].min() - 0.02), 1.005]))
    hnsw = view[view["method"] == "faiss_hnsw"].copy()
    hnsw["Đường"] = "HNSW M=" + hnsw["params"].str.extract(r"M=(\d+)")[0].fillna("?")
    hnsw["ef"] = pd.to_numeric(hnsw["params"].str.extract(r"efSearch=(\d+)")[0], errors="coerce")
    lines = alt.Chart(hnsw).mark_line(strokeWidth=1.5, opacity=0.6, color=data.METHOD_COLORS["faiss_hnsw"]).encode(
        x=x, y=y, detail="Đường:N", order="ef:Q")
    points = alt.Chart(view).mark_point(filled=True, size=90, opacity=0.95, stroke="white", strokeWidth=0.8).encode(
        x=x, y=y, color=color, shape=shape, tooltip=TOOLTIP)
    return alt.layer(lines, points).properties(height=380)


def scaling_chart(view: pd.DataFrame, field: str, title: str, log_y: bool = True) -> alt.Chart:
    color, shape = method_encodings()
    x = alt.X("n_base:Q", title="Số vector trong chỉ mục (thang log)", scale=alt.Scale(type="log"))
    y = alt.Y(f"{field}:Q", title=title, scale=alt.Scale(type="log") if log_y else alt.Undefined)
    base = alt.Chart(view)
    return alt.layer(
        base.mark_line(strokeWidth=2).encode(x=x, y=y, color=color, detail="method_label:N"),
        base.mark_point(filled=True, size=80, stroke="white", strokeWidth=0.8, opacity=1).encode(
            x=x, y=y, color=color, shape=shape, tooltip=TOOLTIP),
    ).properties(height=300)


def results_table(view: pd.DataFrame) -> pd.DataFrame:
    def num(v, digits=3):
        return data.fmt_float(v, digits) if pd.notna(v) else "—"

    order = {m: i for i, m in enumerate(data.METHOD_ORDER)}
    out = view.assign(_order=view["method"].map(order).fillna(len(order))).sort_values(["n_base", "_order"])
    return pd.DataFrame({
        "Số vector": out["n_base"].map(data.fmt_int),
        "Phương pháp": out["method_label"],
        "Cấu hình": out["config"],
        "Trạng thái": out["status"],
        "Recall@10": out["recall_at_k"].map(num),
        "Ứng viên (%)": (out["candidate_frac"] * 100).map(lambda v: num(v, 2)),
        "Trễ TB (ms)": out["lat_mean_ms"].map(num),
        "Trễ p95 (ms)": out["lat_p95_ms"].map(num),
        "Build (s)": out["build_s"].map(lambda v: num(v, 2)),
        "Chỉ mục (MB)": out["index_mb"].map(lambda v: num(v, 1)),
    })


st.title("LSH/ANN Explorer: Exact KNN vs. Spark LSH vs. FAISS HNSW")

results = data.similarity_results()
if results.empty:
    st.warning(f"Chưa có `{data.SIMILARITY_CSV.relative_to(data.PROJECT)}`. Chạy "
               "`03_benchmarks_similarity/benchmark_knn_lsh_faiss.py` của [K6] trước.")
    st.stop()

runs = (results.groupby("run_id")["timestamp_utc"].first().sort_values(ascending=False).index.tolist())
c1, c2 = st.columns([3, 2])
run_id = c1.selectbox("Lần chạy", runs, format_func=lambda r: data.similarity_run_label(results, r))
run = results[results["run_id"] == run_id]
datasets = sorted(run["dataset_name"].unique())
dataset = c2.selectbox("Bộ dữ liệu", datasets)
subset = run[run["dataset_name"] == dataset]
env = subset.iloc[0]
st.caption(
    f"{env['machine']}, {int(env['cpu_logical'])} CPU, {env['total_ram_gb']} GB RAM · PySpark {env['pyspark']}, "
    f"FAISS {env['faiss']} · vector {int(env['dim'])} chiều (cửa sổ 60 phút), stride {int(env['stride'])}, "
    f"k = {int(env['k'])}, {int(env['n_queries'])} truy vấn · mỗi cấu hình đo 1 lần trong lần chạy này"
)

sizes = sorted(subset["n_base"].unique())
c3, c4 = st.columns([2, 3])
n_base = c3.select_slider("Số vector trong chỉ mục", options=sizes, value=sizes[-1], format_func=data.fmt_int)
methods = c4.multiselect("Phương pháp", data.METHOD_ORDER, default=data.METHOD_ORDER,
                         format_func=data.METHOD_LABELS.get)

ok = subset[(subset["status"] == "ok") & subset["method"].isin(methods)]
at_size = ok[ok["n_base"] == n_base]

st.subheader("Đánh đổi Recall@10 – độ trễ")
if at_size.empty:
    st.info("Không có cấu hình nào chạy xong với lựa chọn hiện tại.")
else:
    st.altair_chart(styled(tradeoff_chart(at_size)), width="stretch")
    st.caption("Mỗi điểm là một cấu hình. Đường nối các điểm FAISS HNSW cùng M theo efSearch tăng dần "
               "(16 → 128): efSearch lớn hơn cho recall cao hơn và trễ lớn hơn. Trễ của Spark LSH (join theo lô) "
               "là thời gian cả lô chia cho số truy vấn.")

st.subheader("Cấu hình đại diện theo quy mô chỉ mục")
st.caption("Spark LSH bucketLength=4, FAISS HNSW M=32 / efSearch=64, theo nhật ký sơ bộ "
           "`knn_lsh_faiss_prelim_log.md` của [K6].")
rep = ok[ok["representative"]]
if rep.empty:
    st.info("Lần chạy này không có cấu hình đại diện.")
else:
    t1, t2, t3 = st.tabs(["Độ trễ", "Recall@10", "Bộ nhớ chỉ mục và thời gian build"])
    with t1:
        st.altair_chart(styled(scaling_chart(rep, "lat_mean_ms", "Trễ trung bình (ms, thang log)")), width="stretch")
    with t2:
        st.altair_chart(styled(scaling_chart(rep, "recall_at_k", "Recall@10", log_y=False)), width="stretch")
    with t3:
        a, b = st.columns(2)
        built = rep[rep["method"] != "spark_lsh_join"]
        a.altair_chart(styled(scaling_chart(built, "index_mb", "Chỉ mục (MB, thang log)")), width="stretch")
        b.altair_chart(styled(scaling_chart(built[built["build_s"] > 0], "build_s", "Build (s, thang log)")),
                       width="stretch")

skipped = subset[subset["status"] != "ok"]
if not skipped.empty:
    st.subheader("Cấu hình không chạy")
    st.dataframe(pd.DataFrame({
        "Số vector": skipped["n_base"].map(data.fmt_int), "Phương pháp": skipped["method_label"],
        "Cấu hình": skipped["config"], "Trạng thái": skipped["status"],
    }), hide_index=True, width="stretch")
    st.caption("Theo nhật ký [K6]: Spark LSH join theo lô bị bỏ qua ở quy mô lớn vì tràn bộ nhớ driver.")

st.subheader(f"Bảng chi tiết · {dataset} · {data.fmt_int(n_base)} vector")
st.dataframe(results_table(subset[(subset["n_base"] == n_base) & subset["method"].isin(methods)]),
             hide_index=True, width="stretch")

with st.expander("Dữ liệu thô của lần chạy"):
    st.dataframe(run, hide_index=True, width="stretch")
    st.download_button("Tải CSV", run.to_csv(index=False), file_name=f"knn_lsh_faiss_{run_id}.csv", mime="text/csv")
