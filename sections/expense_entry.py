
import streamlit as st
from datetime import date


def show_expense_entry(
    T,
    supabase,
    CURRENCIES,
    CATEGORIES,
    CATEGORY_AR,
    DISPLAY_CATEGORIES,
    category_from_display,
    add_expense
):
    st.header(T["add"])

    with st.form("expense_form", clear_on_submit=True):

        col1, col2 = st.columns(2)

        with col1:
            item_ar = st.text_input(T["arabic_name"])
            amount = st.number_input(
                T["amount"],
                min_value=0.01,
                step=1.0
            )
            currency = st.selectbox(
                T["currency"],
                CURRENCIES
            )

        with col2:
            item_en = st.text_input(T["english_name"])
            category_display = st.selectbox(
                T["category"],
                DISPLAY_CATEGORIES
            )
            expense_date = st.date_input(
                T["date"],
                value=date.today()
            )

        submitted = st.form_submit_button(T["save"])

        if submitted:
            if item_ar.strip() or item_en.strip():
                try:
                    add_expense(
                        supabase,
                        item_ar.strip(),
                        item_en.strip(),
                        amount,
                        currency,
                        category_from_display(
                            category_display,
                            CATEGORIES,
                            CATEGORY_AR
                        ),
                        expense_date
                    )

                    st.success(T["saved"])
                    st.rerun()

                except Exception as error:
                    st.error("Could not save this expense.")
                    st.caption(str(error))

            else:
                st.warning(T["enter_item"])
