import os
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from olah_data import jalankan_pengolahan_data

# ==========================================
# 1. KONFIGURASI HALAMAN & CUSTOM CSS (TEMA PPT)
# ==========================================
st.set_page_config(
    page_title="Dashboard Analisis Perokok Tembakau Indonesia (2023–2025)",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Latar belakang utama menyatu dengan slide PPT (#fde4e0) */
    .stApp {
        background-color: #fde4e0;
    }
    .block-container {
        padding-top: 1.8rem;
        padding-bottom: 2.5rem;
        max-width: 1320px;
    }
    /* Sidebar putih bersih dengan border rose lembut */
    section[data-testid="stSidebar"] {
        background-color: #fff8f7;
        border-right: 1px solid #f5c2c7;
    }
    /* Hero Banner dengan gradasi Maroon (#7d3540) & Coral (#f26a7e) */
    .hero-banner {
        background: linear-gradient(135deg, #7d3540 0%, #9c414f 100%);
        color: #ffffff;
        padding: 22px 28px;
        border-radius: 14px;
        border-left: 7px solid #f26a7e;
        margin-bottom: 18px;
        box-shadow: 0 6px 16px rgba(125, 53, 64, 0.14);
    }
    .hero-tag {
        display: inline-block;
        background-color: #f26a7e;
        color: #ffffff;
        padding: 3px 12px;
        border-radius: 6px;
        font-size: 12px;
        font-weight: 700;
        margin-bottom: 8px;
        letter-spacing: 0.3px;
    }
    .hero-title {
        font-size: 26px;
        font-weight: 800;
        margin: 0 0 6px 0;
        letter-spacing: -0.3px;
        color: #ffffff;
    }
    .hero-subtitle {
        font-size: 14px;
        color: #fce7ea;
        margin: 0;
    }
    .hero-badge {
        display: inline-block;
        background-color: rgba(255, 255, 255, 0.18);
        color: #ffffff;
        border: 1px solid rgba(255, 255, 255, 0.35);
        padding: 2px 10px;
        border-radius: 999px;
        font-weight: 600;
        font-size: 12.5px;
    }
    /* Kartu KPI */
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #f5c2c7;
        border-top: 4px solid #f26a7e;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 3px 8px rgba(125, 53, 64, 0.05);
    }
    div[data-testid="stMetricLabel"] {
        font-size: 13px;
        color: #8f4752;
        font-weight: 600;
    }
    div[data-testid="stMetricValue"] {
        font-size: 28px;
        color: #7d3540;
        font-weight: 800;
    }
    /* Kartu Grafik */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #ffffff;
        border-radius: 12px;
        border-color: #f5c2c7 !important;
    }
    /* Styling Tabs */
    button[data-baseweb="tab"] {
        font-size: 14px;
        font-weight: 600;
        color: #8f4752;
        padding: 10px 16px;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #7d3540 !important;
        border-bottom-color: #f26a7e !important;
        font-weight: 700;
    }
    /* Kotak Insight Otomatis */
    .insight-box {
        background-color: #ffffff;
        border-left: 5px solid #f26a7e;
        border-top: 1px solid #f5c2c7;
        border-right: 1px solid #f5c2c7;
        border-bottom: 1px solid #f5c2c7;
        padding: 12px 16px;
        border-radius: 8px;
        color: #7d3540;
        font-size: 13.5px;
        margin-top: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Palet Warna Tema PPT
WARNA_UTAMA = "#f26a7e"     # Coral Pink PPT
WARNA_GELAP = "#7d3540"     # Deep Maroon PPT
WARNA_NETRAL = "#d8a7ae"    # Soft Dusty Rose
WARNA_AKSEN = "#e05263"     # Crimson Rose

# ==========================================
# 2. MUAT DATA
# ==========================================
@st.cache_data
def muat_data():
    files_wajib = [
        "data_rokok_bersih.csv",
        "data_nasional_bersih.csv",
        "data_provinsi_bersih.csv",
        "data_wilayah_bersih.csv"
    ]
    if all(os.path.exists(f) for f in files_wajib):
        df_umur = pd.read_csv("data_rokok_bersih.csv")
        df_nasional = pd.read_csv("data_nasional_bersih.csv")
        df_prov = pd.read_csv("data_provinsi_bersih.csv")
        df_wilayah = pd.read_csv("data_wilayah_bersih.csv")
        return df_umur, df_nasional, df_prov, df_wilayah
    else:
        return jalankan_pengolahan_data()

df_umur, df_nasional, df_prov, df_wilayah = muat_data()

# ==========================================
# 3. SIDEBAR FILTER (SLIDER GESER)
# ==========================================
with st.sidebar:
    st.markdown("### Pengaturan Filter")
    
    tahun_pilih = st.select_slider(
        "Pilih Tahun Pengamatan",
        options=["2023", "2024", "2025"],
        value="2025"
    )
    
    daftar_umur = df_umur["Kelompok_Umur"].tolist()
    default_umur = "30-34" if "30-34" in daftar_umur else daftar_umur[0]
    umur_sorotan = st.select_slider(
        "Kelompok Umur Sorotan",
        options=daftar_umur,
        value=default_umur
    )
    
    st.markdown("---")
    st.markdown("### Data Konsumsi Penduduk")
    csv_export = df_umur.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Unduh Data Kelompok Umur (.csv)",
        data=csv_export,
        file_name="data_rokok_bersih.csv",
        mime="text/csv",
        use_container_width=True
    )
    
    st.markdown("---")
    st.caption(
        "**Presented by Kelompok 8** · Project Algoritma & Pemrograman Lanjut Python. "
        "Sumber Data: BPS Susenas (2023–2025)."
    )

# ==========================================
# 4. HERO HEADER BANNER (SELARAS SLIDE JUDUL)
# ==========================================
st.markdown(f"""
<div class="hero-banner">
    <div class="hero-tag">Project Algoritma dan Pemrograman Lanjut Python · Kelompok 8</div>
    <div class="hero-title">Analisis Persentase Penduduk yang Merokok Tembakau</div>
    <p class="hero-subtitle">
        Berdasarkan Kelompok Umur, Klasifikasi Wilayah, dan 38 Provinsi (2023–2025) &nbsp;·&nbsp;
        <span class="hero-badge">Tahun {tahun_pilih}</span> &nbsp;
        <span class="hero-badge">Sorotan: Usia {umur_sorotan} Tahun</span>
    </p>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 5. KPI CARDS DENGAN SPARKLINE MINI
# ==========================================
nas_val = float(df_nasional[tahun_pilih].values[0])
puncak_40_44 = float(df_umur.loc[df_umur["Kelompok_Umur"] == "40-44", tahun_pilih].values[0])
remaja_15_19 = float(df_umur.loc[df_umur["Kelompok_Umur"] == "15-19", tahun_pilih].values[0])

idx_max = df_umur[tahun_pilih].idxmax()
kel_tertinggi = df_umur.loc[idx_max, "Kelompok_Umur"]
val_tertinggi = float(df_umur.loc[idx_max, tahun_pilih])

tahun_sebelum = {"2025": "2024", "2024": "2023", "2023": None}[tahun_pilih]

tren_nas = [float(df_nasional[t].values[0]) for t in ["2023", "2024", "2025"]]
tren_40 = [float(df_umur.loc[df_umur["Kelompok_Umur"] == "40-44", t].values[0]) for t in ["2023", "2024", "2025"]]
tren_15 = [float(df_umur.loc[df_umur["Kelompok_Umur"] == "15-19", t].values[0]) for t in ["2023", "2024", "2025"]]

def tampilkan_kpi(label, nilai, delta_teks, delta_warna, tren=None):
    try:
        if tren is not None:
            st.metric(label, nilai, delta_teks, delta_color=delta_warna, chart_data=tren, chart_type="line")
        else:
            st.metric(label, nilai, delta_teks, delta_color=delta_warna)
    except TypeError:
        st.metric(label, nilai, delta_teks, delta_color=delta_warna)

col_k1, col_k2, col_k3, col_k4 = st.columns(4)

with col_k1:
    delta_nas = (nas_val - float(df_nasional[tahun_sebelum].values[0])) if tahun_sebelum else None
    tampilkan_kpi(
        "Rata-Rata Nasional (15+)",
        f"{nas_val:.2f}%",
        f"{delta_nas:+.2f}% vs {tahun_sebelum}" if tahun_sebelum else "Tahun dasar 2023",
        "inverse" if tahun_sebelum else "off",
        tren_nas
    )

with col_k2:
    delta_40 = (puncak_40_44 - float(df_umur.loc[df_umur["Kelompok_Umur"] == "40-44", tahun_sebelum].values[0])) if tahun_sebelum else None
    tampilkan_kpi(
        "Puncak Usia Produktif (40–44)",
        f"{puncak_40_44:.2f}%",
        f"{delta_40:+.2f}% vs {tahun_sebelum}" if tahun_sebelum else "Tahun dasar 2023",
        "inverse" if tahun_sebelum else "off",
        tren_40
    )

with col_k3:
    delta_rem = (remaja_15_19 - float(df_umur.loc[df_umur["Kelompok_Umur"] == "15-19", tahun_sebelum].values[0])) if tahun_sebelum else None
    tampilkan_kpi(
        "Perokok Remaja (15–19)",
        f"{remaja_15_19:.2f}%",
        f"{delta_rem:+.2f}% vs {tahun_sebelum}" if tahun_sebelum else "Tahun dasar 2023",
        "inverse" if tahun_sebelum else "off",
        tren_15
    )

with col_k4:
    tampilkan_kpi(
        "Kelompok Tertinggi",
        f"Usia {kel_tertinggi}",
        f"{val_tertinggi:.2f}% pada {tahun_pilih}",
        "off"
    )

st.write("")

# ==========================================
# 6. TABS NAVIGASI VISUALISASI
# ==========================================
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "Ringkasan",
    "Fase Usia",
    "Pertumbuhan",
    "Remaja & Simulasi 2030",
    "Klaster K-Means",
    "Sebaran Provinsi & Wilayah",
    "Data"
])

# ------------------------------------------
# TAB 1: RINGKASAN
# ------------------------------------------
with tab1:
    c1, c2 = st.columns(2)
    
    with c1:
        with st.container(border=True):
            st.markdown(f"**10 Kelompok Umur Tertinggi ({tahun_pilih})**")
            df_top10 = df_umur.sort_values(by=tahun_pilih, ascending=True).tail(10).copy()
            df_top10["Warna"] = df_top10["Kelompok_Umur"].apply(
                lambda x: WARNA_UTAMA if x == umur_sorotan else WARNA_NETRAL
            )
            df_top10["Label_Y"] = "Usia " + df_top10["Kelompok_Umur"]
            
            fig_bar = go.Figure(go.Bar(
                x=df_top10[tahun_pilih],
                y=df_top10["Label_Y"],
                orientation="h",
                marker_color=df_top10["Warna"],
                text=df_top10[tahun_pilih].apply(lambda x: f"{x:.2f}%"),
                textposition="outside",
                cliponaxis=False
            ))
            fig_bar.update_layout(
                xaxis_title="Persentase Perokok (%)",
                xaxis=dict(range=[0, 44], gridcolor="#fce7ea"),
                height=390,
                margin=dict(l=10, r=45, t=15, b=35),
                plot_bgcolor="white"
            )
            st.plotly_chart(fig_bar, use_container_width=True)

    with c2:
        with st.container(border=True):
            st.markdown("**Tren Perkembangan (2023–2025)**")
            mode_tren = st.radio(
                "Pilih Cakupan:",
                ["Seluruh Indonesia (15+)", f"Usia {umur_sorotan} Tahun"],
                horizontal=True,
                index=1,
                label_visibility="collapsed"
            )
            tahun_list = ["2023", "2024", "2025"]
            if mode_tren == "Seluruh Indonesia (15+)":
                y_vals = [float(df_nasional[t].values[0]) for t in tahun_list]
            else:
                y_vals = [float(df_umur.loc[df_umur["Kelompok_Umur"] == umur_sorotan, t].values[0]) for t in tahun_list]
                
            y_min, y_max = min(y_vals) - 2.5, max(y_vals) + 2.5
            fig_tren = go.Figure(go.Scatter(
                x=tahun_list,
                y=y_vals,
                mode="lines+markers+text",
                line=dict(color=WARNA_UTAMA, width=3.5),
                marker=dict(size=10, color=WARNA_GELAP, line=dict(width=2, color="white")),
                text=[f"{v:.2f}%" for v in y_vals],
                textposition="top center",
                fill="tozeroy",
                fillcolor="rgba(242, 106, 126, 0.14)",
                cliponaxis=False
            ))
            fig_tren.update_layout(
                yaxis_title="Persentase (%)",
                xaxis=dict(type="category", range=[-0.2, 2.2]),
                yaxis=dict(range=[y_min, y_max], gridcolor="#fce7ea"),
                height=355,
                margin=dict(l=20, r=45, t=20, b=35),
                plot_bgcolor="white"
            )
            st.plotly_chart(fig_tren, use_container_width=True)

    val_sorot = float(df_umur.loc[df_umur["Kelompok_Umur"] == umur_sorotan, tahun_pilih].values[0])
    rasio_nas = val_sorot / nas_val
    st.markdown(
        f"<div class='insight-box'><b>Sorotan Analisis ({tahun_pilih}):</b> Kelompok <b>Usia {umur_sorotan} Tahun</b> "
        f"memiliki prevalensi merokok sebesar <b>{val_sorot:.2f}%</b>, atau setara <b>{rasio_nas:.2f}x</b> dari rata-rata "
        f"nasional ({nas_val:.2f}%).</div>",
        unsafe_allow_html=True
    )

# ------------------------------------------
# TAB 2: FASE USIA
# ------------------------------------------
with tab2:
    c1, c2 = st.columns(2)
    
    with c1:
        with st.container(border=True):
            st.markdown(f"**Proporsi Beban Perokok per Fase Usia ({tahun_pilih})**")
            df_fase = df_umur.groupby("Fase_Usia")[tahun_pilih].sum().reset_index()
            fig_donut = px.pie(
                df_fase,
                values=tahun_pilih,
                names="Fase_Usia",
                hole=0.52,
                color="Fase_Usia",
                color_discrete_map={
                    "Usia Produktif Utama (25-49)": WARNA_UTAMA,
                    "Pra-Lansia & Lansia (50+)": WARNA_GELAP,
                    "Remaja & Dewasa Muda (15-24)": "#f497a5"
                }
            )
            fig_donut.update_traces(textinfo="label+percent", textposition="outside")
            fig_donut.update_layout(
                showlegend=False,
                height=400,
                margin=dict(l=30, r=30, t=25, b=25)
            )
            st.plotly_chart(fig_donut, use_container_width=True)

    with c2:
        with st.container(border=True):
            st.markdown("**Indeks Pertumbuhan Antarfase (Tahun Dasar 2023 = 100)**")
            df_idx_fase = df_umur.groupby("Fase_Usia")[["Indeks_2023", "Indeks_2024", "Indeks_2025"]].mean().reset_index()
            fig_idx = go.Figure()
            warna_fase = {
                "Pra-Lansia & Lansia (50+)": WARNA_GELAP,
                "Remaja & Dewasa Muda (15-24)": WARNA_UTAMA,
                "Usia Produktif Utama (25-49)": "#c97b84"
            }
            for _, row in df_idx_fase.iterrows():
                fase = row["Fase_Usia"]
                fig_idx.add_trace(go.Scatter(
                    x=["2023", "2024", "2025"],
                    y=[row["Indeks_2023"], row["Indeks_2024"], row["Indeks_2025"]],
                    mode="lines+markers",
                    name=fase,
                    line=dict(width=3, color=warna_fase.get(fase, WARNA_NETRAL)),
                    marker=dict(size=8)
                ))
            fig_idx.update_layout(
                yaxis_title="Indeks (2023 = 100)",
                xaxis=dict(type="category"),
                yaxis=dict(gridcolor="#fce7ea"),
                height=400,
                legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
                margin=dict(l=20, r=20, t=25, b=65),
                plot_bgcolor="white"
            )
            st.plotly_chart(fig_idx, use_container_width=True)

# ------------------------------------------
# TAB 3: PERTUMBUHAN
# ------------------------------------------
with tab3:
    c1, c2 = st.columns(2)
    
    with c1:
        with st.container(border=True):
            st.markdown("**Perubahan Relatif per Kelompok Umur (2023–2025)**")
            df_grow = df_umur.sort_values(by="Growth_23_25", ascending=True).copy()
            df_grow["Warna"] = df_grow["Growth_23_25"].apply(lambda x: WARNA_UTAMA if x > 0 else WARNA_NETRAL)
            df_grow["Label_Y"] = "Usia " + df_grow["Kelompok_Umur"]
            
            fig_grow = go.Figure(go.Bar(
                x=df_grow["Growth_23_25"],
                y=df_grow["Label_Y"],
                orientation="h",
                marker_color=df_grow["Warna"],
                text=df_grow["Growth_23_25"].apply(lambda x: f"{x:+.2f}%"),
                textposition="outside",
                cliponaxis=False
            ))
            fig_grow.update_layout(
                xaxis_title="Pertumbuhan Relatif (%)",
                xaxis=dict(range=[-6.5, 11.5], gridcolor="#fce7ea"),
                height=410,
                margin=dict(l=10, r=40, t=15, b=35),
                plot_bgcolor="white"
            )
            st.plotly_chart(fig_grow, use_container_width=True)

    with c2:
        with st.container(border=True):
            st.markdown("**Konsistensi Pertumbuhan Tahunan (2023–2024 vs 2024–2025)**")
            df_umur["Status_Sorotan"] = df_umur["Kelompok_Umur"].apply(
                lambda x: f"Usia {umur_sorotan}" if x == umur_sorotan else "Kelompok Lain"
            )
            fig_scat = px.scatter(
                df_umur,
                x="Growth_23_24",
                y="Growth_24_25",
                size="2025",
                color="Status_Sorotan",
                hover_name="Kelompok_Umur",
                text="Kelompok_Umur",
                color_discrete_map={
                    "Kelompok Lain": WARNA_NETRAL,
                    f"Usia {umur_sorotan}": WARNA_GELAP
                },
                labels={
                    "Growth_23_24": "Pertumbuhan 2023–2024 (%)",
                    "Growth_24_25": "Pertumbuhan 2024–2025 (%)",
                    "Status_Sorotan": ""
                }
            )
            fig_scat.update_traces(textposition="top center")
            fig_scat.add_shape(
                type="line", x0=-4.5, y0=-4.5, x1=7, y1=7,
                line=dict(color=WARNA_UTAMA, width=1.2, dash="dash")
            )
            fig_scat.update_layout(
                height=410,
                margin=dict(l=20, r=20, t=15, b=35),
                xaxis=dict(gridcolor="#fce7ea"),
                yaxis=dict(gridcolor="#fce7ea"),
                plot_bgcolor="white"
            )
            st.plotly_chart(fig_scat, use_container_width=True)

# ------------------------------------------
# TAB 4: REMAJA, SIMULASI 2030 & KALKULATOR KEMENKES
# ------------------------------------------
with tab4:
    with st.container(border=True):
        st.markdown("**1. Dinamika Prevalensi Usia Muda (15–24) vs Puncak Usia Produktif (35–44)**")
        df_comp = df_umur[df_umur["Kelompok_Umur"].isin(["15-19", "20-24", "35-39", "40-44"])].copy()
        df_comp_melt = df_comp.melt(
            id_vars="Kelompok_Umur",
            value_vars=["2023", "2024", "2025"],
            var_name="Tahun",
            value_name="Persentase"
        )
        fig_comp = px.line(
            df_comp_melt,
            x="Tahun",
            y="Persentase",
            color="Kelompok_Umur",
            markers=True,
            text="Persentase",
            color_discrete_map={
                "15-19": WARNA_UTAMA,
                "20-24": "#f497a5",
                "35-39": "#b86b77",
                "40-44": WARNA_GELAP
            }
        )
        fig_comp.update_traces(texttemplate="%{text:.2f}%", textposition="top center", line=dict(width=3))
        fig_comp.update_xaxes(type="category")
        fig_comp.update_yaxes(range=[6, 40], gridcolor="#fce7ea")
        fig_comp.update_layout(height=350, plot_bgcolor="white", yaxis_title="Persentase Perokok (%)")
        st.plotly_chart(fig_comp, use_container_width=True)

    st.write("")
    with st.container(border=True):
        st.markdown("**2. Simulasi Proyeksi Prevalensi Perokok Remaja (Usia 15–19 Tahun) 2026–2030**")
        col_sim1, col_sim2 = st.columns([1, 2])
        
        with col_sim1:
            rem_2023 = float(df_umur.loc[df_umur["Kelompok_Umur"] == "15-19", "2023"].values[0])
            rem_2025 = float(df_umur.loc[df_umur["Kelompok_Umur"] == "15-19", "2025"].values[0])
            cagr_historis = ((rem_2025 / rem_2023) ** (1 / 2) - 1) * 100
            
            st.caption(f"Laju pertumbuhan tahunan historis (2023–2025): **+{cagr_historis:.2f}% / tahun**")
            target_laju = st.slider(
                "Skenario Laju Pertumbuhan Tahunan dengan Intervensi (%):",
                min_value=-5.0,
                max_value=5.0,
                value=-2.0,
                step=0.5
            )
            
            tahun_proj = [2025, 2026, 2027, 2028, 2029, 2030]
            bau_vals = [round(rem_2025 * ((1 + cagr_historis / 100) ** i), 2) for i in range(6)]
            int_vals = [round(rem_2025 * ((1 + target_laju / 100) ** i), 2) for i in range(6)]
            
            selisih_2030 = bau_vals[-1] - int_vals[-1]
            st.metric("Proyeksi Remaja 2030 (Intervensi)", f"{int_vals[-1]:.2f}%", f"{-selisih_2030:+.2f} poin % vs Tanpa Intervensi", delta_color="inverse")

        with col_sim2:
            fig_sim = go.Figure()
            fig_sim.add_trace(go.Scatter(
                x=[str(t) for t in tahun_proj], y=bau_vals,
                mode="lines+markers+text", name="Tanpa Intervensi (Tren Historis)",
                line=dict(color=WARNA_UTAMA, width=3, dash="dash"),
                text=[f"{v:.2f}%" for v in bau_vals], textposition="top center"
            ))
            fig_sim.add_trace(go.Scatter(
                x=[str(t) for t in tahun_proj], y=int_vals,
                mode="lines+markers+text", name=f"Skenario Intervensi ({target_laju:+.1f}%/thn)",
                line=dict(color=WARNA_GELAP, width=3),
                text=[f"{v:.2f}%" for v in int_vals], textposition="bottom center"
            ))
            fig_sim.update_layout(
                height=310,
                plot_bgcolor="white",
                yaxis_title="Prevalensi Remaja (%)",
                yaxis=dict(range=[min(int_vals) - 2, max(bau_vals) + 2], gridcolor="#fce7ea"),
                legend=dict(orientation="h", yanchor="bottom", y=-0.28, xanchor="center", x=0.5),
                margin=dict(l=20, r=20, t=20, b=50)
            )
            st.plotly_chart(fig_sim, use_container_width=True)

    st.write("")
    with st.container(border=True):
        st.markdown("**3. Simulasi Klasifikasi Intensitas Perokok (Standar Kemenkes RI)**")
        col_sim_r1, col_sim_r2 = st.columns([1.2, 1.8])
        
        with col_sim_r1:
            batang_hari = st.slider(
                "Input Konsumsi Rokok (Batang per Hari):",
                min_value=1,
                max_value=40,
                value=12,
                step=1
            )
            
            if batang_hari < 10:
                kategori = "Perokok Ringan (< 10 batang/hari)"
                warna_box = "#fde4e0"
                warna_teks = "#7d3540"
            elif batang_hari <= 20:
                kategori = "Perokok Sedang (10–20 batang/hari)"
                warna_box = "#f9c6ce"
                warna_teks = "#7d3540"
            else:
                kategori = "Perokok Berat (> 20 batang/hari)"
                warna_box = "#7d3540"
                warna_teks = "#ffffff"

            st.markdown(
                f"<div style='background-color:{warna_box}; color:{warna_teks}; padding:12px 16px; "
                f"border-radius:8px; font-weight:700; margin-top:8px;'>Kategori: {kategori}</div>",
                unsafe_allow_html=True
            )
            st.caption("Standar Kementerian Kesehatan RI: Ringan (< 10 batang/hari), Sedang (10–20 batang/hari), Berat (> 20 batang/hari).")

        with col_sim_r2:
            batang_minggu = batang_hari * 7
            batang_tahun = batang_hari * 365
            
            c_m1, c_m2 = st.columns(2)
            c_m1.metric("Konsumsi Mingguan", f"{batang_minggu} batang", f"{batang_minggu - 78:+d} vs rata-rata RI", delta_color="inverse")
            c_m2.metric("Konsumsi Tahunan", f"{batang_tahun:,} batang")
            
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=batang_hari,
                title={"text": "Intensitas Batang / Hari (Ambang Kemenkes)"},
                gauge={
                    "axis": {"range": [0, 40]},
                    "bar": {"color": WARNA_GELAP},
                    "steps": [
                        {"range": [0, 10], "color": "#fde4e0"},
                        {"range": [10, 20], "color": "#f7a8b4"},
                        {"range": [20, 40], "color": "#f26a7e"}
                    ],
                    "threshold": {"line": {"color": WARNA_GELAP, "width": 4}, "thickness": 0.75, "value": 20}
                }
            ))
            fig_gauge.update_layout(height=230, margin=dict(l=20, r=20, t=40, b=10))
            st.plotly_chart(fig_gauge, use_container_width=True)

# ------------------------------------------
# TAB 5: KLASTER K-MEANS
# ------------------------------------------
with tab5:
    with st.container(border=True):
        st.markdown("**Segmentasi Kelompok Umur Menggunakan K-Means Clustering (k = 3)**")
        fig_km = px.scatter(
            df_umur,
            x="2025",
            y="Growth_23_25",
            color="Kategori_Klaster",
            size="2025",
            text="Kelompok_Umur",
            color_discrete_map={
                "Klaster 1: Prevalensi Tinggi (>30%)": WARNA_UTAMA,
                "Klaster 2: Prevalensi Menengah (20–30%)": WARNA_GELAP,
                "Klaster 3: Prevalensi Rendah / Pemula (<15%)": "#d88a96"
            },
            labels={
                "2025": "Prevalensi Perokok Tahun 2025 (%)",
                "Growth_23_25": "Laju Pertumbuhan 2023–2025 (%)",
                "Kategori_Klaster": "Segmen Klaster"
            }
        )
        fig_km.update_traces(textposition="top center")
        fig_km.update_layout(
            height=440,
            plot_bgcolor="white",
            xaxis=dict(gridcolor="#fce7ea"),
            yaxis=dict(gridcolor="#fce7ea")
        )
        st.plotly_chart(fig_km, use_container_width=True)

# ------------------------------------------
# TAB 6: SEBARAN PROVINSI & WILAYAH
# ------------------------------------------
with tab6:
    with st.container(border=True):
        st.markdown(f"**Perbandingan Wilayah Perkotaan vs Perdesaan (Tahun {tahun_pilih})**")
        col_w1, col_w2 = st.columns([1.5, 1])
        
        with col_w1:
            fig_wil = px.bar(
                df_wilayah,
                x="Wilayah",
                y=tahun_pilih,
                color="Wilayah",
                text=tahun_pilih,
                color_discrete_map={"Perkotaan": WARNA_NETRAL, "Perdesaan": WARNA_UTAMA}
            )
            fig_wil.update_traces(texttemplate="%{text:.2f}%", textposition="outside", width=0.42)
            fig_wil.update_yaxes(range=[0, 38], title="Persentase Perokok (%)", gridcolor="#fce7ea")
            fig_wil.update_xaxes(title="")
            fig_wil.update_layout(
                height=320,
                showlegend=False,
                plot_bgcolor="white",
                margin=dict(l=20, r=20, t=20, b=25)
            )
            st.plotly_chart(fig_wil, use_container_width=True)

        with col_w2:
            kota_val = float(df_wilayah.loc[df_wilayah["Wilayah"] == "Perkotaan", tahun_pilih].values[0])
            desa_val = float(df_wilayah.loc[df_wilayah["Wilayah"] == "Perdesaan", tahun_pilih].values[0])
            selisih_dk = desa_val - kota_val
            
            st.metric(f"Perkotaan ({tahun_pilih})", f"{kota_val:.2f}%")
            st.metric(f"Perdesaan ({tahun_pilih})", f"{desa_val:.2f}%", f"+{selisih_dk:.2f} poin % lebih tinggi", delta_color="inverse")

    st.write("")
    col_p1, col_p2 = st.columns(2)
    
    with col_p1:
        with st.container(border=True):
            st.markdown(f"**10 Provinsi Tertinggi ({tahun_pilih})**")
            top_prov = df_prov.dropna(subset=[tahun_pilih]).sort_values(by=tahun_pilih, ascending=True).tail(10)
            fig_top_p = px.bar(
                top_prov,
                x=tahun_pilih,
                y="Provinsi",
                orientation="h",
                text=tahun_pilih,
                color_discrete_sequence=[WARNA_UTAMA]
            )
            fig_top_p.update_traces(texttemplate="%{text:.2f}%", textposition="outside", cliponaxis=False)
            fig_top_p.update_xaxes(range=[0, 42], gridcolor="#fce7ea")
            fig_top_p.update_layout(
                height=410,
                plot_bgcolor="white",
                xaxis_title="Persentase (%)",
                yaxis_title="",
                margin=dict(l=10, r=45, t=15, b=35)
            )
            st.plotly_chart(fig_top_p, use_container_width=True)
        
    with col_p2:
        with st.container(border=True):
            st.markdown(f"**10 Provinsi Terendah ({tahun_pilih})**")
            bot_prov = df_prov.dropna(subset=[tahun_pilih]).sort_values(by=tahun_pilih, ascending=False).tail(10)
            fig_bot_p = px.bar(
                bot_prov,
                x=tahun_pilih,
                y="Provinsi",
                orientation="h",
                text=tahun_pilih,
                color_discrete_sequence=[WARNA_NETRAL]
            )
            fig_bot_p.update_traces(texttemplate="%{text:.2f}%", textposition="outside", cliponaxis=False)
            fig_bot_p.update_xaxes(range=[0, 42], gridcolor="#fce7ea")
            fig_bot_p.update_layout(
                height=410,
                plot_bgcolor="white",
                xaxis_title="Persentase (%)",
                yaxis_title="",
                margin=dict(l=10, r=45, t=15, b=35)
            )
            st.plotly_chart(fig_bot_p, use_container_width=True)

    st.write("")
    with st.container(border=True):
        st.markdown("**Bandingkan Dua Provinsi Secara Langsung (2023–2025)**")
        daftar_prov = sorted(df_prov["Provinsi"].dropna().unique().tolist())
        idx_a = daftar_prov.index("JAWA TENGAH") if "JAWA TENGAH" in daftar_prov else 0
        idx_b = daftar_prov.index("LAMPUNG") if "LAMPUNG" in daftar_prov else 1

        col_sel1, col_sel2 = st.columns(2)
        with col_sel1:
            prov_a = st.selectbox("Provinsi Pertama", daftar_prov, index=idx_a)
        with col_sel2:
            prov_b = st.selectbox("Provinsi Kedua", daftar_prov, index=idx_b)

        df_duel = df_prov[df_prov["Provinsi"].isin([prov_a, prov_b])].melt(
            id_vars="Provinsi",
            value_vars=["2023", "2024", "2025"],
            var_name="Tahun",
            value_name="Persentase"
        )
        fig_duel = px.line(
            df_duel,
            x="Tahun",
            y="Persentase",
            color="Provinsi",
            markers=True,
            text="Persentase",
            color_discrete_sequence=[WARNA_UTAMA, WARNA_GELAP]
        )
        fig_duel.update_traces(texttemplate="%{text:.2f}%", textposition="top center", line=dict(width=3))
        fig_duel.update_xaxes(type="category")
        fig_duel.update_yaxes(gridcolor="#fce7ea")
        fig_duel.update_layout(height=340, plot_bgcolor="white", yaxis_title="Persentase (%)")
        st.plotly_chart(fig_duel, use_container_width=True)

# ------------------------------------------
# TAB 7: DATA MENTAH & HASIL OLAHAN
# ------------------------------------------
with tab7:
    konfigurasi_kolom = {
        "2023": st.column_config.ProgressColumn("Tahun 2023 (%)", format="%.2f%%", min_value=0, max_value=40),
        "2024": st.column_config.ProgressColumn("Tahun 2024 (%)", format="%.2f%%", min_value=0, max_value=40),
        "2025": st.column_config.ProgressColumn("Tahun 2025 (%)", format="%.2f%%", min_value=0, max_value=40),
    }
    with st.container(border=True):
        st.markdown("**1. Dataset Kelompok Umur & Hasil Klaster K-Means**")
        st.dataframe(df_umur, use_container_width=True, hide_index=True, column_config=konfigurasi_kolom)
        
        st.markdown("**2. Dataset Wilayah (Perkotaan vs Perdesaan)**")
        st.dataframe(df_wilayah, use_container_width=True, hide_index=True, column_config=konfigurasi_kolom)
        
        st.markdown("**3. Dataset 38 Provinsi**")
        st.dataframe(df_prov, use_container_width=True, hide_index=True, column_config=konfigurasi_kolom)
