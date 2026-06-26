"""
utils.py — SANTIKA Statistical Audit Engine
Semua logika komputasi terpisah dari Streamlit.
BUG FIX: DIBI.xlsx menyimpan nama kolom dengan kutip literal ('Banjir')
         yang menyebabkan kegagalan perbandingan setelah pickle Streamlit cache.
         Solusi: strip kutip di load_raw + terima DataFrame terpisah di run_audit.
"""
from __future__ import annotations
import hashlib, json
from dataclasses import dataclass, field
import networkx as nx
import numpy as np
import pandas as pd

# ── Konstanta ─────────────────────────────────────────────────────────────────
HAZARD_DIBI_COL = {
    "BANJIR": "Banjir", "GEMPA": "Gempabumi", "TSUNAMI": "Tsunami",
    "LONGSOR": "Longsor", "GUNUNG_API": "Erupsi gunung api",
    "KEKERINGAN": "Kekeringan", "KEBAKARAN_HUTAN": "Kebakaran hutan dan lahan",
}
HAZARD_LABEL = {
    "BANJIR":"Banjir","GEMPA":"Gempa Bumi","TSUNAMI":"Tsunami",
    "LONGSOR":"Longsor","GUNUNG_API":"Gunung Api",
    "KEKERINGAN":"Kekeringan","KEBAKARAN_HUTAN":"Kebakaran Hutan",
}
HAZARD_ICON = {
    "BANJIR":"🌊","GEMPA":"🌐","TSUNAMI":"🌀","LONGSOR":"⛰️",
    "GUNUNG_API":"🌋","KEKERINGAN":"☀️","KEBAKARAN_HUTAN":"🔥",
}
HYDRO_HAZARDS = {"BANJIR","LONGSOR"}
FLAG_SINKRON="SINKRON"; FLAG_NA="DATA_TIDAK_TERSEDIA"; FLAG_ANOMALI="ANOMALI"
FLAG_LABEL={FLAG_SINKRON:"Sinkron",FLAG_NA:"Data Tidak Tersedia",FLAG_ANOMALI:"Anomali"}
FLAG_COLOR={FLAG_SINKRON:"#0A9A60",FLAG_NA:"#D08000",FLAG_ANOMALI:"#D93050"}

# ── Load data (terima path string, kembalikan tiga DataFrame terpisah) ─────────
def load_data(bmkg_path: str, dibi_path: str, bnpb_path: str):
    """
    Kembalikan tuple (bmkg, dibi, bnpb) sebagai tiga DataFrame terpisah.
    TIDAK menggunakan dataclass agar Streamlit cache tidak merusak referensi
    melalui pickle serialization.
    DIBI fix: strip kutip literal dari nama kolom ('Banjir' → Banjir).
    """
    bmkg = pd.read_csv(bmkg_path)
    bmkg.columns = [c.strip().lstrip("\ufeff") for c in bmkg.columns]

    dibi = pd.read_excel(dibi_path)
    dibi = dibi.loc[:, ~dibi.columns.str.startswith("Unnamed")]
    # CRITICAL: DIBI.xlsx has quoted column names ('Banjir') not (Banjir)
    # After Streamlit cache pickle roundtrip this causes silent comparison failure
    dibi.columns = [str(c).strip().strip("'").strip('"') for c in dibi.columns]

    bnpb = pd.read_csv(bnpb_path)
    bnpb.columns = [c.strip().lstrip("\ufeff") for c in bnpb.columns]
    return bmkg, dibi, bnpb

# ── Audit engine — menerima DataFrame terpisah ────────────────────────────────
def run_audit(bnpb: pd.DataFrame, dibi: pd.DataFrame,
              rain_thr: float = 300.0, dibi_pct: float = 0.25) -> pd.DataFrame:
    """
    Rule engine dua aturan.
    Menerima DataFrame terpisah (bukan dataclass) untuk menghindari
    bug pickle cache Streamlit.
    """
    ev = bnpb.drop_duplicates("bencana_id").reset_index(drop=True).copy()

    # Curah hujan puncak per insiden
    ev["ch_puncak"] = ev["bencana_id"].map(
        bnpb.groupby("bencana_id")["curah_hujan_mm"].max()
    )

    # Nilai DIBI aktual per (tahun, hazard) insiden
    hz2col = HAZARD_DIBI_COL
    q25 = {hz: float(dibi[col].dropna().quantile(dibi_pct))
           for hz, col in hz2col.items() if col in dibi.columns}
    ev["ambang_dibi"] = ev["jenis_hazard"].map(q25)

    vals = {}
    for _, row in ev.iterrows():
        col = hz2col.get(row["jenis_hazard"])
        yr_row = dibi[dibi["tahun"] == row["tahun_kejadian"]]
        if col and len(yr_row) > 0 and col in yr_row.columns:
            v = yr_row[col].values[0]
            vals[row["bencana_id"]] = float(v) if pd.notna(v) else np.nan
        else:
            vals[row["bencana_id"]] = np.nan
    ev["dibi_nilai_tahun"] = ev["bencana_id"].map(pd.Series(vals))

    def _flag(row):
        ch  = row.get("ch_puncak", np.nan)
        tss = row.get("text_severity_score", 3)
        dv  = row["dibi_nilai_tahun"]
        amb = row["ambang_dibi"]
        # Rule 2: silent karhutla
        if row["jenis_hazard"] == "KEBAKARAN_HUTAN":
            if pd.notna(ch) and ch < 50 and tss == 0:
                return FLAG_ANOMALI
        if pd.isna(dv):
            return FLAG_NA
        # Rule 1: under-reporting hidrometeorologi
        if row["jenis_hazard"] in HYDRO_HAZARDS:
            if (pd.notna(ch) and ch > rain_thr and tss <= 2
                    and pd.notna(amb) and dv <= amb):
                return FLAG_ANOMALI
        return FLAG_SINKRON

    ev["audit_flag"] = ev.apply(_flag, axis=1)
    return ev

# ── Reliability Index ─────────────────────────────────────────────────────────
def reliability_index(events: pd.DataFrame, w1=0.5, w2=0.5) -> pd.DataFrame:
    rows = []
    for yr, g in events.groupby("tahun_kejadian"):
        n = len(g)
        sr = (g["audit_flag"] != FLAG_NA).sum() / n
        cr = (g["audit_flag"] == FLAG_SINKRON).sum() / n
        rows.append({"tahun": yr, "n": n,
                     "sync_rate": round(sr, 4),
                     "consistency_rate": round(cr, 4),
                     "RI": round(w1*sr + w2*cr, 4)})
    return pd.DataFrame(rows).sort_values("tahun").reset_index(drop=True)

def overall_ri(events: pd.DataFrame, w1=0.5, w2=0.5) -> float:
    n = len(events)
    if n == 0: return float("nan")
    sr = (events["audit_flag"] != FLAG_NA).sum() / n
    cr = (events["audit_flag"] == FLAG_SINKRON).sum() / n
    return round(w1*sr + w2*cr, 4)

def sensitivity_analysis(events: pd.DataFrame) -> pd.DataFrame:
    scenarios = [(0.3,0.7,"Bobot Konsistensi (0,3/0,7)"),
                 (0.5,0.5,"Baseline Seimbang (0,5/0,5)"),
                 (0.7,0.3,"Bobot Sinkronisasi (0,7/0,3)")]
    rows = []
    for ws,wc,label in scenarios:
        ri_df = reliability_index(events, ws, wc)
        for _, r in ri_df.iterrows():
            rows.append({"Skenario": label, "Tahun": int(r["tahun"]), "RI": r["RI"]})
    return pd.DataFrame(rows)

# ── Z-score DIBI ──────────────────────────────────────────────────────────────
TREND_COLS = {
    "Banjir":"BANJIR","Kebakaran hutan dan lahan":"KEBAKARAN_HUTAN",
    "Longsor":"LONGSOR","Gempabumi":"GEMPA","Erupsi gunung api":"GUNUNG_API",
    "Kekeringan":"KEKERINGAN","Tsunami":"TSUNAMI",
}

def dibi_zscore(dibi: pd.DataFrame) -> dict:
    out = {}
    for col in TREND_COLS:
        if col not in dibi.columns: continue
        s = dibi[["tahun", col]].dropna().rename(columns={col:"nilai"}).copy()
        if len(s) < 3: continue
        mu, sigma = s["nilai"].mean(), s["nilai"].std()
        s["z"] = 0.0 if sigma == 0 else (s["nilai"] - mu) / sigma
        s["outlier"] = s["z"].abs() > 2
        s["mu"] = mu
        out[col] = s.reset_index(drop=True)
    return out

# ── Statistical Audit Network ─────────────────────────────────────────────────
NODE_COLORS = {
    "event_normal":"#2060D0","event_anomali":"#D93050",
    "provinsi":"#3FB6E8","kabupaten":"#A9DEF2",
    "hazard":"#0D1B3E","tahun":"#7B5CF0",
}
NODE_SIZES  = {"event_normal":14,"event_anomali":18,"provinsi":11,"kabupaten":8,"hazard":13,"tahun":11}
NODE_KIND_LABEL = {
    "event_normal":"Insiden (Sinkron)","event_anomali":"Insiden (Anomali)",
    "provinsi":"Provinsi","kabupaten":"Kabupaten/Kota",
    "hazard":"Jenis Hazard","tahun":"Tahun",
}

def build_network(events: pd.DataFrame) -> nx.Graph:
    G = nx.Graph()
    for _, row in events.iterrows():
        eid = f"EVT::{row['bencana_id'][:10]}"
        kind = "event_anomali" if row.get("audit_flag") == FLAG_ANOMALI else "event_normal"
        G.add_node(eid, kind=kind,
                   label=f"{HAZARD_LABEL.get(row['jenis_hazard'],row['jenis_hazard'])} {int(row['tahun_kejadian'])}",
                   flag=row.get("audit_flag", FLAG_SINKRON))
        for prefix, col, rel in [
            ("PROV", "provinsi_bnpb", "terjadi_di"),
            ("KAB",  "kabupaten_kota", "terjadi_di_kab"),
        ]:
            nid = f"{prefix}::{row[col]}"
            kind2 = "provinsi" if prefix=="PROV" else "kabupaten"
            G.add_node(nid, kind=kind2, label=row[col])
            G.add_edge(eid, nid, rel=rel)
        hz = f"HAZ::{row['jenis_hazard']}"
        G.add_node(hz, kind="hazard", label=HAZARD_LABEL.get(row["jenis_hazard"],row["jenis_hazard"]))
        G.add_edge(eid, hz, rel="bertipe")
        yr = f"YR::{int(row['tahun_kejadian'])}"
        G.add_node(yr, kind="tahun", label=str(int(row["tahun_kejadian"])))
        G.add_edge(eid, yr, rel="pada_tahun")
    return G

def network_layout(G: nx.Graph, seed=42) -> dict:
    k = 1.2 / max(len(G.nodes), 1)**0.5
    return nx.spring_layout(G, seed=seed, k=k)

# ── Provenance ────────────────────────────────────────────────────────────────
def hash_dataset(df: pd.DataFrame) -> str:
    rows = []
    for _, r in df.iterrows():
        d = {k: (None if pd.isna(v) else (v.item() if hasattr(v,"item") else v))
             for k,v in r.items()}
        rows.append(json.dumps(d, sort_keys=True, default=str))
    return hashlib.sha256("".join(rows).encode()).hexdigest()

def tamper_sim(events, idx, col, new_val):
    h0 = hash_dataset(events)
    t = events.copy(); t.at[idx, col] = new_val
    h1 = hash_dataset(t)
    return h0, h1, h0 != h1

# ── BMKG helpers ──────────────────────────────────────────────────────────────
def bmkg_trend(bmkg: pd.DataFrame) -> pd.DataFrame:
    g = bmkg.groupby("tahun")["curah_hujan_mm"].mean().reset_index()
    g.columns = ["tahun","rerata"]
    return g
