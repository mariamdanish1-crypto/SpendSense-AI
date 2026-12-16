"""
SpendSense AI - soft luxury theme.

    inject_theme(language)       -> fonts + all CSS (call once after st.set_page_config)
    render_hero(title, subtitle) -> the soft blush header at the top of the page
    section_card(name)           -> a card container; use:  with section_card("expense"): ...
"""

import html
import streamlit as st

# -----------------------------
# SOFT LUXURY PALETTE
# -----------------------------
INK = "#3A2E33"         # warm plum-espresso: text and headings
MAUVE = "#9A6B78"       # dusty mauve: buttons, focus, active tab
MAUVE_DARK = "#7F5663"  # hover
CHAMPAGNE = "#BFA27A"   # fine gold lines
PEARL = "#F8F4F3"       # page background
CARD = "#FFFDFC"        # card surface
LINE = "#E8DDDA"        # soft borders
MUTED = "#7A6B6E"       # secondary text
BLUSH = "#F1E4E2"       # hero + soft fills

# Pastel set you can paste into utils/translations.py (PASTEL_COLORS) for charts
LUXURY_CHART_COLORS = [
    "#C9A0A8", "#D9BFA9", "#B9A58A", "#A8B8A8",
    "#B8A9C9", "#E3C7B0", "#9FB1C0", "#D6B5B0",
]


def _base_css():
    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=Manrope:wght@400;500;600;700&family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&display=swap');

:root {{
    --ink: {INK};
    --mauve: {MAUVE};
    --mauve-dark: {MAUVE_DARK};
    --champagne: {CHAMPAGNE};
    --pearl: {PEARL};
    --card: {CARD};
    --line: {LINE};
    --muted: {MUTED};
    --blush: {BLUSH};
    --shadow: 0 10px 34px rgba(90, 60, 70, 0.07);
}}

/* ---------- Page ---------- */
html, body, .stApp, [class*="css"] {{
    font-family: 'Manrope', 'IBM Plex Sans Arabic', -apple-system, 'Segoe UI', sans-serif;
}}
.stApp {{
    background: var(--pearl);
    color: var(--ink);
}}
[data-testid="stHeader"] {{ background: transparent; }}
#MainMenu, footer {{ visibility: hidden; }}

.block-container {{
    max-width: 1160px;
    padding: 1.5rem 2rem 4rem 2rem;
}}

/* ---------- Typography ---------- */
h1, h2, h3, h4 {{
    font-family: 'Cormorant Garamond', 'IBM Plex Sans Arabic', Georgia, serif;
    color: var(--ink);
    font-weight: 600;
    letter-spacing: 0;
}}
h2 {{ font-size: 2rem; margin: 0 0 0.6rem 0; padding-top: 0; }}
h3 {{ font-size: 1.5rem; }}
p, li, label {{ line-height: 1.6; }}
[data-testid="stCaptionContainer"], .stCaption {{ color: var(--muted); }}

hr {{
    border: none;
    border-top: 1px solid var(--line);
    margin: 1.8rem 0;
}}

/* ---------- Hero ---------- */
.ss-hero {{
    background: linear-gradient(120deg, #EBDCD6 0%, #F5EAE8 55%, #F8F1EE 100%);
    border: 1px solid var(--line);
    border-bottom: 2px solid var(--champagne);
    border-radius: 24px;
    padding: 2.4rem 2.4rem;
    margin-bottom: 1.6rem;
}}
.ss-hero h1 {{
    font-family: 'Cormorant Garamond', 'IBM Plex Sans Arabic', Georgia, serif;
    color: var(--ink);
    font-size: clamp(2rem, 5vw, 3.2rem);
    font-weight: 600;
    line-height: 1.1;
    margin: 0 0 0.5rem 0;
    padding: 0;
}}
.ss-hero p {{
    color: var(--muted);
    font-size: clamp(0.95rem, 2.2vw, 1.08rem);
    margin: 0;
    max-width: 58ch;
}}

/* ---------- Section cards (created by section_card) ---------- */
[class*="st-key-ss_card_"] {{
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 22px;
    box-shadow: var(--shadow);
    padding: 1.6rem 1.6rem 1.4rem 1.6rem;
    margin-bottom: 1.4rem;
}}

/* Forms and expanders inside cards stay quiet */
[data-testid="stForm"] {{
    background: transparent;
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: 1.2rem;
}}
[data-testid="stExpander"] {{
    background: transparent;
    border: 1px solid var(--line);
    border-radius: 16px;
}}
[data-testid="stExpander"] summary {{ font-weight: 600; }}

/* ---------- Metrics ---------- */
[data-testid="stMetric"] {{
    background: var(--pearl);
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: 1rem 1.2rem;
}}
[data-testid="stMetricLabel"] {{ color: var(--muted); font-weight: 600; }}
[data-testid="stMetricValue"] {{
    font-family: 'Cormorant Garamond', 'IBM Plex Sans Arabic', Georgia, serif;
    font-variant-numeric: lining-nums;
    color: var(--ink);
    font-weight: 700;
    font-size: clamp(1.7rem, 3.5vw, 2.3rem);
}}

/* ---------- Buttons ---------- */
.stButton > button,
.stFormSubmitButton > button,
.stDownloadButton > button {{
    border-radius: 999px;
    border: 1px solid var(--line);
    background: var(--card);
    color: var(--ink);
    font-weight: 600;
    padding: 0.55rem 1.5rem;
    min-height: 2.8rem;
    transition: background 0.15s ease, border-color 0.15s ease;
}}
.stButton > button:hover,
.stFormSubmitButton > button:hover,
.stDownloadButton > button:hover {{
    border-color: var(--mauve);
    color: var(--mauve-dark);
}}
button[kind="primary"],
button[kind="primaryFormSubmit"],
[data-testid="stBaseButton-primary"],
[data-testid="stBaseButton-primaryFormSubmit"] {{
    background: var(--mauve) !important;
    border: 1px solid var(--mauve) !important;
    color: #FFFFFF !important;
}}
button[kind="primary"]:hover,
button[kind="primaryFormSubmit"]:hover,
[data-testid="stBaseButton-primary"]:hover,
[data-testid="stBaseButton-primaryFormSubmit"]:hover {{
    background: var(--mauve-dark) !important;
    border-color: var(--mauve-dark) !important;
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
    border-radius: 14px !important;
}}
[data-baseweb="input"],
[data-baseweb="select"] > div,
[data-baseweb="textarea"] {{
    background: #FFFFFF;
    border: 1px solid var(--line);
}}
[data-baseweb="input"]:focus-within,
[data-baseweb="select"] > div:focus-within,
[data-baseweb="textarea"]:focus-within {{
    border-color: var(--mauve);
    box-shadow: 0 0 0 3px rgba(154, 107, 120, 0.18);
}}
label, [data-testid="stWidgetLabel"] p {{
    font-weight: 600;
    color: var(--ink);
}}

/* ---------- File uploader ---------- */
[data-testid="stFileUploaderDropzone"] {{
    background: var(--pearl);
    border: 1.5px dashed #D5C4BF;
    border-radius: 20px;
    padding: 1.6rem;
}}
[data-testid="stFileUploaderDropzone"]:hover {{ border-color: var(--mauve); }}

/* ---------- Tabs ---------- */
[data-baseweb="tab-list"] {{ gap: 0.4rem; border-bottom: 1px solid var(--line); }}
[data-baseweb="tab"] {{ font-weight: 600; padding: 0.6rem 1rem; }}
[data-baseweb="tab-highlight"] {{ background: var(--champagne) !important; height: 3px; }}

/* ---------- Tables and charts ---------- */
[data-testid="stDataFrame"],
[data-testid="stTable"] {{
    border: 1px solid var(--line);
    border-radius: 18px;
    overflow: hidden;
    background: #FFFFFF;
}}
[data-testid="stPlotlyChart"],
[data-testid="stVegaLiteChart"],
[data-testid="stArrowVegaLiteChart"] {{
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: 0.6rem;
}}

/* ---------- Alerts ---------- */
[data-testid="stAlert"] {{
    border-radius: 16px;
    border: 1px solid var(--line);
}}

/* ---------- Progress bars (budgets) ---------- */
[data-testid="stProgress"] > div > div {{ background: #EADFDC; border-radius: 999px; }}
[data-testid="stProgress"] > div > div > div {{ background: var(--mauve); border-radius: 999px; }}

/* ---------- Keyboard focus ---------- */
button:focus-visible, a:focus-visible, [role="tab"]:focus-visible {{
    outline: 3px solid rgba(154, 107, 120, 0.5);
    outline-offset: 2px;
}}

/* ---------- Tablet ---------- */
@media (max-width: 992px) {{
    .block-container {{ padding: 1.2rem 1.1rem 3rem 1.1rem; }}
}}

/* ---------- Phone ---------- */
@media (max-width: 768px) {{
    .block-container {{ padding: 0.8rem 0.7rem 3rem 0.7rem; }}
    .ss-hero {{ padding: 1.6rem 1.3rem; border-radius: 20px; }}
    [class*="st-key-ss_card_"] {{ padding: 1.1rem 0.9rem; border-radius: 18px; }}
    h2 {{ font-size: 1.6rem; }}

    [data-testid="stHorizontalBlock"] {{ flex-wrap: wrap !important; gap: 0.75rem !important; }}
    [data-testid="stColumn"] {{
        min-width: 100% !important;
        flex: 1 1 100% !important;
    }}
    [data-testid="stColumn"]:has([data-testid="stMetric"]) {{
        min-width: calc(50% - 0.4rem) !important;
        flex: 1 1 calc(50% - 0.4rem) !important;
    }}

    [data-testid="stForm"] {{ padding: 0.9rem; }}
    .stButton > button, .stFormSubmitButton > button {{ width: 100%; }}
}}

/* ---------- Respect reduced motion ---------- */
@media (prefers-reduced-motion: reduce) {{
    * {{ transition: none !important; animation: none !important; }}
}}
</style>
"""


def _rtl_css():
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
    st.markdown(_base_css(), unsafe_allow_html=True)
    if language == "Arabic":
        st.markdown(_rtl_css(), unsafe_allow_html=True)


def render_hero(title, subtitle=""):
    safe_title = html.escape(str(title))
    safe_subtitle = html.escape(str(subtitle))
    st.markdown(
        f'<div class="ss-hero"><h1>{safe_title}</h1><p>{safe_subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def section_card(name):
    """A styled card. Use as:  with section_card("budgets"):  ...content..."""
    return st.container(key=f"ss_card_{name}")
