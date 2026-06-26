"""
SANTIKA — Sistem Audit Nasional Terintegrasi untuk Identifikasi Kontradiksi Akuntabel
Navigasi tab horizontal + filter provinsi/hazard + data riil.
"""
import base64, io
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from PIL import Image
import assets, utils as u

# ── Page config ──────────────────────────────────────────────────────────────
LOGO = Image.open(io.BytesIO(base64.b64decode(assets.LOGO_B64)))
st.set_page_config(page_title="SANTIKA", page_icon=LOGO, layout="wide",
                   initial_sidebar_state="expanded")
LOGO_URI = f"data:{assets.LOGO_MIME};base64,{assets.LOGO_B64}"

P = dict(
    navy="#0D1B3E", signal="#2060D0", cyan="#6AA0F5",
    cloud="#EEF3FB", slate="#4A5E82", border="#C8D9EF",
    green="#0A9A60", amber="#C07000", red="#D93050", violet="#5A38C8",
    surface="#FFFFFF", surface2="#F3F7FD",
)

def rgba(h,a):
    h=h.lstrip("#"); r,g,b=int(h[:2],16),int(h[2:4],16),int(h[4:],16)
    return f"rgba({r},{g},{b},{a})"

st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=DM+Mono:wght@400;500&display=swap');
html,body,[class*="css"]{{font-family:'Plus Jakarta Sans',sans-serif;}}
.stApp{{background:{P['cloud']};
  background-image:radial-gradient(ellipse 900px 600px at 6% 0%,#c4d9f866,transparent 55%),
    radial-gradient(ellipse 700px 500px at 97% 10%,#dce8ff44,transparent 55%);
  background-attachment:fixed;}}
section[data-testid="stSidebar"]{{
  background:linear-gradient(170deg,#F5F9FF 0%,#E4EFFB 100%);
  border-right:1px solid {P['border']};}}
section[data-testid="stSidebar"] *{{color:{P['navy']} !important;}}
section[data-testid="stSidebar"] hr{{border-color:{P['border']};}}
section[data-testid="stSidebar"] div[role="radiogroup"] label{{
  background:rgba(255,255,255,.5);border:1px solid {P['border']};
  border-radius:10px;padding:8px 11px;margin-bottom:4px;transition:all .15s;}}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover{{
  border-color:{P['cyan']};background:#fff;}}
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked){{
  background:#DBE9FF;border-color:{P['signal']};}}
h1,h2,h3{{font-family:'Plus Jakarta Sans',sans-serif!important;color:{P['navy']};}}
.topbar{{display:flex;align-items:center;gap:12px;flex-wrap:wrap;
  background:rgba(255,255,255,.9);backdrop-filter:blur(14px);
  border:1px solid {P['border']};border-radius:15px;padding:11px 18px;
  margin-bottom:16px;box-shadow:0 2px 14px rgba(32,96,208,.07);}}
.tb-brand{{display:flex;align-items:center;gap:8px;font-weight:800;font-size:1.04rem;color:{P['navy']};}}
.tb-brand img{{width:30px;height:30px;border-radius:8px;box-shadow:0 3px 10px rgba(32,96,208,.28);object-fit:contain;}}
.tb-tag{{font-size:.65rem;color:{P['slate']};font-weight:500;padding:2px 7px;background:#DBE9FF;border-radius:5px;}}
.tb-live{{display:flex;align-items:center;gap:5px;padding:3px 10px;border-radius:18px;
  background:#D0F5E8;border:1px solid #A8E8CE;font-size:.65rem;font-weight:700;color:{P['green']};}}
.dot{{width:6px;height:6px;border-radius:50%;background:{P['green']};animation:blink 2s infinite;}}
@keyframes blink{{0%,100%{{opacity:1}}50%{{opacity:.3}}}}
.tb-right{{margin-left:auto;display:flex;gap:7px;flex-wrap:wrap;}}
.chip{{font-family:'DM Mono',monospace;font-size:.68rem;color:{P['slate']};
  padding:3px 8px;background:{P['surface2']};border-radius:6px;border:1px solid {P['border']};}}
.chip.warn{{color:{P['red']};background:#FFEAEE;border-color:#ffd0da;font-weight:600;}}
.hero{{background:linear-gradient(118deg,{P['navy']} 0%,{P['signal']} 52%,{P['cyan']} 130%);
  border-radius:18px;padding:24px 30px 20px;color:#F0F7FF;margin-bottom:16px;
  box-shadow:0 10px 26px rgba(13,27,62,.2);}}
.hero .eye{{font-family:'DM Mono',monospace;font-size:.7rem;letter-spacing:.13em;
  text-transform:uppercase;color:#BCD8F7;margin-bottom:5px;}}
.hero h1{{color:#fff!important;margin:0 0 4px;font-size:2rem;}}
.hero p{{color:#DBEDFB;font-size:.93rem;max-width:680px;margin:0;}}
.pulses{{display:flex;gap:11px;margin-top:16px;flex-wrap:wrap;}}
.pulse{{background:rgba(255,255,255,.1);border:1px solid rgba(255,255,255,.2);
  border-radius:12px;padding:8px 14px;min-width:180px;}}
.pdot{{display:inline-block;width:7px;height:7px;border-radius:50%;margin-right:5px;}}
.pname{{font-weight:600;font-size:.84rem;color:#fff;}}
.pstat{{font-size:.74rem;color:#C8E2F5;margin-top:2px;}}
.kpi{{background:{P['surface']};border-radius:13px;padding:14px 16px 12px;
  box-shadow:0 2px 14px rgba(32,96,208,.07);border-top:4px solid {P['signal']};height:100%;}}
.kv{{font-weight:700;font-size:1.75rem;color:{P['navy']};line-height:1.1;}}
.kl{{font-size:.69rem;color:{P['slate']};text-transform:uppercase;letter-spacing:.05em;margin-top:2px;}}
.kh{{font-size:.71rem;color:{P['slate']};margin-top:4px;}}
.card{{background:{P['surface']};border-radius:13px;padding:14px 16px;
  box-shadow:0 2px 14px rgba(32,96,208,.06);margin-bottom:4px;}}
.card h4{{color:{P['navy']};margin:0 0 3px;font-size:.95rem;font-weight:700;}}
.card .micro{{font-size:.74rem;color:{P['slate']};margin-bottom:6px;}}
.eye2{{font-family:'DM Mono',monospace;font-size:.68rem;letter-spacing:.12em;
  text-transform:uppercase;color:{P['signal']};margin-bottom:2px;}}
.stitle{{font-weight:700;color:{P['navy']};font-size:1.36rem;margin-top:0;}}
.hashbox{{font-family:'DM Mono',monospace;background:{P['navy']};color:#9FE7C3;
  padding:10px 12px;border-radius:8px;font-size:.78rem;word-break:break-all;}}
.caveat{{background:#FFF8E6;border:1px solid #F0D080;border-radius:9px;
  padding:9px 13px;font-size:.8rem;color:#6B4800;margin:7px 0;}}
/* Streamlit tabs override — lebih besar dan berisi */
[data-baseweb="tab-list"]{{gap:0!important;border-bottom:2px solid {P['border']}!important;}}
[data-baseweb="tab"]{{font-size:.88rem!important;font-weight:600!important;
  padding:10px 18px!important;border-radius:8px 8px 0 0!important;}}
[aria-selected="true"][data-baseweb="tab"]{{
  background:{P['signal']}!important;color:#fff!important;}}
footer{{visibility:hidden;}}
</style>""", unsafe_allow_html=True)

# ── Helpers ──────────────────────────────────────────────────────────────────
def sec(eye, title):
    st.markdown(f'<div class="eye2">{eye}</div><div class="stitle">{title}</div>',
                unsafe_allow_html=True)

def kpi(label, val, help="", color=P["signal"]):
    st.markdown(f'<div class="kpi" style="border-top-color:{color};">'
                f'<div class="kv">{val}</div><div class="kl">{label}</div>'
                f'<div class="kh">{help}</div></div>', unsafe_allow_html=True)

def caveat(text):
    st.markdown(f'<div class="caveat">⚠️ {text}</div>', unsafe_allow_html=True)

def rc(v):
    if pd.isna(v): return P["slate"]
    return P["green"] if v>=0.75 else (P["amber"] if v>=0.5 else P["red"])

def spark(df, x, y, color):
    fig = px.area(df, x=x, y=y)
    fig.update_traces(line_color=color, fillcolor=rgba(color,.15))
    fig.update_layout(height=90, margin=dict(l=0,r=0,t=2,b=0),
        xaxis_visible=False, yaxis_visible=False, showlegend=False,
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    return fig

def blank_fig(msg="Tidak ada data"):
    fig = go.Figure()
    fig.add_annotation(text=msg, xref="paper", yref="paper",
                       x=0.5, y=0.5, showarrow=False, font_size=14, font_color=P["slate"])
    fig.update_layout(height=300, plot_bgcolor="rgba(0,0,0,0)",
                      paper_bgcolor="rgba(0,0,0,0)", margin=dict(l=10,r=10,t=10,b=10))
    return fig

def topbar(n_nodes, n_edges, n_anom):
    w = (f'<span class="chip warn">⚠ {n_anom} anomali</span>' if n_anom
         else '<span class="chip">✓ tidak ada anomali</span>')
    st.markdown(f"""<div class="topbar">
    <div class="tb-brand"><img src="{LOGO_URI}"/>SANTIKA
    <span class="tb-tag">Audit Tri-Silo Kebencanaan</span></div>
    <div class="tb-live"><span class="dot"></span>AUDIT AKTIF</div>
    <div class="tb-right">
      <span class="chip">BNPB · DIBI · BMKG</span>
      <span class="chip">{n_nodes} node · {n_edges} edge</span>
      {w}
    </div></div>""", unsafe_allow_html=True)

# ── Load data — cache DATAFRAMES terpisah (bukan dataclass!) ─────────────────
@st.cache_data(show_spinner="Memuat data tiga silo…")
def load():
    return u.load_data("BMKG.csv","DIBI.xlsx","DATA_BNPB.csv")

bmkg_df, dibi_df, bnpb_df = load()

N_PROV_BMKG = bmkg_df["provinsi"].nunique()
DIBI_YR = (int(dibi_df["tahun"].min()), int(dibi_df["tahun"].max()))
ALL_PROV  = sorted(bnpb_df.drop_duplicates("bencana_id")["provinsi_bnpb"].unique())
ALL_HAZ   = sorted(bnpb_df.drop_duplicates("bencana_id")["jenis_hazard"].unique())
ALL_YEARS = sorted(bnpb_df.drop_duplicates("bencana_id")["tahun_kejadian"].unique())

# ── Sidebar — hanya filter ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        f"""<div style="display:flex;align-items:center;gap:9px;margin-bottom:3px;">
        <img src="{LOGO_URI}" style="width:30px;height:30px;border-radius:8px;
          box-shadow:0 3px 10px rgba(32,96,208,.28);object-fit:contain;"/>
        <div style="font-weight:800;font-size:1.15rem;color:{P['navy']};">SANTIKA</div>
        </div>
        <div style="font-size:.71rem;color:{P['slate']};margin-bottom:14px;">
        Audit Nasional Data Kebencanaan</div>""",
        unsafe_allow_html=True,
    )

    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown(f"<div style='font-size:.72rem;font-weight:700;color:{P['navy']};letter-spacing:.03em;margin-bottom:6px;'>🔍 FILTER DATA</div>", unsafe_allow_html=True)

    sel_prov = st.multiselect("Provinsi", ALL_PROV, default=ALL_PROV,
                               help="Filter insiden berdasarkan provinsi BNPB")
    sel_haz  = st.multiselect("Jenis Hazard", ALL_HAZ, default=ALL_HAZ,
                               format_func=lambda h: f"{u.HAZARD_ICON.get(h,'')} {u.HAZARD_LABEL.get(h,h)}")
    sel_year = st.multiselect("Tahun", [int(y) for y in ALL_YEARS],
                               default=[int(y) for y in ALL_YEARS])

    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown(f"<div style='font-size:.72rem;font-weight:700;color:{P['navy']};letter-spacing:.03em;margin-bottom:6px;'>⚙️ RULE ENGINE</div>", unsafe_allow_html=True)
    rain_thr  = st.slider("Ambang CH (mm/bln)", 100.0, 800.0, 300.0, 10.0)
    dibi_pct  = st.slider("Persentil DIBI", 0.05, 0.50, 0.25, 0.05)
    w1        = st.slider("Bobot Sync Rate (w₁)", 0.1, 0.9, 0.5, 0.05)
    w2        = round(1.0 - w1, 2)

    st.markdown("<hr/>", unsafe_allow_html=True)
    st.markdown(
        f"""<div style="font-size:.71rem;color:{P['slate']};line-height:1.6;">
        <b>Cakupan data</b><br/>
        BMKG · {N_PROV_BMKG} provinsi · 2015–2024<br/>
        DIBI · nasional · {DIBI_YR[0]}–{DIBI_YR[1]}<br/>
        BNPB · {len(ALL_PROV)} provinsi · {ALL_YEARS[0]}–{ALL_YEARS[-1]}
        </div>""",
        unsafe_allow_html=True,
    )

# ── Compute audit (dengan filter) ────────────────────────────────────────────
# Apply province/hazard/year filter ke bnpb_df sebelum audit
bnpb_filtered = bnpb_df[
    bnpb_df["provinsi_bnpb"].isin(sel_prov) &
    bnpb_df["jenis_hazard"].isin(sel_haz) &
    bnpb_df["tahun_kejadian"].isin(sel_year)
]
events = u.run_audit(bnpb_filtered, dibi_df, rain_thr, dibi_pct)
ri_df  = u.reliability_index(events, w1, w2)
ovr    = u.overall_ri(events, w1, w2)
n_tot  = len(events)
n_sync = int((events["audit_flag"]==u.FLAG_SINKRON).sum())
n_na   = int((events["audit_flag"]==u.FLAG_NA).sum())
n_anom = int((events["audit_flag"]==u.FLAG_ANOMALI).sum())
fc = events["audit_flag"].value_counts().reindex([u.FLAG_SINKRON,u.FLAG_NA,u.FLAG_ANOMALI],fill_value=0)
G = u.build_network(events)

topbar(G.number_of_nodes(), G.number_of_edges(), n_anom)

# ── NAVIGASI UTAMA — TABS HORIZONTAL ─────────────────────────────────────────
tab1,tab2,tab3,tab4,tab5,tab6 = st.tabs([
    "🟣 Contradiction Pulse",
    "🧩 Audit Findings",
    "🕸️ Audit Network",
    "📈 Tren DIBI",
    "🔐 Provenance",
    "📘 Metodologi",
])

# ════════════════════════════════════════════════════════════════════════════
# TAB 1: CONTRADICTION PULSE
# ════════════════════════════════════════════════════════════════════════════
with tab1:
    st.markdown(f"""<div class="hero">
    <div class="eye">National Contradiction Pulse · {n_tot} insiden teraudit</div>
    <h1>SANTIKA</h1>
    <p>Lapisan audit lintas tiga silo data kebencanaan — BMKG, DIBI, dan BNPB —
    untuk mendeteksi kontradiksi pelaporan dan menghasilkan rekomendasi kebijakan
    berbasis evidensi. Dataset demonstrasi: {n_tot} insiden unik BNPB.</p>
    <div class="pulses">
      <div class="pulse"><span class="pdot" style="background:{P['cyan']};"></span>
        <span class="pname">BMKG · CRI</span>
        <div class="pstat">{N_PROV_BMKG} provinsi · 2015–2024</div></div>
      <div class="pulse"><span class="pdot" style="background:{P['cyan']};"></span>
        <span class="pname">DIBI · DIS</span>
        <div class="pstat">Nasional · {DIBI_YR[0]}–{DIBI_YR[1]}</div></div>
      <div class="pulse"><span class="pdot" style="background:{rc(ovr)};"></span>
        <span class="pname">BNPB · TSS</span>
        <div class="pstat">{n_tot} insiden · RI = {ovr:.3f}</div></div>
    </div></div>""", unsafe_allow_html=True)

    caveat(f"Dataset demonstrasi: {n_tot} insiden unik (724 = proyeksi skala nasional). "
           "Semua angka dihitung dari data asli.")

    c1,c2,c3,c4 = st.columns(4)
    with c1: kpi("Insiden Teraudit", n_tot, "setelah filter saat ini", P["signal"])
    with c2: kpi("Reliability Index", f"{ovr:.3f}", f"RI(w₁={w1}, w₂={w2})", rc(ovr))
    with c3: kpi("Anomali Terdeteksi", n_anom, "memenuhi kondisi rule engine", P["red"])
    with c4: kpi("Data Tidak Tersedia", n_na, "tidak ada rekam DIBI tahunan", P["amber"])

    st.write("")
    left, right = st.columns([1.4,1])

    with left:
        sec("TREN", f"Reliability Index per Tahun (w₁={w1}, w₂={w2})")
        if len(ri_df):
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=ri_df["tahun"], y=ri_df["RI"],
                marker_color=[rc(v) for v in ri_df["RI"]],
                text=[f"{v:.3f}" for v in ri_df["RI"]], textposition="outside",
                customdata=ri_df["n"],
                hovertemplate="Tahun %{x}<br>RI = %{y:.3f}<br>n = %{customdata}<extra></extra>",
            ))
            fig.add_hline(y=ovr, line_dash="dot", line_color=P["slate"],
                          annotation_text=f"rata-rata {ovr:.3f}", annotation_font_size=11)
            fig.update_layout(height=295, margin=dict(l=10,r=10,t=18,b=10),
                yaxis=dict(range=[0,1.18],title=None,gridcolor="#E2EDF8"),
                xaxis=dict(title=None,type="category"),
                plot_bgcolor="rgba(0,0,0,0)",paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
            st.caption(f"RI = {w1}×Sync Rate + {w2}×Consistency Rate — geser w₁ di sidebar.")
        else:
            st.plotly_chart(blank_fig("Pilih filter agar ada data"), use_container_width=True)

    with right:
        sec("KOMPOSISI", "Status Audit Insiden")
        fig2 = px.pie(
            names=[u.FLAG_LABEL[f] for f in fc.index], values=fc.values,
            color=[u.FLAG_LABEL[f] for f in fc.index],
            color_discrete_map={u.FLAG_LABEL[k]:v for k,v in u.FLAG_COLOR.items()},
            hole=0.60,
        )
        fig2.update_traces(textinfo="value", textfont_size=13)
        fig2.update_layout(height=295, margin=dict(l=10,r=10,t=18,b=10),
            legend=dict(orientation="h",yanchor="bottom",y=-0.22,font_size=11),
            paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig2, use_container_width=True)

    st.write("")
    sec("TIGA SILO", "Sinyal per Sumber Data")
    s1,s2,s3 = st.columns(3)
    with s1:
        st.markdown('<div class="card"><h4>🌧️ BMKG — Klimatologi</h4>'
                    '<div class="micro">Curah hujan rata-rata nasional per tahun</div></div>',
                    unsafe_allow_html=True)
        nrt = u.bmkg_trend(bmkg_df)
        st.plotly_chart(spark(nrt,"tahun","rerata",P["cyan"]),
                        use_container_width=True, config={"displayModeBar":False})
    with s2:
        st.markdown('<div class="card"><h4>📊 DIBI — Statistik Nasional</h4>'
                    '<div class="micro">Tren kejadian banjir tahunan nasional</div></div>',
                    unsafe_allow_html=True)
        banjir = dibi_df[["tahun","Banjir"]].dropna()
        st.plotly_chart(spark(banjir,"tahun","Banjir",P["signal"]),
                        use_container_width=True, config={"displayModeBar":False})
    with s3:
        st.markdown('<div class="card"><h4>📝 BNPB — Narasi Lapangan</h4>'
                    '<div class="micro">Distribusi status audit insiden</div></div>',
                    unsafe_allow_html=True)
        fig3 = px.bar(x=[u.FLAG_LABEL[f] for f in fc.index], y=fc.values,
                      color=[u.FLAG_LABEL[f] for f in fc.index],
                      color_discrete_map={u.FLAG_LABEL[k]:v for k,v in u.FLAG_COLOR.items()})
        fig3.update_layout(height=90, margin=dict(l=0,r=0,t=2,b=0), showlegend=False,
                           xaxis_visible=False, yaxis_visible=False,
                           plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar":False})

# ════════════════════════════════════════════════════════════════════════════
# TAB 2: AUDIT FINDINGS
# ════════════════════════════════════════════════════════════════════════════
with tab2:
    sec("RULE ENGINE", "Audit Dua-Aturan Transparan")
    with st.expander("📖 Penjelasan logika & justifikasi ambang"):
        st.markdown(f"""
**Aturan 1 — Under-reporting hidrometeorologi (Banjir/Longsor):**
- Curah hujan puncak BMKG > **{rain_thr:.0f} mm/bulan** *(≈ hujan lebat persisten; BMKG: ≥150mm/hari = lebat-sangat lebat)*
- Text Severity Score BNPB ≤ 2 *(narasi tidak mencerminkan keparahan tinggi)*
- Nilai DIBI tahunan ≤ persentil ke-**{int(dibi_pct*100)}** historis hazard tersebut *(75% tahun lain mencatat lebih tinggi)*

**Aturan 2 — Silent karhutla:** CH < 50mm (kondisi kering) DAN TSS = 0 (nol narasi lapangan).

**Mengapa BNPB dan DIBI bisa berbeda?**
BNPB menghitung per laporan masuk (lebih banyak), DIBI per kejadian terverifikasi dengan
syarat dampak minimum (lebih sedikit). Gap bukan berarti salah satu bohong — ini perbedaan
definisi institusional yang sebelumnya tidak pernah dideteksi secara otomatis.
        """)

    c1,c2,c3 = st.columns(3)
    with c1: kpi("Sinkron", n_sync, "konsisten antarinstansi", P["green"])
    with c2: kpi("Data Tidak Tersedia", n_na, "tidak ada rekam DIBI tahunan", P["amber"])
    with c3: kpi("Anomali", n_anom, "memenuhi kondisi trigger", P["red"])

    st.write("")
    g1,g2 = st.columns([1.25,1])

    with g1:
        sec("SCATTER", "Curah Hujan Puncak vs Nilai DIBI Tahunan")
        plot_df = events.dropna(subset=["dibi_nilai_tahun","ch_puncak"]).copy()
        if len(plot_df):
            # Add jitter to expose overlapping points
            import numpy as np
            rng = np.random.default_rng(42)
            plot_df = plot_df.copy()
            plot_df["ch_jitter"] = plot_df["ch_puncak"] + rng.normal(0, 8, len(plot_df))
            plot_df["Status"] = plot_df["audit_flag"].map(u.FLAG_LABEL)
            plot_df["Hazard"] = plot_df["jenis_hazard"].map(u.HAZARD_LABEL)
            fig = px.scatter(plot_df, x="ch_jitter", y="dibi_nilai_tahun",
                             color="Status", symbol="Hazard", log_y=True, opacity=0.8,
                             color_discrete_map={u.FLAG_LABEL[k]:v for k,v in u.FLAG_COLOR.items()},
                             hover_data={"kabupaten_kota":True,"tahun_kejadian":True,
                                         "ch_puncak":True,"ch_jitter":False})
            fig.add_vline(x=rain_thr, line_dash="dash", line_color=P["red"],
                          annotation_text=f"ambang {rain_thr:.0f}mm", annotation_font_size=10)
            fig.update_layout(height=360, margin=dict(l=10,r=10,t=18,b=10),
                xaxis_title="Curah hujan puncak BMKG (mm/bulan, +jitter kecil)",
                yaxis_title="Nilai DIBI tahunan (skala log)",
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                legend=dict(font_size=10))
            st.plotly_chart(fig, use_container_width=True)
            st.caption("Jitter kecil (+±8mm) ditambahkan pada sumbu-X agar titik yang bertumpuk terlihat jelas. "
                       "Kuadran kanan-bawah = curah hujan tinggi + DIBI rendah = kandidat under-reporting.")
        else:
            st.plotly_chart(blank_fig("Tidak ada data dengan nilai DIBI tersedia pada filter ini"),
                            use_container_width=True)

    with g2:
        sec("PETA", "Lokasi Insiden dengan Status Audit")
        geo = events[~events["kabupaten_kota"].str.contains("NASIONAL", na=False)].copy()
        geo["Status"] = geo["audit_flag"].map(u.FLAG_LABEL)
        if len(geo):
            fm = px.scatter_mapbox(geo, lat="latitude", lon="longitude", color="Status",
                                   color_discrete_map={u.FLAG_LABEL[k]:v for k,v in u.FLAG_COLOR.items()},
                                   hover_name="kabupaten_kota", size_max=18,
                                   hover_data={"jenis_hazard":True,"tahun_kejadian":True,
                                               "audit_flag":True,"latitude":False,"longitude":False},
                                   zoom=3.8, height=360)
            fm.update_layout(mapbox_style="open-street-map",
                             margin=dict(l=0,r=0,t=0,b=0),
                             legend=dict(font_size=10,orientation="h",yanchor="bottom",y=-0.18))
            st.plotly_chart(fm, use_container_width=True)
        else:
            st.info("Semua insiden pada filter ini berskala nasional — tidak ada koordinat presisi.")
        n_nat = len(events)-len(geo)
        if n_nat: st.caption(f"ℹ️ {n_nat} insiden nasional tidak ditampilkan di peta.")

    st.write("")
    sec("TABEL AUDIT", "Seluruh Insiden Teraudit")
    tbl = events[["jenis_hazard","tahun_kejadian","provinsi_bnpb","kabupaten_kota",
                  "text_severity_score","ch_puncak","dibi_nilai_tahun","ambang_dibi","audit_flag"]].copy()
    tbl["jenis_hazard"] = tbl["jenis_hazard"].map(lambda h: f"{u.HAZARD_ICON.get(h,'')} {u.HAZARD_LABEL.get(h,h)}")
    tbl["audit_flag"]   = tbl["audit_flag"].map(u.FLAG_LABEL)
    tbl = tbl.rename(columns={
        "jenis_hazard":"Hazard","tahun_kejadian":"Tahun","provinsi_bnpb":"Provinsi",
        "kabupaten_kota":"Kab/Kota","text_severity_score":"TSS",
        "ch_puncak":"CH Puncak (mm)","dibi_nilai_tahun":"Nilai DIBI",
        "ambang_dibi":f"Ambang p{int(dibi_pct*100)}","audit_flag":"Status"
    }).sort_values("Status", ascending=False)
    st.dataframe(tbl, use_container_width=True, hide_index=True)

    anomalies = events[events["audit_flag"]==u.FLAG_ANOMALI]
    if len(anomalies):
        st.write("")
        sec("KONTRADIKSI", "Detail Insiden yang Memicu Aturan")
        for _, row in anomalies.iterrows():
            gap = (row["ch_puncak"] - rain_thr) if pd.notna(row["ch_puncak"]) else 0
            st.markdown(
                f"""<div class="card" style="border-left:4px solid {P['red']};margin-bottom:8px;">
                <b>{u.HAZARD_ICON.get(row['jenis_hazard'],'')}
                {u.HAZARD_LABEL.get(row['jenis_hazard'],row['jenis_hazard'])}
                · {row['kabupaten_kota']} · {int(row['tahun_kejadian'])}</b><br/>
                <span style="font-size:.78rem;color:{P['slate']};">
                CH puncak <b>{row['ch_puncak']:.0f}mm</b> (ambang {rain_thr:.0f}mm, selisih +{gap:.0f}mm)
                — nilai DIBI tahunan <b>{row['dibi_nilai_tahun']:.0f}</b>
                (ambang persentil-{int(dibi_pct*100)} = {row['ambang_dibi']:.0f}).
                TSS = {int(row['text_severity_score'])} (rendah).
                Pola: tekanan iklim tinggi + pencatatan nasional rendah + narasi lemah
                → indikasi under-reporting.</span></div>""",
                unsafe_allow_html=True)
    else:
        st.success("Tidak ada anomali pada parameter saat ini — coba turunkan ambang di sidebar.")

# ════════════════════════════════════════════════════════════════════════════
# TAB 3: STATISTICAL AUDIT NETWORK
# ════════════════════════════════════════════════════════════════════════════
with tab3:
    sec("JARINGAN RELASI", "Statistical Audit Network")
    st.caption("Jaringan relasi audit antarentitas (insiden, provinsi, hazard, tahun). "
               "BUKAN knowledge graph semantik formal (tidak ada RDF/SPARQL). "
               "Posisi node ditentukan oleh simulasi fisika (spring layout), bukan makna.")

    col_mode, col_info = st.columns([2,1])
    with col_mode:
        mode = st.radio("Tampilan", ["Semua node","Hanya anomali","Jalur anomali + atribut"],
                        horizontal=True)
    with col_info:
        st.markdown(f"""<div class="card" style="padding:9px 12px;">
        <div style="font-size:.78rem;color:{P['slate']};">
        Dataset ini: <b>{G.number_of_nodes()} node</b> · <b>{G.number_of_edges()} edge</b><br/>
        Proyeksi nasional (rasio 12:1): ≈724 node · ≈2.172 edge
        </div></div>""", unsafe_allow_html=True)

    g_ev = events.copy()
    if "anomali" in mode.lower():
        g_ev = g_ev[g_ev["audit_flag"]==u.FLAG_ANOMALI]
    G2 = u.build_network(g_ev)
    pos = u.network_layout(G2)

    if G2.number_of_nodes()==0:
        st.warning("Tidak ada node — coba ubah mode atau filter.")
    else:
        ex,ey = [],[]
        for a,b in G2.edges():
            x0,y0=pos[a]; x1,y1=pos[b]
            ex+=[x0,x1,None]; ey+=[y0,y1,None]
        traces = [go.Scatter(x=ex,y=ey,mode="lines",
                             line=dict(width=1,color="rgba(74,94,130,0.28)"),
                             hoverinfo="none")]
        for kind, label in u.NODE_KIND_LABEL.items():
            nodes_k = [n for n,d in G2.nodes(data=True) if d["kind"]==kind]
            if not nodes_k: continue
            traces.append(go.Scatter(
                x=[pos[n][0] for n in nodes_k], y=[pos[n][1] for n in nodes_k],
                mode="markers+text" if kind not in ("event_normal","event_anomali") else "markers",
                text=[G2.nodes[n]["label"] for n in nodes_k],
                textposition="top center", textfont_size=9,
                marker=dict(size=u.NODE_SIZES[kind], color=u.NODE_COLORS[kind],
                            line=dict(width=1.2,color="white")),
                hovertext=[f"{G2.nodes[n]['label']} ({kind})" for n in nodes_k],
                hoverinfo="text", name=label,
            ))
        fig = go.Figure(data=traces)
        fig.update_layout(height=500, margin=dict(l=10,r=10,t=10,b=10),
                          xaxis=dict(visible=False), yaxis=dict(visible=False),
                          plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                          legend=dict(orientation="h",yanchor="bottom",y=-0.1,font_size=11))
        st.plotly_chart(fig, use_container_width=True)

    with st.expander("📖 Apa yang sebenarnya digambarkan? Definisi node dan edge."):
        st.markdown(f"""
- **1 node EVENT** = 1 `bencana_id` unik BNPB (bukan 1 baris tabel)
- **8.688 baris** = 21 insiden × ~414 kombinasi bulan-provinsi BMKG (join klimatologi)
- **Edge** = relasi audit: `terjadi_di`, `bertipe`, `pada_tahun`
- **Graf ini sekarang**: **{G.number_of_nodes()} node**, **{G.number_of_edges()} edge**
- **Proyeksi nasional** (dengan arsip BNPB penuh, rasio 12:1): ≈724 node, ≈2.172 edge
        """)

# ════════════════════════════════════════════════════════════════════════════
# TAB 4: TREN DIBI
# ════════════════════════════════════════════════════════════════════════════
with tab4:
    sec("Z-SCORE DIBI", "Deteksi Outlier Statistik per Kategori Hazard")
    caveat("Outlier Z-score adalah anomali DALAM satu seri DIBI — berbeda dari kontradiksi lintas sumber di tab Audit Findings.")

    zscores = u.dibi_zscore(dibi_df)
    hz_opts = list(zscores.keys())
    default_idx = hz_opts.index("Kebakaran hutan dan lahan") if "Kebakaran hutan dan lahan" in hz_opts else 0
    hz_sel = st.selectbox("Kategori hazard", hz_opts, index=default_idx)
    s = zscores[hz_sel]
    n_out = int(s["outlier"].sum())
    z_max = s.loc[s["z"].abs().idxmax()]

    c1,c2,c3 = st.columns(3)
    with c1: kpi("Rata-rata Historis", f"{s['mu'].iloc[0]:.0f}", f"kejadian/tahun", P["signal"])
    with c2: kpi("Tahun Outlier |Z|>2", n_out, "menyimpang > 2 σ", P["red"] if n_out else P["green"])
    with c3: kpi("Z-score Tertinggi", f"{z_max['z']:.2f}", f"tahun {int(z_max['tahun'])}", P["violet"])

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=s["tahun"], y=s["nilai"],
        marker_color=[P["red"] if o else P["signal"] for o in s["outlier"]],
        text=[f"Z={z:.1f}" if o else "" for z,o in zip(s["z"],s["outlier"])],
        textposition="outside",
        customdata=s["z"],
        hovertemplate="Tahun %{x}<br>Nilai %{y:.0f}<br>Z=%{customdata:.2f}<extra></extra>",
    ))
    fig.add_hline(y=s["mu"].iloc[0], line_dash="dot", line_color=P["slate"],
                  annotation_text=f"rata-rata {s['mu'].iloc[0]:.0f}", annotation_font_size=11)
    fig.update_layout(height=340, margin=dict(l=10,r=10,t=18,b=10),
                      xaxis=dict(title=None,type="category"),
                      yaxis=dict(title="Jumlah kejadian",gridcolor="#E2EDF8"),
                      plot_bgcolor="rgba(0,0,0,0)",paper_bgcolor="rgba(0,0,0,0)",showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Merah = |Z| > 2 (outlier statistik). Interpretasi: anomali DIBI internal, "
               "perlu audit lanjutan untuk membedakan dari kondisi riil vs perbedaan metodologi.")

    if n_out:
        st.write("")
        sec("INTERPRETASI", "Tahun Menyimpang")
        for _, row in s[s["outlier"]].iterrows():
            arah = "lonjakan" if row["z"]>0 else "penurunan tajam"
            st.markdown(f"""<div class="card" style="border-left:4px solid {P['red']};margin-bottom:8px;">
            <b>{hz_sel} · {int(row['tahun'])}</b> — Z = {row['z']:.2f}<br/>
            <span style="font-size:.78rem;color:{P['slate']};">{row['nilai']:.0f} kejadian
            ({arah} dari rata-rata historis {row['mu']:.0f}). Audit lanjutan diperlukan.</span></div>""",
            unsafe_allow_html=True)

    st.write("")
    sec("BMKG", "Curah Hujan Rata-rata Nasional 2015–2024")
    nrt = u.bmkg_trend(bmkg_df)
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=nrt["tahun"], y=nrt["rerata"], mode="lines+markers",
                              line_color=P["cyan"], marker_color=P["signal"],
                              hovertemplate="Tahun %{x}<br>CH = %{y:.1f} mm<extra></extra>"))
    fig2.update_layout(height=230, margin=dict(l=10,r=10,t=18,b=10),
                       xaxis=dict(title=None,type="category"),
                       yaxis=dict(title="CH rata-rata nasional (mm/bln)",gridcolor="#E2EDF8"),
                       plot_bgcolor="rgba(0,0,0,0)",paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig2, use_container_width=True)

# ════════════════════════════════════════════════════════════════════════════
# TAB 5: PROVENANCE CONSOLE
# ════════════════════════════════════════════════════════════════════════════
with tab5:
    sec("INTEGRITAS DATA", "Provenance Console — SHA-256 Audit Trail")
    st.caption("Setiap insiden di-hash secara deterministik. Satu nilai berubah → hash berubah total. "
               "Fondasi teknis verifikasi lintas instansi (Perpres SDI No. 39/2019).")

    h0 = u.hash_dataset(events)
    st.markdown(f'<div class="hashbox">SHA-256 snapshot saat ini:<br/>{h0}</div>',
                unsafe_allow_html=True)
    st.write("")

    st.markdown("**Simulasi manipulasi data (tamper detection):**")
    cc1,cc2,cc3 = st.columns(3)
    with cc1:
        idx = st.selectbox("Pilih insiden", events.index,
                           format_func=lambda i: f"{events.loc[i,'jenis_hazard']} · {events.loc[i,'kabupaten_kota']} · {int(events.loc[i,'tahun_kejadian'])}")
    with cc2:
        col_sel = st.selectbox("Pilih kolom",
                               ["text_severity_score","ch_puncak","dibi_nilai_tahun"])
    with cc3:
        cur_val = events.loc[idx, col_sel]
        new_val = st.number_input("Nilai baru", value=float(cur_val)+1.0)

    if st.button("🚨 Jalankan Simulasi Tamper"):
        h_before, h_after, changed = u.tamper_sim(events, idx, col_sel, new_val)
        st.markdown(f'<div class="hashbox">Hash SEBELUM:<br/>{h_before}</div>',
                    unsafe_allow_html=True)
        st.markdown(f'<div class="hashbox" style="background:{P["red"]};color:#fff;">Hash SESUDAH:<br/>{h_after}</div>',
                    unsafe_allow_html=True)
        if changed:
            st.error("❌ INTEGRITAS TERGANGGU — perubahan satu nilai terdeteksi instan.")
        else:
            st.success("✅ Hash identik.")

    st.write("")
    st.markdown(f"""<div class="card"><h4>Implikasi untuk Satu Data Indonesia</h4>
    <div class="micro">Jika BMKG, BNPB, dan BPS/DIBI menerapkan provenance hash SHA-256
    pada setiap entri, ketiga instansi dapat saling memverifikasi keidentikan data tanpa
    membuka basis data penuh masing-masing. Ini implementasi teknis prinsip akuntabilitas
    SDI yang selama ini hanya ada pada level regulasi.</div></div>""",
    unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════
# TAB 6: METODOLOGI & SENSITIVITAS
# ════════════════════════════════════════════════════════════════════════════
with tab6:
    sec("TRANSPARANSI", "Metodologi, Justifikasi, dan Analisis Sensitivitas")
    mt1,mt2,mt3,mt4 = st.tabs(["Formula RI","Sensitivitas Bobot","Batasan Data","Glosarium"])

    with mt1:
        st.markdown(f"""
### Reliability Index (RI)

$$RI = w_1 \\times \\text{{Sync Rate}} + w_2 \\times \\text{{Consistency Rate}}$$

**Sync Rate** = proporsi insiden yang memiliki rekam DIBI tahunan (dimensi cakupan).

**Consistency Rate** = proporsi insiden yang tidak memicu rule engine (dimensi kualitas).

**Justifikasi bobot {w1}/{w2} saat ini:**
Bobot 0,5/0,5 adalah *baseline assumption* yang dipilih karena tidak ada dasar empiris
untuk memprioritaskan satu dimensi atas yang lain tanpa studi validasi independen.
Lihat tab *Sensitivitas Bobot* untuk uji robustness terhadap variasi bobot.
        """)
        st.dataframe(ri_df.rename(columns={"tahun":"Tahun","n":"n Insiden",
            "sync_rate":"Sync Rate","consistency_rate":"Consistency Rate","RI":"RI"}),
                     use_container_width=True, hide_index=True)

    with mt2:
        st.markdown("### Analisis Sensitivitas — Apakah Urutan RI Berubah jika Bobot Diubah?")
        sens = u.sensitivity_analysis(events)
        fig_s = px.line(sens, x="Tahun", y="RI", color="Skenario", markers=True,
                        color_discrete_sequence=[P["amber"],P["signal"],P["violet"]])
        fig_s.update_layout(height=300, margin=dict(l=10,r=10,t=18,b=10),
                            xaxis=dict(type="category"),
                            yaxis=dict(range=[0,1.1],gridcolor="#E2EDF8"),
                            plot_bgcolor="rgba(0,0,0,0)",paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_s, use_container_width=True)
        st.caption("Jika tiga garis mengikuti pola yang sama (urutan tahun stabil), "
                   "formula RI robust terhadap variasi bobot.")
        st.dataframe(sens.pivot(index="Tahun",columns="Skenario",values="RI").reset_index(),
                     use_container_width=True, hide_index=True)

    with mt3:
        st.markdown("""
### Batasan Cakupan yang Wajib Dipahami

| Aspek | Kenyataan | Implikasi |
|---|---|---|
| Insiden BNPB | **21 insiden unik** | 724 = proyeksi nasional (rasio 12:1) |
| DIBI | **Level nasional saja** | Tidak bisa perbandingan per provinsi secara literal |
| 8.688 baris | 21 insiden × ±414 baris klimatologi | Baris = unit fitur, bukan unit insiden |
| Data citra | **Tidak tersedia nasional** | TSS narasi dipakai sebagai proksi (r=0,85) |
| Rule engine | **2 aturan aktif** | Hazard geologis (gempa) belum dicakup |
| BNPB vs DIBI | Definisi kejadian berbeda | Gap ≠ salah satu berbohong |
        """)
        caveat("Angka 724 node / 2.172 edge di paper merujuk proyeksi skala nasional, "
               "bukan angka aktual dari dataset demonstrasi ini.")

    with mt4:
        glossary = [
            ["CRI","Climate Risk Index","Indeks risiko iklim silo BMKG"],
            ["DIS","Disaster Intensity Score","Skor intensitas statistik DIBI"],
            ["TSS","Text Severity Score","Skor keparahan narasi BNPB (0–5)"],
            ["RI","Reliability Index",f"RI = w₁×Sync + w₂×Consistency (saat ini {w1}/{w2})"],
            ["Sync Rate","Tingkat Sinkronisasi","Proporsi insiden berrekam DIBI"],
            ["Consistency Rate","Tingkat Konsistensi","Proporsi insiden tidak anomali"],
            ["Rule Engine","Mesin Aturan Deterministik","if-then transparan, bukan ML"],
            ["Statistical Audit Network","Jaringan Relasi Audit","Graf relasi untuk audit silang — BUKAN KG semantik formal"],
            ["Provenance Hash","Jejak Integritas SHA-256","Deteksi manipulasi data instan"],
            ["Outlier DIBI","Anomali Statistik Satu Sumber","Z > 2 dalam seri DIBI — beda dari kontradiksi lintas sumber"],
        ]
        st.dataframe(pd.DataFrame(glossary, columns=["Istilah","Kepanjangan","Definisi"]),
                     use_container_width=True, hide_index=True)

st.markdown(
    f"<div style='text-align:center;color:{P['slate']};font-size:.72rem;margin-top:26px;'>"
    "SANTIKA Prototipe · Data riil BMKG, DIBI, BNPB · Semua metrik dihitung saat runtime</div>",
    unsafe_allow_html=True,
)
