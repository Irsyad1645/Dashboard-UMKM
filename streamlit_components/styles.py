"""Botanical Pine & Warm Marigold styling and HTML UI component helpers."""
from __future__ import annotations

import html
import streamlit as st

from streamlit_components.state import format_compact_rp, format_rupiah

ICONS = {
    "bep": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5" fill="currentColor" stroke="none"/></svg>',
    "websites": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="6" rx="2"/><rect x="3" y="14" width="18" height="6" rx="2"/><line x1="7" y1="7" x2="7.01" y2="7"/><line x1="7" y1="17" x2="7.01" y2="17"/></svg>',
    "wallet": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 7V5a2 2 0 0 0-2-2H5a2 2 0 0 0 0 4h14a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5"/><path d="M16 14h2"/></svg>',
    "trend": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 17 9 11 13 15 21 7"/><polyline points="15 7 21 7 21 13"/></svg>',
    "overdue": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>',
    "churn_shield": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>',
    "receipt": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1Z"/><line x1="8" y1="8" x2="16" y2="8"/><line x1="8" y1="12" x2="16" y2="12"/><line x1="8" y1="16" x2="13" y2="16"/></svg>',
    "gauge": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 14l4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/></svg>',
    "alert_tri": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0Z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
    "clock": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><polyline points="12 7 12 12 15.5 14"/></svg>',
    "user_x": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="8.5" cy="7" r="4"/><line x1="18" y1="8" x2="23" y2="13"/><line x1="23" y1="8" x2="18" y2="13"/></svg>',
    "users": '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
}


def esc(val: object) -> str:
    return html.escape(str(val), quote=True)


def render_html(markup: str) -> None:
    cleaned = "\n".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def inject_styles(dark_mode: bool = False) -> None:
    if dark_mode:
        theme_vars = """
        --canvas: #0d1310;
        --header-bg: rgba(13, 19, 16, 0.92);
        --sidebar-bg: #121a16;
        --surface: #141c18;
        --surface-subtle: #1b2520;
        --border: #2a3831;
        --text: #f3f4f6;
        --muted: #9ca8a1;
        --pine: #16a34a;
        --pine-dark: #15803d;
        --pine-text: #4ade80;
        --sage: rgba(34, 197, 94, 0.14);
        --marigold: #facc15;
        --butter: rgba(250, 204, 21, 0.14);
        --ochre: #fde047;
        --crimson: #f87171;
        --crimson-bg: rgba(239, 68, 68, 0.16);
        --crimson-text: #fca5a5;
        --hover-bg: rgba(34, 197, 94, 0.08);
        --hover-border: rgba(74, 222, 128, 0.35);
        --hover-shadow: 0 10px 24px -6px rgba(0, 0, 0, 0.48);
        --shadow: 0 1px 2px rgba(0,0,0,0.35), 0 10px 28px rgba(0,0,0,0.3);
        """
        dark_overrides = """
        .kpi-card--green { background: radial-gradient(circle at 92% 12%, rgba(34,197,94,.18), transparent 55%), linear-gradient(145deg, #13221a 0%, #16291f 60%, #193224 100%) !important; border-color: rgba(74,222,128,.24) !important; }
        .kpi-card--yellow { background: radial-gradient(circle at 92% 12%, rgba(250,204,21,.16), transparent 55%), linear-gradient(145deg, #1f1e14 0%, #262316 60%, #2b2717 100%) !important; border-color: rgba(250,204,21,.28) !important; }
        .kpi-card--red { background: radial-gradient(circle at 92% 12%, rgba(248,113,113,.16), transparent 55%), linear-gradient(145deg, #241517 0%, #2a181a 60%, #311b1e 100%) !important; border-color: rgba(248,113,113,.28) !important; }
        .kpi-card--neutral { background: radial-gradient(circle at 92% 12%, rgba(148,163,184,.12), transparent 55%), linear-gradient(145deg, #161d1b 0%, #1b2421 60%, #202a27 100%) !important; border-color: rgba(148,163,184,.22) !important; }
        .kpi-card--green:hover { border-color: rgba(74,222,128,.45) !important; box-shadow: 0 12px 28px -6px rgba(22,163,74,.22) !important; }
        .kpi-card--yellow:hover { border-color: rgba(250,204,21,.48) !important; box-shadow: 0 12px 28px -6px rgba(250,204,21,.18) !important; }
        .kpi-card--red:hover { border-color: rgba(248,113,113,.48) !important; box-shadow: 0 12px 28px -6px rgba(248,113,113,.2) !important; }
        .kpi-card--neutral:hover { border-color: rgba(148,163,184,.38) !important; box-shadow: 0 12px 28px -6px rgba(0,0,0,.45) !important; }
        .kpi-icon-badge { background: rgba(255,255,255,.08) !important; border-color: rgba(255,255,255,.12) !important; }
        .kpi-footer .pill { background: rgba(13,19,16,.55) !important; border-color: rgba(255,255,255,.12) !important; }
        .business-status--green { background: radial-gradient(circle at 92% 14%, rgba(34,197,94,.16), transparent 52%), linear-gradient(135deg, #122219 0%, #162c20 55%, #1a3526 100%) !important; border-color: rgba(74,222,128,.26) !important; }
        .business-status--yellow { background: radial-gradient(circle at 92% 14%, rgba(250,204,21,.16), transparent 52%), linear-gradient(135deg, #221f13 0%, #2a2616 55%, #302b18 100%) !important; border-color: rgba(250,204,21,.3) !important; }
        .business-status--red { background: radial-gradient(circle at 92% 14%, rgba(248,113,113,.16), transparent 52%), linear-gradient(135deg, #261517 0%, #2e191c 55%, #351c20 100%) !important; border-color: rgba(248,113,113,.3) !important; }
        .business-visual-tile, .business-status-note { background: rgba(13,19,16,.52) !important; border-color: rgba(255,255,255,.1) !important; }
        .bep-calc-card { background: linear-gradient(155deg, rgba(20, 35, 27, 0.92), var(--surface)) !important; border-color: rgba(34, 197, 94, 0.28) !important; }
        .bep-calc-card--warn { background: linear-gradient(155deg, rgba(45, 20, 22, 0.92), var(--surface)) !important; border-color: rgba(248, 113, 113, 0.34) !important; }
        .overdue-card { background: linear-gradient(135deg, #271517 0%, #31191c 100%) !important; border-color: rgba(248,113,113,.3) !important; }
        .overdue-card-meta { color: #fca5a5 !important; border-top-color: rgba(248,113,113,.2) !important; }
        .matrix-note-card--red { background: linear-gradient(150deg, #261517 0%, #31191d 100%) !important; border-color: rgba(248,113,113,.3) !important; }
        .matrix-note-card--red .matrix-note-card-top strong, .matrix-note-card--red p, .matrix-note-card--red p strong { color: #fecaca !important; }
        .matrix-note-card--orange { background: linear-gradient(150deg, #261b13 0%, #322116 100%) !important; border-color: rgba(251,146,60,.3) !important; }
        .matrix-note-card--orange .matrix-note-card-top strong, .matrix-note-card--orange p, .matrix-note-card--orange p strong { color: #fed7aa !important; }
        .matrix-note-card--yellow { background: linear-gradient(150deg, #242012 0%, #2e2915 100%) !important; border-color: rgba(250,204,21,.3) !important; }
        .matrix-note-card--yellow .matrix-note-card-top strong, .matrix-note-card--yellow p, .matrix-note-card--yellow p strong { color: #fef08a !important; }
        .matrix-note-card--green { background: linear-gradient(150deg, #132219 0%, #172b1f 100%) !important; border-color: rgba(74,222,128,.28) !important; }
        .matrix-note-card--green .matrix-note-card-top strong, .matrix-note-card--green p, .matrix-note-card--green p strong { color: #bbf7d0 !important; }
        .matrix-note-card .pill { background: rgba(13,19,16,.6) !important; border-color: rgba(255,255,255,.15) !important; }
        .sim-kpi-box { background: linear-gradient(135deg, #141c18, #172820) !important; border-color: rgba(74,222,128,.26) !important; }
        .forecast-row td { background: rgba(250, 204, 21, 0.08) !important; color: var(--ochre) !important; }
        .bep-success { background: var(--sage) !important; color: var(--pine-text) !important; border-color: rgba(74,222,128,.28) !important; }
        .bep-warning-box { background: rgba(239,68,68,.12) !important; color: #fecaca !important; border-color: rgba(248,113,113,.35) !important; }
        .context-strip--red { background: rgba(239, 68, 68, 0.12) !important; color: var(--crimson-text) !important; }
        """
    else:
        theme_vars = """
        --canvas: #fafaf7;
        --header-bg: rgba(250, 250, 247, 0.92);
        --sidebar-bg: #ffffff;
        --surface: #ffffff;
        --surface-subtle: #f5f5f0;
        --border: #e7e5df;
        --text: #1c1917;
        --muted: #57534e;
        --pine: #15803d;
        --pine-dark: #14532d;
        --pine-text: #14532d;
        --sage: #f0fdf4;
        --marigold: #eab308;
        --butter: #fef9c3;
        --ochre: #854d0e;
        --crimson: #dc2626;
        --crimson-bg: #fee2e2;
        --crimson-text: #991b1b;
        --hover-bg: rgba(21, 128, 61, 0.06);
        --hover-border: rgba(21, 128, 61, 0.34);
        --hover-shadow: 0 12px 26px -6px rgba(28, 25, 23, 0.1);
        --shadow: 0 1px 2px rgba(28, 25, 23, 0.04), 0 9px 28px rgba(28, 25, 23, 0.035);
        """
        dark_overrides = ""

    css = f"""
    <style>
    @import url("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap");

    :root {{
        {theme_vars}
        color-scheme: {"dark" if dark_mode else "light"};
    }}

    html, body, .stApp, [data-testid="stAppViewContainer"] {{
        font-family: "Inter", sans-serif;
        font-variant-numeric: tabular-nums;
        background-color: var(--canvas) !important;
        color: var(--text) !important;
        transition: background-color .24s ease, color .24s ease;
    }}

    /* Top bar: override Streamlit Cloud dark header with theme-matched translucent header */
    [data-testid="stHeader"] {{
        background: var(--header-bg) !important;
        border-bottom: 1px solid var(--border) !important;
        backdrop-filter: blur(10px);
        transition: background-color .24s ease, border-color .24s ease;
    }}
    [data-testid="stHeader"] button,
    [data-testid="stHeader"] a,
    [data-testid="stHeader"] svg,
    [data-testid="stToolbar"] button,
    [data-testid="stToolbar"] svg {{
        color: var(--muted) !important;
        fill: currentColor;
        transition: color .18s ease, background-color .18s ease;
    }}
    [data-testid="stHeader"] button:hover,
    [data-testid="stToolbar"] button:hover {{
        color: var(--text) !important;
        background: var(--surface-subtle) !important;
    }}

    /* 4px Warm Marigold top accent bar */
    .stApp::before {{
        content: "";
        position: fixed;
        top: 0; left: 0; right: 0;
        height: 4px;
        background: var(--marigold);
        z-index: 999999;
        pointer-events: none;
    }}

    .block-container {{
        padding: 4rem clamp(1.25rem, 2.5vw, 2.75rem) 2.5rem !important;
        max-width: 100% !important;
        width: 100% !important;
    }}

    /* Sidebar theming & text contrast */
    [data-testid="stSidebar"] {{
        background-color: var(--sidebar-bg) !important;
        border-right: 1px solid var(--border) !important;
        transition: background-color .24s ease, border-color .24s ease;
    }}
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] small,
    [data-testid="stSidebar"] summary,
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {{
        color: var(--text) !important;
    }}
    [data-testid="stSidebar"] [data-testid="stCheckbox"] label span,
    [data-testid="stSidebar"] [data-testid="stFileUploaderDropzoneInstructions"] span,
    [data-testid="stSidebar"] [data-testid="stFileUploaderDropzoneInstructions"] small {{
        color: var(--muted) !important;
    }}
    [data-testid="stSidebar"] [data-testid="stExpander"] {{
        background: var(--surface-subtle) !important;
        border-color: var(--border) !important;
    }}
    [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {{
        background: var(--surface) !important;
        border: 1px dashed var(--border) !important;
        border-radius: 10px !important;
        transition: border-color .2s ease, background-color .2s ease;
    }}
    [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"]:hover {{
        border-color: var(--pine) !important;
        background: var(--sage) !important;
    }}
    [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button {{
        background: var(--surface-subtle) !important;
        color: var(--text) !important;
        border: 1px solid var(--border) !important;
    }}

    /* Native Expanders, Inputs, Metrics, Dialogs, & Buttons (borderless clean look) */
    [data-testid="stExpander"] {{
        background: var(--surface) !important;
        border: none !important;
        border-radius: 11px !important;
        transition: background-color .2s ease;
    }}
    [data-testid="stExpander"] details {{
        background: var(--surface) !important;
        border: none !important;
        border-radius: 11px !important;
    }}
    [data-testid="stExpander"] details > summary,
    [data-testid="stExpander"] details > summary:focus,
    [data-testid="stExpander"] details > summary:active,
    [data-testid="stSidebar"] [data-testid="stExpander"] details > summary {{
        background: var(--surface-subtle) !important;
        color: var(--text) !important;
        border: none !important;
        border-radius: 10px !important;
        transition: color .18s ease, background-color .18s ease !important;
    }}
    [data-testid="stExpander"] details > summary p,
    [data-testid="stExpander"] details > summary span,
    [data-testid="stExpander"] details > summary svg {{
        color: var(--text) !important;
        fill: currentColor;
    }}
    [data-testid="stExpander"] details > summary:hover {{
        background: var(--sage) !important;
        color: var(--pine-text) !important;
    }}
    [data-testid="stExpanderDetails"] {{
        background: var(--surface) !important;
        color: var(--text) !important;
        border: none !important;
    }}

    .stButton > button,
    .stDownloadButton > button,
    [data-testid="stBaseButton-secondary"],
    [data-testid="stBaseButton-primary"] {{
        border-radius: 9px !important;
        font-weight: 600 !important;
        transition: transform .18s cubic-bezier(.22,1,.36,1), background-color .2s ease, border-color .2s ease, color .2s ease, box-shadow .2s ease !important;
    }}
    [data-testid="stBaseButton-secondary"] {{
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        color: var(--text) !important;
    }}
    [data-testid="stBaseButton-secondary"] p,
    [data-testid="stBaseButton-secondary"] span {{
        color: var(--text) !important;
    }}
    [data-testid="stBaseButton-secondary"]:hover {{
        background: var(--surface-subtle) !important;
        border-color: var(--pine) !important;
        color: var(--pine-text) !important;
        transform: translateY(-1px);
    }}
    [data-testid="stBaseButton-secondary"]:hover p {{
        color: var(--pine-text) !important;
    }}
    [data-testid="stBaseButton-primary"] {{
        background: var(--pine) !important;
        border: 1px solid var(--pine) !important;
        color: #ffffff !important;
    }}
    [data-testid="stBaseButton-primary"] p,
    [data-testid="stBaseButton-primary"] span {{
        color: #ffffff !important;
    }}
    [data-testid="stBaseButton-primary"]:hover {{
        background: var(--pine-dark) !important;
        border-color: var(--pine-dark) !important;
        box-shadow: 0 6px 16px rgba(21, 128, 61, 0.25) !important;
        transform: translateY(-1px);
    }}

    /* Circular '?' Owner Guide button */
    .st-key-owner_guide_btn {{
        display: flex !important;
        justify-content: flex-end !important;
    }}
    .st-key-owner_guide_btn button {{
        width: 32px !important;
        min-width: 32px !important;
        height: 32px !important;
        min-height: 32px !important;
        padding: 0 !important;
        border-radius: 999px !important;
        font-weight: 800 !important;
        font-size: 13px !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
    }}
    .st-key-owner_guide_btn button:hover {{
        background: var(--sage) !important;
        border-color: var(--pine) !important;
        color: var(--pine-text) !important;
    }}

    /* Number inputs, Metrics, Captions, Segmented Control */
    [data-testid="stWidgetLabel"] p,
    [data-testid="stMetricLabel"] p,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li {{
        color: var(--text);
    }}
    [data-testid="stCaptionContainer"] p {{
        color: var(--muted) !important;
    }}
    [data-testid="stMetricValue"] {{
        color: var(--text) !important;
    }}
    .stNumberInput > div > div {{
        background: var(--surface) !important;
        border-color: var(--border) !important;
        border-radius: 9px !important;
        transition: border-color .18s ease, box-shadow .18s ease;
    }}
    .stNumberInput > div > div:focus-within {{
        border-color: var(--pine) !important;
        box-shadow: 0 0 0 2px rgba(21, 128, 61, 0.16) !important;
    }}
    .stNumberInput input {{
        color: var(--text) !important;
        background: transparent !important;
    }}
    .stNumberInput button {{
        color: var(--text) !important;
        background: var(--surface-subtle) !important;
        transition: background-color .18s ease;
    }}
    .stNumberInput button:hover {{
        background: var(--sage) !important;
        color: var(--pine-text) !important;
    }}

    /* Segmented control pills (Streamlit 1.56 stBaseButton-segmented_control) */
    [data-baseweb="button-group"],
    [data-testid="stButtonGroup"] {{
        background: var(--surface-subtle) !important;
        border: none !important;
        border-radius: 10px !important;
        padding: 3px !important;
        gap: 4px !important;
    }}
    [data-baseweb="button-group"] button,
    [data-testid="stBaseButton-segmented_control"] {{
        background: transparent !important;
        color: var(--muted) !important;
        border: none !important;
        border-radius: 7px !important;
        box-shadow: none !important;
        transition: background-color .18s ease, color .18s ease !important;
    }}
    [data-baseweb="button-group"] button p,
    [data-baseweb="button-group"] button span,
    [data-testid="stBaseButton-segmented_control"] p,
    [data-testid="stBaseButton-segmented_control"] span {{
        color: var(--muted) !important;
        font-weight: 600 !important;
    }}
    [data-baseweb="button-group"] button:hover,
    [data-testid="stBaseButton-segmented_control"]:hover {{
        background: var(--sage) !important;
        color: var(--pine-text) !important;
    }}
    [data-baseweb="button-group"] button:hover p,
    [data-testid="stBaseButton-segmented_control"]:hover p {{
        color: var(--pine-text) !important;
    }}
    [data-testid="stBaseButton-segmented_controlActive"],
    [data-baseweb="button-group"] button[aria-checked="true"],
    [data-baseweb="button-group"] button[aria-pressed="true"] {{
        background: var(--pine) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 7px !important;
        box-shadow: 0 2px 8px rgba(21, 128, 61, 0.22) !important;
    }}
    [data-testid="stBaseButton-segmented_controlActive"] p,
    [data-testid="stBaseButton-segmented_controlActive"] span,
    [data-testid="stBaseButton-segmented_controlActive"]:hover p,
    [data-baseweb="button-group"] button[aria-checked="true"] p,
    [data-baseweb="button-group"] button[aria-pressed="true"] p {{
        color: #ffffff !important;
        font-weight: 700 !important;
    }}

    /* Clean checkbox accent in sidebar */
    [data-testid="stCheckbox"] input:checked + div,
    [data-baseweb="checkbox"] [aria-checked="true"] {{
        background-color: var(--pine) !important;
        border-color: var(--pine) !important;
    }}

    /* Borderless iframes, Vega charts in tabs, & table wrappers */
    iframe, [data-testid="stHtml"] {{
        border: none !important;
        outline: none !important;
    }}
    [data-testid="stVegaLiteChart"],
    [data-testid="stVegaLiteChart"] > div,
    .vega-embed {{
        width: 100% !important;
    }}

    /* Dialog modal theming & Owner Guide cards */
    [data-testid="stDialog"] [role="dialog"] {{
        background: var(--surface) !important;
        color: var(--text) !important;
        border: none !important;
        box-shadow: 0 24px 64px rgba(0, 0, 0, 0.22) !important;
    }}
    [data-testid="stDialog"] [role="dialog"] * {{
        color: var(--text);
    }}
    [data-testid="stMarkdownContainer"] code,
    [data-testid="stDialog"] code {{
        background: var(--sage) !important;
        color: var(--pine-text) !important;
        padding: 2px 6px !important;
        border-radius: 5px !important;
        font-size: 11.5px !important;
        font-weight: 700 !important;
    }}
    .guide-intro {{
        margin: 0 0 14px;
        color: var(--muted) !important;
        font-size: 13px;
        line-height: 1.6;
    }}
    .guide-subhead {{
        margin: 14px 0 10px;
        font-family: "Plus Jakarta Sans", sans-serif;
        font-size: 14px;
        font-weight: 800;
        color: var(--text) !important;
    }}
    .guide-tab-grid {{
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 10px;
        margin-bottom: 14px;
    }}
    .guide-tab-card {{
        display: grid;
        grid-template-columns: 30px 1fr;
        gap: 11px;
        align-items: start;
        border: 1px solid var(--border);
        border-radius: 11px;
        background: var(--surface-subtle);
        padding: 12px 13px;
        transition: border-color .18s ease, background-color .18s ease, transform .18s ease;
    }}
    .guide-tab-card:hover {{
        border-color: var(--hover-border);
        background: var(--sage);
        transform: translateY(-1px);
    }}
    .guide-tab-num {{
        display: grid;
        width: 28px;
        height: 28px;
        place-items: center;
        border-radius: 8px;
        background: var(--pine);
        color: #ffffff !important;
        font-family: "Plus Jakarta Sans", sans-serif;
        font-size: 12px;
        font-weight: 800;
    }}
    .guide-tab-card strong {{
        display: block;
        font-size: 12.5px;
        font-weight: 700;
        color: var(--text) !important;
    }}
    .guide-tab-card small {{
        display: block;
        margin-top: 3px;
        font-size: 11.5px;
        line-height: 1.45;
        color: var(--muted) !important;
    }}
    .guide-glossary-grid {{
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 9px;
    }}
    .guide-glossary-card {{
        border: 1px solid rgba(202, 138, 4, 0.28);
        border-radius: 10px;
        background: var(--butter);
        padding: 11px 12px;
    }}
    .guide-glossary-card strong {{
        display: block;
        font-size: 12px;
        font-weight: 800;
        color: var(--ochre) !important;
    }}
    .guide-glossary-card span {{
        display: block;
        margin-top: 4px;
        font-size: 11px;
        line-height: 1.45;
        color: var(--ochre) !important;
    }}
    @media (max-width: 720px) {{
        .guide-tab-grid, .guide-glossary-grid {{ grid-template-columns: 1fr; }}
    }}

    /* Hide stray anchor link icon next to custom section titles */
    .section-title a,
    [data-testid="stHeaderActionElements"] {{
        display: none !important;
    }}

    .brand-lockup {{
        display: flex; align-items: center; gap: 10px;
        padding: 4px 2px 12px; border-bottom: 1px solid var(--border); margin-bottom: 12px;
    }}
    .brand-mark {{
        display: grid; width: 38px; height: 38px; flex: 0 0 auto; place-items: center;
        border-radius: 10px; background: var(--pine); color: #ffffff;
        font-family: "Plus Jakarta Sans", sans-serif; font-size: 13px; font-weight: 800;
        box-shadow: 0 5px 13px rgba(21,128,61,.18);
    }}
    .brand-name {{ font-family: "Plus Jakarta Sans", sans-serif; font-size: 14px; font-weight: 800; letter-spacing: -.02em; color: var(--text); }}
    .brand-meta {{ margin-top: 2px; color: var(--muted); font-size: 9px; font-weight: 700; letter-spacing: .1em; text-transform: uppercase; }}

    .sidebar-foot {{
        margin-top: 14px; padding-top: 12px; border-top: 1px solid var(--border);
    }}
    .sidebar-foot span {{ display: block; color: var(--pine-text); font-size: 10px; font-weight: 800; text-transform: uppercase; letter-spacing: .06em; }}
    .sidebar-foot strong {{ display: block; margin-top: 4px; color: var(--muted); font-size: 11px; font-weight: 600; word-break: break-word; }}

    /* Streamlit Tabs styled as Dashboard Subtabs with high-contrast text & smooth hover */
    .stTabs [data-baseweb="tab-list"],
    [data-testid="stTabs"] [data-baseweb="tab-list"] {{
        width: 100% !important;
        gap: 8px !important;
        background: var(--surface) !important;
        border: none !important;
        border-radius: 16px !important;
        padding: 6px 8px !important;
        box-shadow: var(--shadow);
        margin-bottom: 14px;
        overflow-x: auto;
        transition: background-color .24s ease;
    }}
    .stTabs [data-baseweb="tab-list"] button[role="tab"],
    [data-testid="stTabs"] [data-baseweb="tab-list"] button[role="tab"],
    .stTabs [data-baseweb="tab"] {{
        flex: 1 0 auto !important;
        justify-content: center !important;
        align-items: center !important;
        min-height: 40px !important;
        height: auto !important;
        width: auto !important;
        border-radius: 20% !important;
        padding: 9px 26px !important;
        margin: 2px 3px !important;
        font-size: 13px !important;
        font-weight: 600 !important;
        color: var(--muted) !important;
        background: transparent !important;
        border: none !important;
        border-bottom: none !important;
        white-space: nowrap !important;
        overflow: visible !important;
        transition: transform .22s cubic-bezier(.22,1,.36,1), background-color .22s ease, color .22s ease, box-shadow .22s ease !important;
    }}
    .stTabs [data-baseweb="tab-list"] button[role="tab"] p,
    .stTabs [data-baseweb="tab-list"] button[role="tab"] span,
    [data-testid="stTabs"] button[role="tab"] p,
    .stTabs [data-baseweb="tab"] p,
    .stTabs [data-baseweb="tab"] span,
    .stTabs [data-baseweb="tab"] div {{
        margin: 0 4px !important;
        color: var(--muted) !important;
        white-space: nowrap !important;
        overflow: visible !important;
        text-overflow: unset !important;
        transition: color .22s ease !important;
    }}
    .stTabs [data-baseweb="tab-list"] button[role="tab"]:hover,
    [data-testid="stTabs"] button[role="tab"]:hover,
    .stTabs [data-baseweb="tab"]:hover {{
        background: var(--sage) !important;
        color: var(--pine-text) !important;
        transform: translateY(-1px);
    }}
    .stTabs [data-baseweb="tab-list"] button[role="tab"]:hover p,
    .stTabs [data-baseweb="tab-list"] button[role="tab"]:hover span,
    [data-testid="stTabs"] button[role="tab"]:hover p,
    .stTabs [data-baseweb="tab"]:hover p,
    .stTabs [data-baseweb="tab"]:hover span,
    .stTabs [data-baseweb="tab"]:hover div {{
        color: var(--pine-text) !important;
    }}
    .stTabs [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"],
    [data-testid="stTabs"] button[role="tab"][aria-selected="true"],
    .stTabs [aria-selected="true"] {{
        background: var(--pine) !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        border-radius: 20% !important;
        box-shadow: 0 4px 12px rgba(21,128,61,.24) !important;
    }}
    .stTabs [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"] p,
    .stTabs [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"] span,
    [data-testid="stTabs"] button[role="tab"][aria-selected="true"] p,
    .stTabs [aria-selected="true"] p,
    .stTabs [aria-selected="true"] span,
    .stTabs [aria-selected="true"] div,
    .stTabs [aria-selected="true"]:hover p,
    .stTabs [aria-selected="true"]:hover span {{
        color: #ffffff !important;
    }}
    .stTabs [data-baseweb="tab-list"] button[role="tab"][aria-selected="true"]:hover,
    [data-testid="stTabs"] button[role="tab"][aria-selected="true"]:hover,
    .stTabs [aria-selected="true"]:hover {{
        background: var(--pine-dark) !important;
        transform: translateY(-1px);
    }}
    div[data-baseweb="tab-highlight"],
    div[data-baseweb="tab-border"],
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] {{
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
        height: 0 !important;
        background: transparent !important;
    }}

    .dataset-scope {{
        display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px;
        padding: 9px 14px; margin-bottom: 4px;
        border: 1px solid var(--border); border-radius: 10px;
        background: var(--surface); color: var(--muted); font-size: 12px;
        box-shadow: var(--shadow);
        transition: background-color .24s ease, border-color .24s ease;
    }}
    .dataset-scope strong {{ color: var(--ochre); background: var(--butter); padding: 3px 9px; border-radius: 999px; font-size: 11px; }}

    .section-eyebrow {{
        display: block; color: var(--pine-text); font-size: 10px; font-weight: 800;
        letter-spacing: .1em; text-transform: uppercase;
    }}
    .section-title {{
        margin: 4px 0 10px; font-family: "Plus Jakarta Sans", sans-serif;
        font-size: 16px; font-weight: 800; letter-spacing: -.025em; color: var(--text);
    }}
    .section-caption {{
        margin: 0 0 12px; color: var(--muted); font-size: 12px; line-height: 1.55;
    }}

    .pill {{
        display: inline-flex; min-height: 22px; align-items: center;
        border-radius: 999px; padding: 3px 10px; font-size: 10.5px; font-weight: 700;
        line-height: 1.2; white-space: nowrap;
        transition: transform .18s ease, box-shadow .18s ease;
    }}
    .pill--green {{ background: var(--sage); color: var(--pine-text); }}
    .pill--yellow {{ background: var(--butter); color: var(--ochre); }}
    .pill--orange {{ background: #ffedd5; color: #9a3412; }}
    .pill--red {{ background: var(--crimson-bg); color: var(--crimson-text); }}
    .pill--neutral {{ background: var(--surface-subtle); color: var(--muted); }}

    .kpi-card {{
        position: relative; overflow: hidden;
        border: 1px solid var(--border); border-radius: 15px;
        background: var(--surface); padding: 17px 18px 15px;
        box-shadow: var(--shadow);
        margin-bottom: 12px;
        transition: transform .22s cubic-bezier(.22,1,.36,1), box-shadow .22s ease, border-color .22s ease, background .24s ease;
    }}
    .kpi-card:hover {{
        transform: translateY(-2px);
        box-shadow: var(--hover-shadow);
        border-color: var(--hover-border);
    }}
    .kpi-card--green {{
        border-color: rgba(21,128,61,.26);
        background: radial-gradient(circle at 92% 12%, rgba(34,197,94,.22), transparent 52%), linear-gradient(145deg, #ecfdf3 0%, #dcfce7 52%, #bbf7d0 100%);
    }}
    .kpi-card--yellow {{
        border-color: rgba(202,138,4,.32);
        background: radial-gradient(circle at 92% 12%, rgba(234,179,8,.26), transparent 52%), linear-gradient(145deg, #fefce8 0%, #fef9c3 55%, #fef08a 100%);
    }}
    .kpi-card--red {{
        border-color: rgba(220,38,38,.3);
        background: radial-gradient(circle at 92% 12%, rgba(239,68,68,.22), transparent 52%), linear-gradient(145deg, #fff5f5 0%, #fee2e2 55%, #fecaca 100%);
    }}
    .kpi-card--neutral {{
        border-color: rgba(100,116,139,.26);
        background: radial-gradient(circle at 92% 12%, rgba(148,163,184,.22), transparent 52%), linear-gradient(145deg, #f8fafc 0%, #f1f5f9 55%, #e2e8f0 100%);
    }}
    .kpi-head {{ display: flex; align-items: flex-start; justify-content: space-between; gap: 10px; }}
    .kpi-label {{
        display: block; color: var(--muted); font-size: 10px; font-weight: 700;
        letter-spacing: .05em; text-transform: uppercase; line-height: 1.35;
    }}
    .kpi-card--green .kpi-label {{ color: var(--pine-text); opacity: .88; }}
    .kpi-card--yellow .kpi-label {{ color: var(--ochre); opacity: .92; }}
    .kpi-card--red .kpi-label {{ color: var(--crimson-text); opacity: .92; }}
    .kpi-icon-badge {{
        display: inline-flex; width: 32px; height: 32px; flex: 0 0 auto;
        align-items: center; justify-content: center; border-radius: 9px;
        border: 1px solid rgba(255,255,255,.78); background: rgba(255,255,255,.82);
        box-shadow: 0 3px 10px rgba(28,25,23,.07);
        transition: transform .2s cubic-bezier(.22,1,.36,1);
    }}
    .kpi-card:hover .kpi-icon-badge {{ transform: scale(1.06); }}
    .kpi-icon-badge--green {{ color: var(--pine-text); }}
    .kpi-icon-badge--yellow {{ color: var(--ochre); }}
    .kpi-icon-badge--red {{ color: var(--crimson-text); }}
    .kpi-icon-badge--neutral {{ color: var(--muted); }}
    .kpi-value {{
        display: block; margin-top: 8px;
        font-family: "Plus Jakarta Sans", sans-serif;
        font-size: 21px; font-weight: 800; letter-spacing: -.03em; line-height: 1.2; color: var(--text);
    }}
    .kpi-footer {{
        display: flex; flex-wrap: wrap; align-items: center; gap: 7px;
        margin-top: 12px; color: var(--muted); font-size: 11px;
    }}
    .kpi-footer .pill {{ border: 1px solid rgba(255,255,255,.75); background: rgba(255,255,255,.82); }}

    .business-status {{
        display: flex; flex-direction: column; gap: 14px;
        border: 1px solid rgba(21,128,61,.28); border-radius: 15px;
        padding: 18px 20px; margin: 6px 0 18px;
        box-shadow: var(--shadow);
        transition: border-color .22s ease, box-shadow .22s ease;
    }}
    .business-status--green {{ background: radial-gradient(circle at 92% 14%, rgba(34,197,94,.2), transparent 50%), linear-gradient(135deg, #ecfdf3 0%, #dcfce7 55%, #d1fae5 100%); }}
    .business-status--yellow {{ border-color: rgba(202,138,4,.36); background: radial-gradient(circle at 92% 14%, rgba(234,179,8,.28), transparent 52%), linear-gradient(135deg, #fefce8 0%, #fef9c3 55%, #fef08a 100%); }}
    .business-status--red {{ border-color: rgba(220,38,38,.34); background: radial-gradient(circle at 92% 14%, rgba(239,68,68,.24), transparent 52%), linear-gradient(135deg, #fff5f5 0%, #fee2e2 55%, #fecaca 100%); }}
    .business-status-head {{ display: flex; flex-wrap: wrap; align-items: flex-start; justify-content: space-between; gap: 14px; }}
    .business-status h2 {{ margin: 4px 0 0; font-family: "Plus Jakarta Sans", sans-serif; font-size: 21px; font-weight: 800; letter-spacing: -.03em; color: var(--text); }}
    .business-visual-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }}
    .business-visual-tile {{
        border: 1px solid rgba(255,255,255,.68); border-radius: 11px;
        background: rgba(255,255,255,.55); padding: 12px 14px;
        display: flex; flex-direction: column; justify-content: space-between; gap: 8px;
        transition: border-color .2s ease, background-color .2s ease;
    }}
    .bviz-top, .bviz-meta {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
    .bviz-top span {{ color: var(--muted); font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: .04em; }}
    .bviz-top strong {{ font-family: "Plus Jakarta Sans", sans-serif; font-size: 13.5px; font-weight: 800; color: var(--text); }}
    .bviz-meter {{ position: relative; height: 9px; border-radius: 999px; background: rgba(128,128,128,.2); overflow: visible; }}
    .bviz-meter-fill {{ height: 100%; border-radius: 999px; transition: width .35s ease; }}
    .bviz-meter-fill.is-ok {{ background: linear-gradient(90deg, #15803d, #22c55e); }}
    .bviz-meter-fill.is-warn {{ background: linear-gradient(90deg, #dc2626, #f97316); }}
    .bviz-meter-mark {{ position: absolute; top: -3px; bottom: -3px; width: 3px; border-radius: 2px; background: var(--marigold); box-shadow: 0 0 0 2px rgba(255,255,255,.85); }}
    .bviz-trend-wrap {{ position: relative; width: 100%; height: 48px; }}
    .bviz-trend-svg {{ display: block; width: 100%; height: 100%; overflow: visible; }}
    .bviz-trend-guide {{ stroke: var(--border); stroke-dasharray: 3 4; stroke-width: 1; opacity: .75; }}
    .bviz-meta {{ font-size: 10.5px; color: var(--muted); }}
    .bviz-meta b {{ color: var(--text); font-weight: 800; }}
    .business-status-note {{
        border: 1px solid rgba(255,255,255,.66); border-radius: 10px;
        background: rgba(255,255,255,.55); padding: 10px 13px; font-size: 12px; line-height: 1.5; color: var(--text);
    }}

    .content-card {{
        border: 1px solid var(--border); border-radius: 14px;
        background: var(--surface); padding: 18px 20px; box-shadow: var(--shadow);
        margin-bottom: 14px;
    }}

    .priority-list {{ display: flex; flex-direction: column; gap: 8px; }}
    .priority-item {{
        display: grid; grid-template-columns: auto minmax(0,1fr); gap: 10px;
        padding: 12px 10px; border: 1px solid var(--border); border-radius: 11px;
        background: var(--surface);
        transition: transform .2s cubic-bezier(.22,1,.36,1), border-color .2s ease, background-color .2s ease, box-shadow .2s ease;
    }}
    .priority-item:hover {{
        transform: translateY(-1px);
        border-color: var(--hover-border);
        background: var(--hover-bg);
        box-shadow: var(--hover-shadow);
    }}
    .priority-rank {{ display: grid; width: 28px; height: 28px; place-items: center; border-radius: 7px; font-size: 11px; font-weight: 800; }}
    .priority-rank--red {{ background: var(--crimson-bg); color: var(--crimson-text); }}
    .priority-rank--yellow {{ background: var(--butter); color: var(--ochre); }}
    .priority-rank--green {{ background: var(--sage); color: var(--pine-text); }}
    .priority-top {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px; }}
    .priority-top strong {{ font-size: 13px; color: var(--text); }}
    .priority-item p {{ margin: 5px 0; color: var(--muted); font-size: 12px; line-height: 1.45; }}
    .amount-risk {{ color: var(--crimson-text); font-size: 11.5px; font-weight: 700; }}
    .amount-positive {{ color: var(--pine-text); font-size: 11.5px; font-weight: 700; }}

    .bep-calc-card {{
        display: flex; flex-direction: column; gap: 12px;
        border: 1px solid #bbf7d0; border-radius: 14px;
        background: linear-gradient(155deg, #f4fdf6 0%, #ffffff 55%, #f0fdf4 100%);
        padding: 18px; box-shadow: var(--shadow); margin-bottom: 12px;
    }}
    .bep-calc-card--warn {{
        border-color: #fecaca;
        background: linear-gradient(155deg, #fff5f5 0%, #ffffff 55%, #fef2f2 100%);
    }}
    .bep-calc-head {{ display: flex; align-items: flex-start; justify-content: space-between; gap: 10px; }}
    .calculation-title {{ display: block; font-family: "Plus Jakarta Sans", sans-serif; font-size: 14px; font-weight: 800; color: var(--text); }}
    .bep-progress-box {{ border: 1px solid var(--border); border-radius: 11px; background: var(--surface); padding: 11px 12px; }}
    .bep-progress-top, .bep-progress-foot {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 11.5px; color: var(--muted); }}
    .bep-progress-top strong {{ color: var(--text); font-weight: 800; }}
    .bep-progress-target b {{ color: var(--pine-text); font-weight: 800; }}
    .bep-progress-track {{ position: relative; height: 9px; margin: 8px 0 6px; border-radius: 999px; background: var(--surface-subtle); }}
    .bep-progress-fill {{ height: 100%; border-radius: 999px; transition: width .35s ease; }}
    .bep-progress-fill.is-ok {{ background: linear-gradient(90deg, #16a34a, #22c55e); }}
    .bep-progress-fill.is-warn {{ background: linear-gradient(90deg, #dc2626, #f97316); }}
    .bep-progress-marker {{ position: absolute; top: -3px; bottom: -3px; width: 3px; border-radius: 2px; background: var(--marigold); box-shadow: 0 0 0 2px var(--surface); }}
    .bep-metric-rows {{ display: flex; flex-direction: column; gap: 6px; margin: 8px 0; }}
    .bep-metric-row {{
        display: flex; align-items: center; justify-content: space-between; gap: 12px;
        border: 1px solid var(--border); border-radius: 10px; background: var(--surface); padding: 10px 12px;
        font-size: 12px;
        transition: transform .18s ease, border-color .18s ease, background-color .18s ease;
    }}
    .bep-metric-row:hover {{
        transform: translateX(2px);
        border-color: var(--hover-border);
        background: var(--hover-bg);
    }}
    .bep-metric-row span {{ display: flex; align-items: center; gap: 8px; color: var(--muted); font-weight: 600; }}
    .bep-metric-row strong {{ color: var(--text); font-weight: 800; }}
    .bep-dot {{ display: inline-block; width: 8px; height: 8px; border-radius: 50%; }}
    .bep-dot--pine {{ background: var(--pine); }}
    .bep-dot--marigold {{ background: var(--marigold); }}
    .bep-dot--dark {{ background: var(--pine-dark); }}
    .bep-success, .bep-warning-box {{
        border: 1px solid #bbf7d0; border-radius: 10px; background: var(--sage);
        padding: 11px 13px; color: var(--pine-text); font-size: 12px;
    }}
    .bep-warning-box {{ border-color: #fecaca; background: #fff5f5; color: var(--crimson-text); }}
    .bep-success strong, .bep-warning-box strong {{ display: block; font-size: 11px; font-weight: 800; text-transform: uppercase; }}
    .bep-success p, .bep-warning-box p {{ margin: 4px 0 0; line-height: 1.5; }}

    .diagnostic-warning {{
        margin: 10px 0 12px; border: 1px solid #fde68a; border-radius: 9px;
        background: var(--butter); padding: 11px 13px; color: var(--ochre); font-size: 12px;
    }}

    .overdue-card {{
        border: 1px solid rgba(220,38,38,.32); border-radius: 13px;
        background: radial-gradient(circle at 96% 15%, rgba(239,68,68,.16), transparent 46%), linear-gradient(135deg, #fff5f5 0%, #fee2e2 100%);
        padding: 14px 17px; margin-bottom: 10px;
        transition: transform .2s cubic-bezier(.22,1,.36,1), box-shadow .2s ease, border-color .2s ease;
    }}
    .overdue-card:hover {{ transform: translateY(-2px); box-shadow: var(--hover-shadow); }}
    .overdue-card-top {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; }}
    .overdue-identity {{ display: flex; align-items: center; gap: 10px; }}
    .overdue-icon {{
        display: inline-flex; width: 30px; height: 30px; align-items: center; justify-content: center;
        border: 1px solid rgba(255,255,255,.75); border-radius: 9px; background: rgba(255,255,255,.78); color: var(--crimson-text);
    }}
    .overdue-card strong {{ color: var(--crimson-text); font-family: "Plus Jakarta Sans", sans-serif; font-size: 14px; font-weight: 800; }}
    .overdue-card-meta {{ margin-top: 9px; border-top: 1px solid rgba(220,38,38,.14); padding-top: 8px; color: #7f1d1d; font-size: 12px; }}

    .matrix-insight-box {{
        margin-top: 14px; border: 1px solid var(--border); border-radius: 14px;
        background: linear-gradient(180deg, var(--surface-subtle) 0%, var(--surface) 100%);
        padding: 16px 18px; box-shadow: var(--shadow);
    }}
    .matrix-insight-head {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 10px; }}
    .matrix-insight-title {{ display: flex; align-items: center; gap: 9px; }}
    .matrix-insight-dot {{ width: 9px; height: 9px; border-radius: 50%; background: var(--marigold); box-shadow: 0 0 0 3px rgba(234,179,8,.22); }}
    .matrix-insight-head strong {{ font-family: "Plus Jakarta Sans", sans-serif; font-size: 14.5px; color: var(--text); }}
    .matrix-insight-summary {{ margin: 0 0 12px; color: var(--muted); font-size: 12.5px; line-height: 1.6; }}
    .matrix-insight-summary strong {{ color: var(--text); }}
    .matrix-zone-bar {{ display: flex; height: 8px; gap: 3px; margin-bottom: 14px; border-radius: 999px; overflow: hidden; background: var(--surface-subtle); }}
    .mzb-seg {{ display: block; height: 100%; border-radius: 999px; }}
    .mzb-seg--red {{ background: linear-gradient(90deg, #dc2626, #ef4444); }}
    .mzb-seg--orange {{ background: linear-gradient(90deg, #ea580c, #f97316); }}
    .mzb-seg--yellow {{ background: linear-gradient(90deg, #ca8a04, #eab308); }}
    .mzb-seg--green {{ background: linear-gradient(90deg, #15803d, #22c55e); }}
    .matrix-notes-grid {{ display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 11px; }}
    .matrix-note-card {{
        border: 1px solid var(--border); border-radius: 13px; background: var(--surface);
        padding: 13px 14px; font-size: 11.5px; line-height: 1.5;
        transition: transform .2s cubic-bezier(.22,1,.36,1), box-shadow .2s ease, border-color .2s ease;
    }}
    .matrix-note-card:hover {{ transform: translateY(-2px); box-shadow: var(--hover-shadow); }}
    .matrix-note-card--red {{ border-color: rgba(220,38,38,.34); background: linear-gradient(150deg, #fff5f5 0%, #fee2e2 100%); color: #7f1d1d; }}
    .matrix-note-card--orange {{ border-color: rgba(234,88,12,.34); background: linear-gradient(150deg, #fff9f5 0%, #ffedd5 100%); color: #7c2d12; }}
    .matrix-note-card--yellow {{ border-color: rgba(202,138,4,.36); background: linear-gradient(150deg, #fefce8 0%, #fef08a 100%); color: #713f12; }}
    .matrix-note-card--green {{ border-color: rgba(21,128,61,.32); background: linear-gradient(150deg, #f0fdf4 0%, #dcfce7 100%); color: #166534; }}
    .matrix-note-card-top {{ display: flex; align-items: center; justify-content: space-between; gap: 6px; margin-bottom: 8px; }}
    .matrix-note-card-top strong {{ display: inline-flex; align-items: center; gap: 6px; font-family: "Plus Jakarta Sans", sans-serif; font-size: 12.5px; }}
    .zone-dot {{ display: inline-block; width: 8px; height: 8px; border-radius: 50%; }}
    .zone-dot--red {{ background: #dc2626; }}
    .zone-dot--orange {{ background: #ea580c; }}
    .zone-dot--yellow {{ background: #ca8a04; }}
    .zone-dot--green {{ background: #15803d; }}
    .matrix-note-card p {{ margin: 0; }}

    .ranking-list {{ display: flex; flex-direction: column; gap: 10px; padding: 8px 0; }}
    .ranking-row {{
        display: grid; grid-template-columns: min(42%, 170px) minmax(0, 1fr) 64px;
        align-items: center; gap: 10px; font-size: 12px;
        padding: 4px 6px; border-radius: 8px; transition: background-color .18s ease;
    }}
    .ranking-row:hover {{ background: var(--surface-subtle); }}
    .ranking-row > span {{ color: var(--text); font-weight: 500; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
    .ranking-track {{ height: 10px; border-radius: 999px; background: var(--surface-subtle); overflow: hidden; }}
    .ranking-fill {{ display: block; height: 100%; border-radius: 999px; background: var(--pine); transition: width .3s ease; }}
    .ranking-fill--red {{ background: linear-gradient(90deg, #fb7185 0%, #e11d48 100%); }}
    .ranking-fill--yellow {{ background: linear-gradient(90deg, #fbbf24 0%, #d97706 100%); }}
    .ranking-fill--green {{ background: linear-gradient(90deg, #34d399 0%, #059669 100%); }}
    .ranking-row > strong {{ text-align: right; font-weight: 700; color: var(--text); }}

    .sim-kpi-box {{
        border: 1px solid rgba(21,128,61,.26); border-radius: 14px;
        background: linear-gradient(135deg, #ffffff, var(--sage));
        padding: 18px 20px; box-shadow: var(--shadow);
        transition: border-color .2s ease, box-shadow .2s ease;
    }}
    .sim-kpi-box strong.sim-val {{
        display: block; margin: 10px 0 8px; font-family: "Plus Jakarta Sans", sans-serif;
        font-size: 24px; font-weight: 800; letter-spacing: -.03em; color: var(--text);
    }}
    .sim-kpi-box p {{ margin: 12px 0 0; color: var(--muted); font-size: 11px; }}

    .context-strip {{
        display: flex; align-items: center; justify-content: space-between; gap: 16px;
        border: 1px solid rgba(21,128,61,.26); border-radius: 11px;
        background: var(--sage); padding: 12px 15px; color: var(--pine-text);
        font-size: 12px; line-height: 1.5; margin-top: 10px;
    }}
    .context-strip--red {{ border-color: rgba(220,38,38,.28); background: #fff5f5; color: var(--crimson-text); }}

    .data-table-wrap {{ overflow-x: auto; border: none; border-radius: 12px; background: var(--surface); padding: 4px 10px; }}
    .data-table {{ width: 100%; border-collapse: separate; border-spacing: 0 4px; font-size: 12.5px; }}
    .data-table th {{
        border-bottom: 1px solid var(--border); background: var(--surface-subtle);
        padding: 10px 12px; color: var(--muted); font-size: 10.5px; font-weight: 700;
        letter-spacing: .04em; text-align: left; text-transform: uppercase; white-space: nowrap;
    }}
    .data-table td {{
        border-bottom: 1px solid var(--border); padding: 10px 12px; color: var(--muted); white-space: nowrap;
        transition: background-color .18s ease, color .18s ease;
    }}
    .data-table tbody tr:hover td {{ background: var(--hover-bg); color: var(--text); }}
    .data-table td strong {{ color: var(--text); }}
    .data-table tbody tr:last-child td {{ border-bottom: none; }}
    .text-red {{ color: var(--crimson-text) !important; font-weight: 700; }}
    .text-green {{ color: var(--pine-text) !important; font-weight: 700; }}
    .align-right {{ text-align: right !important; }}
    .forecast-row td {{ background: #fffdf1; color: var(--ochre); }}

    .donut-legend-list {{ display: flex; flex-direction: column; gap: 8px; margin-top: 10px; }}
    .donut-legend-row {{
        display: flex; align-items: center; justify-content: space-between; gap: 12px;
        border: 1px solid var(--border); border-radius: 10px; background: var(--surface);
        padding: 9px 12px; font-size: 12.5px;
        transition: transform .18s ease, border-color .18s ease, background-color .18s ease;
    }}
    .donut-legend-row:hover {{
        transform: translateX(2px);
        border-color: var(--hover-border);
        background: var(--hover-bg);
    }}
    .donut-legend-left {{ display: inline-flex; align-items: center; gap: 8px; font-weight: 600; color: var(--text); }}
    .donut-legend-right {{ display: inline-flex; align-items: center; gap: 10px; color: var(--muted); }}
    .donut-legend-right strong {{ color: var(--text); }}
    .dot {{ display: inline-block; width: 9px; height: 9px; border-radius: 50%; }}

    @media (max-width: 960px) {{
        .business-visual-grid, .matrix-notes-grid {{ grid-template-columns: 1fr; }}
    }}

    {dark_overrides}
    </style>
    """
    render_html(css)


def render_section_head(eyebrow: str, title: str) -> None:
    eyebrow_html = f'<span class="section-eyebrow">{esc(eyebrow)}</span>' if eyebrow else ""
    render_html(f'<div>{eyebrow_html}<h2 class="section-title">{esc(title)}</h2></div>')


def render_kpi_card(label: str, value: str, note: str, badge: str, tone: str = "green", icon_key: str | None = None) -> None:
    icon_svg = ICONS.get(icon_key or "", "")
    icon_html = f'<span class="kpi-icon-badge kpi-icon-badge--{esc(tone)}" aria-hidden="true">{icon_svg}</span>' if icon_svg else ""
    render_html(f"""
    <article class="kpi-card kpi-card--{esc(tone)}">
        <div class="kpi-head">
            <span class="kpi-label">{esc(label)}</span>
            {icon_html}
        </div>
        <strong class="kpi-value">{esc(value)}</strong>
        <div class="kpi-footer">
            <span class="pill pill--{esc(tone)}">{esc(badge)}</span>
            <span>{esc(note)}</span>
        </div>
    </article>
    """)


def render_business_status_banner(data: dict, isp_cost: int, hosting_price: int, forecast_months: int) -> None:
    kpis = data["kpis"]
    summary = data["summary"]
    is_critical = kpis["vs_bep"] < 0 or kpis["total_net_profit"] < 0
    has_attention = (
        summary["overdue_clients_count"] > 0
        or summary["churn_risk_count"] > 0
        or summary["unpaid_vendors_count"] > 0
    )
    status_tone = "red" if is_critical else ("yellow" if has_attention else "green")
    if is_critical:
        heading = "Belum Mencapai BEP" if kpis["vs_bep"] < 0 else "Perlu Pemulihan Profit"
        advice = f"Saran: Tambah {abs(kpis['vs_bep'])} website untuk capai BEP" if kpis["vs_bep"] < 0 else "Saran: Evaluasi biaya & tingkatkan omzet"
    else:
        heading = "Profitabel"
        advice = "Saran: Perlu perhatian tagihan" if has_attention else "Saran: Kondisi sehat, pertahankan layanan"

    max_scale = max(kpis["active_websites"], kpis["bep_isp_ceil"] * 2, 10)
    active_meter_pct = min(100, max(6, round((kpis["active_websites"] / max_scale) * 100)))
    bep_marker_pct = min(94, max(6, round((kpis["bep_isp_ceil"] / max_scale) * 100)))

    events = []
    if summary["overdue_clients_count"] > 0:
        events.append(f"{summary['overdue_clients_count']} klien lewat jatuh tempo")
    if summary["churn_risk_count"] > 0:
        events.append(f"{summary['churn_risk_count']} klien berisiko churn ({format_rupiah(summary['churn_risk_revenue'])}/bln)")
    if summary["unpaid_vendors_count"] > 0:
        events.append(f"{summary['unpaid_vendors_count']} tagihan vendor belum lunas ({format_rupiah(summary['unpaid_vendors_total'])})")

    if kpis["vs_bep"] >= 0:
        bep_cond = f"Kapasitas aktif ({kpis['active_websites']} website) sudah melampaui BEP ISP (+{kpis['vs_bep']} web)"
    else:
        bep_cond = f"Kapasitas aktif ({kpis['active_websites']} website) masih kurang {abs(kpis['vs_bep'])} web dari BEP ISP"

    note = f"{bep_cond}, namun sedang terjadi {', '.join(events)}." if events else f"{bep_cond} dan tidak ada tunggakan tagihan maupun risiko churn tinggi saat ini."

    pts_src = [float(r["pred_hybrid"]) for r in data["bep"]["table"] if r.get("pred_hybrid") is not None]
    if not pts_src:
        pts_src = [0.0]
    min_pt, max_pt = min(pts_src), max(pts_src)
    span_pt = max(1.0, max_pt - min_pt)
    svg_pts = []
    for i, val in enumerate(pts_src):
        x_pct = (i / (len(pts_src) - 1)) * 100 if len(pts_src) > 1 else 100
        y_pct = 82 - ((val - min_pt) / span_pt) * 66
        svg_pts.append((round(x_pct * 3.6, 1), round(y_pct * 0.48, 1)))
    line_path = " ".join(f"{'M' if i == 0 else 'L'} {x} {y}" for i, (x, y) in enumerate(svg_pts))
    area_path = f"{line_path} L {svg_pts[-1][0]} 46 L {svg_pts[0][0]} 46 Z"
    is_pos = kpis["projected_profit"] >= 0
    stroke_col = "#16a34a" if is_pos else "#dc2626"
    last_x, last_y = svg_pts[-1]
    vs_bep_lbl = f"+{kpis['vs_bep']} web" if kpis["vs_bep"] >= 0 else f"{kpis['vs_bep']} web"

    render_html(f"""
    <section class="business-status business-status--{esc(status_tone)}">
        <div class="business-status-head">
            <div>
                <span class="section-eyebrow">Kondisi bisnis pada akhir periode</span>
                <h2>{esc(heading)}</h2>
            </div>
            <span class="pill pill--{esc(status_tone)}">{esc(advice)}</span>
        </div>
        <div class="business-visual-grid">
            <div class="business-visual-tile">
                <div class="bviz-top">
                    <span>Website Aktif vs BEP</span>
                    <strong>{kpis['active_websites']} / {kpis['bep_isp_ceil']} web</strong>
                </div>
                <div class="bviz-meter">
                    <div class="bviz-meter-fill {'is-ok' if kpis['vs_bep'] >= 0 else 'is-warn'}" style="width: {active_meter_pct}%"></div>
                    <span class="bviz-meter-mark" style="left: {bep_marker_pct}%"></span>
                </div>
                <div class="bviz-meta">
                    <span>{kpis['active_clients']} klien aktif</span>
                    <b>{esc(vs_bep_lbl)}</b>
                </div>
            </div>
            <div class="business-visual-tile">
                <div class="bviz-top">
                    <span>Proyeksi {forecast_months} Bln</span>
                    <strong>{esc(format_rupiah(kpis['projected_profit']))}</strong>
                </div>
                <div class="bviz-trend-wrap">
                    <svg class="bviz-trend-svg" viewBox="0 0 360 48" preserveAspectRatio="none">
                        <defs>
                            <linearGradient id="bvizTrendGrad" x1="0" x2="0" y1="0" y2="1">
                                <stop offset="0%" stop-color="{stroke_col}" stop-opacity="0.28" />
                                <stop offset="100%" stop-color="{stroke_col}" stop-opacity="0.02" />
                            </linearGradient>
                        </defs>
                        <line class="bviz-trend-guide" x1="0" x2="360" y1="39" y2="39" />
                        <path d="{area_path}" fill="url(#bvizTrendGrad)" />
                        <path d="{line_path}" fill="none" stroke="{stroke_col}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" />
                        <circle cx="{last_x}" cy="{last_y}" r="4.2" fill="{stroke_col}" stroke="#ffffff" stroke-width="1.8" />
                    </svg>
                </div>
                <div class="bviz-meta">
                    <span>Estimasi Hybrid</span>
                    <b>{'Positif' if is_pos else 'Negatif'}</b>
                </div>
            </div>
        </div>
        <div class="business-status-note">
            <strong>Catatan:</strong> <span>{esc(note)}</span>
        </div>
    </section>
    """)


def render_priority_list(priorities: list[dict]) -> None:
    if not priorities:
        render_html('<div class="content-card"><p class="section-caption">Tidak ada pelanggan aktif dengan skor tinggi.</p></div>')
        return
    cards = []
    for item in priorities:
        amt_cls = "amount-positive" if item["tone"] == "green" else "amount-risk"
        cards.append(f"""
        <article class="priority-item">
            <span class="priority-rank priority-rank--{esc(item['tone'])}">{esc(item['rank'])}</span>
            <div>
                <div class="priority-top">
                    <strong>{esc(item['name'])}</strong>
                    <span class="pill pill--{esc(item['tone'])}">{esc(item['badge'])}</span>
                </div>
                <p>{esc(item['action'])}</p>
                <span class="{amt_cls}">{esc(item['impact'])}</span>
            </div>
        </article>
        """)
    render_html(f'<div class="priority-list">{"".join(cards)}</div>')


def render_overdue_cards(alerts: list[dict]) -> None:
    if not alerts:
        render_html('<div class="content-card"><p class="section-caption" style="margin:0;">Tidak ada tagihan pelanggan yang lewat tempo.</p></div>')
        return
    cards = []
    for alert in alerts:
        cards.append(f"""
        <article class="overdue-card">
            <div class="overdue-card-top">
                <div class="overdue-identity">
                    <span class="overdue-icon" aria-hidden="true">{ICONS['alert_tri']}</span>
                    <strong>{esc(alert['id'])} — {esc(alert['name'])}</strong>
                </div>
                <span class="pill pill--red">{esc(alert['due_label'])}</span>
            </div>
            <div class="overdue-card-meta"><span>{esc(alert['advice'])}</span></div>
        </article>
        """)
    render_html("".join(cards))


def render_matrix_insights(points: list[dict]) -> None:
    critical = [p for p in points if p["x"] >= 55 and p["y"] >= 55]
    churn_only = [p for p in points if p["x"] < 55 and p["y"] >= 55]
    late_only = [p for p in points if p["x"] >= 55 and p["y"] < 55]
    safe = [p for p in points if p["x"] < 55 and p["y"] < 55]

    sum_web = lambda lst: sum(int(p["websites"]) for p in lst)
    fmt_names = lambda lst: ", ".join(f"<strong>{esc(p['name'])} ({p['websites']} web)</strong>" for p in lst) if lst else "<strong>Tidak ada klien di zona ini</strong>"

    total_web = sum_web(points)
    crit_web = sum_web(critical)
    churn_web = sum_web(churn_only)
    late_web = sum_web(late_only)
    safe_web = sum_web(safe)
    risky_web = crit_web + churn_web + late_web
    pct_of = lambda w: round((w / total_web) * 100) if total_web > 0 else 0

    bar_segs = []
    if crit_web > 0:
        bar_segs.append(f'<span class="mzb-seg mzb-seg--red" style="width:{max(4, pct_of(crit_web))}%"></span>')
    if churn_web > 0:
        bar_segs.append(f'<span class="mzb-seg mzb-seg--orange" style="width:{max(3, pct_of(churn_web))}%"></span>')
    if late_web > 0:
        bar_segs.append(f'<span class="mzb-seg mzb-seg--yellow" style="width:{max(4, pct_of(late_web))}%"></span>')
    if safe_web > 0:
        bar_segs.append(f'<span class="mzb-seg mzb-seg--green" style="width:{max(4, pct_of(safe_web))}%"></span>')
    zone_bar_html = f'<div class="matrix-zone-bar">{"".join(bar_segs)}</div>' if total_web > 0 else ""

    top_safe_name = sorted(safe, key=lambda a: a["websites"], reverse=True)[0]["name"] if safe else "—"
    crit_pill = f"{len(critical)} Klien Zona Kritis" if critical else "Tidak Ada Zona Kritis"

    render_html(f"""
    <div class="matrix-insight-box">
        <div class="matrix-insight-head">
            <div class="matrix-insight-title">
                <span class="matrix-insight-dot"></span>
                <strong>Catatan: Apa yang Terjadi pada Matriks Risiko?</strong>
            </div>
            <span class="pill pill--{'red' if critical else 'green'}">{esc(crit_pill)}</span>
        </div>
        <p class="matrix-insight-summary">
            Dari <strong>{len(points)} klien aktif ({total_web} website)</strong>, sebanyak
            <strong>{len(critical) + len(churn_only) + len(late_only)} klien ({risky_web} website)</strong> berada di area
            <strong>waspada/kritis (≥55 telat atau churn)</strong>, sedangkan
            <strong>{len(safe)} klien ({safe_web} website)</strong> berada di <strong>zona aman</strong> dengan kedua skor di bawah 55.
        </p>
        {zone_bar_html}
        <div class="matrix-notes-grid">
            <article class="matrix-note-card matrix-note-card--red">
                <div class="matrix-note-card-top">
                    <strong><i class="zone-dot zone-dot--red"></i>Zona Kritis ({len(critical)})</strong>
                    <span class="pill pill--red">{crit_web} web</span>
                </div>
                <p><strong>Risiko telat &amp; churn tinggi:</strong> {fmt_names(critical)}. <strong>Prioritas tagih langsung</strong> &amp; tawarkan <strong>paket retensi</strong>.</p>
            </article>
            <article class="matrix-note-card matrix-note-card--orange">
                <div class="matrix-note-card-top">
                    <strong><i class="zone-dot zone-dot--orange"></i>Waspada Churn ({len(churn_only)})</strong>
                    <span class="pill pill--orange">{churn_web} web</span>
                </div>
                <p>Skor telat di bawah 55 dan <strong>berisiko berhenti:</strong> {fmt_names(churn_only)}. <strong>Perlu follow-up kepuasan layanan</strong>.</p>
            </article>
            <article class="matrix-note-card matrix-note-card--yellow">
                <div class="matrix-note-card-top">
                    <strong><i class="zone-dot zone-dot--yellow"></i>Risiko Telat ({len(late_only)})</strong>
                    <span class="pill pill--yellow">{late_web} web</span>
                </div>
                <p>Skor churn di bawah 55 dan <strong>sering telat bayar:</strong> {fmt_names(late_only)}. <strong>Kirim pengingat invoice lebih awal</strong>.</p>
            </article>
            <article class="matrix-note-card matrix-note-card--green">
                <div class="matrix-note-card-top">
                    <strong><i class="zone-dot zone-dot--green"></i>Zona Aman ({len(safe)})</strong>
                    <span class="pill pill--green">{safe_web} web</span>
                </div>
                <p><strong>Stabil &amp; tepat waktu</strong> (kontributor terbesar: <strong>{esc(top_safe_name)}</strong>). <strong>Jaga SLA &amp; peluang upsell</strong>.</p>
            </article>
        </div>
    </div>
    """)


def render_ranking_bars(rows: list[tuple[str, int, str, str]]) -> None:
    """rows: list of (label, pct_0_100, value_text, tone_class)"""
    if not rows:
        render_html('<p class="section-caption">Belum ada data peringkat.</p>')
        return
    items = []
    for label, pct, val_text, tone in rows:
        fill_cls = f"ranking-fill ranking-fill--{tone}" if tone else "ranking-fill"
        items.append(f"""
        <div class="ranking-row">
            <span title="{esc(label)}">{esc(label)}</span>
            <div class="ranking-track"><b class="{esc(fill_cls)}" style="width:{min(100, max(0, pct))}%"></b></div>
            <strong>{esc(val_text)}</strong>
        </div>
        """)
    render_html(f'<div class="ranking-list">{"".join(items)}</div>')


def render_styled_table(headers: list[tuple[str, str]], rows_html: list[str]) -> None:
    ths = "".join(
        f'<th class="{esc(cls)}">{esc(label)}</th>' if cls else f"<th>{esc(label)}</th>"
        for label, cls in headers
    )
    body = "".join(rows_html) if rows_html else f'<tr><td colspan="{len(headers)}">Tidak ada data.</td></tr>'
    render_html(f"""
    <div class="data-table-wrap">
        <table class="data-table">
            <thead><tr>{ths}</tr></thead>
            <tbody>{body}</tbody>
        </table>
    </div>
    """)
