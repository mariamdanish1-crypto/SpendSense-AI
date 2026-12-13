
import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
from datetime import date
from google import genai

# -----------------------------
# PAGE SETTINGS
# -----------------------------
st.set_page_config(
    page_title="SpendSense AI",
    page_icon="💰",
    layout="wide"
)

PASTEL_COLORS = [
    "#A8C3A0",
    "#E8AEB7",
    "#B9AEDC",
    "#F4C6A6",
    "#F2D98D",
    "#B5D8C0",
    "#D9B8A7"
]

st.title("💰 SpendSense AI")
st.caption("Your smart household expense tracker")

DB_NAME = "spendsense.db"


# -----------------------------
# DATABASE
# -----------------------------
def create_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item TEXT,
            amount REAL,
            currency TEXT,
            category TEXT,
            expense_date TEXT
        )
    """)

    conn.commit()
    conn.close()


def add_expense(item, amount, currency, category, expense_date):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO expenses
        (item, amount, currency, category, expense_date)
        VALUES (?, ?, ?, ?, ?)
    """, (item, amount, currency, category, str(expense_date)))

    conn.commit()
    conn.close()


def get_expenses():
    conn = sqlite3.connect(DB_NAME)

    df = pd.read_sql_query(
        "SELECT * FROM expenses ORDER BY expense_date DESC, id DESC",
        conn
    )

    conn.close()
    return df


create_database()


# -----------------------------
# ADD EXPENSE
# -----------------------------
st.header("➕ Add a New Expense")

with st.form("expense_form", clear_on_submit=True):

    item = st.text_input("Item name", placeholder="Example: Milk")

    col1, col2 = st.columns(2)

    with col1:
        amount = st.number_input(
            "Amount",
            min_value=0.01,
            step=1.0
        )

        currency = st.selectbox(
            "Currency",
            ["SAR", "PKR", "USD", "AED", "EUR", "GBP"]
        )

    with col2:
        category = st.selectbox(
            "Category",
            [
                "Groceries",
                "Household",
                "Personal Care",
                "Transport",
                "Bills",
                "Other"
            ]
        )

        expense_date = st.date_input("Date", value=date.today())

    submitted = st.form_submit_button("Save Expense")

    if submitted:
        if item.strip():
            add_expense(
                item.strip(),
                amount,
                currency,
                category,
                expense_date
            )
            st.success("Expense saved successfully! 🎉")
            st.rerun()
        else:
            st.warning("Please enter an item name.")


# -----------------------------
# LOAD EXPENSES
# -----------------------------
df = get_expenses()

st.divider()
st.header("📊 Expense Dashboard")

if df.empty:
    st.info("No expenses yet. Add your first expense above!")
    st.stop()

df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
df["expense_date"] = pd.to_datetime(
    df["expense_date"],
    errors="coerce"
)

df = df.dropna(subset=["amount", "expense_date"])

if df.empty:
    st.info("No valid expense records found.")
    st.stop()


# -----------------------------
# TOTALS BY CURRENCY
# -----------------------------
st.subheader("💵 Total Spending")

currencies = sorted(df["currency"].dropna().unique())
metric_cols = st.columns(min(len(currencies), 3))

for index, curr in enumerate(currencies):
    total = df.loc[
        df["currency"] == curr, "amount"
    ].sum()

    with metric_cols[index % len(metric_cols)]:
        st.metric(
            label=f"Total in {curr}",
            value=f"{total:,.2f} {curr}"
        )

st.divider()


# -----------------------------
# SPENDING BY ITEM
# -----------------------------
st.subheader("🛒 Spending by Item")
st.caption("See which products are costing you the most.")

for curr in currencies:

    currency_df = df[df["currency"] == curr]

    item_totals = (
        currency_df.groupby("item", as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=True)
    )

    st.markdown(f"**{curr}**")

    fig = px.bar(
        item_totals,
        x="amount",
        y="item",
        orientation="h",
        text="amount",
        color="item",
        color_discrete_sequence=PASTEL_COLORS,
        title=f"Items purchased in {curr}"
    )

    fig.update_traces(
        texttemplate="%{text:,.2f}",
        textposition="outside"
    )

    fig.update_layout(
        xaxis_title=f"Amount ({curr})",
        yaxis_title="Item",
        showlegend=False,
        height=max(300, len(item_totals) * 45),
        margin=dict(l=20, r=50, t=50, b=30),
        plot_bgcolor="white",
        paper_bgcolor="white"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()


# -----------------------------
# CATEGORY BREAKDOWN
# -----------------------------
st.subheader("📂 Category Breakdown")

for curr in currencies:

    currency_df = df[df["currency"] == curr]

    category_totals = (
        currency_df.groupby("category", as_index=False)["amount"]
        .sum()
    )

    st.markdown(f"**{curr}**")

    if len(category_totals) > 1:

        fig = px.pie(
            category_totals,
            names="category",
            values="amount",
            hole=0.55,
            color_discrete_sequence=PASTEL_COLORS,
            title=f"Category Breakdown - {curr}"
        )

        fig.update_traces(
            textposition="inside",
            textinfo="label+percent"
        )

        fig.update_layout(paper_bgcolor="white")

        st.plotly_chart(fig, use_container_width=True)

    else:
        only_category = category_totals.iloc[0]["category"]

        st.info(
            f"All spending in {curr} is currently under "
            f"{only_category}. Add expenses in other categories "
            "to see a category breakdown."
        )

st.divider()


# -----------------------------
# MONTHLY SPENDING TREND
# -----------------------------
st.subheader("📅 Monthly Spending Trend")

df["month"] = df["expense_date"].dt.to_period("M").astype(str)

for curr in currencies:

    currency_df = df[df["currency"] == curr]

    monthly_totals = (
        currency_df.groupby("month", as_index=False)["amount"]
        .sum()
        .sort_values("month")
    )

    st.markdown(f"**{curr}**")

    if len(monthly_totals) >= 2:

        fig = px.line(
            monthly_totals,
            x="month",
            y="amount",
            markers=True,
            title=f"Monthly Spending - {curr}"
        )

        fig.update_traces(
            line=dict(color="#8EAD85", width=3),
            marker=dict(color="#E8AEB7", size=10)
        )

        fig.update_layout(
            xaxis_title="Month",
            yaxis_title=f"Amount ({curr})",
            plot_bgcolor="white",
            paper_bgcolor="white"
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info(
            "Your monthly trend will appear when you have "
            "expenses recorded across at least two different months."
        )

st.divider()


# -----------------------------
# TRANSACTION HISTORY
# -----------------------------
st.subheader("📜 Transaction History")

history = df.copy()

history["expense_date"] = history["expense_date"].dt.strftime(
    "%d %b %Y"
)

history = history.rename(columns={
    "item": "Item",
    "amount": "Amount",
    "currency": "Currency",
    "category": "Category",
    "expense_date": "Date"
})

st.dataframe(
    history[["Date", "Item", "Amount", "Currency", "Category"]],
    use_container_width=True,
    hide_index=True
)

st.divider()


# -----------------------------
# GEMINI AI CONNECTION TEST
# -----------------------------
st.header("🤖 Gemini AI Connection")
st.caption("Let's check whether SpendSense can communicate with Gemini.")

if st.button("Test Gemini Connection"):

    try:
        api_key = st.secrets["GEMINI_API_KEY"]

        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents="Reply with exactly: SpendSense AI is connected!"
        )

        if response.text:
            st.success("Gemini connected successfully! 🎉")
            st.write(response.text)
        else:
            st.warning("Gemini responded, but returned no text.")

    except Exception as error:
        st.error("Gemini connection failed.")
        st.caption(
            "Please check your API key, model access, "
            "package installation and Streamlit logs."
        )
        st.code(str(error))

st.divider()
st.caption("SpendSense AI | Household Expense Tracker 🌸")
