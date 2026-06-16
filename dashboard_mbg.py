
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import re

# ============================================================
# Page Config
# ============================================================
st.set_page_config(
    page_title="Dashboard Risiko MBG",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main .block-container { padding-top: 1rem; }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem 0;
    }
    .risk-high { background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%); }
    .risk-med { background: linear-gradient(135deg, #f39c12 0%, #e67e22 100%); }
    .risk-low { background: linear-gradient(135deg, #2ecc71 0%, #27ae60 100%); }
</style>
""", unsafe_allow_html=True)

# ============================================================
# Load Data
# ============================================================
@st.cache_data
def load_data():
    df_berita = pd.read_csv("hasil_klasifikasi_berita.csv")
    df_risiko = pd.read_csv("skor_risiko_provinsi.csv", index_col=0)
    df_tren = pd.read_csv("tren_bulanan_kategori.csv", index_col=0)
    return df_berita, df_risiko, df_tren

df_berita, df_risiko, df_tren = load_data()

# ============================================================
# Sidebar
# ============================================================
st.sidebar.title("Dashboard MBG")
st.sidebar.markdown("---")

# Filter provinsi
selected_prov = st.sidebar.multiselect(
    "Pilih Provinsi:",
    options=sorted(df_berita["provinsi"].unique()),
    default=sorted(df_berita["provinsi"].unique())
)

# Filter kategori
all_labels = ["KRISIS", "SANKSI", "PELUNCURAN", "EKONOMI", "SERTIFIKASI", "NORMAL_POSITIF"]
selected_labels = st.sidebar.multiselect(
    "Pilih Kategori:",
    options=all_labels,
    default=all_labels
)

# Filter data
df_filtered = df_berita[df_berita["provinsi"].isin(selected_prov)]
df_filtered = df_filtered[df_filtered["label_primary"].isin(selected_labels)]

st.sidebar.markdown("---")
st.sidebar.info(f"Menampilkan {len(df_filtered)} dari {len(df_berita)} berita")

# ============================================================
# Header
# ============================================================
st.title("Sistem Klasifikasi Isu & Pemetaan Risiko Provinsi")
st.markdown("**Dashboard NLP-based untuk Monitoring Program Makan Bergizi Gratis (MBG)**")
st.markdown("---")

# ============================================================
# KPI Cards
# ============================================================
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("Total Berita", len(df_filtered))
with col2:
    st.metric("Provinsi", df_filtered["provinsi"].nunique())
with col3:
    krisis_count = len(df_filtered[df_filtered["label_primary"] == "KRISIS"])
    st.metric("🔴 Berita KRISIS", krisis_count)
with col4:
    sanksi_count = len(df_filtered[df_filtered["label_primary"] == "SANKSI"])
    st.metric("🟠 Berita SANKSI", sanksi_count)
with col5:
    positif_count = len(df_filtered[df_filtered["label_primary"].isin(["PELUNCURAN", "NORMAL_POSITIF"])])
    st.metric("🟢 Berita Positif", positif_count)

st.markdown("---")

# ============================================================
# Tab Layout
# ============================================================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Peta Risiko", "Tren Temporal", "Word Cloud",
    "Detail Berita", "Rekomendasi"
])

# --- TAB 1: Peta Risiko ---
with tab1:
    st.subheader("Peta Risiko Provinsi")

    col_left, col_right = st.columns([1.2, 1])

    with col_left:
        risk_filtered = df_risiko[df_risiko.index.isin(selected_prov)].sort_values("SKOR_RISIKO", ascending=True)

        fig = px.bar(
            risk_filtered.reset_index(),
            y="provinsi", x="SKOR_RISIKO",
            orientation="h",
            color="SKOR_RISIKO",
            color_continuous_scale="RdYlGn_r",
            title="Skor Risiko per Provinsi (%)",
            labels={"SKOR_RISIKO": "Skor Risiko (%)", "provinsi": "Provinsi"}
        )
        fig.update_layout(height=500, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with col_right:
        # Stacked composition
        categories = ["KRISIS", "SANKSI", "PELUNCURAN", "EKONOMI", "SERTIFIKASI", "NORMAL_POSITIF"]
        color_map = {
            "KRISIS": "#e74c3c", "SANKSI": "#e67e22", "PELUNCURAN": "#2ecc71",
            "EKONOMI": "#3498db", "SERTIFIKASI": "#9b59b6", "NORMAL_POSITIF": "#1abc9c"
        }

        comp_data = []
        for prov in risk_filtered.index:
            for cat in categories:
                if cat in risk_filtered.columns:
                    comp_data.append({"Provinsi": prov, "Kategori": cat,
                                     "Jumlah": risk_filtered.loc[prov, cat]})

        if comp_data:
            comp_df = pd.DataFrame(comp_data)
            fig2 = px.bar(
                comp_df, y="Provinsi", x="Jumlah", color="Kategori",
                orientation="h", color_discrete_map=color_map,
                title="Komposisi Kategori per Provinsi"
            )
            fig2.update_layout(height=500, barmode="stack")
            st.plotly_chart(fig2, use_container_width=True)

    # Scatter plot
    st.subheader("Peta Posisi: Rasio Positif vs Rasio Risiko")
    scatter_data = risk_filtered.copy()
    scatter_data["provinsi"] = scatter_data.index
    if "RASIO_RISIKO" not in scatter_data.columns:
        scatter_data["RASIO_RISIKO"] = (scatter_data["KRISIS"] + scatter_data["SANKSI"]) / scatter_data["TOTAL"]
    if "RASIO_POSITIF" not in scatter_data.columns:
        scatter_data["RASIO_POSITIF"] = (scatter_data["PELUNCURAN"] + scatter_data["NORMAL_POSITIF"] + scatter_data["EKONOMI"]) / scatter_data["TOTAL"]

    fig3 = px.scatter(
        scatter_data, x="RASIO_POSITIF", y="RASIO_RISIKO",
        size="TOTAL", color="SKOR_RISIKO", hover_name="provinsi",
        text="provinsi", color_continuous_scale="RdYlGn_r",
        labels={"RASIO_POSITIF": "Rasio Positif", "RASIO_RISIKO": "Rasio Risiko"}
    )
    fig3.update_traces(textposition="top center")
    fig3.update_layout(height=500)
    st.plotly_chart(fig3, use_container_width=True)

# --- TAB 2: Tren Temporal ---
with tab2:
    st.subheader("Tren Kategori per Bulan")

    tren_melted = df_tren.reset_index().melt(
        id_vars=[df_tren.index.name or "index"],
        var_name="Kategori", value_name="Jumlah"
    )
    first_col = tren_melted.columns[0]
    tren_melted = tren_melted.rename(columns={first_col: "Bulan"})
    tren_melted = tren_melted[tren_melted["Kategori"].isin(selected_labels)]

    fig4 = px.line(
        tren_melted, x="Bulan", y="Jumlah", color="Kategori",
        color_discrete_map=color_map, markers=True,
        title="Tren Semua Kategori per Bulan"
    )
    fig4.update_layout(height=450)
    st.plotly_chart(fig4, use_container_width=True)

    # Fokus KRISIS
    st.subheader("Fokus: Tren KRISIS & SANKSI")
    focus_cats = [c for c in ["KRISIS", "SANKSI"] if c in df_tren.columns]
    if focus_cats:
        focus_melted = df_tren[focus_cats].reset_index().melt(
            id_vars=[df_tren.index.name or "index"],
            var_name="Kategori", value_name="Jumlah"
        )
        first_col = focus_melted.columns[0]
        focus_melted = focus_melted.rename(columns={first_col: "Bulan"})

        fig5 = px.area(
            focus_melted, x="Bulan", y="Jumlah", color="Kategori",
            color_discrete_map=color_map,
            title="Tren Kasus KRISIS & SANKSI (Area Chart)"
        )
        fig5.update_layout(height=400)
        st.plotly_chart(fig5, use_container_width=True)

# --- TAB 3: Word Cloud ---
with tab3:
    st.subheader("Word Cloud per Provinsi")

    wc_prov = st.selectbox("Pilih Provinsi:", sorted(df_filtered["provinsi"].unique()))

    prov_texts = df_filtered[df_filtered["provinsi"] == wc_prov]["isi"].dropna()
    combined_text = " ".join(prov_texts.tolist())

    # Clean text
    combined_text = re.sub(r"[^a-zA-Z\s]", " ", combined_text.lower())
    stopwords_basic = {"yang", "dan", "di", "ke", "dari", "untuk", "dengan", "pada",
                       "ini", "itu", "oleh", "dalam", "adalah", "sebagai", "juga",
                       "akan", "telah", "sudah", "atau", "serta", "tidak", "agar",
                       "dapat", "bisa", "lebih", "bahwa", "secara", "tersebut",
                       "melalui", "antara", "hingga", "saat", "masih", "harus",
                       "mbg", "sppg", "program", "makan", "bergizi", "gratis",
                       "pemerintah", "daerah", "kabupaten", "kota", "provinsi"}
    words = [w for w in combined_text.split() if w not in stopwords_basic and len(w) > 2]
    clean_text = " ".join(words)

    if len(clean_text.strip()) > 10:
        wc = WordCloud(width=1000, height=500, background_color="white",
                       max_words=100, colormap="viridis", max_font_size=120).generate(clean_text)
        fig_wc, ax_wc = plt.subplots(figsize=(12, 6))
        ax_wc.imshow(wc, interpolation="bilinear")
        ax_wc.axis("off")
        ax_wc.set_title(f"Word Cloud: {wc_prov}", fontsize=16, fontweight="bold")
        st.pyplot(fig_wc)
    else:
        st.warning("Data teks tidak cukup untuk word cloud.")

# --- TAB 4: Detail Berita ---
with tab4:
    st.subheader("Detail Berita")

    cols_display = ["no", "provinsi", "tanggal", "judul", "label_primary", "labels_str"]
    available_cols = [c for c in cols_display if c in df_filtered.columns]

    st.dataframe(
        df_filtered[available_cols].sort_values("provinsi"),
        use_container_width=True,
        height=600
    )

    # Download button
    csv = df_filtered.to_csv(index=False).encode("utf-8-sig")
    st.download_button("Download Data Terfilter (CSV)", csv, "data_filtered.csv", "text/csv")

# --- TAB 5: Rekomendasi ---
with tab5:
    st.subheader("Insight & Rekomendasi Strategis")

    risk_sorted_desc = df_risiko.sort_values("SKOR_RISIKO", ascending=False)

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("### 🔴 Provinsi Risiko Tertinggi")
        for prov in risk_sorted_desc.index[:5]:
            score = risk_sorted_desc.loc[prov, "SKOR_RISIKO"]
            status = risk_sorted_desc.loc[prov, "STATUS"]
            st.markdown(f"**{prov}**: Skor {score:.1f}% {status}")

    with col_b:
        st.markdown("### 🟢 Provinsi Role Model")
        risk_sorted_asc = df_risiko.sort_values("SKOR_RISIKO", ascending=True)
        for prov in risk_sorted_asc.index[:5]:
            score = risk_sorted_asc.loc[prov, "SKOR_RISIKO"]
            status = risk_sorted_asc.loc[prov, "STATUS"]
            st.markdown(f"**{prov}**: Skor {score:.1f}% {status}")

    st.markdown("---")
    st.markdown("###Rekomendasi Aksi")

    if len(risk_sorted_desc) > 0:
        top_prov = risk_sorted_desc.index[0]
        top_score = risk_sorted_desc.iloc[0]["SKOR_RISIKO"]
        st.warning(f"**Fokus inspeksi mendadak** ke **{top_prov}** (skor risiko {top_score:.1f}%)")

    if len(risk_sorted_asc) > 0:
        best_prov = risk_sorted_asc.index[0]
        st.success(f"**Jadikan {best_prov}** sebagai role model program MBG")

    st.info("**Update berkala**: Tambahkan berita baru ke Data Gabungan.csv, "
            "jalankan ulang notebook, lalu refresh dashboard.")

# ============================================================
# Footer
# ============================================================
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #888;'>"
    "Dashboard Klasifikasi Isu & Pemetaan Risiko MBG | "
    "Powered by NLP + Machine Learning</div>",
    unsafe_allow_html=True
)
