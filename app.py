
import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
from datetime import date

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="SpendSense AI",
    page_icon="💰",
    layout="wide"
)

# ---------------- DATABASE ----------------

def get_connection():
    return sqlite3.connect("spendsense.db")

def create_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item TEXT NOT NULL,
                amount REAL NOT NULL,
                currency TEXT NOT NULL,
                category TEXT NOT NULL,
                expense_date TEXT NOT NULL
            )
        """)

def add_expense(item, amount, currency, category, expense_date):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO expenses
            (item, amount, currency, category, expense_date)
            VALUES (?, ?, ?, ?, ?)
        """, (item, amount, currency, category, expense_date))

def get_expenses():
    with get_connection() as conn:
        return pd.read_sql_query(
            "SELECT * FROM expenses ORDER BY expense_date DESC, id DESC",
            conn
        )

create_database()

# ---------------- HEADER ----------------

st.title("💰 SpendSense AI")
st.subheader("Your smart household expense tracker")

st.write(
    "Understand your spending. Track your purchases. "
    "Manage multiple currencies."
)

st.divider()

# ---------------- ADD EXPENSE ----------------

st.header("➕ Add a New Expense")

with st.form("expense_form", clear_on_submit=True):

    item = st.text_input(
        "What did you buy?",
        placeholder="e.g. Milk, Rice, Chicken"
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        amount = st.number_input(
            "Amount",
            min_value=0.01,
            value=10.0,
            step=1.0
        )

    with col2:
        currency = st.selectbox(
            "Currency",
            ["SAR", "PKR", "USD", "AED", "EUR", "GBP"]
        )

    with col3:
        category = st.selectbox(
            "Category",
            [
                "Groceries",
                "Dairy",
                "Meat",
                "Vegetables",
                "Fruits",
                "Snacks",
                "Cleaning",
                "Other"
            ]
        )

    expense_date = st.date_input(
        "Purchase Date",
        value=date.today()
    )

    submitted = st.form_submit_button(
        "➕ Save Expense",
        use_container_width=True
    )

    if submitted:
        if item.strip():
            add_expense(
                item.strip(),
                amount,
                currency,
                category,
                expense_date.isoformat()
            )
            st.success("Expense saved successfully!")
            st.rerun()
        else:
            st.error("Please enter an item name.")

st.divider()

# ---------------- DASHBOARD ----------------

df = get_expenses()

st.header("📊 Your Spending Dashboard")

if not df.empty:

    # Currency totals
    st.subheader("💰 Spending by Currency")

    totals = df.groupby("currency")["amount"].sum()

    cols = st.columns(len(totals))

    for col, (curr, total) in zip(cols, totals.items()):
        col.metric(curr, f"{total:,.2f}")

    st.divider()

    # Category donut charts
    st.subheader("🍩 Spending by Category")

    for curr in sorted(df["currency"].unique()):

        currency_data = df[df["currency"] == curr]

        category_data = (
            currency_data.groupby("category")["amount"]
            .sum()
            .reset_index()
        )

        fig = px.pie(
            category_data,
            names="category",
            values="amount",
            hole=0.55,
            title=f"{curr} Category Breakdown"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    # Monthly spending trends
    st.subheader("📈 Monthly Spending Trends")

    df["month"] = pd.to_datetime(
        df["expense_date"]
    ).dt.to_period("M").astype(str)

    monthly = (
        df.groupby(["month", "currency"])["amount"]
        .sum()
        .reset_index()
        .sort_values("month")
    )

    for curr in sorted(monthly["currency"].unique()):

        monthly_data = monthly[
            monthly["currency"] == curr
        ]

        fig = px.line(
            monthly_data,
            x="month",
            y="amount",
            markers=True,
            title=f"{curr} Monthly Spending",
            labels={
                "month": "Month",
                "amount": f"Amount ({curr})"
            }
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.divider()

    # Transaction history
    st.subheader("🧾 Transaction History")

    st.dataframe(
        df.drop(columns=["id", "month"], errors="ignore"),
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No expenses yet. Add your first expense above!")

st.divider()

st.caption("SpendSense AI | Built with Python, Streamlit, SQLite and Plotly")
