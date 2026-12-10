"""Streamlit entry point for the static dielectric-constant database."""
from __future__ import annotations
import html
import sqlite3
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "dielectric_static_only.db"
st.set_page_config(page_title="Static Dielectric Database", page_icon="ε", layout="wide")
st.markdown("""<style>
header[data-testid="stHeader"]{display:none}.stApp{background:#f7faff;color:#0b1c4c}.block-container{max-width:1540px;padding:0 2rem 2.5rem}.topbar{margin:0 -2rem 20px;padding:16px 2rem 12px;background:rgba(255,255,255,.94);border-bottom:1px solid #e4ebf6}.brand{font-size:26px;font-weight:800;letter-spacing:-.7px;color:#061950}.tagline{border-left:1px solid #b7c5da;padding-left:18px;margin-left:18px;color:#536782;font-size:13px}.nav{font-size:14px;font-weight:650;color:#10245d;padding:11px 15px;border-radius:10px}.nav.active{color:#1357e8;background:linear-gradient(135deg,#edf4ff,#dfeaff)}.search-row div[data-testid="stTextInput"] input{height:2.75rem;border:1px solid #cbd9f2;border-radius:10px;font-size:16px;background:#fff}.search-row div[data-testid="stButton"]>button{height:2.75rem;background:linear-gradient(135deg,#1d69ed,#0c43cb)!important;border:0!important;border-radius:10px;font-size:15px;font-weight:700}.connection{padding-top:12px;font-size:13px;color:#102660;font-weight:600}.panel{background:#fff;border:1px solid #e0e9f6;border-radius:15px;padding:14px;box-shadow:0 5px 20px rgba(34,74,136,.045)}.side-panel{height:100%;padding:18px 16px}.structure{height:148px;border-radius:12px;background:linear-gradient(145deg,#f3f7ff,#e8effc);display:flex;align-items:center;justify-content:center;color:#2563dd;font-weight:800;font-size:44px;margin-bottom:18px}.compound{font-size:22px;line-height:1.15;font-weight:800;color:#071b51;word-break:break-word}.meta{font-size:13px;color:#3f5272;margin-top:13px}.meta-row{display:flex;justify-content:space-between;padding:9px 0;border-bottom:1px solid #edf1f7}.side-nav{margin-top:22px;border-top:1px solid #e5ecf6;padding-top:13px}.side-nav div{padding:10px 12px;font-weight:600;color:#31466d}.side-nav div:first-child{border-left:4px solid #1765ec;background:#edf4ff;border-radius:5px;color:#1558d6}.section-title{font-size:19px;font-weight:800;color:#0b2059;margin:0 0 10px;padding-left:11px;border-left:5px solid #1765ec}.summary-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-bottom:18px}.summary{border:1px solid #dbe6f6;border-radius:11px;padding:13px 16px;min-height:88px}.summary.primary{background:linear-gradient(135deg,#edf4ff,#dce9ff)}.summary-label{font-size:14px;font-weight:700;color:#12255c}.summary-value{font-size:26px;font-weight:800;line-height:1.15;margin-top:4px;color:#071950}.summary-note{font-size:13px;color:#435877;margin-top:3px}.metric-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}.metric{background:linear-gradient(145deg,#f5f8fe,#edf3fc);border-radius:10px;padding:10px 13px;min-height:72px}.metric-label{font-size:12px;font-weight:650;color:#263c66}.metric-value{font-size:19px;line-height:1.13;font-weight:800;color:#102456;margin-top:4px}.unit{font-size:12px;font-weight:500;color:#4d6282;margin-left:2px}.chart-shell{border:1px solid #dce6f5;border-radius:12px;padding:8px 12px 0;margin-bottom:16px}@media(max-width:900px){.tagline,.nav{display:none}.metric-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.summary-grid{grid-template-columns:1fr}.block-container{padding:0 1rem 2rem}.topbar{margin:0 -1rem 16px;padding:15px 1rem}.structure{height:100px}}
</style>""", unsafe_allow_html=True)

def query(sql: str, params: tuple = ()) -> pd.DataFrame:
    with sqlite3.connect(DB) as con: return pd.read_sql_query(sql, con, params=params)

@st.cache_data(show_spinner=False)
def compounds() -> pd.DataFrame:
    return query("""SELECT c.id,c.name_en,c.cas,p.smiles,p.molecular_formula,p.mass_g_mol,p.dipole_moment_d,p.melting_point_c,p.boiling_point_c,p.density_g_cm3,p.refractive_index,p.molar_volume_cm3_mol,p.polarizability_a3,p.logp,p.hbond_acceptors,p.hbond_donors FROM compounds c LEFT JOIN compound_properties p ON p.compound_id=c.id""")

@st.cache_data(show_spinner=False)
def measurements(compound_id: int) -> pd.DataFrame:
    return query("""SELECT sm.temperature_c,sm.epsilon_static,sm.data_kind,sm.doi,s.citation_display,s.source_name AS original_source_name,sm.source_detail,sm.notes FROM static_measurements sm LEFT JOIN sources s ON s.id=sm.source_id WHERE sm.compound_id=? AND sm.sample_type='pure' ORDER BY sm.temperature_c,sm.measurement_id""", (compound_id,))

def find_items(frame: pd.DataFrame, text: str) -> pd.DataFrame:
    if not text.strip(): return frame.iloc[0:0]
    fields = frame[["name_en", "cas", "smiles"]].fillna("").astype(str)
    return frame[fields.apply(lambda col: col.str.contains(text, case=False, regex=False)).any(axis=1)]

def sig3(value: object) -> str: return "—" if pd.isna(value) else f"{float(value):.3g}"
def metric(label: str, value: object, unit: str = "") -> str:
    suffix = f'<span class="unit">{html.escape(unit)}</span>' if not pd.isna(value) and unit else ""
    return f'<div class="metric"><div class="metric-label">{html.escape(label)}</div><div class="metric-value">{sig3(value)}{suffix}</div></div>'

if not DB.exists(): st.error("Database file not found: data/dielectric_static_only.db"); st.stop()
items = compounds()
st.markdown("""<div class="topbar"><div style="display:flex;align-items:center;justify-content:space-between;gap:14px"><div style="display:flex;align-items:center"><span class="brand">Static Dielectric Database</span><span class="tagline">Static dielectric constants for pure liquids and binary mixtures. Complex dielectric properties are excluded.</span></div><div style="display:flex;gap:8px"><span class="nav active">Pure Compound</span><span class="nav">Mixture</span><span class="nav">Data Overview</span><span class="nav">Model Prediction</span></div></div></div>""", unsafe_allow_html=True)
with st.container():
    st.markdown('<div class="search-row">', unsafe_allow_html=True)
    s1,s2,s3=st.columns([8,1.2,4])
    search_text=s1.text_input("Search",value="Methanol",placeholder="Compound name, CAS, or SMILES",label_visibility="collapsed")
    s2.button("Search",type="primary",use_container_width=True)
    s3.markdown('<div class="connection">Local SQLite database connected</div>',unsafe_allow_html=True)
    st.markdown('</div>',unsafe_allow_html=True)
hits=find_items(items,search_text)
if hits.empty: st.info("No matching compound was found."); st.stop()
exact=hits[hits.name_en.fillna("").str.casefold()==search_text.strip().casefold()]
selected=exact.iloc[0] if not exact.empty else hits.iloc[0]
if len(hits)>1:
    options=hits.index.tolist(); default=options.index(selected.name)
    index=st.selectbox("Compound",options,index=default,format_func=lambda i:f"{items.loc[i,'name_en']} | {items.loc[i,'cas'] or 'No CAS'}")
    selected=items.loc[index]
records=measurements(int(selected.id))
nearest=records.iloc[(records.temperature_c-25).abs().argsort().iloc[0]] if not records.empty else None
tmin=records.temperature_c.min() if not records.empty else None; tmax=records.temperature_c.max() if not records.empty else None
side,main=st.columns([1.3,5],gap="large")
with side:
    st.markdown('<div class="panel side-panel">',unsafe_allow_html=True); st.markdown('<div class="structure">ε<sub>s</sub></div>',unsafe_allow_html=True)
    st.markdown(f'<div class="compound">{html.escape(str(selected.name_en))}</div>',unsafe_allow_html=True)
    st.markdown(f'<div class="meta"><div class="meta-row"><b>CAS No.</b><span>{html.escape(str(selected.cas or "—"))}</span></div><div class="meta-row"><b>Formula</b><span>{html.escape(str(selected.molecular_formula or "—"))}</span></div><div class="meta-row"><b>Material type</b><span>Pure compound</span></div></div><div class="side-nav"><div>Static dielectric properties</div><div>Basic properties</div><div>Experimental records</div></div></div>',unsafe_allow_html=True)
with main:
    st.markdown('<div class="section-title">Static dielectric properties</div>',unsafe_allow_html=True)
    eps=nearest.epsilon_static if nearest is not None else None; temp=nearest.temperature_c if nearest is not None else None
    st.markdown(f'<div class="summary-grid"><div class="summary primary"><div class="summary-label">Static dielectric constant ε<sub>s</sub></div><div class="summary-value">{sig3(eps)}</div><div class="summary-note">at {sig3(temp)} °C</div></div><div class="summary"><div class="summary-label">Temperature range</div><div class="summary-value">{sig3(tmin)} – {sig3(tmax)} °C</div><div class="summary-note">reported measurement temperatures</div></div><div class="summary"><div class="summary-label">Data points</div><div class="summary-value">{len(records):,}</div><div class="summary-note">static dielectric records</div></div></div>',unsafe_allow_html=True)
    st.markdown('<div class="section-title">ε<sub>s</sub> temperature dependence</div><div class="chart-shell">',unsafe_allow_html=True)
    if records.empty: st.info("No temperature-complete static dielectric records are available.")
    else:
        chart=records.groupby("temperature_c",as_index=False).epsilon_static.median().rename(columns={"temperature_c":"T (°C)","epsilon_static":"εs"})
        st.line_chart(chart,x="T (°C)",y="εs",height=260,use_container_width=True)
    st.markdown('</div>',unsafe_allow_html=True)
    st.markdown('<div class="section-title">Basic properties</div>',unsafe_allow_html=True)
    cards=[metric("Molar mass",selected.mass_g_mol,"g/mol"),metric("Dipole moment",selected.dipole_moment_d,"D"),metric("Melting point",selected.melting_point_c,"°C"),metric("Boiling point",selected.boiling_point_c,"°C"),metric("Density",selected.density_g_cm3,"g/cm³"),metric("Refractive index",selected.refractive_index),metric("Molar volume",selected.molar_volume_cm3_mol,"cm³/mol"),metric("Polarizability",selected.polarizability_a3,"Å³"),metric("LogP",selected.logp),metric("H-bond acceptors",selected.hbond_acceptors),metric("H-bond donors",selected.hbond_donors)]
    st.markdown('<div class="metric-grid">'+''.join(cards)+'</div><br><div class="section-title">Original static dielectric records</div>',unsafe_allow_html=True)
    st.caption("Every row is an unmodified static-dielectric record. Pressure is not available in the current database.")
    shown=records[["temperature_c","epsilon_static","citation_display","original_source_name","doi"]].copy(); shown["citation_display"]=shown.citation_display.fillna(shown.original_source_name)
    shown=shown.drop(columns=["original_source_name"]).rename(columns={"temperature_c":"T (°C)","epsilon_static":"εs","citation_display":"Source","doi":"DOI"})
    st.dataframe(shown,use_container_width=True,hide_index=True,height=280)
    st.download_button("Download CSV",records.to_csv(index=False).encode("utf-8-sig"),"static_dielectric_records.csv","text/csv")
