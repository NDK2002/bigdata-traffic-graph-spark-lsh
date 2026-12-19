import sys
from pathlib import Path

_DASH_DIR = str(Path(__file__).resolve().parents[1])
if _DASH_DIR not in sys.path:
    sys.path.insert(0, _DASH_DIR)

import altair as alt  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

import dashboard_data as data  # noqa: E402

def method_scale_params(methods: list[str]) -> tuple[list[str], list[str], list[str]]:
    domain = [data.METHOD_LABELS.get(m, m) for m in methods]
    colors = [data.METHOD_COLORS.get(m, "#6c6a65") for m in methods]
    shapes = [data.METHOD_SHAPES.get(m, "circle") for m in methods]
    return domain, colors, shapes


def styled(chart: alt.Chart) -> alt.Chart:
    return (chart.configure_axis(labelFontSize=11, titleFontSize=11)
            .configure_view(strokeWidth=0)
            .configure_legend(orient="top", title=None))


def method_encodings(methods: list[str]):
    domain, colors, shapes = method_scale_params(methods)
    color = alt.Color("method_label:N", scale=alt.Scale(domain=domain, range=colors), title=None)
    shape = alt.Shape("method_label:N", scale=alt.Scale(domain=domain, range=shapes), title=None)
    return color, shape


def make_tooltip(k_label: str) -> list:
    return [
        alt.Tooltip("method_label:N", title="Phương pháp"), alt.Tooltip("config:N", title="Cấu hình"),
        alt.Tooltip("n_base:Q", title="Số vector chỉ mục", format=","),
        alt.Tooltip("recall_at_k:Q", title=k_label, format=".3f"),
        alt.Tooltip("lat_mean_ms:Q", title="Trễ TB (ms)", format=".3f"),
        alt.Tooltip("lat_p95_ms:Q", title="Trễ p95 (ms)", format=".3f"),
        alt.Tooltip("candidate_frac:Q", title="Tỷ lệ ứng viên", format=".4~%"),
        alt.Tooltip("build_s:Q", title="Build (s)", format=".2f"),
        alt.Tooltip("index_mb:Q", title="Chỉ mục (MB)", format=",.1f"),
        alt.Tooltip("queries_timed:Q", title="Số truy vấn đo", format=","),
    ]


def tradeoff_chart(view: pd.DataFrame, methods: list[str], k_label: str = "Recall@10") -> alt.Chart | None:
    valid = view[(view["lat_mean_ms"] > 0) & view["recall_at_k"].notna()].copy()
    if valid.empty:
        return None
    tooltip = make_tooltip(k_label)
    color, shape = method_encodings(methods)
    x = alt.X("lat_mean_ms:Q", title="Trễ trung bình mỗi truy vấn (ms, thang log)", scale=alt.Scale(type="log"))
    y = alt.Y("recall_at_k:Q", title=k_label,
              scale=alt.Scale(domain=[max(0.0, float(valid["recall_at_k"].min()) - 0.02), 1.005]))
    hnsw = valid[valid["method"] == "faiss_hnsw"].copy()
    points = alt.Chart(valid).mark_point(filled=True, size=90, opacity=0.95, stroke="white", strokeWidth=0.8).encode(
        x=x, y=y, color=color, shape=shape, tooltip=tooltip)
    if hnsw.empty:
        return points.properties(height=380)
    m_col = hnsw["params"].astype(str).str.extract(r"M=(\d+)")[0].fillna("?")
    efc_col = hnsw["params"].astype(str).str.extract(r"efConstruction=(\d+)")[0].fillna("?")
    hnsw["Đường"] = "HNSW M=" + m_col + (", efC=" + efc_col if efc_col.nunique() > 1 else "")
    hnsw["ef"] = pd.to_numeric(hnsw["params"].astype(str).str.extract(r"efSearch=(\d+)")[0], errors="coerce")
    line_enc = dict(x=x, y=y, detail="Đường:N", order="ef:Q", tooltip=[alt.Tooltip("Đường:N", title="Đường HNSW")])
    if hnsw["Đường"].nunique() > 1:
        line_enc["strokeDash"] = alt.StrokeDash("Đường:N", title="Cấu hình HNSW")
    lines = alt.Chart(hnsw).mark_line(strokeWidth=1.7, opacity=0.7, color=data.METHOD_COLORS["faiss_hnsw"]).encode(
        **line_enc)
    return alt.layer(lines, points).properties(height=380)


def scaling_chart(view: pd.DataFrame, field: str, title: str, methods: list[str],
                  log_y: bool = True, k_label: str = "Recall@10") -> alt.Chart | None:
    valid = view[view[field].notna() & (view["n_base"] > 0)].copy()
    if log_y:
        valid = valid[valid[field] > 0]
    if valid.empty:
        return None
    tooltip = make_tooltip(k_label)
    valid["scale_cfg"] = [
        data.scaling_config_key(m, p) for m, p in zip(valid["method"], valid["params"])
    ]
    multi_cfg = valid.groupby("method_label")["scale_cfg"].nunique() > 1
    valid["series"] = valid.apply(
        lambda r: f"{r['method_label']} · {r['scale_cfg']}" if multi_cfg.get(r["method_label"], False) else r["method_label"],
        axis=1,
    )
    color, shape = method_encodings(methods)
    x = alt.X("n_base:Q", title="Số vector trong chỉ mục (thang log)", scale=alt.Scale(type="log"))
    y = alt.Y(f"{field}:Q", title=title, scale=alt.Scale(type="log") if log_y else alt.Undefined)
    base = alt.Chart(valid)
    return alt.layer(
        base.mark_line(strokeWidth=2).encode(x=x, y=y, color=color, detail="series:N"),
        base.mark_point(filled=True, size=80, stroke="white", strokeWidth=0.8, opacity=1).encode(
            x=x, y=y, color=color, shape=shape, tooltip=tooltip),
    ).properties(height=300)


def results_table(view: pd.DataFrame, k_label: str = "Recall@10") -> pd.DataFrame:
    def num(v, digits=3):
        return data.fmt_float_half_up(v, digits) if pd.notna(v) else "—"

    order = {m: i for i, m in enumerate(data.METHOD_ORDER)}
    out = view.assign(_order=view["method"].map(order).fillna(len(order))).sort_values(
        ["n_base", "_order"], kind="stable"
    )
    cols = {
        "Số vector": out["n_base"].map(data.fmt_int),
        "Phương pháp": out["method_label"],
        "Cấu hình": out["config"],
        "Trạng thái": out["status"],
        k_label: out["recall_at_k"].map(num),
        "Ứng viên (%)": (out["candidate_frac"] * 100).map(lambda v: num(v, 2) if pd.isna(v) or v >= 1 else num(v, 4)),
        "Trễ TB (ms)": out["lat_mean_ms"].map(num),
        "Trễ p95 (ms)": out["lat_p95_ms"].map(num),
        "Build (s)": out["build_s"].map(lambda v: num(v, 2)),
        "Chỉ mục (MB)": out["index_mb"].map(lambda v: num(v, 1)),
    }
    if "repeats" in out.columns and (out["repeats"] > 1).any():
        cols["Lần lặp"] = out["repeats"].map(data.fmt_int)
    return pd.DataFrame(cols)


def _opt_int(row: pd.Series, col: str) -> str:
    val = row.get(col)
    return str(int(val)) if pd.notna(val) else "?"


st.title("LSH/ANN Explorer: Exact KNN · Spark LSH · FAISS (HNSW / IVF)")

results = data.similarity_results()
if results.empty:
    st.warning(f"Chưa có `{data.SIMILARITY_CSV.relative_to(data.PROJECT)}`. Chạy "
               "`03_benchmarks_similarity/benchmark_knn_lsh_faiss.py` trước.")
    st.stop()

group_batches = st.toggle(
    "Gộp các lần chạy cùng stride, k & cấu hình máy (lấy trung vị các lần lặp)",
    value=True,
)
c1, c2 = st.columns([3, 2])
if group_batches:
    batches = data.similarity_batches(results)
    batch_id = c1.selectbox("Mẻ đo", batches, format_func=lambda b: data.similarity_batch_label(results, b))
    run = results[results["batch_id"] == batch_id]
    download_slug = f"stride_{_opt_int(run.iloc[0], 'stride')}_k_{_opt_int(run.iloc[0], 'k')}"
else:
    runs = (results.groupby("run_id")["timestamp_utc"].first().sort_values(ascending=False).index.tolist())
    run_id = c1.selectbox("Lần chạy (run_id)", runs, format_func=lambda r: data.similarity_run_label(results, r))
    run = results[results["run_id"] == run_id]
    download_slug = run_id

datasets = sorted(run["dataset_name"].unique())
dataset = c2.selectbox("Bộ dữ liệu", datasets)
raw_subset = run[run["dataset_name"] == dataset]
env = raw_subset.iloc[0]
k_val = int(env["k"]) if pd.notna(env.get("k")) else 10
k_label = f"Recall@{k_val}"
subset, n_repeats = data.summarise_similarity(raw_subset)
min_repeats = int(subset["repeats"].min()) if "repeats" in subset.columns and not subset.empty else n_repeats
if n_repeats > 1:
    rep_span = f"{min_repeats}–{n_repeats}" if min_repeats != n_repeats else f"{n_repeats}"
    repeat_note = f"mỗi cấu hình lấy median của {rep_span} lần đo"
else:
    repeat_note = "mỗi cấu hình đo 1 lần trong lựa chọn này"
st.caption(
    f"{env.get('machine', '?')}, {_opt_int(env, 'cpu_logical')} CPU, {env.get('total_ram_gb', '?')} GB RAM · "
    f"PySpark {env.get('pyspark', '?')}, FAISS {env.get('faiss', '?')} · vector {_opt_int(env, 'dim')} chiều "
    f"(cửa sổ 60 phút), stride {_opt_int(env, 'stride')}, k = {k_val}, "
    f"{_opt_int(env, 'n_queries')} truy vấn · {repeat_note}"
)

avail_methods = [m for m in data.METHOD_ORDER if m in set(subset["method"])]
for m in subset["method"].unique():
    if m not in avail_methods:
        avail_methods.append(m)

sizes = sorted(subset["n_base"].unique())
c3, c4 = st.columns([2, 3])
n_base = c3.select_slider("Số vector trong chỉ mục", options=sizes, value=sizes[-1], format_func=data.fmt_int)
methods = c4.multiselect("Phương pháp", avail_methods, default=avail_methods,
                         format_func=lambda m: data.METHOD_LABELS.get(m, m))

ok = subset[(subset["status"] == "ok") & subset["method"].isin(methods)]
at_size = ok[ok["n_base"] == n_base]

st.subheader(f"Đánh đổi {k_label} – độ trễ")
chart_tradeoff = tradeoff_chart(at_size, avail_methods, k_label=k_label) if not at_size.empty else None
if chart_tradeoff is None:
    st.info("Không có cấu hình nào chạy xong với lựa chọn hiện tại.")
else:
    st.altair_chart(styled(chart_tradeoff), width="stretch")
    ef_vals = pd.to_numeric(
        at_size.loc[at_size["method"] == "faiss_hnsw", "params"].astype(str).str.extract(r"efSearch=(\d+)")[0],
        errors="coerce",
    ).dropna().astype(int)
    ef_range = (
        f" ({int(ef_vals.min())} → {int(ef_vals.max())})"
        if not ef_vals.empty and ef_vals.min() != ef_vals.max()
        else (f" ({int(ef_vals.iloc[0])})" if not ef_vals.empty else "")
    )
    st.caption(
        f"Mỗi điểm là một cấu hình. Đường nối các điểm FAISS HNSW cùng M (và efConstruction) theo efSearch tăng dần"
        f"{ef_range}: efSearch lớn hơn cho recall cao hơn và trễ lớn hơn. Trễ của Spark LSH (join theo lô) "
        "là thời gian cả lô chia cho số truy vấn."
    )

st.subheader("Cấu hình đại diện theo quy mô chỉ mục")
rep, rep_note = data.representative_subset(ok)
if rep_note:
    st.caption(f"Cấu hình đại diện: {rep_note}.")
elif not rep.empty:
    st.caption("Cấu hình đại diện cho các phương pháp đang chọn.")
if rep.empty:
    st.info("Lựa chọn này không có cấu hình đại diện.")
else:
    t1, t2, t3 = st.tabs(["Độ trễ", k_label, "Bộ nhớ chỉ mục và thời gian build"])
    with t1:
        chart_lat = scaling_chart(rep, "lat_mean_ms", "Trễ trung bình (ms, thang log)", avail_methods, k_label=k_label)
        if chart_lat is None:
            st.info("Không có số đo độ trễ hợp lệ.")
        else:
            st.altair_chart(styled(chart_lat), width="stretch")
    with t2:
        chart_rec = scaling_chart(rep, "recall_at_k", k_label, avail_methods, log_y=False, k_label=k_label)
        if chart_rec is None:
            st.info(f"Không có số đo {k_label} hợp lệ.")
        else:
            st.altair_chart(styled(chart_rec), width="stretch")
    with t3:
        built = rep[rep["method"] != "spark_lsh_join"]
        chart_idx = scaling_chart(built, "index_mb", "Chỉ mục (MB, thang log)", avail_methods, k_label=k_label)
        chart_bld = scaling_chart(built, "build_s", "Build (s, thang log)", avail_methods, k_label=k_label)
        if chart_idx is None and chart_bld is None:
            st.info("Spark LSH (join theo lô) dùng chung chỉ mục đã băm với Spark LSH; chọn thêm phương pháp khác để xem biểu đồ.")
        else:
            a, b = st.columns(2)
            if chart_idx is None:
                a.info("Không có số đo kích thước chỉ mục.")
            else:
                a.altair_chart(styled(chart_idx), width="stretch")
            if chart_bld is None:
                b.info("Không có số đo thời gian build > 0.")
            else:
                b.altair_chart(styled(chart_bld), width="stretch")

skipped = subset[subset["status"] != "ok"]
if not skipped.empty:
    st.subheader("Cấu hình không chạy")
    st.dataframe(pd.DataFrame({
        "Số vector": skipped["n_base"].map(data.fmt_int), "Phương pháp": skipped["method_label"],
        "Cấu hình": skipped["config"], "Trạng thái": skipped["status"],
    }), hide_index=True, width="stretch")
    if (skipped["method"] == "spark_lsh_join").any():
        st.caption("Spark LSH join theo lô bị bỏ qua hoặc lỗi ở quy mô lớn vì tràn bộ nhớ driver.")

st.subheader(f"Bảng chi tiết · {dataset} · {data.fmt_int(n_base)} vector")
st.dataframe(results_table(subset[(subset["n_base"] == n_base) & subset["method"].isin(methods)], k_label=k_label),
             hide_index=True, width="stretch")

with st.expander(f"Dữ liệu thô của lựa chọn hiện tại ({dataset})"):
    st.dataframe(raw_subset, hide_index=True, width="stretch")
    ds_slug = (
        dataset.lower()
        .replace(" · đồ thị 24d", "_graph_24d")
        .replace(" (sạch)", "_cleaned")
        .replace(" (thô)", "_raw")
        .replace(" (sạch_graph_24d)", "_cleaned_graph_24d")
        .replace(" (thô_graph_24d)", "_raw_graph_24d")
        .replace("-", "_")
        .replace(" ", "_")
    )
    ds_slug = "".join(ch for ch in ds_slug if ch.isalnum() or ch == "_").strip("_")
    st.download_button(
        "Tải CSV",
        raw_subset.to_csv(index=False),
        file_name=f"knn_lsh_faiss_{download_slug}_{ds_slug}.csv",
        mime="text/csv",
    )

sim_figures = sorted((data.BENCH / "figures").glob("knn_lsh_faiss_*.png"))
if sim_figures:
    with st.expander("Biểu đồ tĩnh Recall–Độ trễ dùng trong báo cáo"):
        for fig in sim_figures:
            st.image(str(fig), caption=fig.name, width="stretch")
