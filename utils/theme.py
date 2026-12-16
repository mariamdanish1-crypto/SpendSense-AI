"""
SpendSense AI - visual theme.

Two helpers:
    inject_theme(language)  -> adds fonts + all CSS (call once, near the top of app.py)
    render_hero(title, subtitle) -> the dark header band at the top of the page
"""

import html
import streamlit as st

# -----------------------------
# DESIGN TOKENS
# -----------------------------
INK = "#0F2A2E"        # deep teal-ink: header band, headings
JADE = "#0E8F6E"       # main accent: buttons, focus, active tab
JADE_DARK = "#0A6F55"  # button hover
GOLD = "#C9A24B"       # thin accent line only (used once, in the header)
MIST = "#F2F5F4"       # page background
CARD = "#FFFFFF"       # card surfaces
LINE = "#DDE5E3"       # borders
MUTED = "#5B6F72"      # secondary text


def _base_css():
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap');

:root {{
    --ink: {INK};
    --jade: {JADE};
    --jade-dark: {JADE_DARK};
    --gold: {GOLD};
    --mist: {MIST};
    --card: {CARD};
    --line: {LINE};
    --muted: {MUTED};
    --radius-lg: 18px;
    --radius-md: 12px;
    --radius-sm: 8px;
}}

/* ---------- Page ---------- */
html, body, .stApp, [class*="css"] {{
    font-family: 'Manrope', 'IBM Plex Sans Arabic', -apple-system, 'Segoe UI', sans-serif;
}}
.stApp {{
    background: var(--mist);
    color: var(--ink);
}}
[data-testid="stHeader"] {{ background: transparent; }}
#MainMenu, footer {{ visibility: hidden; }}

.block-container {{
    max-width: 1180px;
    padding: 1.5rem 2rem 4rem 2rem;
}}

/* ---------- Typography ---------- */
h1, h2, h3, h4 {{
    color: var(--ink);
    letter-spacing: -0.01em;
    font-weight: 700;
}}
h2 {{ font-size: 1.55rem; margin-top: 0.5rem; }}
h3 {{ font-size: 1.2rem; }}
[data-testid="stCaptionContainer"], .stCaption {{ color: var(--muted); }}

hr {{
    border: none;
    border-top: 1px solid var(--line);
    margin: 2.2rem 0;
}}

/* ---------- Hero header ---------- */
.ss-hero {{
    background: var(--ink);
    color: #FFFFFF;
    border-radius: 22px;
    padding: 2rem 2.2rem;
    margin-bottom: 1.6rem;
    border-bottom: 3px solid var(--gold);
}}
.ss-hero h1 {{
    color: #FFFFFF;
    font-size: clamp(1.6rem, 4vw, 2.4rem);
    font-weight: 800;
    margin: 0 0 0.35rem 0;
    padding: 0;
}}
.ss-hero p {{
    color: rgba(255, 255, 255, 0.78);
    font-size: clamp(0.92rem, 2.2vw, 1.05rem);
    margin: 0;
    max-width: 60ch;
    line-height: 1.55;
}}

/* ---------- Cards: forms, expanders, containers ---------- */
[data-testid="stForm"],
[data-testid="stExpander"],
[data-testid="stVerticalBlockBorderWrapper"]:has(> div > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]) {{
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: var(--radius-lg);
    box-shadow: 0 1px 2px rgba(15, 42, 46, 0.04);
}}
[data-testid="stForm"] {{ padding: 1.4rem; }}
[data-testid="stExpander"] summary {{ font-weight: 600; }}

/* ---------- Metrics ---------- */
[data-testid="stMetric"] {{
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: var(--radius-lg);
    padding: 1.1rem 1.2rem;
    box-shadow: 0 1px 2px rgba(15, 42, 46, 0.04);
}}
[data-testid="stMetricLabel"] {{ color: var(--muted); font-weight: 600; }}
[data-testid="stMetricValue"] {{
    color: var(--ink);
    font-weight: 800;
    font-size: clamp(1.3rem, 3vw, 1.9rem);
}}

/* ---------- Buttons ---------- */
.stButton > button,
.stFormSubmitButton > button,
.stDownloadButton > button {{
    border-radius: var(--radius-md);
    border: 1px solid var(--line);
    background: var(--card);
    color: var(--ink);
    font-weight: 600;
    padding: 0.55rem 1.2rem;
    min-height: 2.8rem;
    transition: background 0.15s ease, border-color 0.15s ease;
}}
.stButton > button:hover,
.stFormSubmitButton > button:hover,
.stDownloadButton > button:hover {{
    border-color: var(--jade);
    color: var(--jade-dark);
}}
button[kind="primary"],
button[kind="primaryFormSubmit"],
[data-testid="stBaseButton-primary"],
[data-testid="stBaseButton-primaryFormSubmit"] {{
    background: var(--jade) !important;
    border: 1px solid var(--jade) !important;
    color: #FFFFFF !important;
}}
button[kind="primary"]:hover,
button[kind="primaryFormSubmit"]:hover,
[data-testid="stBaseButton-primary"]:hover,
[data-testid="stBaseButton-primaryFormSubmit"]:hover {{
    background: var(--jade-dark) !important;
    border-color: var(--jade-dark) !important;
    color: #FFFFFF !important;
}}

/* ---------- Inputs ---------- */
[data-baseweb="input"],
[data-baseweb="base-input"],
[data-baseweb="select"] > div,
[data-baseweb="textarea"],
.stTextInput input,
.stNumberInput input,
.stDateInput input {{
    border-radius: var(--radius-md) !important;
}}
[data-baseweb="input"],
[data-baseweb="select"] > div,
[data-baseweb="textarea"] {{
    background: var(--card);
    border: 1px solid var(--line);
}}
[data-baseweb="input"]:focus-within,
[data-baseweb="select"] > div:focus-within,
[data-baseweb="textarea"]:focus-within {{
    border-color: var(--jade);
    box-shadow: 0 0 0 3px rgba(14, 143, 110, 0.18);
}}
label, [data-testid="stWidgetLabel"] p {{
    font-weight: 600;
    color: var(--ink);
}}

/* ---------- File uploader (receipt scanner) ---------- */
[data-testid="stFileUploaderDropzone"] {{
    background: var(--card);
    border: 1.5px dashed #B9C9C6;
    border-radius: var(--radius-lg);
    padding: 1.6rem;
}}
[data-testid="stFileUploaderDropzone"]:hover {{ border-color: var(--jade); }}

/* ---------- Tabs ---------- */
[data-baseweb="tab-list"] {{ gap: 0.4rem; border-bottom: 1px solid var(--line); }}
[data-baseweb="tab"] {{ font-weight: 600; padding: 0.6rem 1rem; }}
[data-baseweb="tab-highlight"] {{ background: var(--jade) !important; height: 3px; }}

/* ---------- Tables and charts ---------- */
[data-testid="stDataFrame"],
[data-testid="stTable"] {{
    border: 1px solid var(--line);
    border-radius: var(--radius-lg);
    overflow: hidden;
    background: var(--card);
}}
[data-testid="stPlotlyChart"],
[data-testid="stVegaLiteChart"],
[data-testid="stArrowVegaLiteChart"] {{
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: var(--radius-lg);
    padding: 0.6rem;
}}

/* ---------- Alerts ---------- */
[data-testid="stAlert"] {{
    border-radius: var(--radius-md);
    border: 1px solid var(--line);
}}

/* ---------- Progress bars (budgets) ---------- */
[data-testid="stProgress"] > div > div {{ background: #DCE6E4; border-radius: 999px; }}
[data-testid="stProgress"] > div > div > div {{ background: var(--jade); border-radius: 999px; }}

/* ---------- Keyboard focus ---------- */
button:focus-visible, a:focus-visible, [role="tab"]:focus-visible {{
    outline: 3px solid rgba(14, 143, 110, 0.5);
    outline-offset: 2px;
}}

/* ---------- Tablet ---------- */
@media (max-width: 992px) {{
    .block-container {{ padding: 1.2rem 1.2rem 3rem 1.2rem; }}
}}

/* ---------- Phone ---------- */
@media (max-width: 768px) {{
    .block-container {{ padding: 0.8rem 0.9rem 3rem 0.9rem; }}
    .ss-hero {{ padding: 1.4rem 1.25rem; border-radius: 18px; }}
    h2 {{ font-size: 1.3rem; }}

    /* Stack columns, but keep metric cards two per row */
    [data-testid="stHorizontalBlock"] {{ flex-wrap: wrap !important; gap: 0.75rem !important; }}
    [data-testid="stColumn"] {{
        min-width: 100% !important;
        flex: 1 1 100% !important;
    }}
    [data-testid="stColumn"]:has([data-testid="stMetric"]) {{
        min-width: calc(50% - 0.4rem) !important;
        flex: 1 1 calc(50% - 0.4rem) !important;
    }}

    [data-testid="stForm"] {{ padding: 1rem; }}
    .stButton > button, .stFormSubmitButton > button {{ width: 100%; }}
    hr {{ margin: 1.5rem 0; }}
}}

/* ---------- Respect reduced motion ---------- */
@media (prefers-reduced-motion: reduce) {{
    * {{ transition: none !important; animation: none !important; }}
}}
</style>
"""


def _rtl_css():
    # Arabic: flip the reading direction, keep charts/tables/numbers readable
    return """
<style>
.stApp, .block-container, [data-testid="stSidebar"] {
    direction: rtl;
    text-align: right;
}
.ss-hero { text-align: right; }
[data-testid="stPlotlyChart"],
[data-testid="stVegaLiteChart"],
[data-testid="stArrowVegaLiteChart"],
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    direction: ltr;
}
[data-testid="stMetric"] { text-align: right; }
.stTextInput input, .stNumberInput input { text-align: right; }
</style>
"""


def inject_theme(language="English"):
    """Call once near the top of app.py, right after st.set_page_config."""
    st.markdown(_base_css(), unsafe_allow_html=True)
    if language == "Arabic":
        st.markdown(_rtl_css(), unsafe_allow_html=True)


def render_hero(title, subtitle=""):
    """Dark header band shown at the top of the page and on the login screen."""
    safe_title = html.escape(str(title))
    safe_subtitle = html.escape(str(subtitle))
    st.markdown(
        f'<div class="ss-hero"><h1>{safe_title}</h1><p>{safe_subtitle}</p></div>',
        unsafe_allow_html=True,
    )
