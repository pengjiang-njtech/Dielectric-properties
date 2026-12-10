"""Streamlit deployment entry point for the static dielectric database."""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "dielectric_static_only.db"

st.set_page_config(page_title="静态介电常数数据库", page_icon="ε", layout="wide")
st.markdown("""<style>
header[data-testid="stHeader"]{background:rgba(255,255,255,.96)}
div[data-testid="stMetric"]{background:#f5f8fc;border-radius:8px;padding:12px}
.block-container{max-width:1500px;padding-top:5.2rem;padding-bottom:2rem}
div[data-testid="stTextInput"] input{height:2.7rem;border-radius:8px}
div[data-testid="stButton"] > button{height:2.7rem;border-radius:8px;font-weight:600}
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
st.title("静态介电常数数据库")
st.caption("纯物质与二元混合物的静态介电常数 εs 查询。仅收录静态数据，不包含复介电字段。")
with st.container(border=True):
    left, action, status = st.columns([7, 1, 4], vertical_alignment="bottom")
    query = left.text_input("检索", value="Methanol", placeholder="名称、CAS 或 SMILES，例如：Methanol、67-56-1", label_visibility="collapsed")
    action.button("检索", type="primary", use_container_width=True)
    status.caption("🟢 本地 SQLite 数据库已连接")

hits = matches(compounds, query)
if query and hits.empty:
    st.info("没有找到匹配物质。")
    st.stop()
if not query:
    st.info("输入物质名称、CAS 或 SMILES，查询静态介电常数 εs。系统不展示复介电实部、虚部或频率字段。")
    st.stop()

labels = hits.apply(lambda r: f"{r.name_en} | {r.cas or '无 CAS'}", axis=1)
selected_label = st.selectbox("确认物质", labels.tolist()) if len(hits) > 1 else labels.iloc[0]
item = hits.loc[labels[labels == selected_label].index[0]]
records = load_records(int(item.id))

top, source_button = st.columns([9, 1])
top.subheader(item.name_en)
top.caption(f"{item.name_cn or ''}　|　CAS {item.cas or '未收录'}　|　{item.molecular_formula or ''}")
source_button.link_button("查看来源", "#数据来源")
st.markdown("#### 物性数据")
st.caption("字段保留原始值；空值表示当前未收录。")
metrics = [
    ("分子量 Mass", item.mass_g_mol, "g/mol"), ("偶极矩 Dipole moment", item.dipole_moment_d, "D"),
    ("熔点 Melting point", item.melting_point_c, "°C"), ("沸点 Boiling point", item.boiling_point_c, "°C"),
    ("密度 Density", item.density_g_cm3, "g/cm³"), ("折射率 Refractive index", item.refractive_index, ""),
    ("摩尔体积 Molar volume", item.molar_volume_cm3_mol, "cm³/mol"), ("极化率 Polarizability", item.polarizability_a3, "Å³"),
    ("LogP", item.logp, ""), ("极性表面积 PSA", item.polar_surface_area_a2, "Å²"),
    ("H-bond acceptors", item.hbond_acceptors, ""), ("H-bond donors", item.hbond_donors, ""),
]
for offset in range(0, len(metrics), 6):
    for col, (name, value, unit) in zip(st.columns(6), metrics[offset:offset + 6]):
        display = "—" if pd.isna(value) else f"{value:g} {unit}".strip()
        col.metric(name, display)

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
