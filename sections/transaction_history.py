
import streamlit as st


def show_transaction_history(T, df, display_category):
    st.subheader(T["history"])

    if df.empty:
        st.info(T["empty"])
        return

    history = df.copy()

    history["expense_date"] = (
        history["expense_date"].dt.strftime("%d %b %Y")
    )

    history["display_category"] = (
        history["category"].apply(display_category)
    )

    history = history.rename(
        columns={
            "display_item": T["item_col"],
            "amount": T["amount_col"],
            "currency": T["currency_col"],
            "display_category": T["category_col"],
            "expense_date": T["date_col"]
        }
    )

    st.dataframe(
        history[
            [
                T["date_col"],
                T["item_col"],
                T["amount_col"],
                T["currency_col"],
                T["category_col"]
            ]
        ],
        use_container_width=True,
        hide_index=True
    )
