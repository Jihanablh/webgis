"""
styles.py — Custom CSS & Styling constants for the Jogja WebGIS Dashboard.
"""

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

/* ── Global ──────────────────────────────────────── */
html, body, .stApp {
    font-family: 'Plus Jakarta Sans', sans-serif;
}
.stApp {
    background: linear-gradient(135deg, #0f0c29 0%, #1a1a3e 40%, #24243e 100%);
}

/* ── Sidebar ─────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1e1b4b 0%, #0f172a 100%);
    border-right: 1px solid rgba(139,92,246,0.2);
}
section[data-testid="stSidebar"] .stMarkdown h1,
section[data-testid="stSidebar"] .stMarkdown h2,
section[data-testid="stSidebar"] .stMarkdown h3 {
    color: #e0e7ff !important;
}
section[data-testid="stSidebar"] .stMarkdown p,
section[data-testid="stSidebar"] .stMarkdown li,
section[data-testid="stSidebar"] label {
    color: #c7d2fe !important;
}
section[data-testid="stSidebar"] hr {
    border-color: rgba(139,92,246,0.3);
}

/* ── Metric cards ────────────────────────────────── */
div[data-testid="stMetric"] {
    background: linear-gradient(135deg, rgba(99,102,241,0.15), rgba(139,92,246,0.08));
    border: 1px solid rgba(139,92,246,0.25);
    border-radius: 16px;
    padding: 18px 20px;
    backdrop-filter: blur(10px);
}
div[data-testid="stMetric"] label {
    color: #a5b4fc !important;
    font-weight: 600;
    letter-spacing: 0.5px;
    text-transform: uppercase;
    font-size: 0.72rem !important;
}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #e0e7ff !important;
    font-weight: 800;
    font-size: 1.7rem !important;
}

/* ── Tab styling ─────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: rgba(15,23,42,0.5);
    border-radius: 12px;
    padding: 4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 10px;
    color: #94a3b8 !important;
    font-weight: 600;
    padding: 8px 20px;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: white !important;
}

/* ── Main header ─────────────────────────────────── */
.main-header {
    background: linear-gradient(135deg, rgba(99,102,241,0.12), rgba(139,92,246,0.06));
    border: 1px solid rgba(139,92,246,0.2);
    border-radius: 20px;
    padding: 28px 36px;
    margin-bottom: 24px;
    backdrop-filter: blur(12px);
}
.main-header h1 {
    background: linear-gradient(135deg, #818cf8, #c084fc);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 2rem;
    font-weight: 800;
    margin: 0;
}
.main-header p {
    color: #94a3b8;
    font-size: 0.95rem;
    margin: 6px 0 0 0;
}

/* ── Info boxes ──────────────────────────────────── */
.info-box {
    background: linear-gradient(135deg, rgba(16,185,129,0.1), rgba(52,211,153,0.05));
    border: 1px solid rgba(52,211,153,0.25);
    border-radius: 14px;
    padding: 16px 20px;
    color: #a7f3d0;
    font-size: 0.88rem;
    line-height: 1.5;
    margin: 12px 0;
}
.info-box strong { color: #6ee7b7; }

/* ── Legend ───────────────────────────────────────── */
.legend-box {
    background: rgba(15,23,42,0.7);
    border: 1px solid rgba(139,92,246,0.2);
    border-radius: 12px;
    padding: 14px 18px;
    color: #cbd5e1;
    font-size: 0.82rem;
}
.legend-item { display: flex; align-items: center; gap: 8px; margin: 5px 0; }
.legend-dot {
    width: 12px; height: 12px;
    border-radius: 50%;
    display: inline-block;
    flex-shrink: 0;
}

/* ── Checkbox & Radio styling ────────────────────── */
.stCheckbox label span, .stRadio label span {
    color: #c7d2fe !important;
}

/* ── Hide default Streamlit branding ─────────────── */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* ── Scrollbar ───────────────────────────────────── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #1e1b4b; }
::-webkit-scrollbar-thumb { background: #6366f1; border-radius: 8px; }
</style>
"""

# ── Color palette ──────────────────────────────────────────────────────────
COLORS = {
    "kampus_icon": "purple",
    "halte_icon": "blue",
    "boundary_line": "#8b5cf6",
    "boundary_fill": "#6366f1",
    "buffer_line": "#10b981",
    "buffer_fill": "#34d399",
    "road_line": "#fbbf24",
    "residential_fill": "#f97316",
    "heatmap_gradient": {0.2: '#2563eb', 0.4: '#7c3aed', 0.6: '#db2777', 0.8: '#f97316', 1.0: '#ef4444'},
}
