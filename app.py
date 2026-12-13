
import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import json
import tempfile
import os
from datetime import date
from google import genai
from google.genai import types

# -----------------------------
# PAGE SETTINGS
# -----------------------------
st.set_page_config(
    page_title="SpendSense AI",
    page_icon="💰",
    layout="wide"
)

PASTEL_COLORS = [
    "#A8C3A0", "#E8AEB7", "#B9AEDC",
    "#F4C6A6", "#F2D98D", "#B5D8C0",
    "#D9B8A7"
]

CURRENCIES = ["SAR", "PKR", "USD", "AED", "EUR", "GBP"]

CATEGORIES = [
    "Groceries",
    "Household",
    "Personal Care",
    "Clothing",
    "Electronics",
    "Transport",
    "Bills",
    "Medicine",
    "Other"
]

DB_NAME = "spendsense.db"
MODEL_NAME = "gemini-3.8-flash"

st.title("💰 SpendSense AI")
st.caption("Your smart household expense tracker")


# -----------------------------
# DATABASE
# -----------------------------
def create_database():
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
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

    conn.execute("""
        INSERT INTO expenses
        (item, amount, currency, category, expense_date)
        VALUES (?, ?, ?, ?, ?)
    """, (
        item,
        amount,
        currency,
        category,
        str(expense_date)
    ))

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
# GEMINI RECEIPT READER
# -----------------------------
def read_receipt(uploaded_file):

    client = genai.Client(
        api_key=st.secrets["GEMINI_API_KEY"]
    )

    prompt = """
    You are an expert receipt reader and expense categorization assistant.

    Read this receipt carefully. It may contain Arabic, English,
    or a mixture of both.

    IMPORTANT LANGUAGE INSTRUCTIONS:
    1. Translate every Arabic product name into clear English.
    2. Return all product names in English only.
    3. Do not leave product names in Arabic.
    4. Preserve recognizable brand names and product details.
    5. If a product name is unclear, use the best careful
       English interpretation. Do not invent details.

    Extract:
    - Store name
    - Receipt date
    - Currency
    - Every purchased product
    - Each product's individual final price
    - A suitable category for each product

    Choose ONE category for each item from this list:

    Groceries: Food, drinks, snacks, fruits, vegetables.
    Household: Cleaning products, detergents, tissues,
               kitchen supplies, home supplies.
    Personal Care: Shampoo, soap, skincare, cosmetics,
                   toothpaste, hygiene products.
    Clothing: Clothes, shoes, bags, accessories.
    Electronics: Electronic devices and accessories.
    Transport: Fuel, parking, transport-related purchases.
    Bills: Utility or service payments.
    Medicine: Medicines and pharmacy health products.
    Other: Anything that does not fit the categories above.

    Do not categorize everything as Groceries.
    Select the most appropriate category for each product.

    IMPORTANT PRICE INSTRUCTIONS:
    - Extract the individual final price for each product.
    - Amounts must be numbers, not strings.
    - Do not include subtotal, tax, discounts,
      payment amounts, or grand total as separate products.
    - Do not confuse quantities with prices.
    - Do not invent missing prices.

    Return ONLY valid JSON in this structure:

    {
      "store_name": "Store name or Unknown",
      "receipt_date": "YYYY-MM-DD or empty string",
      "currency": "SAR, PKR, USD, AED, EUR, GBP or UNKNOWN",
      "items": [
        {
          "item": "English product name",
          "amount": 0.00,
          "category": "Household"
        }
      ]
    }
    """

    file_bytes = uploaded_file.getvalue()
    mime_type = uploaded_file.type

    if mime_type == "application/pdf":

        temp_path = None
        remote_file = None

        try:
            with tempfile.NamedTemporaryFile(
                suffix=".pdf",
                delete=False
            ) as temp:
                temp.write(file_bytes)
                temp_path = temp.name

            remote_file = client.files.upload(file=temp_path)

            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=[prompt, remote_file],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.1
                )
            )

        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)

            if remote_file is not None:
                try:
                    client.files.delete(name=remote_file.name)
                except Exception:
                    pass

    else:

        image_part = types.Part.from_bytes(
            data=file_bytes,
            mime_type=mime_type
        )

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[prompt, image_part],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.1
            )
        )

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    result = json.loads(response.text)

    if not isinstance(result.get("items"), list):
        raise ValueError("No valid item list was returned.")

    return result


# -----------------------------
# MANUAL EXPENSE ENTRY
# -----------------------------
st.header("➕ Add a New Expense")

with st.form("expense_form", clear_on_submit=True):

    item = st.text_input(
        "Item name",
        placeholder="Example: Milk"
    )

    col1, col2 = st.columns(2)

    with col1:
        amount = st.number_input(
            "Amount",
            min_value=0.01,
            step=1.0
        )

        currency = st.selectbox(
            "Currency",
            CURRENCIES
        )

    with col2:
        category = st.selectbox(
            "Category",
            CATEGORIES
        )

        expense_date = st.date_input(
            "Date",
            value=date.today()
        )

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

            st.success("Expense saved successfully!")
            st.rerun()

        else:
            st.warning("Please enter an item name.")


# -----------------------------
# AI RECEIPT SCANNER
# -----------------------------
st.divider()
st.header("📸 AI Receipt Scanner")

st.write(
    "Upload a supermarket or grocery receipt. "
    "Gemini will translate Arabic product names into English, "
    "extract prices, and suggest categories."
)

uploaded_file = st.file_uploader(
    "Choose a receipt",
    type=["jpg", "jpeg", "png", "pdf"],
    help="Upload a clear receipt photo or PDF."
)

if uploaded_file is not None:

    st.caption(f"Selected file: {uploaded_file.name}")

    if uploaded_file.size > 15 * 1024 * 1024:

        st.error("Please upload a file smaller than 15 MB.")

    else:

        if uploaded_file.type.startswith("image/"):

            st.image(
                uploaded_file,
                caption="Receipt preview",
                use_container_width=True
            )

        if st.button("✨ Scan Receipt with Gemini"):

            try:
                with st.spinner(
                    "Gemini is translating and analyzing your receipt..."
                ):

                    result = read_receipt(uploaded_file)

                items = result.get("items", [])
                cleaned_items = []

                for entry in items:

                    try:
                        name = str(
                            entry.get("item", "")
                        ).strip()

                        price = float(
                            entry.get("amount", 0)
                        )

                        suggested_category = str(
                            entry.get("category", "Other")
                        ).strip()

                        if suggested_category not in CATEGORIES:
                            suggested_category = "Other"

                        if name and price > 0:

                            cleaned_items.append({
                                "Item": name,
                                "Amount": price,
                                "Category": suggested_category
                            })

                    except (ValueError, TypeError):
                        continue

                if not cleaned_items:

                    st.warning(
                        "Gemini could not find readable products. "
                        "Try a clearer receipt."
                    )

                else:

                    # Reset previous editor state
                    st.session_state.pop(
                        "receipt_editor",
                        None
                    )

                    st.session_state["receipt_items"] = (
                        pd.DataFrame(cleaned_items)
                    )

                    st.session_state["receipt_store"] = (
                        result.get("store_name", "Unknown")
                    )

                    st.session_state["receipt_date"] = (
                        result.get("receipt_date", "")
                    )

                    extracted_currency = str(
                        result.get("currency", "SAR")
                    ).upper()

                    st.session_state["receipt_currency"] = (
                        extracted_currency
                        if extracted_currency in CURRENCIES
                        else "SAR"
                    )

                    st.success(
                        f"Found {len(cleaned_items)} products!"
                    )

            except Exception as error:

                st.error("Receipt scanning failed.")
                st.caption(str(error))


# -----------------------------
# REVIEW EXTRACTED ITEMS
# -----------------------------
if "receipt_items" in st.session_state:

    st.divider()
    st.subheader("📝 Review Your Receipt")

    st.write(
        "Check the English product names, prices, and categories. "
        "You can edit anything before saving."
    )

    st.write(
        f"**Store:** {st.session_state.get('receipt_store', 'Unknown')}"
    )

    default_date = date.today()

    try:

        parsed_date = pd.to_datetime(
            st.session_state.get("receipt_date", ""),
            errors="coerce"
        )

        if pd.notna(parsed_date):
            default_date = parsed_date.date()

    except Exception:
        pass

    receipt_date = st.date_input(
        "Receipt date",
        value=default_date,
        key="review_receipt_date"
    )

    receipt_currency = st.selectbox(
        "Receipt currency",
        CURRENCIES,
        index=CURRENCIES.index(
            st.session_state.get("receipt_currency", "SAR")
        ),
        key="review_receipt_currency"
    )

    edited_items = st.data_editor(
        st.session_state["receipt_items"],
        num_rows="dynamic",
        use_container_width=True,
        key="receipt_editor",
        column_config={

            "Item": st.column_config.TextColumn(
                "Product name (English)",
                required=True
            ),

            "Amount": st.column_config.NumberColumn(
                "Amount",
                min_value=0.01,
                format="%.2f",
                required=True
            ),

            "Category": st.column_config.SelectboxColumn(
                "Category",
                options=CATEGORIES,
                required=True
            )
        }
    )

    st.caption(
        "Check all names and amounts before confirming. "
        "Only valid rows will be saved."
    )

    if st.button("✅ Confirm & Save Expenses"):

        saved_count = 0

        for _, row in edited_items.iterrows():

            name = str(row["Item"]).strip()

            try:
                price = float(row["Amount"])
            except (ValueError, TypeError):
                continue

            selected_category = str(
                row["Category"]
            ).strip()

            if selected_category not in CATEGORIES:
                selected_category = "Other"

            if not name or price <= 0:
                continue

            add_expense(
                name,
                price,
                receipt_currency,
                selected_category,
                receipt_date
            )

            saved_count += 1

        if saved_count > 0:

            del st.session_state["receipt_items"]

            st.session_state.pop(
                "receipt_editor",
                None
            )

            st.success(
                f"Successfully saved {saved_count} expenses!"
            )

            st.rerun()

        else:

            st.warning("No valid expenses to save.")


# -----------------------------
# EXPENSE DASHBOARD
# -----------------------------
st.divider()
st.header("📊 Expense Dashboard")

df = get_expenses()

if df.empty:

    st.info("No expenses recorded yet.")

else:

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
    )

    if not df.empty:

        currencies = sorted(
            df["currency"].dropna().unique()
        )

        # TOTALS
        st.subheader("💵 Total Spending")

        metric_cols = st.columns(
            min(len(currencies), 3)
        )

        for index, curr in enumerate(currencies):

            total = df.loc[
                df["currency"] == curr,
                "amount"
            ].sum()

            with metric_cols[index % len(metric_cols)]:

                st.metric(
                    f"Total in {curr}",
                    f"{total:,.2f} {curr}"
                )

        st.divider()

        # ITEM CHART
        st.subheader("🛒 Spending by Item")

        for curr in currencies:

            currency_df = df[
                df["currency"] == curr
            ]

            item_totals = (
                currency_df.groupby(
                    "item",
                    as_index=False
                )["amount"]
                .sum()
                .sort_values("amount")
            )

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
                showlegend=False,
                height=max(300, len(item_totals) * 45),
                plot_bgcolor="white",
                paper_bgcolor="white"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.divider()

        # CATEGORY CHART
        st.subheader("📂 Category Breakdown")

        for curr in currencies:

            category_totals = (
                df[df["currency"] == curr]
                .groupby(
                    "category",
                    as_index=False
                )["amount"]
                .sum()
            )

            if len(category_totals) > 1:

                fig = px.pie(
                    category_totals,
                    names="category",
                    values="amount",
                    hole=0.55,
                    color_discrete_sequence=PASTEL_COLORS
                )

                fig.update_traces(
                    textposition="inside",
                    textinfo="label+percent"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:

                st.info(
                    f"All {curr} spending is currently "
                    f"under {category_totals.iloc[0]['category']}."
                )

        st.divider()

        # MONTHLY CHART
        st.subheader("📅 Monthly Spending Trend")

        df["month"] = (
            df["expense_date"]
            .dt.to_period("M")
            .astype(str)
        )

        for curr in currencies:

            monthly = (
                df[df["currency"] == curr]
                .groupby(
                    "month",
                    as_index=False
                )["amount"]
                .sum()
                .sort_values("month")
            )

            if len(monthly) >= 2:

                fig = px.line(
                    monthly,
                    x="month",
                    y="amount",
                    markers=True
                )

                fig.update_traces(
                    line=dict(
                        color="#8EAD85",
                        width=3
                    ),
                    marker=dict(
                        color="#E8AEB7",
                        size=10
                    )
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:

                st.info(
                    f"Monthly {curr} trend will appear "
                    "after you record expenses in two or more months."
                )

        st.divider()

        # TRANSACTION HISTORY
        st.subheader("📜 Transaction History")

        history = df.copy()

        history["expense_date"] = (
            history["expense_date"]
            .dt.strftime("%d %b %Y")
        )

        history = history.rename(
            columns={
                "item": "Item",
                "amount": "Amount",
                "currency": "Currency",
                "category": "Category",
                "expense_date": "Date"
            }
        )

        st.dataframe(
            history[
                [
                    "Date",
                    "Item",
                    "Amount",
                    "Currency",
                    "Category"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )


st.divider()
st.caption(
    "SpendSense AI | Household Expense Tracker 🌸"
)
