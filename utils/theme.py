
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
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Cairo:wght@400;600;700&family=Noto+Nastaliq+Urdu:wght@400;500;600;700&family=Noto+Sans+Devanagari:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: %FONT%;
    color: %INK%;
}

[data-testid="stAppViewContainer"] {
    direction: %DIR%;
}

[data-testid="stHeader"] {
    background: transparent;
}

.stApp {
    background: %CREAM%;
}

[data-testid="stSidebar"] {
    background: %LINEN%;
}

h1, h2, h3, h4, h5, h6 {
    color: %INK%;
    font-weight: 700;
}

.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button {
    background: %SAGE%;
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
}

.stButton > button:hover,
.stDownloadButton > button:hover,
.stFormSubmitButton > button:hover {
    background: %SAGE_DARK%;
    color: white;
    border: none;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid %BORDER%;
    border-radius: 14px;
    padding: 14px;
}

hr {
    border-color: %BORDER%;
}
</style>
"""


def inject_theme(language="English"):
    font_map = {
        "English": "'Inter', sans-serif",
        "Arabic": "'Cairo', sans-serif",
        "Urdu": "'Noto Nastaliq Urdu', serif",
        "Hindi": "'Noto Sans Devanagari', sans-serif",
        "Filipino": "'Inter', sans-serif",
    }

    rtl_languages = ["Arabic", "Urdu"]

    css = (
        _CSS
        .replace("%FONT%", font_map.get(language, "'Inter', sans-serif"))
        .replace("%DIR%", "rtl" if language in rtl_languages else "ltr")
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
