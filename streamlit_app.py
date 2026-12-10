"""Static dielectric constant database UI."""
from __future__ import annotations

import html
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "dielectric_static_only.db"

st.set_page_config(page_title="Static Dielectric Constant Database", page_icon="ε", layout="wide")
st.markdown("""<style>
header[data-testid="stHeader"]{display:none}.stApp{background:#f5f9ff;color:#071856}.block-container{max-width:1660px;padding:0 1.5rem 2.5rem}.topbar{margin:0 -1.5rem 18px;padding:12px 2.3rem;background:linear-gradient(90deg,#fff,#f1f6ff);border-bottom:2px solid #3375ee}.brand{font-size:27px;font-weight:800;letter-spacing:-.8px}.tagline{border-left:1px solid #9baed1;margin-left:22px;padding-left:22px;color:#3f5784;font-size:14px}.nav div{padding:9px 15px;text-align:center;font-size:14px;font-weight:750;border-radius:9px;color:#071856}.nav .active{background:linear-gradient(135deg,#2877f4,#0750d9);color:#fff;box-shadow:0 4px 10px #b4ccfa}.search div[data-testid="stTextInput"] input{height:2.85rem;border:1px solid #aac7fb;border-radius:10px;background:#fff;font-size:16px}.search div[data-testid="stButton"]>button{height:2.85rem;border:0!important;border-radius:10px;background:linear-gradient(135deg,#2877f4,#0750d9)!important;font-size:16px;font-weight:750}.compound-card,.section{background:#fff;border:1px solid #d6e5fb;border-radius:17px;box-shadow:0 6px 22px rgba(38,91,177,.05)}.compound-card{padding:15px 20px;margin:4px 0 14px}.compound-name{font-size:30px;font-weight:800}.header-meta{font-size:15px;color:#344d80;padding-top:8px}.section{padding:10px 14px 15px;margin:14px 0}.section-heading{background:linear-gradient(90deg,#edf4ff,#cfe0ff);margin:-10px -14px 12px;padding:8px 22px;border-radius:16px 16px 0 0;font-size:20px;font-weight:800}.metric-grid{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:10px}.metric{background:linear-gradient(145deg,#f5f9ff,#eaf2ff);border-radius:10px;padding:11px;min-height:78px;text-align:center}.metric-label{font-size:12px;font-weight:650;color:#263d70}.metric-value{font-size:20px;font-weight:800;line-height:1.15;margin-top:7px}.unit{font-size:12px;font-weight:500;margin-left:2px}.summary-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}.summary{background:linear-gradient(145deg,#f5f9ff,#e3edff);border-radius:10px;padding:11px 20px;min-height:76px;text-align:center}.summary-label{font-weight:700;color:#19336d}.summary-value{font-size:27px;font-weight:800;margin-top:4px}.summary-note{font-size:12px;color:#536b95}.plotbox{border:1px solid #d6e5fb;border-radius:11px;padding:8px 12px}.blank{height:520px;background:#fff;border:1px solid #d6e5fb;border-radius:16px}@media(max-width:1000px){.tagline,.nav{display:none}.metric-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.summary-grid{grid-template-columns:1fr}.block-container{padding:0 .8rem 2rem}.topbar{margin:0 -.8rem 14px;padding:14px 1rem}}
</style>""", unsafe_allow_html=True)


def sql(statement: str, params: tuple = ()) -> pd.DataFrame:
    with sqlite3.connect(DB) as con:
        return pd.read_sql_query(statement, con, params=params)


@st.cache_data(show_spinner=False)
def all_compounds() -> pd.DataFrame:
    return sql("""SELECT c.id,c.name_en,c.cas,p.smiles,p.molecular_formula,p.mass_g_mol,p.dipole_moment_d,
    p.polarizability_a3,p.density_g_cm3,p.density_temperature_c,p.refractive_index,p.refractive_index_temperature_c,
    p.molar_volume_cm3_mol,p.melting_point_c,p.boiling_point_c,p.logp,p.hbond_acceptors,p.hbond_donors
    FROM compounds c LEFT JOIN compound_properties p ON p.compound_id=c.id""")


@st.cache_data(show_spinner=False)
def pure_records(compound_id: int) -> pd.DataFrame:
    return sql("""SELECT m.temperature_c,m.epsilon_static,m.data_kind,m.doi,s.citation_display,s.source_name
    FROM static_measurements m LEFT JOIN sources s ON s.id=m.source_id
    WHERE m.sample_type='pure' AND m.compound_id=? ORDER BY m.temperature_c,m.measurement_id""", (compound_id,))


@st.cache_data(show_spinner=False)
def mixture_components() -> pd.DataFrame:
    return sql("""SELECT DISTINCT c.id,c.name_en FROM compounds c JOIN (
    SELECT component1_id AS compound_id FROM static_measurements WHERE sample_type='mixture'
    UNION SELECT component2_id FROM static_measurements WHERE sample_type='mixture') q ON q.compound_id=c.id ORDER BY c.name_en""")


@st.cache_data(show_spinner=False)
def mixture_records(first_id: int, second_id: int) -> pd.DataFrame:
    return sql("""SELECT m.component1_id,m.component2_id,a.name_en AS component1_name,b.name_en AS component2_name,
    m.x1,m.x2,m.composition_basis,m.temperature_c,m.epsilon_static,m.doi,s.citation_display,s.source_name
    FROM static_measurements m JOIN compounds a ON a.id=m.component1_id JOIN compounds b ON b.id=m.component2_id
    LEFT JOIN sources s ON s.id=m.source_id WHERE m.sample_type='mixture' AND
    ((m.component1_id=? AND m.component2_id=?) OR (m.component1_id=? AND m.component2_id=?))
    ORDER BY m.temperature_c,m.x1,m.measurement_id""", (first_id, second_id, second_id, first_id))


def sig3(value: object) -> str:
    return "—" if pd.isna(value) else f"{float(value):.3g}"


def metric(label: str, value: object, unit: str = "") -> str:
    end = f'<span class="unit">{html.escape(unit)}</span>' if unit and not pd.isna(value) else ""
    return f'<div class="metric"><div class="metric-label">{html.escape(label)}</div><div class="metric-value">{sig3(value)}{end}</div></div>'


def chart(frame: pd.DataFrame, x: str, y: str, height: int = 300) -> None:
    if frame.empty:
        st.info("No records are available for the selected conditions.")
    else:
        st.vega_lite_chart(frame, {"mark": {"type": "line", "point": {"filled": True, "size": 55}, "color": "#1464e8"},
            "encoding": {"x": {"field": x, "type": "quantitative", "title": x}, "y": {"field": y, "type": "quantitative", "title": y}},
            "height": height}, use_container_width=True)


def reference_summary(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty:
        return pd.DataFrame(columns=["Reference", "Temperature range (°C)", "Data points", "DOI"])
    source = frame.citation_display.fillna(frame.source_name).fillna("Unspecified source")
    data = frame.assign(Reference=source).groupby("Reference", dropna=False).agg(
        minimum=("temperature_c", "min"), maximum=("temperature_c", "max"), points=("epsilon_static", "size"), DOI=("doi", "first")).reset_index()
    data["Temperature range (°C)"] = data.apply(lambda r: f"{sig3(r.minimum)} – {sig3(r.maximum)}", axis=1)
    return data[["Reference", "Temperature range (°C)", "points", "DOI"]].rename(columns={"points": "Data points"})


if not DB.exists():
    st.error("Database file not found: data/dielectric_static_only.db")
    st.stop()

items = all_compounds()
pages = ["Pure Components", "Binary Mixtures", "Data Overview", "Model Prediction"]
top_left, top_right = st.columns([2.7, 2.2])
with top_left:
    st.markdown('<div class="brand">Static Dielectric Constant Database</div>', unsafe_allow_html=True)
with top_right:
    page = st.radio("Navigation", pages, horizontal=True, label_visibility="collapsed")
st.markdown('<div class="topbar"><span class="tagline">Experimental data of pure liquids and binary mixtures</span></div>', unsafe_allow_html=True)

if page == "Pure Components":
    st.markdown('<div class="search">', unsafe_allow_html=True)
    s1, s2 = st.columns([8, 1.25])
    text = s1.text_input("Compound Search", value="Methanol", placeholder="Compound name, CAS, or SMILES", label_visibility="collapsed")
    s2.button("Search", type="primary", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
    fields = items[["name_en", "cas", "smiles"]].fillna("").astype(str)
    hits = items[fields.apply(lambda c: c.str.contains(text, case=False, regex=False)).any(axis=1)]
    if hits.empty:
        st.info("No matching compound was found.")
        st.stop()
    exact = hits[hits.name_en.fillna("").str.casefold() == text.strip().casefold()]
    chosen = exact.iloc[0] if not exact.empty else hits.iloc[0]
    if len(hits) > 1:
        options = hits.index.tolist()
        default = options.index(chosen.name)
        chosen_index = st.selectbox("Compound", options, index=default, format_func=lambda i: f"{items.loc[i, 'name_en']} | {items.loc[i, 'cas'] or 'No CAS'}")
        chosen = items.loc[chosen_index]
    records = pure_records(int(chosen.id))
    nearest = records.iloc[(records.temperature_c - 25).abs().argsort().iloc[0]] if not records.empty else None
    st.markdown(f'<div class="compound-card"><span class="compound-name">{html.escape(str(chosen.name_en))}</span><span class="header-meta">　 CAS: {html.escape(str(chosen.cas or "—"))}　 |　 Molecular formula: {html.escape(str(chosen.molecular_formula or "—"))}　 |　 Molecular weight: {sig3(chosen.mass_g_mol)} g/mol</span></div>', unsafe_allow_html=True)
    cards = [metric("Dipole moment", chosen.dipole_moment_d, "D"), metric("Polarizability", chosen.polarizability_a3, "Å³"),
        metric("Density", chosen.density_g_cm3, "g/cm³"), metric("Refractive index", chosen.refractive_index),
        metric("Molar volume", chosen.molar_volume_cm3_mol, "cm³/mol"), metric("Melting point", chosen.melting_point_c, "°C"),
        metric("Boiling point", chosen.boiling_point_c, "°C"), metric("LogP", chosen.logp)]
    st.markdown('<div class="section"><div class="section-heading">Basic Properties</div><div class="metric-grid">' + ''.join(cards) + '</div></div>', unsafe_allow_html=True)
    eps = nearest.epsilon_static if nearest is not None else None
    ref_temp = nearest.temperature_c if nearest is not None else None
    tmin = records.temperature_c.min() if not records.empty else None
    tmax = records.temperature_c.max() if not records.empty else None
    st.markdown(f'<div class="section"><div class="section-heading">Static Dielectric Properties</div><div class="summary-grid"><div class="summary"><div class="summary-label">Static dielectric constant ε<sub>s</sub></div><div class="summary-value">{sig3(eps)}</div><div class="summary-note">at {sig3(ref_temp)} °C</div></div><div class="summary"><div class="summary-label">Temperature range</div><div class="summary-value">{sig3(tmin)} – {sig3(tmax)} °C</div></div><div class="summary"><div class="summary-label">Data points</div><div class="summary-value">{len(records)}</div></div></div></div>', unsafe_allow_html=True)
    chart_col, ref_col = st.columns([1, 1.08])
    with chart_col:
        st.markdown('<div class="section"><div class="section-heading">Temperature Dependence</div><div class="plotbox">', unsafe_allow_html=True)
        plotted = records.groupby("temperature_c", as_index=False).epsilon_static.median().rename(columns={"temperature_c": "Temperature (°C)", "epsilon_static": "εs"})
        chart(plotted, "Temperature (°C)", "εs", 260)
        st.markdown('</div></div>', unsafe_allow_html=True)
    with ref_col:
        st.markdown('<div class="section"><div class="section-heading">References</div>', unsafe_allow_html=True)
        st.dataframe(reference_summary(records), use_container_width=True, hide_index=True, height=302)
        st.markdown('</div>', unsafe_allow_html=True)
    st.markdown('<div class="section"><div class="section-heading">Experimental Data</div>', unsafe_allow_html=True)
    display = records.copy(); display["Reference"] = display.citation_display.fillna(display.source_name)
    display = display[["temperature_c", "epsilon_static", "data_kind", "Reference", "doi"]].rename(columns={"temperature_c": "Temperature (°C)", "epsilon_static": "εs", "data_kind": "Data type", "doi": "DOI"})
    st.dataframe(display, use_container_width=True, hide_index=True, height=310)
    st.download_button("Download CSV", display.to_csv(index=False).encode("utf-8-sig"), "static_dielectric_records.csv", "text/csv")
    st.markdown('</div>', unsafe_allow_html=True)

elif page == "Binary Mixtures":
    components = mixture_components()
    names = components.name_en.tolist()
    default_a = names.index("Methanol") if "Methanol" in names else 0
    default_b = names.index("Water") if "Water" in names else min(1, len(names)-1)
    controls, body = st.columns([1.35, 4.5], gap="large")
    with controls:
        st.markdown('<div class="section"><div class="section-heading">Mixture Query</div>', unsafe_allow_html=True)
        first_name = st.selectbox("Component 1", names, index=default_a)
        second_name = st.selectbox("Component 2", names, index=default_b)
        first_id = int(components.loc[components.name_en == first_name, "id"].iloc[0])
        second_id = int(components.loc[components.name_en == second_name, "id"].iloc[0])
        mix = mixture_records(first_id, second_id)
        available_basis = sorted(mix.composition_basis.dropna().unique().tolist())
        basis = st.selectbox("Composition basis", available_basis) if available_basis else None
        if basis:
            mix = mix[mix.composition_basis == basis]
        if not mix.empty:
            low, high = float(mix.temperature_c.min()), float(mix.temperature_c.max())
            t_range = st.slider("Temperature range (°C)", low, high, (low, high))
            mix = mix[mix.temperature_c.between(*t_range)]
        st.markdown('</div>', unsafe_allow_html=True)
    with body:
        if mix.empty:
            st.info("No mixture records match the selected conditions.")
        else:
            mix = mix.copy()
            direct = mix.component1_id == first_id
            mix["x_component1"] = mix.x1.where(direct, mix.x2)
            mix["x_component2"] = mix.x2.where(direct, mix.x1)
            basis_label = {"mole_fraction": "Mole fraction", "mass_fraction": "Mass fraction", "volume_fraction": "Volume fraction", "molarity": "Molarity", "salt_molarity": "Salt molarity"}.get(basis, basis or "Not specified")
            st.markdown(f'<div class="compound-card"><span class="compound-name">{html.escape(first_name)} – {html.escape(second_name)}</span><span class="header-meta">　 Composition basis: {html.escape(basis_label)}</span></div>', unsafe_allow_html=True)
            st.markdown(f'<div class="section"><div class="section-heading">Static Dielectric Properties</div><div class="summary-grid"><div class="summary"><div class="summary-label">Data points</div><div class="summary-value">{len(mix)}</div></div><div class="summary"><div class="summary-label">Temperature range</div><div class="summary-value">{sig3(mix.temperature_c.min())} – {sig3(mix.temperature_c.max())} °C</div></div><div class="summary"><div class="summary-label">Composition range</div><div class="summary-value">{sig3(mix.x_component1.min())} – {sig3(mix.x_component1.max())}</div><div class="summary-note">x({html.escape(first_name)})</div></div></div></div>', unsafe_allow_html=True)
            c1, c2 = st.columns(2)
            with c1:
                st.markdown('<div class="section"><div class="section-heading">Composition Dependence</div><div class="plotbox">', unsafe_allow_html=True)
                plotted = mix.groupby("x_component1", as_index=False).epsilon_static.median().rename(columns={"x_component1": f"x({first_name})", "epsilon_static": "εs"})
                chart(plotted, f"x({first_name})", "εs", 245); st.markdown('</div></div>', unsafe_allow_html=True)
            with c2:
                st.markdown('<div class="section"><div class="section-heading">Temperature Dependence</div><div class="plotbox">', unsafe_allow_html=True)
                plotted = mix.groupby("temperature_c", as_index=False).epsilon_static.median().rename(columns={"temperature_c": "Temperature (°C)", "epsilon_static": "εs"})
                chart(plotted, "Temperature (°C)", "εs", 245); st.markdown('</div></div>', unsafe_allow_html=True)
            st.markdown('<div class="section"><div class="section-heading">Experimental Data and References</div>', unsafe_allow_html=True)
            result = mix.assign(Reference=mix.citation_display.fillna(mix.source_name))[["x_component1", "x_component2", "temperature_c", "epsilon_static", "composition_basis", "Reference", "doi"]].rename(columns={"x_component1": f"x({first_name})", "x_component2": f"x({second_name})", "temperature_c": "Temperature (°C)", "epsilon_static": "εs", "composition_basis": "Composition basis", "doi": "DOI"})
            st.dataframe(result, use_container_width=True, hide_index=True, height=320)
            st.markdown('</div>', unsafe_allow_html=True)

elif page == "Data Overview":
    all_records = sql("SELECT sample_type,compound_id,component1_id,component2_id,temperature_c,epsilon_static,source_id FROM static_measurements")
    pure = all_records[all_records.sample_type == "pure"]
    mixtures = all_records[all_records.sample_type == "mixture"]
    systems = mixtures.apply(lambda r: tuple(sorted((r.component1_id, r.component2_id))), axis=1).nunique()
    sources = all_records.source_id.nunique()
    st.markdown('<div class="section"><div class="section-heading">Database Summary</div>', unsafe_allow_html=True)
    summary = [metric("Pure compounds", pure.compound_id.nunique()), metric("Binary mixture systems", systems), metric("Pure component records", len(pure)), metric("Mixture records", len(mixtures)), metric("References", sources)]
    st.markdown('<div class="metric-grid">' + ''.join(summary) + '</div></div>', unsafe_allow_html=True)
    left, right = st.columns(2)
    with left:
        st.markdown('<div class="section"><div class="section-heading">Database Coverage</div>', unsafe_allow_html=True)
        st.write(f"Temperature range: {sig3(all_records.temperature_c.min())} – {sig3(all_records.temperature_c.max())} °C")
        st.write(f"Static dielectric constant range: {sig3(all_records.epsilon_static.min())} – {sig3(all_records.epsilon_static.max())}")
        st.write(f"Pure compounds with records: {pure.compound_id.nunique()}")
        st.write(f"Components represented in mixtures: {pd.concat([mixtures.component1_id, mixtures.component2_id]).nunique()}")
        st.markdown('</div>', unsafe_allow_html=True)
    with right:
        prop_cols = ["mass_g_mol", "dipole_moment_d", "melting_point_c", "boiling_point_c", "density_g_cm3", "refractive_index", "molar_volume_cm3_mol", "polarizability_a3"]
        pure_ids = pure.compound_id.dropna().unique().tolist()
        props = items[items.id.isin(pure_ids)]
        complete = pd.DataFrame({"Property": prop_cols, "Completeness (%)": [float(props[c].notna().mean() * 100) for c in prop_cols]})
        st.markdown('<div class="section"><div class="section-heading">Basic Property Completeness</div>', unsafe_allow_html=True)
        st.bar_chart(complete, x="Property", y="Completeness (%)", height=225, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
    h1, h2 = st.columns(2)
    with h1:
        distribution = pd.cut(all_records.epsilon_static, bins=20).value_counts().sort_index().reset_index(); distribution.columns = ["Static dielectric constant", "Records"]
        st.markdown('<div class="section"><div class="section-heading">Static Dielectric Constant Distribution</div>', unsafe_allow_html=True)
        st.bar_chart(distribution, x="Static dielectric constant", y="Records", height=260, use_container_width=True); st.markdown('</div>', unsafe_allow_html=True)
    with h2:
        distribution = pd.cut(all_records.temperature_c, bins=20).value_counts().sort_index().reset_index(); distribution.columns = ["Temperature (°C)", "Records"]
        st.markdown('<div class="section"><div class="section-heading">Experimental Temperature Distribution</div>', unsafe_allow_html=True)
        st.bar_chart(distribution, x="Temperature (°C)", y="Records", height=260, use_container_width=True); st.markdown('</div>', unsafe_allow_html=True)

else:
    st.markdown('<div class="section"><div class="section-heading">Model Prediction</div></div><div class="blank"></div>', unsafe_allow_html=True)
