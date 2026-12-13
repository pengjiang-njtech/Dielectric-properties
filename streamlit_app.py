"""Static dielectric constant database UI."""
from __future__ import annotations

import html
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
DB = ROOT / "data" / "dielectric_static_only.db"

st.set_page_config(page_title="Static Dielectric Constant Database", layout="wide")
st.markdown("""<style>
header[data-testid="stHeader"]{display:none}.stApp{background:#f6f9fd;color:#071856}.block-container{max-width:1660px;padding:0 1.5rem 2.5rem}.topbar{margin:0 -1.5rem 18px;padding:12px 2.3rem;background:#ffffff;border-bottom:2px solid #3375ee}.brand{font-size:27px;font-weight:800;letter-spacing:-.8px}.nav div{padding:9px 15px;text-align:center;font-size:14px;font-weight:750;border-radius:9px;color:#071856}.nav .active{background:#1463e6;color:#fff;box-shadow:none}.search div[data-testid="stTextInput"] input{height:2.85rem;border:1px solid #aac7fb;border-radius:10px;background:#fff;font-size:16px}.search div[data-testid="stButton"]>button{height:2.85rem;border:0!important;border-radius:10px;background:#1463e6!important;font-size:16px;font-weight:750}.compound-card,.section{background:#fff;border:1px solid #d6e5fb;border-radius:17px;box-shadow:none}.compound-card{padding:15px 20px;margin:4px 0 14px}.compound-name{font-size:30px;font-weight:800}.header-meta{font-size:15px;color:#344d80;padding-top:8px}.section{padding:10px 14px 15px;margin:14px 0}.section-heading{background:#dbe9fc;margin:-10px -14px 12px;padding:8px 22px;border-radius:16px 16px 0 0;font-size:20px;font-weight:800}.metric-grid{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:10px}.metric{background:#f1f5fb;border-radius:10px;padding:11px;min-height:78px;text-align:center;box-sizing:border-box}.metric-label{font-size:12px;font-weight:650;color:#263d70}.metric-value{font-size:20px;font-weight:800;line-height:1.15;margin-top:7px}.unit{font-size:12px;font-weight:500;margin-left:2px}.summary-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;align-items:stretch}.summary{background:#eef4fc;border-radius:10px;padding:8px 12px;height:78px;box-sizing:border-box;text-align:center;overflow:hidden}.summary-label{font-weight:700;color:#19336d;font-size:13px;line-height:1.15}.summary-value{font-size:22px;font-weight:800;line-height:1.1;margin-top:4px;white-space:nowrap}.summary-note{font-size:10px;line-height:1.1;color:#536b95;margin-top:2px}.blank{height:520px;background:#fff;border:1px solid #d6e5fb;border-radius:16px}@media(max-width:1000px){.nav{display:none}.metric-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.summary-grid{grid-template-columns:1fr}.block-container{padding:0 .8rem 2rem}.topbar{margin:0 -.8rem 14px;padding:14px 1rem}}
</style>""", unsafe_allow_html=True)
st.markdown("""<style>
.stApp{background:#f6f9fd!important}.topbar{display:none!important}.brand{font-size:25px!important}.compound-card,.section{background:#ffffff!important;border-color:#cbdcf5!important;box-shadow:none!important}.compound-card{margin:3px 0 8px!important;padding:12px 18px!important}.section{margin:8px 0!important;padding:8px 12px 12px!important}.section-heading{margin:-8px -12px 9px!important;padding:7px 18px!important}.metric{background:#f1f5fb!important}.summary{background:#eef4fc!important}.nav .active,div[data-testid="stButton"]>button{background:#1463e6!important;box-shadow:none!important}.section-heading{background:#dbe9fc!important}.query-card{background:#ffffff;border:1px solid #cbdcf5;border-radius:12px;padding:14px 16px;margin:10px 0 14px}.query-label{font-size:13px;font-weight:700;color:#203d71;margin:0 0 8px}.header-divider{height:1px;background:#d6e4f7;margin:7px 0 9px}div[data-testid="stSegmentedControl"] button{font-size:14px;font-weight:700;color:#173466;background:#ffffff;border-color:#d7e2f1}div[data-testid="stSegmentedControl"] button[aria-pressed="true"]{background:#1463e6!important;color:#ffffff!important;border-color:#1463e6}.header-row{padding:8px 0 5px}.basic-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:8px}.overview-grid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px}.basic-grid .metric{min-height:82px}.basic-grid .metric-label{font-size:13px}.basic-grid .metric-value{font-size:21px}.inline-summary{background:#eef4fc;border-radius:8px;padding:6px;text-align:center;height:52px;box-sizing:border-box}.inline-summary-label{font-size:10px;font-weight:700;color:#19336d}.inline-summary-value{font-size:17px;font-weight:800;color:#071856;margin-top:2px}.inline-summary-note{font-size:8px;color:#536b95;white-space:nowrap}div[data-testid="stDownloadButton"]>button{height:52px;width:100%;white-space:nowrap;background:#ffffff!important;color:#0b3f98!important;border:1px solid #b9cdec!important;border-radius:8px!important;font-size:12px;font-weight:700}.chart-footer-spacer{height:10px}div[data-testid="stVerticalBlock"]{gap:.45rem}div[data-testid="stVerticalBlockBorderWrapper"]{background:#ffffff!important;border:1px solid #cbdcf5!important;border-radius:12px!important;box-shadow:none!important}.panel-title{font-size:18px;font-weight:800;color:#0b2059;line-height:1.35;padding:0;margin:0 0 10px;border:0}.chart-card-title{font-size:17px;font-weight:800;color:#0b2059;line-height:1.35;padding:0;margin:8px 0 0;border:0}
</style>""", unsafe_allow_html=True)


st.markdown("""<style>
.inline-summary{height:72px!important;padding:4px 5px!important;display:flex;flex-direction:column;justify-content:center;gap:1px}
.inline-summary-label{font-size:10px;line-height:1.15}
.inline-summary-value{font-size:17px;line-height:1.15;margin:0}
.inline-summary-note{font-size:9px;line-height:1.15;margin:0;white-space:nowrap}
.reference-heading{font-size:17px;font-weight:800;color:#0b2059;line-height:1.4;margin:0 0 12px;padding:0}
.basic-grid, .summary-grid{padding-bottom:16px;box-sizing:border-box}
.summary{height:auto;min-height:78px;overflow:visible}
.inline-summary{height:auto!important;min-height:72px}
.mix-footer-title{font-size:16px;font-weight:800;color:#0b2059;line-height:1.3;margin:0}
.st-key-mix_composition_download button,.st-key-mix_temperature_download button{height:38px!important;min-height:38px!important;font-size:12px!important;padding:0 12px!important}
.st-key-mixture_composition_panel, .st-key-mixture_temperature_panel {padding: 12px!important}
.st-key-mixture_composition_panel .stDownloadButton button, .st-key-mixture_temperature_panel .stDownloadButton button {height:36px!important;min-height:36px!important;max-width:165px!important;font-size:12px!important;padding:0 8px!important}
</style>""", unsafe_allow_html=True)

st.markdown("""<style>
:root {--primary-color:#1463e6;}
[data-testid="stSegmentedControl"] button[aria-pressed="true"],
[data-testid="stSegmentedControl"] button[aria-selected="true"],
[data-testid="stSegmentedControl"] button[kind="segmented_controlActive"] {background:#1463e6!important;color:white!important;border-color:#1463e6!important;}
[data-testid="stButton"] button[kind="primary"] {color:white!important;border-color:#1463e6!important;}
[data-testid="stSlider"] [role="slider"] {background:#1463e6!important;border-color:#1463e6!important;}
[data-testid="stSlider"] [data-testid="stThumbValue"], [data-testid="stSlider"] [data-testid="stTickBarMin"], [data-testid="stSlider"] [data-testid="stTickBarMax"] {color:#1463e6!important;}
.unit {margin-left:5px!important;}.basic-grid,.summary-grid{padding-bottom:0!important;}.summary-value{white-space:normal!important;font-size:21px!important;}.mix-summary{grid-template-columns:repeat(4,minmax(0,1fr));}.reference-scroll{max-height:410px;overflow:auto;}.references-table{width:100%;border-collapse:collapse;font-size:13px;table-layout:auto;}.references-table th,.references-table td{padding:9px 8px;border-bottom:1px solid #dce6f3;text-align:left;vertical-align:top;white-space:normal;overflow-wrap:anywhere;}.references-table th{background:#e9f1fc;position:sticky;top:0;}.references-table td:last-child{text-align:right;}.references-table td:nth-child(2){min-width:105px;}@media(max-width:1000px){.basic-grid,.mix-summary{grid-template-columns:repeat(2,minmax(0,1fr));}}
</style>""", unsafe_allow_html=True)

def sql(statement: str, params: tuple = ()) -> pd.DataFrame:
    with sqlite3.connect(DB) as con:
        return pd.read_sql_query(statement, con, params=params)


@st.cache_data(show_spinner=False, ttl=60)
def all_compounds() -> pd.DataFrame:
    return sql("""SELECT c.id,c.name_en,c.cas,p.smiles,p.molecular_formula,p.mass_g_mol,p.dipole_moment_d,
    p.polarizability_a3,p.polar_surface_area_a2,p.density_g_cm3,p.density_temperature_c,p.refractive_index,p.refractive_index_temperature_c,
    p.molar_volume_cm3_mol,p.melting_point_c,p.boiling_point_c,p.logp,p.hbond_acceptors,p.hbond_donors,p.viscosity_mpas,p.viscosity_temperature_c
    FROM compounds c LEFT JOIN compound_properties p ON p.compound_id=c.id""")


@st.cache_data(show_spinner=False, ttl=60)
def pressure_expression():
    columns = set(sql("PRAGMA table_info(static_measurements)")["name"])
    return "m.pressure_mpa" if "pressure_mpa" in columns else "NULL AS pressure_mpa"


@st.cache_data(show_spinner=False, ttl=60)
def pure_records(compound_id: int) -> pd.DataFrame:
    return sql(f"""SELECT m.*,s.citation_display,s.source_name,{pressure_expression()}
    FROM static_measurements m LEFT JOIN sources s ON s.id=m.source_id
    WHERE m.sample_type='pure' AND m.compound_id=? ORDER BY m.temperature_c,m.measurement_id""", (compound_id,))


@st.cache_data(show_spinner=False, ttl=60)
def mixture_components() -> pd.DataFrame:
    return sql("""SELECT DISTINCT c.id,c.name_en FROM compounds c JOIN (
    SELECT component1_id AS compound_id FROM static_measurements WHERE sample_type='mixture'
    UNION SELECT component2_id FROM static_measurements WHERE sample_type='mixture') q ON q.compound_id=c.id ORDER BY c.name_en""")


@st.cache_data(show_spinner=False, ttl=60)
def mixture_records(first_id: int, second_id: int) -> pd.DataFrame:
    return sql(f"""SELECT m.*,a.name_en AS component1_name,b.name_en AS component2_name,
    s.citation_display,s.source_name,{pressure_expression()}
    FROM static_measurements m JOIN compounds a ON a.id=m.component1_id JOIN compounds b ON b.id=m.component2_id
    LEFT JOIN sources s ON s.id=m.source_id WHERE m.sample_type='mixture' AND
    ((m.component1_id=? AND m.component2_id=?) OR (m.component1_id=? AND m.component2_id=?))
    ORDER BY m.temperature_c,m.x1,m.measurement_id""", (first_id, second_id, second_id, first_id))


def sig3(value: object) -> str:
    return "—" if pd.isna(value) else f"{float(value):.3f}"


def metric(label: str, value: object, unit: str = "") -> str:
    end = f'<span class="unit">{html.escape(unit)}</span>' if unit and not pd.isna(value) else ""
    return f'<div class="metric"><div class="metric-label">{html.escape(label)}</div><div class="metric-value">{sig3(value)}{end}</div></div>'


def count_metric(label: str, value: int) -> str:
    return f'<div class="metric"><div class="metric-label">{html.escape(label)}</div><div class="metric-value">{int(value)}</div></div>'


def panel_title(title: str) -> None:
    """Render a consistent title inside a native Streamlit panel."""
    st.markdown(f'<div class="panel-title">{html.escape(title)}</div>', unsafe_allow_html=True)


def histogram_frame(values: pd.Series, label: str) -> pd.DataFrame:
    bins = pd.cut(values.dropna(), bins=20)
    counts = bins.astype(str).value_counts().sort_index()
    return pd.DataFrame({label: counts.index.astype(str), "Records": counts.values})


REFERENCE_COLORS = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf", "#3050bb", "#aa5500", "#16856d", "#b33b67", "#6354a1", "#5a7840"]


def reference_colors(frame: pd.DataFrame) -> dict[str, str]:
    names = sorted(frame.citation_display.fillna(frame.source_name).fillna("Unspecified source").unique())
    return {name: REFERENCE_COLORS[i % len(REFERENCE_COLORS)] for i, name in enumerate(names)}


def chart(frame: pd.DataFrame, x: str, x_title: str, color_field: str, color_title: str, conditions: list[str], height: int = 310) -> None:
    # Preserve every original observation. Never average across experimental conditions.
    f = frame.copy().dropna(subset=[x, "epsilon_static"])
    if f.empty:
        st.info("No records are available for the selected conditions.")
        return
    f["Reference"] = f.citation_display.fillna(f.source_name).fillna("Unspecified source")
    f["Source key"] = f.source_id.astype(str) + " | " + f["Reference"]
    f["Series"] = f.groupby(["Source key", "pressure_mpa", "data_kind", *conditions], dropna=False).ngroup().astype(str)
    f["Pressure (MPa)"] = f.pressure_mpa.map(sig3)
    f["Temperature (°C)"] = f.temperature_c.map(sig3)
    f["Dielectric constant"] = f.epsilon_static.map(sig3)
    if "x_component1" in f:
        f["Composition"] = f.x_component1.map(sig3)
    f["Color group"] = f[color_field].map(lambda value: sig3(value) if pd.notna(value) else "Unspecified") if color_field != "Reference" else f["Reference"]
    # Do not connect unknown-pressure groups or ambiguous repeat x values.
    ambiguous = f.duplicated(["Series", x], keep=False).groupby(f.Series).transform("any")
    f["Connect"] = (~ambiguous & f.pressure_mpa.notna() & f.source_id.notna() & f.data_kind.notna())
    for condition in conditions:
        f["Connect"] &= f[condition].notna()
    encoding = {"x": {"field": x, "type": "quantitative", "title": x_title, "axis": {"format": "~f"}, "scale": {"zero": False}},
                "y": {"field": "epsilon_static", "type": "quantitative", "title": "εs", "axis": {"format": "~f"}, "scale": {"zero": False, "padding": 14}},
                "color": {"field": "Color group", "type": "nominal", "title": color_title, "legend": {"orient": "bottom", "labelLimit": 180, "symbolLimit": 12}}}
    if color_field == "Reference":
        colors = reference_colors(frame)
        encoding["color"].update({"scale": {"domain": list(colors), "range": list(colors.values())}, "legend": None})
    tooltip = [{"field": k, "type": "nominal"} for k in ["Reference", "Temperature (°C)", "Pressure (MPa)", "Dielectric constant", "data_kind"] + (["Composition"] if "Composition" in f else [])]
    st.vega_lite_chart(f, {"layer": [
        {"mark": {"type": "point", "filled": True, "size": 40, "opacity": 0.85}, "encoding": {**encoding, "tooltip": tooltip}}],
        "height": height, "background": None, "config": {"view": {"stroke": None}, "axis": {"gridColor": "#e1e8f1", "labelColor": "#52627b", "titleColor": "#334866"}}}, use_container_width=True)
    if (~f.Connect).any():
        st.caption("Uncertain conditions or repeated coordinates are shown as points only.")


def summary_card(label, value, note=""):
    return f'<div class="summary"><div class="summary-label">{html.escape(label)}</div><div class="summary-value">{html.escape(str(value))}</div><div class="summary-note">{html.escape(note)}</div></div>'


def references_panel(records):
    panel_title("References")
    refs = reference_summary(records)
    colors = reference_colors(records)
    rows = []
    for _, row in refs.iterrows():
        color = colors[row["Reference"]]
        reference = html.escape(str(row["Reference"]))
        temperature = html.escape(str(row["Temperature range (°C)"]))
        rows.append(f'<tr><td><span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:{color};margin-right:8px"></span>{reference}</td><td>{temperature}</td><td>{int(row["Data points"])}</td></tr>')
    table = '<table class="references-table"><thead><tr><th>Reference</th><th>Temperature range (°C)</th><th>Data points</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table>'
    st.markdown('<div class="reference-scroll">' + table + '</div>', unsafe_allow_html=True)


def download_records(records, name, key):
    st.download_button("Download source data", records.to_csv(index=False).encode("utf-8-sig"), name, "text/csv", key=key, use_container_width=True)


BASIS_LABELS = {"mole_fraction": "Mole fraction", "mass_fraction": "Mass fraction", "volume_fraction": "Volume fraction", "molarity": "Molarity", "salt_molarity": "Salt molarity"}


def reference_summary(frame: pd.DataFrame) -> pd.DataFrame:
    if frame.empty:
        return pd.DataFrame(columns=["Reference", "Temperature range (°C)", "Data points"])
    source = frame.citation_display.fillna(frame.source_name).fillna("Unspecified source")
    data = frame.assign(Reference=source).groupby("Reference", dropna=False).agg(
        minimum=("temperature_c", "min"), maximum=("temperature_c", "max"), points=("epsilon_static", "size")).reset_index()
    data["Temperature range (°C)"] = data.apply(lambda r: f"{sig3(r.minimum)} – {sig3(r.maximum)}", axis=1)
    return data[["Reference", "Temperature range (°C)", "points"]].rename(columns={"points": "Data points"})


if not DB.exists():
    st.error("Database file not found: data/dielectric_static_only.db")
    st.stop()

items = all_compounds()
pages = ["Pure Components", "Binary Mixtures", "Data Overview", "Model Prediction"]
top_left, top_right = st.columns([2.7, 2.2])
with top_left:
    st.markdown('<div class="brand header-row">Static Dielectric Constant Database</div>', unsafe_allow_html=True)
with top_right:
    page = st.segmented_control("Navigation", pages, default="Pure Components", label_visibility="collapsed")
st.markdown('<div class="header-divider"></div>', unsafe_allow_html=True)

if page == "Pure Components":
    with st.container(border=True):
        st.markdown('<div class="query-label">Compound Search</div>', unsafe_allow_html=True)
        s1, s2 = st.columns([8, 1.25])
        text = s1.text_input("Compound Search", value="Methanol", placeholder="Compound name, CAS, or SMILES", label_visibility="collapsed")
        s2.button("Search", type="primary", use_container_width=True)
    fields = items[["name_en", "cas", "smiles"]].fillna("").astype(str)
    hits = items[fields.apply(lambda c: c.str.contains(text, case=False, regex=False)).any(axis=1)]
    if hits.empty:
        st.info("No matching compound was found.")
        st.stop()
    exact = hits[hits.name_en.fillna("").str.casefold() == text.strip().casefold()]
    chosen = exact.iloc[0] if not exact.empty else hits.iloc[0]
    if len(hits) > 1 and exact.empty:
        options = hits.index.tolist()
        default = options.index(chosen.name)
        chosen_index = st.selectbox("Compound", options, index=default, format_func=lambda i: f"{items.loc[i, 'name_en']} | {items.loc[i, 'cas'] or 'No CAS'}")
        chosen = items.loc[chosen_index]
    records = pure_records(int(chosen.id))
    valid = records.dropna(subset=["temperature_c", "epsilon_static"])
    nearest = valid.loc[(valid.temperature_c - 25).abs().idxmin()] if not valid.empty else None
    st.markdown(f'<div class="compound-card"><span class="compound-name">{html.escape(str(chosen.name_en))}</span><span class="header-meta">　 CAS: {html.escape(str(chosen.cas or "—"))}　 |　 Molecular formula: {html.escape(str(chosen.molecular_formula or "—"))}　 |　 SMILES: {html.escape(str(chosen.smiles or "—"))}</span></div>', unsafe_allow_html=True)
    cards = [
        metric("Molar mass", chosen.mass_g_mol, "g/mol"),
        metric("Dipole moment", chosen.dipole_moment_d, "D"),
        metric("Melting point", chosen.melting_point_c, "°C"),
        metric("Boiling point", chosen.boiling_point_c, "°C"),
        metric("Density", chosen.density_g_cm3, "g/cm³"),
        metric("Refractive index", chosen.refractive_index),
        metric("Molar volume", chosen.molar_volume_cm3_mol, "cm³/mol"),
        metric("Polarizability", chosen.polarizability_a3, "Å³"),
        metric("LogP", chosen.logp),
        metric("Polar surface area", chosen.polar_surface_area_a2, "Å²"),
        metric("H-bond acceptors", chosen.hbond_acceptors),
        metric("H-bond donors", chosen.hbond_donors),
    ]
    with st.container(border=True):
        panel_title("Basic Properties")
        st.markdown('<div class="basic-grid">' + ''.join(cards) + '</div>', unsafe_allow_html=True)
    eps = nearest.epsilon_static if nearest is not None else None
    ref_temp = nearest.temperature_c if nearest is not None else None
    tmin = records.temperature_c.min() if not records.empty else None
    tmax = records.temperature_c.max() if not records.empty else None
    chart_col, ref_col = st.columns([1, 1], gap="small")
    with chart_col:
        with st.container(border=True):
            s1, s2, s3, s4 = st.columns(4, gap="small")
            s1.markdown(summary_card("Static dielectric constant εs", sig3(eps), f"at {sig3(ref_temp)} °C" if pd.notna(ref_temp) else "No data"), unsafe_allow_html=True)
            s2.markdown(summary_card("Temperature range", f"{sig3(tmin)} – {sig3(tmax)} °C"), unsafe_allow_html=True)
            s3.markdown(summary_card("Data points", len(records)), unsafe_allow_html=True)
            with s4:
                download_records(records, "pure_temperature_dependence.csv", "pure_download")
            st.markdown('<div style="height: 18px"></div>', unsafe_allow_html=True)
            chart(records, "temperature_c", "Temperature (°C)", "Reference", "Reference", [], 300)
            panel_title("Temperature Dependence")
    with ref_col:
        with st.container(border=True):
            references_panel(records)

elif page == "Binary Mixtures":
    components = mixture_components()
    names = components.name_en.tolist()
    if not names:
        st.info("No binary mixture records are available.")
        st.stop()
    default_a = names.index("Methanol") if "Methanol" in names else 0
    default_b = names.index("Water") if "Water" in names else min(1, len(names)-1)
    controls, body = st.columns([2, 4], gap="small")
    with controls:
        with st.container(border=True):
            panel_title("Mixture Query")
            first_name = st.selectbox("Component 1", names, index=default_a)
            second_name = st.selectbox("Component 2", names, index=default_b)
            first_id = int(components.loc[components.name_en == first_name, "id"].iloc[0])
            second_id = int(components.loc[components.name_en == second_name, "id"].iloc[0])
            mix = mixture_records(first_id, second_id)
            available_basis = sorted(mix.composition_basis.dropna().unique().tolist())
            basis = st.selectbox("Composition basis", available_basis, format_func=lambda v: BASIS_LABELS.get(v, v.replace("_", " ").capitalize())) if available_basis else None
            if basis:
                mix = mix[mix.composition_basis == basis]
            if not mix.empty and mix.temperature_c.notna().any():
                low, high = float(mix.temperature_c.min()), float(mix.temperature_c.max())
                if low < high:
                    t_range = st.slider("Temperature range (°C)", low, high, (low, high))
                    mix = mix[mix.temperature_c.between(*t_range)]
                else:
                    st.caption(f"Temperature: {sig3(low)} °C")
    with body:
        if mix.empty:
            st.info("No mixture records match the selected conditions.")
        else:
            mix = mix.copy()
            direct = mix.component1_id == first_id
            mix["x_component1"] = mix.x1.where(direct, mix.x2)
            mix["x_component2"] = mix.x2.where(direct, mix.x1)
            basis_label = BASIS_LABELS.get(basis, basis or "Not specified")
            st.markdown(f'<div class="compound-card"><span class="compound-name">{html.escape(first_name)} – {html.escape(second_name)}</span><span class="header-meta">　 Composition basis: {html.escape(basis_label)}</span></div>', unsafe_allow_html=True)
            with st.container(border=True):
                panel_title("Static Dielectric Properties")
                cards = [summary_card("Data points", len(mix)), summary_card("Temperature range", f"{sig3(mix.temperature_c.min())} – {sig3(mix.temperature_c.max())} °C"),
                         summary_card("Composition range", f"{sig3(mix.x_component1.min())} – {sig3(mix.x_component1.max())}")]
                st.markdown('<div class="summary-grid">' + ''.join(cards) + '</div>', unsafe_allow_html=True)
            c1, c2 = st.columns(2, gap="small")
            with c1:
                with st.container(border=True, key="mixture_composition_panel"):
                    chart(mix, "x_component1", f"{basis_label} of {first_name}", "temperature_c", "Temperature (°C)", ["temperature_c"], 290)
                    label, button = st.columns([1.5, 1], vertical_alignment="center")
                    with label: panel_title("Composition Dependence")
                    with button: download_records(mix, "mixture_composition_dependence.csv", "mix_composition_download")
            with c2:
                with st.container(border=True, key="mixture_temperature_panel"):
                    chart(mix, "temperature_c", "Temperature (°C)", "x_component1", f"{basis_label} of {first_name}", ["x_component1", "x_component2"], 290)
                    label, button = st.columns([1.5, 1], vertical_alignment="center")
                    with label: panel_title("Temperature Dependence")
                    with button: download_records(mix, "mixture_temperature_dependence.csv", "mix_temperature_download")

elif page == "Data Overview":
    all_records = sql("SELECT sample_type,compound_id,component1_id,component2_id,temperature_c,epsilon_static,source_id FROM static_measurements")
    pure = all_records[all_records.sample_type == "pure"]
    mixtures = all_records[all_records.sample_type == "mixture"]
    systems = mixtures.apply(lambda r: tuple(sorted((r.component1_id, r.component2_id))), axis=1).nunique()
    sources = all_records.source_id.nunique()
    summary = [count_metric("Pure compounds", pure.compound_id.nunique()), count_metric("Binary mixture systems", systems), count_metric("Pure component records", len(pure)), count_metric("Mixture records", len(mixtures)), count_metric("References", sources)]
    with st.container(border=True):
        panel_title("Database Summary")
        st.markdown('<div class="overview-grid">' + ''.join(summary) + '</div>', unsafe_allow_html=True)
    coverage = pd.DataFrame({"Metric": ["Temperature range (°C)", "Static dielectric constant range", "Pure compounds with records", "Components represented in mixtures"], "Value": [f"{sig3(all_records.temperature_c.min())} – {sig3(all_records.temperature_c.max())}", f"{sig3(all_records.epsilon_static.min())} – {sig3(all_records.epsilon_static.max())}", str(pure.compound_id.nunique()), str(pd.concat([mixtures.component1_id, mixtures.component2_id]).nunique())]})
    with st.container(border=True):
        panel_title("Database Coverage")
        st.dataframe(coverage, use_container_width=True, hide_index=True, height=180)
    prop_cols = ["mass_g_mol", "dipole_moment_d", "melting_point_c", "boiling_point_c", "density_g_cm3", "refractive_index", "molar_volume_cm3_mol", "polarizability_a3", "logp", "polar_surface_area_a2", "hbond_acceptors", "hbond_donors"]
    pure_ids = pure.compound_id.dropna().unique().tolist()
    props = items[items.id.isin(pure_ids)]
    display_names = {"mass_g_mol": "Molar mass", "dipole_moment_d": "Dipole moment", "melting_point_c": "Melting point", "boiling_point_c": "Boiling point", "density_g_cm3": "Density", "refractive_index": "Refractive index", "molar_volume_cm3_mol": "Molar volume", "polarizability_a3": "Polarizability", "logp": "LogP", "polar_surface_area_a2": "Polar surface area", "hbond_acceptors": "H-bond acceptors", "hbond_donors": "H-bond donors"}
    complete = pd.DataFrame({"Property": [display_names[c] for c in prop_cols], "Available compounds": [int(props[c].notna().sum()) for c in prop_cols], "Coverage (%)": [float(props[c].notna().mean() * 100) for c in prop_cols]})
    with st.container(border=True):
        panel_title("Basic Property Completeness")
        st.dataframe(complete.style.format({"Coverage (%)": "{:.3f}"}), use_container_width=True, hide_index=True, height=430)

else:
    with st.container(border=True):
        panel_title("Model Prediction")
        st.markdown('<div class="blank"></div>', unsafe_allow_html=True)
