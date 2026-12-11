# style.py — studio styling, nocturnal wind/snow & transition.
import html
import re

import streamlit as st

from images import BG_IMAGE, HERO_IMAGE


# ====================================================================
# 5. STUDIO STYLING, NOCTURNAL WIND/SNOW & DEMON SLAYER TRANSITION
# ====================================================================

THEMES = {
    "Abyss":    {"tint": "#130e1c", "accent": "#9d6fd0", "soft": "#c8a6f5"},
    "Stone":    {"tint": "#11151c", "accent": "#7e95b0", "soft": "#b6c7db"},
    "Ocean":    {"tint": "#0b1622", "accent": "#4d96d1", "soft": "#96c7f0"},
    "Amber":    {"tint": "#1c140c", "accent": "#c98a4b", "soft": "#ebd0b0"},
    "Forest":   {"tint": "#0d1a14", "accent": "#4ca673", "soft": "#9ed9b6"},
    "Crimson":  {"tint": "#1f0e16", "accent": "#cc5c88", "soft": "#f2a7c4"},
}

def current_theme():
    return THEMES.get(st.session_state.get("theme", "Abyss"), THEMES["Abyss"])

def render_ambient_atmosphere(accent_hex):
    """Subtle drifting frost/ash motes and nocturnal wind currents over the stone backdrop."""
    specs = [
        (4, 3, 13, 0, 26), (11, 2, 16, -4, 34), (19, 3.5, 12, -2, 22),
        (26, 2, 18, -7, 30), (34, 3, 14, -3, 28), (42, 2.5, 19, -9, 36),
        (49, 3, 13, -1, 24), (57, 2, 15, -6, 32), (64, 3.5, 12, -5, 25),
        (72, 2.5, 17, -8, 35), (79, 3, 14, -2, 27), (86, 2, 16, -10, 31),
        (93, 3, 13, -4, 23), (15, 2.5, 20, -11, 38), (38, 2, 15, -6, 29),
        (61, 3, 14, -3, 26), (83, 2.5, 18, -8, 33), (96, 2, 15, -5, 28),
    ]
    motes_html = "".join(
        f'<span class="frost-mote" style="left:{left}%;width:{size}px;height:{size}px;'
        f'animation-duration:{dur}s;animation-delay:{delay}s;--drift:{drift}px;'
        f'box-shadow:0 0 8px {accent_hex}66;"></span>'
        for left, size, dur, delay, drift in specs
    )
    st.markdown(f"""
    <div class="ambient-layer" aria-hidden="true">
        <div class="wind-streak w1"></div>
        <div class="wind-streak w2"></div>
        <div class="wind-streak w3"></div>
        {motes_html}
    </div>
    """, unsafe_allow_html=True)

def apply_style():
    st.set_page_config(
        page_title="IEM Store · Studio & Governance",
        page_icon="🎧",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    t = current_theme()
    logged_in = st.session_state.get("user") is not None

    overlay_alpha = "0.86" if logged_in else "0.62"
    page_bg = (
        f"background: linear-gradient({t['tint']}e0, {t['tint']}eb), "
        f"url('{BG_IMAGE}') center/cover fixed !important;"
        if logged_in else
        f"background: linear-gradient({t['tint']}99, {t['tint']}b3), "
        f"url('{BG_IMAGE}') center/cover fixed !important;"
    )

    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
        font-size: 17px;
    }}

    .stApp, [data-testid="stAppViewContainer"] {{
        {page_bg}
        color: #f3f1f8 !important;
    }}

    /* Hide default Streamlit chrome without breaking popovers */
    #MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {{
        display: none !important;
    }}
    [data-testid="stHeader"] {{
        background: transparent !important;
    }}
    .block-container {{
        padding-top: 1.75rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1380px !important;
        position: relative;
        z-index: 2;
    }}

    /* Typography */
    h1, h2, h3, h4 {{
        color: #ffffff !important;
        font-weight: 800 !important;
        letter-spacing: -0.02em !important;
    }}
    h1 {{ font-size: 2.7rem !important; }}
    h2 {{ font-size: 1.95rem !important; }}
    h3 {{ font-size: 1.5rem !important; }}
    p, span, label, div {{
        color: #ece8f6;
        font-weight: 500;
    }}
    small, [data-testid="stCaptionContainer"] p {{
        color: #beb6d0 !important;
        font-size: 0.98rem !important;
    }}

    /* Smoked architectural glass panels */
    [data-testid="stVerticalBlockBorderWrapper"] {{
        background: rgba(16, 14, 24, {overlay_alpha}) !important;
        backdrop-filter: blur(14px) !important;
        -webkit-backdrop-filter: blur(14px) !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-top: 2px solid {t['accent']} !important;
        border-radius: 2px !important;
        padding: 1.45rem 1.55rem !important;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.45) !important;
    }}

    /* Left governance sidebar rail */
    [data-testid="stVerticalBlockBorderWrapper"]:has(.nav-rail-header) {{
        min-height: 82vh;
        background: rgba(12, 10, 19, 0.90) !important;
        border-top: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-left: 3px solid {t['accent']} !important;
    }}

    /* Buttons */
    .stButton > button, [data-testid="stDownloadButton"] > button {{
        background: {t['accent']} !important;
        color: #ffffff !important;
        border: 1px solid rgba(255, 255, 255, 0.18) !important;
        border-radius: 2px !important;
        padding: 1.05rem 1.7rem !important;
        font-size: 1.12rem !important;
        font-weight: 700 !important;
        transition: all 0.15s ease !important;
    }}
    .stButton > button:hover, [data-testid="stDownloadButton"] > button:hover {{
        filter: brightness(1.12);
        border-color: #ffffff !important;
    }}
    .stButton > button[kind="secondary"] {{
        background: rgba(255, 255, 255, 0.06) !important;
        border: 1px solid rgba(255, 255, 255, 0.22) !important;
        color: #f3f1f8 !important;
    }}
    .stButton > button[kind="secondary"]:hover {{
        border-color: {t['accent']} !important;
        background: rgba(255, 255, 255, 0.11) !important;
    }}

    /* FIXED Theme Popover Button */
    [data-testid="stPopover"] button,
    [data-testid="stPopoverButton"] {{
        background: rgba(22, 19, 34, 0.92) !important;
        color: #ffffff !important;
        border: 1px solid {t['accent']} !important;
        border-radius: 2px !important;
        padding: 0.75rem 1.25rem !important;
        font-size: 1.02rem !important;
        font-weight: 700 !important;
    }}
    [data-testid="stPopover"] button:hover,
    [data-testid="stPopoverButton"]:hover {{
        background: {t['accent']} !important;
        color: #ffffff !important;
    }}
    [data-testid="stPopover"] button p,
    [data-testid="stPopover"] button span,
    [data-testid="stPopoverButton"] p {{
        color: #ffffff !important;
    }}
    [data-testid="stPopoverBody"] {{
        background: #14111f !important;
        border: 1px solid {t['accent']} !important;
        border-radius: 2px !important;
    }}

    /* Inputs & Selectboxes */
    [data-testid="stTextInput"] input,
    [data-testid="stNumberInput"] input {{
        background: rgba(255, 255, 255, 0.07) !important;
        color: #ffffff !important;
        border: 1px solid rgba(255, 255, 255, 0.18) !important;
        border-radius: 2px !important;
        font-size: 1.08rem !important;
        font-weight: 600 !important;
        padding: 0.85rem 1rem !important;
    }}
    [data-testid="stTextInput"] input:focus,
    [data-testid="stNumberInput"] input:focus {{
        border-color: {t['accent']} !important;
        box-shadow: 0 0 0 1px {t['accent']} !important;
    }}
    [data-testid="stTextInput"] input::placeholder {{
        color: rgba(255, 255, 255, 0.42) !important;
    }}
    [data-testid="stSelectbox"] [data-baseweb="select"] > div {{
        background: rgba(255, 255, 255, 0.07) !important;
        border: 1px solid rgba(255, 255, 255, 0.18) !important;
        border-radius: 2px !important;
        color: #ffffff !important;
    }}
    [data-baseweb="popover"], [data-baseweb="menu"] {{
        background: #161322 !important;
        border: 1px solid rgba(255, 255, 255, 0.15) !important;
    }}
    [data-baseweb="menu"] li {{
        color: #f3f1f8 !important;
    }}
    [data-baseweb="menu"] li:hover {{
        background: {t['accent']}44 !important;
    }}
    [data-testid="stSelectbox"] [data-baseweb="select"] * {{
        font-size: 1.08rem !important;
        font-weight: 600 !important;
    }}
    [data-testid="stExpander"] summary p {{
        font-size: 1.12rem !important;
        font-weight: 700 !important;
        color: #ffffff !important;
    }}

    /* Radio Navigation Items */
    [data-testid="stRadio"] label {{
        padding: 0.75rem 0.4rem !important;
        font-size: 1.12rem !important;
        font-weight: 600 !important;
        color: #e6e2f0 !important;
        border-bottom: 1px solid rgba(255, 255, 255, 0.06);
    }}
    [data-testid="stRadio"] label:hover {{
        color: {t['soft']} !important;
    }}

    /* Tabs */
    [data-testid="stTabs"] [role="tab"] {{
        color: #b8b0c8 !important;
        font-weight: 700 !important;
        font-size: 1.12rem !important;
        padding: 0.6rem 1.1rem !important;
    }}
    [data-testid="stTabs"] [aria-selected="true"] {{
        color: #ffffff !important;
        border-bottom-color: {t['accent']} !important;
    }}

    /* Metrics */
    div[data-testid="stMetric"] {{
        background: rgba(16, 14, 24, 0.86) !important;
        border: 1px solid rgba(255, 255, 255, 0.12) !important;
        border-left: 3px solid {t['accent']} !important;
        border-radius: 2px !important;
        padding: 1.2rem 1.35rem !important;
    }}
    [data-testid="stMetricLabel"] p {{
        color: #beb6d0 !important;
        font-size: 0.92rem !important;
        font-weight: 700 !important;
        text-transform: uppercase;
        letter-spacing: 0.06em;
    }}
    [data-testid="stMetricValue"] {{
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 2.3rem !important;
        font-weight: 700 !important;
        color: #ffffff !important;
    }}

    /* Price & Monospace Badges */
    .price {{
        font-family: 'JetBrains Mono', monospace !important;
        color: {t['soft']} !important;
        font-weight: 700;
        font-size: 1.45rem;
    }}
    .meta-tag {{
        display: inline-block;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.86rem;
        font-weight: 600;
        padding: 3px 9px;
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.14);
        color: #d8d2e6;
        margin-right: 4px;
    }}

    /* Hero Banner */
    .hero-banner {{
        background: linear-gradient(90deg, rgba(13, 11, 20, 0.92) 0%, rgba(13, 11, 20, 0.45) 60%, rgba(13, 11, 20, 0.25) 100%),
                    url('{HERO_IMAGE}') center/cover;
        border: 1px solid rgba(255, 255, 255, 0.14);
        border-left: 4px solid {t['accent']};
        border-radius: 2px;
        min-height: 230px;
        display: flex;
        align-items: flex-end;
        padding: 1.8rem 2.1rem;
        margin-bottom: 1rem;
    }}
    .hero-banner h1 {{
        margin: 0 !important;
        font-size: 2.7rem !important;
    }}
    .hero-banner p {{
        margin: 0.25rem 0 0 !important;
        color: #ddd6ec !important;
        font-size: 1.18rem !important;
        font-weight: 500 !important;
    }}

    /* Front Page Ambient Frost Motes & Cool Wind Streaks */
    .ambient-layer {{
        position: fixed;
        inset: 0;
        pointer-events: none;
        z-index: 1;
        overflow: hidden;
    }}
    .frost-mote {{
        position: absolute;
        top: -12px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(255,255,255,0.85) 0%, {t['soft']}66 70%, transparent 100%);
        box-shadow: 0 0 6px {t['accent']}55;
        opacity: 0;
        animation-name: frost-fall;
        animation-timing-function: linear;
        animation-iteration-count: infinite;
    }}
    @keyframes frost-fall {{
        0%   {{ transform: translate3d(0, -10px, 0); opacity: 0; }}
        15%  {{ opacity: 0.55; }}
        85%  {{ opacity: 0.45; }}
        100% {{ transform: translate3d(var(--drift, 30px), 104vh, 0); opacity: 0; }}
    }}
    .wind-streak {{
        position: absolute;
        left: -35%;
        width: 35%;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.16), {t['soft']}33, transparent);
        opacity: 0;
        animation: wind-gust 9s ease-in-out infinite;
    }}
    .wind-streak.w1 {{ top: 22%; animation-delay: 0s; }}
    .wind-streak.w2 {{ top: 54%; animation-delay: 3.2s; width: 45%; }}
    .wind-streak.w3 {{ top: 79%; animation-delay: 6.1s; width: 30%; }}
    @keyframes wind-gust {{
        0%   {{ transform: translateX(0) skewX(-18deg); opacity: 0; }}
        25%  {{ opacity: 0.65; }}
        65%  {{ opacity: 0.35; }}
        100% {{ transform: translateX(420%) skewX(-18deg); opacity: 0; }}
    }}

    /* Demon Slayer Sumi-e & Breathing Energy Page Transition */
    .ds-slash-wrap {{
        position: fixed;
        inset: 0;
        z-index: 9999;
        pointer-events: none;
        overflow: hidden;
    }}
    .ds-slash-wrap svg {{
        width: 115vw;
        height: 100vh;
        display: block;
        animation: ds-sweep 1.25s cubic-bezier(0.45, 0, 0.2, 1) forwards;
    }}
    @keyframes ds-sweep {{
        0%   {{ transform: translateX(-105%) skewX(-10deg); opacity: 0; }}
        18%  {{ opacity: 1; }}
        42%  {{ transform: translateX(-5%) skewX(-5deg);  opacity: 1; }}
        62%  {{ transform: translateX(-5%) skewX(-5deg);  opacity: 1; }}
        100% {{ transform: translateX(105%) skewX(0deg);   opacity: 0; }}
    }}

    [data-testid="StyledFullScreenButton"], [data-testid="stImage"] button {{
        display: none !important;
    }}
    hr {{
        border-color: rgba(255, 255, 255, 0.10) !important;
        margin: 1rem 0 !important;
    }}
    </style>
    """, unsafe_allow_html=True)

    # Render subtle wind & frost particles only on the front login view
    if not logged_in:
        render_ambient_atmosphere(t["accent"])

    # Trigger Demon Slayer slash transition on page/view changes
    if st.session_state.get("show_wave"):
        st.session_state.show_wave = False
        st.markdown(f"""
        <div class="ds-slash-wrap" aria-hidden="true">
          <svg viewBox="0 0 1440 900" preserveAspectRatio="none">
            <path d="M-100,0 L1180,0 C1060,210 1310,360 1140,560 C1020,700 1240,810 1110,900 L-100,900 Z"
                  fill="#0b0912" opacity="0.94"/>
            <path d="M1180,0 C1060,210 1310,360 1140,560 C1020,700 1240,810 1110,900 L1165,900 C1295,810 1075,700 1195,560 C1365,360 1115,210 1235,0 Z"
                  fill="{t['accent']}" opacity="0.95"/>
            <path d="M1235,0 C1115,210 1365,360 1195,560 C1075,700 1295,810 1165,900 L1182,900 C1312,810 1092,700 1212,560 C1382,360 1132,210 1252,0 Z"
                  fill="#ffffff" opacity="0.92"/>
          </svg>
        </div>
        """, unsafe_allow_html=True)

def hero_banner(title, tagline):
    st.markdown(
        f'<div class="hero-banner"><div><h1>{html.escape(title)}</h1>'
        f'<p>{html.escape(tagline)}</p></div></div>',
        unsafe_allow_html=True,
    )

def theme_popover():
    t_name = st.session_state.get("theme", "Abyss")
    with st.popover(f"🎨 Theme · {t_name}", use_container_width=True):
        st.caption("Select Studio Accent")
        st.radio("Colour Theme", list(THEMES), key="theme", label_visibility="collapsed")

def _rich(msg):
    safe = html.escape(msg)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", safe)

def _box(msg, bg, fg, border):
    st.markdown(
        f'<div style="background:{bg};color:{fg};border:1px solid {border};'
        f'border-left:4px solid {border};border-radius:2px;'
        f'padding:1.05rem 1.3rem;margin:0.6rem 0;font-size:1.08rem;font-weight:600">{_rich(msg)}</div>',
        unsafe_allow_html=True,
    )

def error_box(msg):
    _box(msg, "rgba(110, 20, 28, 0.65)", "#ffd6d9", "#f05252")

def info_box(msg):
    _box(msg, "rgba(22, 52, 92, 0.65)", "#d6e8ff", "#5c9ce6")

def warn_box(msg):
    _box(msg, "rgba(105, 68, 12, 0.65)", "#ffebb8", "#e3a008")

def success_box(msg):
    _box(msg, "rgba(18, 78, 38, 0.65)", "#cef5d8", "#31c48d")
