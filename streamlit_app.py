"""Streamlit deployment entry point for the static dielectric database."""
from __future__ import annotations

import html
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "dielectric_static_only.db"

st.set_page_config(page_title="静态介电常数数据库", page_icon="ε", layout="wide")
st.markdown("""<style>
header[data-testid="stHeader"]{display:none}.stApp{background:#f7f9fc;color:#18263d}
.block-container{max-width:1320px;padding-top:2.4rem;padding-bottom:3rem}
div[data-testid="stTextInput"] input{height:2.9rem;border:1px solid #ccd8e8;border-radius:9px;background:#fff}
div[data-testid="stButton"] > button{height:2.9rem;border-radius:9px;font-weight:650;background:#2563d9!important;border-color:#2563d9!important}
.hero{padding:4px 0 18px}.hero h1{margin:0;color:#172a46;font-size:35px;line-height:1.22;letter-spacing:-.7px}.hero p{margin:7px 0 0;color:#6b7c93;font-size:14px}
.search-shell{background:#fff;border:1px solid #dbe4f0;border-radius:13px;padding:12px 14px;margin-bottom:22px;box-shadow:0 5px 18px rgba(20,48,90,.04)}
.section-card{background:#fff;border:1px solid #dce5f0;border-radius:14px;padding:22px 24px;margin:14px 0;box-shadow:0 5px 18px rgba(20,48,90,.035)}
.compound-name{font-size:27px;font-weight:700;letter-spacing:-.35px;color:#152b49}.compound-meta{color:#718198;font-size:13px;margin-top:5px}.eyebrow{color:#2563d9;font-size:12px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;margin-bottom:5px}
.metric-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px;margin-top:17px}.metric-card{background:#f5f8fc;border:1px solid #edf2f8;border-radius:10px;padding:13px 14px;min-height:92px}.metric-label{color:#637793;font-size:11px;line-height:1.35}.metric-value{color:#182b46;font-size:20px;font-weight:700;line-height:1.2;margin-top:10px;word-break:break-word}.metric-unit{color:#718198;font-size:12px;font-weight:500;margin-left:3px}@media(max-width:900px){.metric-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.hero h1{font-size:28px}}
</style>""", unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def load_compounds() -> pd.DataFrame:
    with sqlite3.connect(DB) as con:
        return pd.read_sql_query("""SELECT c.id,c.name_en,c.name_cn,c.cas,p.smiles,p.molecular_formula,
        p.mass_g_mol,p.dipole_moment_d,p.melting_point_c,p.boiling_point_c,p.density_g_cm3,
        p.refractive_index,p.molar_volume_cm3_mol,p.polarizability_a3,p.logp,p.polar_surface_area_a2,
        p.hbond_acceptors,p.hbond_donors FROM compounds c LEFT JOIN compound_properties p ON p.compound_id=c.id""", con)


@st.cache_data(show_spinner=False)
def load_records(compound_id: int) -> pd.DataFrame:
    with sqlite3.connect(DB) as con:
        return pd.read_sql_query("""SELECT sm.temperature_c,sm.epsilon_static,sm.data_kind,
        sm.data_quality,sm.method,sm.doi,sm.source_detail,sm.notes,
        s.source_name AS original_source_name,s.citation_display
        FROM static_measurements sm LEFT JOIN sources s ON s.id=sm.source_id
        WHERE sm.compound_id=? AND sm.sample_type='pure'
        ORDER BY sm.temperature_c,sm.measurement_id""", con, params=(compound_id,))


def matches(frame: pd.DataFrame, query: str) -> pd.DataFrame:
    if not query.strip():
        return frame.iloc[0:0]
    fields = frame[["name_en", "name_cn", "cas", "smiles"]].fillna("").astype(str)
    return frame[fields.apply(lambda col: col.str.contains(query, case=False, regex=False)).any(axis=1)]


if not DB.exists():
    st.error("未找到 SQLite 数据库。请确认仓库保留了 deliverables/dielectric_static_only_database/dielectric_static_only.db。")
    st.stop()

compounds = load_compounds()
st.markdown("""<div class="hero"><h1>静态介电常数数据库</h1><p>纯物质与二元混合物的静态介电常数 εs 查询。仅收录静态数据，不包含复介电字段。</p></div>""", unsafe_allow_html=True)
with st.container():
    st.markdown('<div class="search-shell">', unsafe_allow_html=True)
    left, action, status = st.columns([7, 1, 4], vertical_alignment="bottom")
    query = left.text_input("检索", value="Methanol", placeholder="名称、CAS 或 SMILES，例如：Methanol、67-56-1", label_visibility="collapsed")
    action.button("检索", type="primary", use_container_width=True)
    status.caption("🟢 本地 SQLite 数据库已连接")
    st.markdown('</div>', unsafe_allow_html=True)

hits = matches(compounds, query)
if query and hits.empty:
    st.info("没有找到匹配物质。")
    st.stop()
if not query:
    st.info("输入物质名称、CAS 或 SMILES，查询静态介电常数 εs。系统不展示复介电实部、虚部或频率字段。")
    st.stop()

labels = hits.apply(lambda r: f"{r.name_en} | {r.cas or '无 CAS'}", axis=1)
exact = hits[hits.name_en.fillna("").str.casefold() == query.strip().casefold()]
selected_index = labels.index.get_loc(exact.index[0]) if not exact.empty else 0
selected_label = st.selectbox("确认物质", labels.tolist(), index=selected_index) if len(hits) > 1 else labels.iloc[0]
item = hits.loc[labels[labels == selected_label].index[0]]
records = load_records(int(item.id))

st.markdown(f'''<section class="section-card"><div class="eyebrow">Compound profile</div><div class="compound-name">{html.escape(str(item.name_en))}</div><div class="compound-meta">{html.escape(str(item.name_cn or ''))}　|　CAS {html.escape(str(item.cas or '未收录'))}　|　{html.escape(str(item.molecular_formula or ''))}</div>''', unsafe_allow_html=True)
st.markdown("<div class='eyebrow' style='margin-top:22px'>物性数据</div><div style='color:#718198;font-size:12px'>字段保留原始值；空值表示当前未收录。</div>", unsafe_allow_html=True)
metrics = [
    ("分子量 Mass", item.mass_g_mol, "g/mol"), ("偶极矩 Dipole moment", item.dipole_moment_d, "D"),
    ("熔点 Melting point", item.melting_point_c, "°C"), ("沸点 Boiling point", item.boiling_point_c, "°C"),
    ("密度 Density", item.density_g_cm3, "g/cm³"), ("折射率 Refractive index", item.refractive_index, ""),
    ("摩尔体积 Molar volume", item.molar_volume_cm3_mol, "cm³/mol"), ("极化率 Polarizability", item.polarizability_a3, "Å³"),
    ("LogP", item.logp, ""), ("极性表面积 PSA", item.polar_surface_area_a2, "Å²"),
    ("H-bond acceptors", item.hbond_acceptors, ""), ("H-bond donors", item.hbond_donors, ""),
]

def format_value(value: object) -> str:
    return "—" if pd.isna(value) else f"{float(value):.3g}"

cards = "".join(f'''<div class="metric-card"><div class="metric-label">{html.escape(name)}</div><div class="metric-value">{format_value(value)}<span class="metric-unit">{html.escape(unit) if not pd.isna(value) else ''}</span></div></div>''' for name, value, unit in metrics)
st.markdown(f'<div class="metric-grid">{cards}</div></section>', unsafe_allow_html=True)

with st.expander("全部物性字段与不同条件下的原始值"):
    st.dataframe(pd.DataFrame([item]).drop(columns=["id"]), use_container_width=True, hide_index=True)

st.divider()
first, download = st.columns([9, 1])
first.subheader("静态介电常数随温度变化")
first.caption("每个点为一条原始静态记录。不同来源的同温度记录不会被静默合并。")
download.download_button("下载 CSV", records.to_csv(index=False).encode("utf-8-sig"), "static_dielectric_records.csv", "text/csv")
if records.empty:
    st.warning("该物质没有温度完整的纯物质静态介电常数记录。")
else:
    chart = records[["temperature_c", "epsilon_static", "data_kind"]].rename(columns={"temperature_c": "Temperature / °C", "epsilon_static": "εs"})
    st.scatter_chart(chart, x="Temperature / °C", y="εs", color="data_kind", use_container_width=True, height=360)

st.divider()
st.subheader("数据来源", anchor="数据来源")
st.caption(f"当前显示 {len(records):,} 条纯物质静态记录。")
columns = ["temperature_c", "epsilon_static", "data_kind", "citation_display", "original_source_name", "doi", "source_detail", "notes"]
st.dataframe(records[columns], use_container_width=True, hide_index=True, height=420)
