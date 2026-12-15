
import streamlit as st
import pandas as pd
from datetime import date


def show_budget_tracker(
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
):

    # -----------------------------
    # MONTHLY CATEGORY BUDGETS
    # -----------------------------
    st.divider()
    st.header(T["budget_title"])
    st.caption(T["budget_help"])
    st.caption(T["budget_month_note"])

    budget_month_input = st.date_input(
        T["budget_month"],
        value=date.today().replace(day=1),
        key="budget_month_picker"
    )

    budget_month = budget_month_input.replace(day=1)

    # Load saved budgets for the selected month
    try:
        budgets_df = get_budgets(supabase, budget_month)
    except Exception as error:
        st.error("Could not load budgets from Supabase.")
        st.caption(str(error))
        budgets_df = pd.DataFrame()

    # Budget entry form
    st.subheader(T["budget_set"])

    with st.form("budget_form", clear_on_submit=True):

        budget_col1, budget_col2 = st.columns(2)

        with budget_col1:
            budget_category_display = st.selectbox(
                T["budget_category"],
                DISPLAY_CATEGORIES
            )

            budget_currency = st.selectbox(
                T["budget_currency"],
                CURRENCIES,
                index=CURRENCIES.index("SAR")
            )

        with budget_col2:
            budget_amount = st.number_input(
                T["budget_amount"],
                min_value=0.0,
                step=50.0,
                format="%.2f"
            )

        budget_submitted = st.form_submit_button(
            T["budget_save"]
        )

        if budget_submitted:
            if budget_amount > 0:
                try:
                    save_budget(
                        supabase,
                        budget_month,
                        category_from_display(
                            budget_category_display,
                            CATEGORIES,
                            CATEGORY_AR
                        ),
                        budget_currency,
                        budget_amount
                    )

                    st.success(T["budget_saved"])
                    st.rerun()

                except Exception as error:
                    st.error("Could not save this budget.")
                    st.caption(str(error))

            else:
                st.warning(T["budget_invalid"])

    st.divider()
    st.subheader(T["budget_status"])

    if budgets_df.empty:
        st.info(T["budget_no_data"])

    else:
        budget_records = budgets_df.to_dict(orient="records")

        for budget in budget_records:

            category = budget["category"]
            curr = budget["currency"]
            limit = float(budget["budget_amount"])

            month_expenses = df[
                (df["expense_date"].dt.year == budget_month.year) &
                (df["expense_date"].dt.month == budget_month.month) &
                (df["category"] == category) &
                (df["currency"] == curr)
            ]

            spent = float(month_expenses["amount"].sum())
            remaining = limit - spent
            percentage = spent / limit if limit > 0 else 0

            category_label = display_category(
                category,
                language,
                CATEGORY_AR
            )

            st.markdown(
                f"**{category_label} — {curr}**"
            )

            metric1, metric2, metric3 = st.columns(3)

            metric1.metric(
                T["budget_spent"],
                f"{spent:,.2f} {curr}"
            )

            metric2.metric(
                T["budget_limit"],
                f"{limit:,.2f} {curr}"
            )

            metric3.metric(
                T["budget_left"] if remaining >= 0
                else T["budget_over"],
                f"{abs(remaining):,.2f} {curr}"
            )

            if percentage > 1:
                st.progress(1.0)
                st.error(
                    f'⚠️ {T["budget_warning"]} '
                    f'**{category_label}**. '
                    f'{percentage * 100:.1f}% {T["budget_used"]}.'
                )

            else:
                st.progress(max(0.0, percentage))
                st.success(
                    f'{T["budget_ok"]}: '
                    f'{percentage * 100:.1f}% '
                    f'{T["budget_used"]}.'
                )

            if spent == 0:
                st.caption(T["budget_no_expenses"])

            if st.button(
                T["budget_delete"],
                key=f'delete_budget_{budget["id"]}'
            ):
                try:
                    delete_budget(supabase, budget["id"])
                    st.success(T["budget_deleted"])
                    st.rerun()

                except Exception as error:
                    st.error("Could not delete this budget.")
                    st.caption(str(error))

            st.divider()

    # Return data needed by Spending Insights
    return budget_month, budgets_df
