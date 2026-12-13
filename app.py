
import streamlit as st
import pandas as pd
import sqlite3
from datetime import date

st.set_page_config(
    page_title="SpendSense AI",
    page_icon="💰",
    layout="wide"
)

# Connect to our database
def get_connection():
    return sqlite3.connect("spendsense.db")

# Create the expenses table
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

st.title("💰 SpendSense AI")
st.subheader("Your smart household expense tracker")

st.write("Track your spending across different currencies.")

st.divider()

st.header("➕ Add a new expense")

with st.form("expense_form"):

    expense_name = st.text_input("What did you buy?")

    col1, col2 = st.columns(2)

    with col1:
        amount = st.number_input(
            "Amount",
            min_value=0.01,
            value=10.0,
            step=1.0
        )

        currency = st.selectbox(
            "Currency",
            ["SAR", "PKR", "USD", "AED", "EUR", "GBP"]
        )

    with col2:
        category = st.selectbox(
            "Category",
            ["Groceries", "Dairy", "Meat",
             "Vegetables", "Snacks", "Other"]
        )

        expense_date = st.date_input(
            "Purchase date",
            value=date.today()
        )

    submitted = st.form_submit_button("Add Expense")

    if submitted:
        if expense_name.strip():
            with get_connection() as conn:
                conn.execute(
                    """
                    INSERT INTO expenses
                    (item, amount, currency, category, expense_date)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        expense_name.strip(),
                        amount,
                        currency,
                        category,
                        expense_date.isoformat()
                    )
                )

            st.success("Expense saved to database!")
        else:
            st.error("Please enter an item name.")

st.divider()

st.header("📊 Your expenses")

with get_connection() as conn:
    df = pd.read_sql_query(
        "SELECT * FROM expenses ORDER BY expense_date DESC, id DESC",
        conn
    )


if not df.empty:

    st.subheader("📋 All Transactions")

    st.dataframe(
        df.drop(columns=["id"]),
        use_container_width=True
    )

    st.divider()

    st.header("📊 Spending Dashboard")

    # Total spending by currency
    st.subheader("💰 Spending by Currency")

    totals = df.groupby("currency")["amount"].sum()

    columns = st.columns(len(totals))

    for column, (currency, total) in zip(columns, totals.items()):
        column.metric(currency, f"{total:,.2f}")

    st.divider()

    # Category charts, separated by currency
    st.subheader("🛒 Spending by Category")

    for currency in df["currency"].unique():

        currency_data = df[df["currency"] == currency]

        category_totals = (
            currency_data.groupby("category")["amount"].sum()
        )

        st.write(f"**{currency}**")
        st.bar_chart(category_totals)

    st.divider()

    # Monthly spending
    st.subheader("📅 Monthly Spending")

    df["month"] = pd.to_datetime(
        df["expense_date"]
    ).dt.to_period("M").astype(str)

    monthly_totals = (
        df.groupby(["month", "currency"])["amount"].sum()
        .reset_index()
    )

    for currency in monthly_totals["currency"].unique():

        monthly_data = monthly_totals[
            monthly_totals["currency"] == currency
        ]

        st.write(f"**{currency}**")
        st.bar_chart(
            monthly_data.set_index("month")["amount"]
        )

else:
    st.info("No expenses yet. Add your first expense!")


