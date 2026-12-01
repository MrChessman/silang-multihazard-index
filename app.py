import os
import streamlit as st
import pandas as pd
import numpy as np
import joblib
import folium
from streamlit_folium import st_folium
import altair as alt

os.makedirs(".streamlit", exist_ok=True)
config_path = os.path.join(".streamlit", "config.toml")
if not os.path.exists(config_path):
    with open(config_path, "w") as f:
        f.write('[theme]\nbase="light"\nbackgroundColor="#F4F1EA"\nsecondaryBackgroundColor="#EAE5DA"\ntextColor="#14191F"\n')

st.set_page_config(
    page_title="SILANG MULTI-HAZARD SPATIAL INDEX",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- EDITORIAL CARTOGRAPHIC DESIGN SYSTEM ---
st.markdown("""
<style>
    :root {
        --bg-paper: #F4F1EA;
        --bg-surface: #EAE5DA;
        --bg-card: #FFFFFF;
        --ink-primary: #14191F;
        --ink-secondary: #3E4651;
        --ink-muted: #5F6772;
        --rule-hairline: #CBC4B6;
        --font-sans: 'Segoe UI', system-ui, -apple-system, BlinkMacSystemFont, sans-serif;
        --font-mono: 'Cascadia Code', 'Consolas', ui-monospace, monospace;
    }

    html, body, .stApp, [class*="css"] {
        font-family: var(--font-sans) !important;
        color: var(--ink-primary) !important;
        background-color: var(--bg-paper) !important;
    }

    .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1420px !important;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Full-Screen Blocking Loader ONLY on Actual Click / Scenario Change */
    div[data-testid="stStatusWidget"] {
        position: fixed !important;
        inset: 0 !important;
        width: 100vw !important;
        height: 100vh !important;
        background: rgba(244, 241, 234, 0.86) !important;
        backdrop-filter: blur(4px) !important;
        z-index: 999999 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        pointer-events: all !important;
    }
    div[data-testid="stStatusWidget"]::after {
        content: "ANALYZING COORDINATE RISK...";
        font-family: var(--font-mono) !important;
        font-size: 0.85rem !important;
        font-weight: 600 !important;
        letter-spacing: 0.14em !important;
        color: #14191F !important;
        padding: 18px 28px !important;
        background: #FFFFFF !important;
        border: 1.5px solid #14191F !important;
        box-shadow: 6px 6px 0px #14191F !important;
        animation: pulseLoader 1.1s infinite ease-in-out;
    }
    div[data-testid="stStatusWidget"] > div {
        display: none !important;
    }

    @keyframes pulseLoader {
        0%, 100% { transform: scale(1); opacity: 1; }
        50% { transform: scale(0.985); opacity: 0.72; }
    }

    /* Masthead */
    .masthead {
        border-top: 2px solid var(--ink-primary);
        border-bottom: 1px solid var(--rule-hairline);
        padding: 14px 0 12px 0;
        margin-bottom: 16px;
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
        flex-wrap: wrap;
        gap: 12px;
    }
    .masthead-kicker {
        font-family: var(--font-mono) !important;
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.11em;
        text-transform: uppercase;
        color: var(--ink-secondary) !important;
        margin-bottom: 4px;
    }
    .masthead-title {
        font-family: var(--font-sans) !important;
        font-size: 1.9rem !important;
        font-weight: 700 !important;
        line-height: 1.15 !important;
        letter-spacing: -0.025em !important;
        color: #14191F !important;
        margin: 0 !important;
    }
    .masthead-meta {
        font-family: var(--font-mono) !important;
        font-size: 0.74rem;
        line-height: 1.5;
        color: var(--ink-secondary) !important;
        text-align: right;
    }

    /* Unified Telemetry Strip */
    .telemetry-strip {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        border: 1px solid var(--rule-hairline);
        margin-bottom: 20px;
        background: var(--bg-surface);
    }
    .tele-cell {
        padding: 11px 16px;
        border-right: 1px solid var(--rule-hairline);
    }
    .tele-cell:last-child {
        border-right: none;
    }
    .tele-label {
        font-family: var(--font-mono) !important;
        font-size: 0.68rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: var(--ink-muted) !important;
    }
    .tele-num {
        font-family: var(--font-mono) !important;
        font-variant-numeric: tabular-nums;
        font-size: 1.42rem;
        font-weight: 700;
        color: var(--ink-primary);
        line-height: 1.25;
        margin: 2px 0;
    }
    .tele-sub {
        font-size: 0.76rem;
        color: var(--ink-secondary) !important;
    }

    /* Section Overlines */
    .sec-overline {
        font-family: var(--font-mono) !important;
        font-size: 0.73rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        color: var(--ink-primary) !important;
        border-bottom: 1.5px solid var(--ink-primary);
        padding-bottom: 6px;
        margin-bottom: 12px;
    }

    .control-caption {
        font-family: var(--font-mono) !important;
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        color: var(--ink-muted) !important;
        margin-bottom: 5px;
    }

    /* Sample Location Pill Selectors */
    div[data-testid="stRadio"] > div {
        flex-direction: row !important;
        gap: 7px !important;
        flex-wrap: wrap !important;
    }
    div[data-testid="stRadio"] label {
        background: #FFFFFF !important;
        border: 1px solid var(--rule-hairline) !important;
        padding: 5px 11px !important;
        border-radius: 0px !important;
        font-size: 0.8rem !important;
        font-weight: 600 !important;
        color: var(--ink-primary) !important;
        cursor: pointer !important;
    }
    div[data-testid="stRadio"] label:hover {
        border-color: var(--ink-primary) !important;
        background: var(--bg-surface) !important;
    }

    /* Clean Map Toggles Styling */
    div[data-testid="stToggle"] label,
    div[data-testid="stToggle"] label p {
        color: var(--ink-primary) !important;
        font-size: 0.84rem !important;
        font-weight: 600 !important;
    }

    .legend-strip {
        display: flex;
        align-items: center;
        gap: 16px;
        flex-wrap: wrap;
        padding: 8px 12px;
        background: var(--bg-surface);
        border: 1px solid var(--rule-hairline);
        border-bottom: none;
        font-family: var(--font-mono) !important;
        font-size: 0.72rem;
        color: var(--ink-primary) !important;
        margin-top: 8px;
    }
    .legend-item {
        display: inline-flex;
        align-items: center;
        gap: 6px;
    }
    .swatch {
        width: 11px;
        height: 11px;
        border-radius: 50%;
        display: inline-block;
        border: 1px solid rgba(0,0,0,0.25);
    }

    /* Verdict Ledger */
    .verdict-ledger {
        background: #FFFFFF;
        border: 1px solid var(--ink-primary);
        padding: 18px 20px;
        margin-bottom: 12px;
    }
    .verdict-coord {
        font-family: var(--font-mono) !important;
        font-size: 0.74rem;
        font-weight: 600;
        color: var(--ink-secondary) !important;
        letter-spacing: 0.04em;
        margin-bottom: 4px;
    }
    .verdict-heading {
        font-family: var(--font-sans) !important;
        font-size: 1.7rem !important;
        font-weight: 700 !important;
        line-height: 1.15 !important;
        letter-spacing: -0.02em !important;
        margin: 0 0 12px 0 !important;
    }

    .verdict-stat-row {
        display: grid;
        grid-template-columns: 1fr 1fr 1.35fr;
        border-top: 1px solid var(--rule-hairline);
        border-bottom: 1px solid var(--rule-hairline);
        padding: 10px 0;
        margin-bottom: 12px;
        gap: 12px;
    }
    .v-stat-label {
        font-family: var(--font-mono) !important;
        font-size: 0.66rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        color: var(--ink-muted) !important;
        margin-bottom: 2px;
    }
    .v-stat-val {
        font-family: var(--font-mono) !important;
        font-size: 0.92rem;
        font-weight: 700;
        color: var(--ink-primary) !important;
    }
    .verdict-copy {
        font-size: 0.89rem;
        line-height: 1.55;
        color: var(--ink-secondary) !important;
        margin: 0;
    }

    /* Out-of-Boundary Warning Box */
    .oob-banner {
        background: #EAE5DA;
        border: 1.5px solid #4B5563;
        border-left: 5px solid #4B5563;
        padding: 14px 16px;
        margin-bottom: 12px;
        font-size: 0.86rem;
        line-height: 1.55;
        color: #14191F !important;
    }

    /* Flood vs Landslide Driver Matrix */
    .driver-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        border: 1px solid var(--ink-primary);
        background: #FFFFFF;
        margin-bottom: 12px;
    }
    .driver-cell {
        padding: 13px 16px;
        border-right: 1px solid var(--rule-hairline);
    }
    .driver-cell:last-child {
        border-right: none;
    }
    .driver-title {
        font-family: var(--font-mono) !important;
        font-size: 0.69rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: var(--ink-muted) !important;
    }
    .driver-pct {
        font-family: var(--font-mono) !important;
        font-variant-numeric: tabular-nums;
        font-size: 1.35rem;
        font-weight: 700;
        color: var(--ink-primary) !important;
        margin: 3px 0 6px 0;
    }
    .driver-breakdown {
        font-size: 0.8rem;
        color: var(--ink-secondary) !important;
        line-height: 1.55;
    }

    .ref-row {
        background: var(--bg-surface);
        border-left: 3px solid var(--ink-primary);
        padding: 10px 14px;
        font-size: 0.84rem;
        line-height: 1.5;
        color: var(--ink-primary) !important;
        margin-bottom: 12px;
    }
    .mono-num {
        font-family: var(--font-mono) !important;
        font-weight: 600;
    }

    div[data-testid="stExpander"],
    div[data-testid="stExpander"] details {
        background-color: #FFFFFF !important;
        border: 1px solid var(--ink-primary) !important;
        border-radius: 0px !important;
        color: var(--ink-primary) !important;
    }
    div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] summary:hover,
    div[data-testid="stExpander"] summary:focus {
        background-color: #FFFFFF !important;
        color: var(--ink-primary) !important;
        font-weight: 600 !important;
        font-size: 0.85rem !important;
    }
    div[data-testid="stExpander"] summary p,
    div[data-testid="stExpander"] summary span {
        color: var(--ink-primary) !important;
    }
    div[data-testid="stExpander"] svg {
        fill: var(--ink-primary) !important;
        color: var(--ink-primary) !important;
    }
    .ledger-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.81rem;
        margin-top: 8px;
        background: #FFFFFF;
        color: #14191F;
    }
    .ledger-table th {
        text-align: left;
        font-family: var(--font-mono);
        font-size: 0.71rem;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        padding: 7px 10px;
        background: #EAE5DA;
        border-bottom: 1px solid #14191F;
        color: #14191F;
    }
    .ledger-table td {
        padding: 6px 10px;
        border-bottom: 1px solid #E2DDD2;
        color: #14191F;
    }
    .ledger-table td.val {
        font-family: var(--font-mono);
        font-weight: 600;
        text-align: right;
    }
</style>
""", unsafe_allow_html=True)

# --- 1. CACHE MODEL & DATASET ---
@st.cache_resource
def load_assets():
    model = joblib.load("silang_rf_multihazard_model.pkl")
    grid = pd.read_csv("Silang_MultiHazard_Predictions.csv")
    return model, grid

@st.cache_data
def get_grid_tuples(_grid_df: pd.DataFrame):
    palette = {0: "#1F6E58", 1: "#B5851D", 2: "#C85A17", 3: "#A62626"}
    return [
        (float(la), float(lo), palette[int(rc)])
        for la, lo, rc in zip(_grid_df["latitude"], _grid_df["longitude"], _grid_df["predicted_risk_class"])
    ]

model, grid = load_assets()
grid_points = get_grid_tuples(grid)

LON_MIN, LON_MAX = 120.9234255, 121.0554255
LAT_MIN, LAT_MAX = 14.1334592, 14.2834592
POB_LON, POB_LAT = 120.975, 14.2285
CEN_LON, CEN_LAT = 120.98590326, 14.21304169

# ~220m grid spacing -> anything >250m from the nearest surveyed point is outside Silang's survey grid
BOUNDARY_THRESHOLD_METERS = 250.0

RISK_PALETTE = {
    0: {
        "title": "Safe / Minimal Risk",
        "hex": "#1F6E58",
        "advisory": "Low historical flood and landslide susceptibility across return periods. Standard municipal drainage maintenance applies."
    },
    1: {
        "title": "Low Risk",
        "hex": "#B5851D",
        "advisory": "Minor localized surface runoff or gentle slope exposure during heavy rainfall. Keep street waterways unobstructed."
    },
    2: {
        "title": "Moderate Risk",
        "hex": "#C85A17",
        "advisory": "Significant flood return exposure or slope sensitivity. Drainage reinforcement and active storm monitoring advised."
    },
    3: {
        "title": "High Risk",
        "hex": "#A62626",
        "advisory": "Critical multi-hazard hotspot prone to severe flooding or slope instability. Prioritize early evacuation and structural mitigation."
    }
}

SEVERITY_TEXT = {0: "None", 1: "Low", 2: "Moderate", 3: "High"}

def engineer_features(lon: float, lat: float) -> pd.DataFrame:
    lon_norm = (lon - LON_MIN) / (LON_MAX - LON_MIN)
    lat_norm = (lat - LAT_MIN) / (LAT_MAX - LAT_MIN)
    dist_poblacion = np.sqrt((lon - POB_LON) ** 2 + (lat - POB_LAT) ** 2)
    dist_centroid = np.sqrt((lon - CEN_LON) ** 2 + (lat - CEN_LAT) ** 2)
    ridge_gradient = lat_norm - lon_norm
    coord_interaction = lon_norm * lat_norm

    return pd.DataFrame([{
        "longitude": lon,
        "latitude": lat,
        "lon_norm": lon_norm,
        "lat_norm": lat_norm,
        "dist_poblacion": dist_poblacion,
        "dist_centroid": dist_centroid,
        "ridge_gradient": ridge_gradient,
        "coord_interaction": coord_interaction
    }])

def compute_hazard_drivers(lon: float, lat: float, grid_df: pd.DataFrame):
    dists = np.sqrt((grid_df["longitude"] - lon) ** 2 + (grid_df["latitude"] - lat) ** 2)
    nearest_idx = dists.idxmin()
    nearest_row = grid_df.loc[nearest_idx]
    dist_m = float(dists.loc[nearest_idx] * 111000.0)

    k_idx = dists.nsmallest(8).index
    sub = grid_df.loc[k_idx]
    w = 1.0 / (dists.loc[k_idx].to_numpy() + 1e-5)
    w = w / w.sum()

    has_flood = ((sub["flood_5yr"] > 0) | (sub["flood_25yr"] > 0) | (sub["flood_100yr"] > 0)).astype(float).to_numpy()
    has_landslide = (sub["landslide_hazard"] > 0).astype(float).to_numpy()

    flood_pct = float(np.dot(w, has_flood) * 100.0)
    landslide_pct = float(np.dot(w, has_landslide) * 100.0)

    if flood_pct >= 35 and landslide_pct >= 35:
        driver_tag = "Flood + Landslide"
    elif flood_pct > landslide_pct and flood_pct >= 20:
        driver_tag = "Flood Corridor"
    elif landslide_pct > flood_pct and landslide_pct >= 20:
        driver_tag = "Landslide Slope"
    else:
        driver_tag = "Minimal Exposure"

    return nearest_row, dist_m, flood_pct, landslide_pct, driver_tag

# --- 2. MASTHEAD & TELEMETRY ---
st.markdown("""
<div class="masthead">
    <div>
        <div class="masthead-kicker">Municipality of Silang, Cavite &middot; Geospatial Risk Assessment</div>
        <h1 class="masthead-title">Silang Multi-Hazard Spatial Index</h1>
    </div>
    <div class="masthead-meta">
        RESOLUTION: ~220M GRID (2,855 ZONES)<br>
        CLASSIFIER: RANDOM FOREST (BALANCED WEIGHTS)
    </div>
</div>

<div class="telemetry-strip">
    <div class="tele-cell">
        <div class="tele-label">Surveyed Grid</div>
        <div class="tele-num">2,855</div>
        <div class="tele-sub">Municipal spatial cells</div>
    </div>
    <div class="tele-cell">
        <div class="tele-label">Exposed Terrain</div>
        <div class="tele-num" style="color:#C85A17;">26.9%</div>
        <div class="tele-sub">769 flood or landslide zones</div>
    </div>
    <div class="tele-cell">
        <div class="tele-label">Training Accuracy</div>
        <div class="tele-num">86.7%</div>
        <div class="tele-sub">Spatial CV: 51.5%</div>
    </div>
    <div class="tele-cell">
        <div class="tele-label">High-Risk Recall</div>
        <div class="tele-num" style="color:#1F6E58;">100.0%</div>
        <div class="tele-sub">120 of 120 (training data)</div>
    </div>
</div>
""", unsafe_allow_html=True)

# --- 3. DESCRIPTIVE SAMPLE LOCATIONS & CLICK-ONLY LISTENER ---
sectors = {
    "Biga · Northern Safe Zone": (14.255459, 120.975426),
    "Inchican · Eastern Plateau": (14.235459, 121.035426),
    "Tartaria · Moderate Landslide Zone": (14.185459, 121.005426),
    "Lalaan · Southern Upland Slope": (14.155459, 120.955426),
    "Luksuhin · Western Corridor": (14.215459, 120.937426),
    "NW Sector · High-Risk Hotspot": (14.239459, 120.929425),
}

if "pin_lat" not in st.session_state:
    st.session_state.pin_lat, st.session_state.pin_lon = sectors["Biga · Northern Safe Zone"]
    st.session_state.active_label = "Biga · Northern Safe Zone"

def on_sector_change():
    chosen = st.session_state.sector_radio
    st.session_state.pin_lat, st.session_state.pin_lon = sectors[chosen]
    st.session_state.active_label = chosen

def on_map_click():
    map_state = st.session_state.get("silang_editorial_map")
    if map_state and map_state.get("last_clicked"):
        st.session_state.pin_lat = round(float(map_state["last_clicked"]["lat"]), 6)
        st.session_state.pin_lon = round(float(map_state["last_clicked"]["lng"]), 6)
        st.session_state.active_label = "Custom Clicked Coordinate"

# --- 4. MAIN TWO-COLUMN EDITORIAL WORKSPACE ---
col_map, col_diag = st.columns([1.25, 1], gap="large")

with col_map:
    st.markdown('<div class="sec-overline">01 / Interactive Spatial Explorer &mdash; Click Any Point to Center &amp; Inspect</div>', unsafe_allow_html=True)

    st.markdown('<div class="control-caption">Sample Locations Across Silang (Select a Preset or Click Directly on Map):</div>', unsafe_allow_html=True)
    st.radio(
        "Sample Locations Across Silang",
        list(sectors.keys()),
        key="sector_radio",
        on_change=on_sector_change,
        horizontal=True,
        label_visibility="collapsed"
    )

    st.markdown('<div class="control-caption" style="margin-top:8px;">Map Display Toggles:</div>', unsafe_allow_html=True)
    t1, t2 = st.columns([1, 1.2])
    with t1:
        use_satellite = st.toggle("Satellite View (Off = Street Map)", value=False)
    with t2:
        show_grid = st.toggle("Show 220m Risk Grid Overlay", value=True)

    st.markdown("""
    <div class="legend-strip">
        <span style="font-weight:700;">GRID LEGEND:</span>
        <span class="legend-item"><span class="swatch" style="background:#1F6E58;"></span>Safe (0)</span>
        <span class="legend-item"><span class="swatch" style="background:#B5851D;"></span>Low (1)</span>
        <span class="legend-item"><span class="swatch" style="background:#C85A17;"></span>Moderate (2)</span>
        <span class="legend-item"><span class="swatch" style="background:#A62626;"></span>High (3)</span>
    </div>
    """, unsafe_allow_html=True)

    if not use_satellite:
        m = folium.Map(
            location=[st.session_state.pin_lat, st.session_state.pin_lon],
            zoom_start=13,
            tiles="OpenStreetMap",
            prefer_canvas=True
        )
    else:
        m = folium.Map(
            location=[st.session_state.pin_lat, st.session_state.pin_lon],
            zoom_start=13,
            tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            attr="Esri",
            prefer_canvas=True
        )

    if show_grid:
        fg = folium.FeatureGroup(name="Silang 220m Hazard Grid")
        for la, lo, color_hex in grid_points:
            folium.CircleMarker(
                location=(la, lo),
                radius=6,
                color="#FFFFFF",
                weight=0.7,
                fill=True,
                fill_color=color_hex,
                fill_opacity=0.72,
                interactive=False
            ).add_to(fg)
        fg.add_to(m)

    folium.Marker(
        location=[st.session_state.pin_lat, st.session_state.pin_lon],
        tooltip=f"{st.session_state.pin_lat:.5f} N, {st.session_state.pin_lon:.5f} E",
        icon=folium.DivIcon(html="""
            <div style="
                width: 22px; height: 22px;
                background: #14191F;
                border: 3px solid #FFFFFF;
                border-radius: 50%;
                box-shadow: 0 2px 10px rgba(0,0,0,0.55);
                transform: translate(-11px, -11px);
            "></div>
        """)
    ).add_to(m)

    st_folium(
        m,
        height=465,
        width="stretch",
        key="silang_editorial_map",
        on_change=on_map_click,
        returned_objects=["last_clicked"]
    )

with col_diag:
    st.markdown('<div class="sec-overline">02 / Site Risk Diagnosis</div>', unsafe_allow_html=True)

    active_lat = st.session_state.pin_lat
    active_lon = st.session_state.pin_lon

    features_df = engineer_features(active_lon, active_lat)
    nearest, dist_m, flood_pct, landslide_pct, driver_tag = compute_hazard_drivers(active_lon, active_lat, grid)
    is_outside_silang = dist_m > BOUNDARY_THRESHOLD_METERS

    if is_outside_silang:
        # --- OUT-OF-BOUNDARY / NO HISTORICAL DATA FLAG ---
        st.markdown(f"""
        <div class="verdict-ledger" style="border-top: 5px solid #4B5563;">
            <div class="verdict-coord">OUTSIDE SILANG BOUNDARY &nbsp;|&nbsp; {active_lat:.5f}°N, {active_lon:.5f}°E</div>
            <h2 class="verdict-heading" style="color: #374151;">No Historical Data Found</h2>
            <div class="verdict-stat-row">
                <div>
                    <div class="v-stat-label">Coverage Status</div>
                    <div class="v-stat-val" style="color:#A62626;">Out of Scope</div>
                </div>
                <div>
                    <div class="v-stat-label">Grid Offset</div>
                    <div class="v-stat-val">{dist_m:.0f} meters</div>
                </div>
                <div>
                    <div class="v-stat-label">Jurisdiction</div>
                    <div class="v-stat-val">Outside Silang</div>
                </div>
            </div>
            <p class="verdict-copy">
                This coordinate lies <strong>{dist_m:.0f} meters</strong> beyond Silang's ~220m Project NOAH surveyed boundary. 
                Inference is suppressed to prevent spatial extrapolation outside the municipality.
            </p>
        </div>

        <div class="driver-grid">
            <div class="driver-cell">
                <div class="driver-title">Local Flood Exposure</div>
                <div class="driver-pct" style="color:#6B7280;">No Data</div>
                <div class="driver-breakdown">Outside municipal flood survey grid</div>
            </div>
            <div class="driver-cell">
                <div class="driver-title">Local Landslide Exposure</div>
                <div class="driver-pct" style="color:#6B7280;">No Data</div>
                <div class="driver-breakdown">Outside municipal landslide survey grid</div>
            </div>
        </div>

        <div class="oob-banner">
            <strong>Boundary Flag Active:</strong> Select any colored 220m grid dot inside Silang or choose one of the 6 municipal sample presets on the left to inspect verified hazard data.
        </div>
        """, unsafe_allow_html=True)

    else:
        # --- IN-BOUNDARY SILANG PREDICTION & DIAGNOSIS ---
        loc_header = st.session_state.active_label.upper()
        pred_class = int(model.predict(features_df)[0])
        probs = model.predict_proba(features_df)[0]
        confidence = float(probs[pred_class] * 100)
        severity_score = float(np.dot(probs, [0, 1, 2, 3]))
        hist_title = RISK_PALETTE[int(nearest["risk_class"])]["title"]
        cfg = RISK_PALETTE[pred_class]

        st.markdown(f"""
        <div class="verdict-ledger" style="border-top: 5px solid {cfg['hex']};">
            <div class="verdict-coord">{loc_header} &nbsp;|&nbsp; {active_lat:.5f}°N, {active_lon:.5f}°E</div>
            <h2 class="verdict-heading" style="color: {cfg['hex']};">{cfg['title']}</h2>
            <div class="verdict-stat-row">
                <div>
                    <div class="v-stat-label">Model Confidence</div>
                    <div class="v-stat-val">{confidence:.1f}%</div>
                </div>
                <div>
                    <div class="v-stat-label">Risk Index (0–3)</div>
                    <div class="v-stat-val">{severity_score:.2f} / 3.00</div>
                </div>
                <div>
                    <div class="v-stat-label">Primary Threat</div>
                    <div class="v-stat-val">{driver_tag}</div>
                </div>
            </div>
            <p class="verdict-copy">{cfg['advisory']}</p>
        </div>
        """, unsafe_allow_html=True)

        f5 = SEVERITY_TEXT.get(int(nearest["flood_5yr"]), "None")
        f25 = SEVERITY_TEXT.get(int(nearest["flood_25yr"]), "None")
        f100 = SEVERITY_TEXT.get(int(nearest["flood_100yr"]), "None")
        ls_txt = SEVERITY_TEXT.get(int(nearest["landslide_hazard"]), "None")

        st.markdown(f"""
        <div class="driver-grid">
            <div class="driver-cell">
                <div class="driver-title">Local Flood Exposure</div>
                <div class="driver-pct" style="color:{'#C85A17' if flood_pct >= 25 else '#14191F'};">{flood_pct:.1f}%</div>
                <div class="driver-breakdown">
                    <b>5-Year Rain:</b> {f5} &middot; <b>25-Year:</b> {f25}<br>
                    <b>100-Year Extreme Storm:</b> {f100}
                </div>
            </div>
            <div class="driver-cell">
                <div class="driver-title">Local Landslide Exposure</div>
                <div class="driver-pct" style="color:{'#A62626' if landslide_pct >= 25 else '#14191F'};">{landslide_pct:.1f}%</div>
                <div class="driver-breakdown">
                    <b>Slope Susceptibility:</b> {ls_txt}<br>
                    Based on Project NOAH terrain layer
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="ref-row">
            <strong>Historical Survey Alignment:</strong> Closest Project NOAH grid point lies <span class="mono-num">{dist_m:.0f} meters</span> from this pin and is recorded as <strong>{hist_title}</strong>.
        </div>
        """, unsafe_allow_html=True)

        chart_df = pd.DataFrame({
            "Class": ["Safe", "Low", "Moderate", "High"],
            "Probability": np.round(probs * 100, 1),
            "Label": [f"{p:.1f}%" for p in np.round(probs * 100, 1)],
            "Hex": ["#1F6E58", "#B5851D", "#C85A17", "#A62626"]
        })

        base_chart = alt.Chart(chart_df).encode(
            x=alt.X(
                "Class:N",
                sort=["Safe", "Low", "Moderate", "High"],
                title=None,
                axis=alt.Axis(
                    labelColor="#14191F",
                    labelAngle=0,
                    labelFont="Segoe UI",
                    labelFontWeight="bold",
                    labelFontSize=12,
                    domainColor="#14191F",
                    tickColor="#14191F"
                )
            ),
            y=alt.Y(
                "Probability:Q",
                scale=alt.Scale(domain=[0, 108]),
                title="Class Likelihood (%)",
                axis=alt.Axis(
                    labelColor="#3E4651",
                    labelFont="Consolas",
                    titleColor="#3E4651",
                    titleFont="Segoe UI",
                    gridColor="#DFD9CE"
                )
            )
        )

        bars = base_chart.mark_bar(size=44).encode(
            color=alt.Color("Hex:N", scale=None),
            tooltip=["Class", "Probability"]
        )

        labels = base_chart.mark_text(
            dy=-7,
            font="Consolas",
            fontSize=11,
            fontWeight="bold",
            color="#14191F"
        ).encode(text="Label:N")

        final_chart = (bars + labels).properties(height=185).configure_view(strokeWidth=0).configure(background="#F4F1EA")
        st.altair_chart(final_chart, width="stretch")

    with st.expander("Underlying Spatial Features & Historical Layers"):
        feat_rows = "".join([
            f"<tr><td>{col}</td><td class='val'>{val:.6f}</td></tr>"
            for col, val in features_df.iloc[0].items()
        ])
        st.markdown(f"""
        <table class="ledger-table">
            <thead>
                <tr><th>Engineered Spatial Feature</th><th style="text-align:right;">Computed Value</th></tr>
            </thead>
            <tbody>{feat_rows}</tbody>
        </table>
        """, unsafe_allow_html=True)