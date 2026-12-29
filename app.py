import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.exc import SQLAlchemyError

st.set_page_config(
    page_title="Earthquake Monitoring — IPSD Final Project",
    page_icon="🌍",
    layout="wide",
)
st.title("🌍 Global Earthquake Monitoring Dashboard")
st.caption("Pipeline: USGS API → PySpark (Google Colab) → Supabase PostgreSQL → Streamlit")


@st.cache_resource
def get_engine():
    # menerima judul [postgres] maupun [database] di Secrets
    name = next((n for n in ("postgres", "database") if n in st.secrets), None)
    if name is None:
        st.error("Secrets belum ada. Isi [postgres] di Settings → Secrets.")
        st.stop()
    cfg = st.secrets[name]
    url = URL.create(
        drivername="postgresql+psycopg2",
        username=cfg["user"],
        password=cfg["password"],
        host=cfg["host"],
        port=int(cfg["port"]),
        database=cfg.get("database", cfg.get("dbname", "postgres")),
        query={"sslmode": "require"},
    )
    return create_engine(url, pool_pre_ping=True)


@st.cache_data(ttl=60)
def load_data():
    engine = get_engine()
    with engine.connect() as conn:
        df_clean = pd.read_sql(
            text("SELECT * FROM public.earthquakes_clean ORDER BY event_time DESC"),
            conn,
        )
        df_summary = pd.read_sql(
            text(
                "SELECT * FROM public.earthquakes_summary_magnitude "
                "ORDER BY total_events DESC"
            ),
            conn,
        )
        try:
            df_audit = pd.read_sql(
                text("SELECT * FROM public.pipeline_run_audit ORDER BY created_at DESC LIMIT 5"),
                conn,
            )
        except Exception:
            df_audit = pd.DataFrame()
    return df_clean, df_summary, df_audit


if st.button("🔄 Refresh Data from Supabase"):
    st.cache_data.clear()

try:
    df_clean, df_summary, df_audit = load_data()
except SQLAlchemyError as e:
    st.error(f"Gagal mengambil data: {getattr(e, 'orig', e)}")
    st.stop()

# Sidebar filter
st.sidebar.header("Filter Data")
min_mag = st.sidebar.slider("Minimum Magnitude", 0.0, 8.0, 0.0, 0.5)
search_place = st.sidebar.text_input("Search Location (e.g., Alaska, Japan, Indonesia)")

filtered = df_clean.copy()
if "magnitude" in filtered.columns:
    filtered = filtered[filtered["magnitude"].fillna(0) >= min_mag]
if search_place and "place" in filtered.columns:
    filtered = filtered[
        filtered["place"].astype(str).str.contains(search_place, case=False, na=False)
    ]

# KPI Metrics
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Events", len(filtered))
c2.metric(
    "Average Magnitude",
    f"{filtered['magnitude'].mean():.2f}" if len(filtered) and "magnitude" in filtered else "0.00",
)
c3.metric(
    "Max Magnitude",
    f"{filtered['magnitude'].max():.2f}" if len(filtered) and "magnitude" in filtered else "0.00",
)
c4.metric(
    "Tsunami Alerts",
    int(filtered["tsunami"].fillna(0).sum()) if len(filtered) and "tsunami" in filtered else 0,
)

# Grafik & Peta
col_left, col_right = st.columns([1, 1.3])
with col_left:
    st.subheader("Events by Magnitude Category")
    if len(df_summary) > 0:
        fig_bar = px.bar(
            df_summary,
            x="magnitude_category",
            y="total_events",
            color="magnitude_category",
            text="total_events",
        )
        st.plotly_chart(fig_bar, width="stretch")
    else:
        st.info("Belum ada data pada public.earthquakes_summary_magnitude.")

with col_right:
    st.subheader("Earthquake Epicenter Map")
    if len(filtered) > 0 and {"latitude", "longitude"}.issubset(filtered.columns):
        map_df = filtered[["latitude", "longitude"]].dropna().rename(
            columns={"latitude": "lat", "longitude": "lon"}
        )
        if len(map_df) > 0:
            st.map(map_df)

# ---------- Grafik tambahan (mengikuti filter) ----------
if len(filtered) > 0:
    data = filtered.copy()
    waktu = pd.to_datetime(data["event_time"], utc=True).dt.tz_convert("Asia/Jakarta")

    st.subheader("Jumlah Gempa Berdasarkan Waktu (WIB)")
    # data sedikit hari -> tampilkan per jam
    per_jam = waktu.dt.date.nunique() < 3
    tren = (
        waktu.dt.floor("h" if per_jam else "D")
        .value_counts()
        .sort_index()
        .rename_axis("waktu")
        .reset_index(name="jumlah")
    )
    st.plotly_chart(px.line(tren, x="waktu", y="jumlah", markers=True), width="stretch")

    kiri, kanan = st.columns(2)
    with kiri:
        st.subheader("Distribusi Magnitudo")
        st.plotly_chart(px.histogram(data, x="magnitude", nbins=20), width="stretch")
    with kanan:
        st.subheader("Kategori Kedalaman")
        urutan = ["Dangkal (<70 km)", "Menengah (70-300 km)", "Dalam (>300 km)"]
        kategori = pd.cut(
            data["depth_km"],
            bins=[float("-inf"), 70, 300, float("inf")],
            labels=urutan,
            right=False,
        )
        dalam = kategori.value_counts().reindex(urutan).rename_axis("kategori").reset_index(name="jumlah")
        st.plotly_chart(px.bar(dalam, x="kategori", y="jumlah", text="jumlah"), width="stretch")

    kiri, kanan = st.columns(2)
    with kiri:
        st.subheader("10 Wilayah dengan Gempa Terbanyak")
        wilayah = (
            data["place"].fillna("Unknown").str.split(",").str[-1].str.strip()
            .value_counts().head(10).rename_axis("wilayah").reset_index(name="jumlah")
        )
        fig = px.bar(wilayah, x="jumlah", y="wilayah", orientation="h", text="jumlah")
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(fig, width="stretch")
    with kanan:
        st.subheader("Magnitudo vs Kedalaman")
        st.plotly_chart(
            px.scatter(data, x="depth_km", y="magnitude", hover_name="place"),
            width="stretch",
        )

st.subheader("Cleaned Earthquake Records")
st.dataframe(filtered, width="stretch")

if len(df_audit) > 0:
    st.subheader("Recent Pipeline Audit Runs")
    st.dataframe(df_audit, width="stretch")
