
import streamlit as st
import pandas as pd
from datetime import date

st.set_page_config(
    page_title="SpendSense AI",
    page_icon="💰",
    layout="wide"
)

st.title("💰 SpendSense AI")
st.subheader("Your smart household expense tracker")

st.write("Track your spending across different currencies.")

# Store expenses during the current app session
if "expenses" not in st.session_state:
    st.session_state.expenses = []

st.divider()

st.header("➕ Add a new expense")

with st.form("expense_form"):

    expense_name = st.text_input(
        "What did you buy?",
        placeholder="e.g. Milk, rice, vegetables"
    )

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
            st.session_state.expenses.append({
                "Item": expense_name,
                "Amount": amount,
                "Currency": currency,
                "Category": category,
                "Date": expense_date
            })
            st.success("Expense added successfully!")
        else:
            st.error("Please enter an item name.")

st.divider()

st.header("📊 Your expenses")

if st.session_state.expenses:

    df = pd.DataFrame(st.session_state.expenses)

    st.dataframe(df, use_container_width=True)

    st.subheader("Spending by currency")

    totals = df.groupby("Currency")["Amount"].sum()

    for currency, total in totals.items():
        st.metric(currency, f"{total:,.2f}")

else:
    st.info("No expenses yet. Add your first expense above!")

