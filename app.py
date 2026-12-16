
import streamlit as st
import pandas as pd
from datetime import date

# -----------------------------
# IMPORTS
# -----------------------------
from utils.translations import (
    PASTEL_COLORS,
    CURRENCIES,
    CATEGORIES,
    CATEGORY_AR,
    TEXT
)

from utils.database import (
    get_supabase_client,
    add_expense,
    get_expenses,
    get_budgets,
    save_budget,
    delete_budget
)

from utils.ai_services import (
    read_receipt,
    generate_spending_analysis
)

from utils.helpers import (
    display_category,
    category_from_display,
    get_display_categories
)

from sections.expense_entry import show_expense_entry
from sections.receipt_scanner import show_receipt_scanner
from sections.budget_tracker import show_budget_tracker
from sections.spending_insights import show_spending_insights
from sections.dashboard import show_dashboard
from sections.transaction_history import show_transaction_history


# -----------------------------
# PAGE SETTINGS
# -----------------------------
st.set_page_config(
    page_title="SpendSense AI",
    page_icon="💰",
    layout="wide"
)


# -----------------------------
# APP PASSWORD
# -----------------------------
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

if not st.session_state["authenticated"]:
    st.title("🔐 SpendSense AI")
    st.write("Enter your private app password to continue.")

    entered_password = st.text_input(
        "App password",
        type="password"
    )

    if st.button("Unlock SpendSense"):
        if entered_password == st.secrets["APP_PASSWORD"]:
            st.session_state["authenticated"] = True
            st.rerun()
        else:
            st.error("Incorrect password. Please try again.")

    st.stop()


# -----------------------------
# SUPABASE CONNECTION
# -----------------------------
try:
    supabase = get_supabase_client()
except Exception as error:
    st.error("Could not connect to the database.")
    st.caption(str(error))
    st.stop()


# -----------------------------
# LANGUAGE SELECTOR
# -----------------------------
if "app_language" not in st.session_state:
    st.session_state["app_language"] = "English"

language = st.selectbox(
    "🌐 Language / اللغة",
    ["English", "Arabic"],
    format_func=lambda x: "English" if x == "English" else "العربية",
    key="app_language"
)

T = TEXT[language]

if language == "Arabic":
    st.markdown("""
       <style>
/* Total Spending metric card */
div[data-testid="stMetric"] > div {
background-color: #E8EDE3 !important;
    background: #E8EDE3 !important;
    border: 1px solid #D5DDCD !important;
    border-radius: 16px !important;
    padding: 18px !important;
    box-shadow: none !important;
}

/* Remove inner background */
div[data-testid="stMetric"] > div {
    background: transparent !important;
}

/* Metric label */
div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] p {
    color: #64745C !important;
    background: transparent !important;
}

/* Spending amount */
div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] div {
    color: #3F493D !important;
    background: transparent !important;
    font-weight: 650 !important;
}

/* Chart containers */
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 16px !important;
}
</style>
    """, unsafe_allow_html=True)


# -----------------------------
# CATEGORY DISPLAY HELPERS
# -----------------------------
DISPLAY_CATEGORIES = get_display_categories(
    CATEGORIES,
    language,
    CATEGORY_AR
)


def display_category_for_app(category):
    return display_category(
        category,
        language,
        CATEGORY_AR
    )


# -----------------------------
# APP TITLE
# -----------------------------
st.title(T["title"])
st.caption(T["subtitle"])


# -----------------------------
# MANUAL EXPENSE ENTRY
# -----------------------------
show_expense_entry(
    T,
    supabase,
    CURRENCIES,
    CATEGORIES,
    CATEGORY_AR,
    DISPLAY_CATEGORIES,
    category_from_display,
    add_expense
)


# -----------------------------
# AI RECEIPT SCANNER
# -----------------------------
st.divider()

show_receipt_scanner(
    T,
    supabase,
    CURRENCIES,
    CATEGORIES,
    CATEGORY_AR,
    DISPLAY_CATEGORIES,
    language,
    read_receipt,
    display_category,
    category_from_display,
    add_expense
)


# -----------------------------
# LOAD EXPENSES
# -----------------------------
st.divider()
st.header(T["dashboard"])

try:
    df = get_expenses(supabase)

except Exception as error:
    st.error("Could not load your expenses from Supabase.")
    st.caption(str(error))
    st.stop()


# -----------------------------
# PREPARE EXPENSE DATA
# -----------------------------
if df.empty:
    st.info(T["empty"])

else:
    # Ensure expected columns exist
    for column in [
        "item", "item_ar", "item_en",
        "amount", "currency", "category",
        "expense_date", "id"
    ]:
        if column not in df.columns:
            df[column] = None

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    df["expense_date"] = pd.to_datetime(
        df["expense_date"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["amount", "expense_date"]
    ).copy()

    if not df.empty:

        # Choose the product name according to app language
        if language == "Arabic":
            preferred = (
                df["item_ar"]
                .fillna("")
                .astype(str)
                .str.strip()
                .replace("", pd.NA)
            )

            secondary = (
                df["item_en"]
                .fillna("")
                .astype(str)
                .str.strip()
                .replace("", pd.NA)
            )

        else:
            preferred = (
                df["item_en"]
                .fillna("")
                .astype(str)
                .str.strip()
                .replace("", pd.NA)
            )

            secondary = (
                df["item_ar"]
                .fillna("")
                .astype(str)
                .str.strip()
                .replace("", pd.NA)
            )

        legacy = (
            df["item"]
            .fillna("")
            .astype(str)
            .str.strip()
            .replace("", pd.NA)
        )

        df["display_item"] = (
            preferred
            .fillna(secondary)
            .fillna(legacy)
            .fillna("Unknown")
        )

        currencies = sorted(
            df["currency"].dropna().unique().tolist()
        )


        # -----------------------------
        # MONTHLY CATEGORY BUDGETS
        # -----------------------------
        budget_month, budgets_df = show_budget_tracker(
            T,
            df,
            supabase,
            CURRENCIES,
            CATEGORIES,
            DISPLAY_CATEGORIES,
            CATEGORY_AR,
            language,
            category_from_display,
            display_category,
            get_budgets,
            save_budget,
            delete_budget
        )


        # -----------------------------
        # SMART SPENDING INSIGHTS
        # -----------------------------
        st.divider()

        show_spending_insights(
            T,
            df,
            language,
            CATEGORY_AR,
            display_category,
            generate_spending_analysis,
            budget_month,
            budgets_df
        )


        # -----------------------------
        # EXPENSE DASHBOARD
        # -----------------------------
        st.divider()

        show_dashboard(
            T,
            df,
            currencies,
            PASTEL_COLORS,
            display_category_for_app
        )


        # -----------------------------
        # TRANSACTION HISTORY
        # -----------------------------
        st.divider()

        show_transaction_history(
            T,
            df,
            display_category_for_app
        )


# -----------------------------
# FOOTER
# -----------------------------
st.divider()
st.caption(T["footer"])
