import streamlit as st
from contextlib import contextmanager

SAGE = "#5F7758"
SAGE_DARK = "#4A5E45"
CREAM = "#FBF9F3"
LINEN = "#F3EEE0"
INK = "#2F3A33"
MUTED = "#6B7569"
BORDER = "rgba(47, 58, 51, 0.12)"

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Cairo:wght@400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: %FONT%;
    color: %INK%;
}

[data-testid="stAppViewContainer"] {
    direction: %DIR%;
}

#MainMenu, footer, header[data-testid="stHeader"] {
    visibility: hidden;
}

.block-container {
    max-width: 1180px;
    padding-top: 2.5rem;
    padding-bottom: 4rem;
}

h1, h2, h3 {
    font-weight: 600;
    letter-spacing: -0.02em;
    color: %INK%;
}

/* Hero */
.ss-hero {
    text-align: center;
    padding: 2.5rem 1rem 2rem;
    margin-bottom: 1.5rem;
}
.ss-hero h1 {
    font-size: 2.6rem;
    margin: 0 0 0.4rem 0;
    color: %SAGE%;
}
.ss-hero p {
    color: %MUTED%;
    font-size: 1.02rem;
    margin: 0;
}

/* Cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF;
    border: 1px solid %BORDER% !important;
    border-radius: 18px !important;
    padding: 1.25rem 1.5rem;
    box-shadow: 0 8px 24px rgba(47, 58, 51, 0.06);
    margin-bottom: 1.25rem;
}

/* Inputs */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div,
div[data-baseweb="textarea"] > div,
textarea {
    background: %CREAM% !important;
    border: 1px solid %BORDER% !important;
    border-radius: 12px !important;
}

/* Focus rings (replaces Streamlit's default red/pink) */
div[data-baseweb="input"]:focus-within,
div[data-baseweb="select"]:focus-within,
div[data-baseweb="textarea"]:focus-within {
    border-color: %SAGE% !important;
    box-shadow: 0 0 0 1px %SAGE% !important;
}

/* Sliders and checkboxes */
[data-baseweb="slider"] div[role="slider"],
[data-baseweb="checkbox"] span {
    background-color: %SAGE% !important;
}

/* Buttons */
.stButton > button {
    border-radius: 999px;
    padding: 0.55rem 1.6rem;
    font-weight: 600;
    border: 1px solid %SAGE%;
    background: transparent;
    color: %SAGE%;
    transition: all 0.2s ease;
}
.stButton > button:hover {
    background: %LINEN%;
    color: %SAGE_DARK%;
    border-color: %SAGE_DARK%;
}
.stButton > button[kind="primary"] {
    background: %SAGE%;
    color: #FFFFFF;
}
.stButton > button[kind="primary"]:hover {
    background: %SAGE_DARK%;
    color: #FFFFFF;
}

/* Metrics */
div[data-testid="stMetric"] {
    background: %LINEN%;
    border-radius: 14px;
    padding: 0.9rem 1rem;
}
div[data-testid="stMetricValue"] {
    color: %SAGE%;
    font-weight: 600;
}

label p {
    color: %MUTED% !important;
}
</style>
"""


def inject_theme(language="English"):
    rtl = language == "Arabic"
    css = (
        _CSS
        .replace("%FONT%", "'Cairo', 'Inter', sans-serif" if rtl else "'Inter', sans-serif")
        .replace("%DIR%", "rtl" if rtl else "ltr")
        .replace("%INK%", INK)
        .replace("%SAGE_DARK%", SAGE_DARK)
        .replace("%SAGE%", SAGE)
        .replace("%CREAM%", CREAM)
        .replace("%LINEN%", LINEN)
        .replace("%MUTED%", MUTED)
        .replace("%BORDER%", BORDER)
    )
    st.markdown(css, unsafe_allow_html=True)


def render_hero(title, subtitle=""):
    st.markdown(
        f'<div class="ss-hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True
    )


@contextmanager
def section_card(name=None):
    with st.container(border=True):
        yield
