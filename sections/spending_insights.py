
import streamlit as st


def show_spending_insights(
    T,
    df,
    language,
    CATEGORY_AR,
    display_category,
    generate_spending_analysis,
    budget_month,
    budgets_df
):
    st.header(T["insights"])
    st.caption(T["insights_help"])

    if df.empty:
        st.info(T["no_insights"])
        return

    # Prepare budget records for Gemini
    budget_records = (
        budgets_df.to_dict(orient="records")
        if budgets_df is not None and not budgets_df.empty
        else []
    )

    period_choice = st.selectbox(
        T["period"],
        [T["all_time"], T["custom"]],
        key="insights_period"
    )

    if period_choice == T["custom"]:
        min_date = df["expense_date"].min().date()
        max_date = df["expense_date"].max().date()

        date_col1, date_col2 = st.columns(2)

        with date_col1:
            start_date = st.date_input(
                T["start_date"],
                value=min_date,
                min_value=min_date,
                max_value=max_date,
                key="insights_start"
            )

        with date_col2:
            end_date = st.date_input(
                T["end_date"],
                value=max_date,
                min_value=min_date,
                max_value=max_date,
                key="insights_end"
            )

        if start_date > end_date:
            st.warning("Start date cannot be after end date.")
            insight_df = df.iloc[0:0].copy()
        else:
            insight_df = df[
                (df["expense_date"].dt.date >= start_date) &
                (df["expense_date"].dt.date <= end_date)
            ].copy()
    else:
        insight_df = df.copy()

    st.caption(T["currency_note"])

    if insight_df.empty:
        st.info(T["no_insights"])
        return

    # Highest spending category
    st.subheader(T["insight_category"])

    category_data = (
        insight_df.dropna(subset=["category"])
        .groupby(["currency", "category"], as_index=False)["amount"]
        .sum()
    )

    if category_data.empty:
        st.info(T["no_category"])
    else:
        for curr in sorted(category_data["currency"].unique()):
            curr_categories = category_data[
                category_data["currency"] == curr
            ].sort_values("amount", ascending=False)

            total_for_currency = curr_categories["amount"].sum()
            top_category = curr_categories.iloc[0]

            share = (
                top_category["amount"] / total_for_currency * 100
                if total_for_currency > 0 else 0
            )

            st.metric(
                f'{display_category(top_category["category"], language, CATEGORY_AR)} ({curr})',
                f'{top_category["amount"]:,.2f} {curr}',
                f'{share:.1f}% {T["share"]}'
            )

    st.divider()

    # Top 5 products
    st.subheader(T["insight_products"])

    product_data = (
        insight_df.groupby(
            ["currency", "display_item"],
            as_index=False
        )
        .agg(
            amount=("amount", "sum"),
            count=("id", "count")
        )
    )

    if product_data.empty:
        st.info(T["no_products"])
    else:
        for curr in sorted(product_data["currency"].unique()):
            st.markdown(f"**{curr}**")

            top_products = (
                product_data[
                    product_data["currency"] == curr
                ]
                .sort_values("amount", ascending=False)
                .head(5)
                .rename(
                    columns={
                        "display_item": T["product_col"],
                        "amount": T["spent_col"],
                        "count": T["count_col"]
                    }
                )
            )

            top_products[T["spent_col"]] = (
                top_products[T["spent_col"]]
                .map(lambda x: f"{x:,.2f} {curr}")
            )

            st.dataframe(
                top_products[
                    [
                        T["product_col"],
                        T["spent_col"],
                        T["count_col"]
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

    st.divider()

    # Frequently purchased products
    st.subheader(T["insight_frequent"])

    frequent_data = (
        insight_df.groupby(
            ["currency", "display_item"],
            as_index=False
        )
        .agg(
            count=("id", "count"),
            amount=("amount", "sum")
        )
    )

    frequent_data = frequent_data[
        frequent_data["count"] >= 2
    ].sort_values(
        ["currency", "count"],
        ascending=[True, False]
    )

    if frequent_data.empty:
        st.info(T["no_frequent"])
    else:
        for curr in sorted(frequent_data["currency"].unique()):
            st.markdown(f"**{curr}**")

            frequent_currency = frequent_data[
                frequent_data["currency"] == curr
            ].copy()

            frequent_currency = frequent_currency.rename(
                columns={
                    "display_item": T["product_col"],
                    "count": T["count_col"],
                    "amount": T["spent_col"]
                }
            )

            frequent_currency[T["spent_col"]] = (
                frequent_currency[T["spent_col"]]
                .map(lambda x: f"{x:,.2f} {curr}")
            )

            st.dataframe(
                frequent_currency[
                    [
                        T["product_col"],
                        T["count_col"],
                        T["spent_col"]
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

    st.divider()

    # Spending observations
    st.subheader(T["insight_alerts"])
    observations_found = False

    if not category_data.empty:
        for curr in sorted(category_data["currency"].unique()):
            curr_categories = category_data[
                category_data["currency"] == curr
            ].sort_values("amount", ascending=False)

            total_spending = curr_categories["amount"].sum()

            if total_spending > 0:
                top_category = curr_categories.iloc[0]
                share = (
                    top_category["amount"] /
                    total_spending * 100
                )

                if share >= 50:
                    observations_found = True
                    st.info(
                        f'📌 {T["concentration"]} '
                        f'**{display_category(top_category["category"], language, CATEGORY_AR)}** '
                        f'({curr}). {T["concentration_detail"]} '
                        f'**{share:.1f}%** {T["share"]}.'
                    )

    repeated_products = frequent_data[
        frequent_data["count"] >= 3
    ]

    for _, product in repeated_products.iterrows():
        observations_found = True
        st.info(
            f'🔁 {T["repeat_alert"]} '
            f'**{product["display_item"]}** '
            f'{product["count"]} {T["times"]}. '
            f'{T["repeat_detail"]} '
            f'({product["currency"]})'
        )

    if not observations_found:
        st.success(T["no_alerts"])

    # Gemini spending explanation
    st.divider()
    st.subheader(T["ai_analysis"])
    st.caption(T["ai_help"])
    st.caption(T["ai_note"])

    if st.button(T["ai_button"], key="gemini_analysis"):
        category_summary = (
            category_data
            .groupby(["currency", "category"])["amount"]
            .sum()
            .reset_index()
            .to_dict(orient="records")
        )

        top_product_summary = (
            product_data
            .sort_values("amount", ascending=False)
            .groupby("currency")
            .head(5)
            .to_dict(orient="records")
        )

        frequent_summary = frequent_data.to_dict(
            orient="records"
        )

        budget_summary = []

        for budget in budget_records:
            category = budget["category"]
            curr = budget["currency"]
            limit = float(budget["budget_amount"])

            monthly_expenses = df[
                (df["expense_date"].dt.year == budget_month.year) &
                (df["expense_date"].dt.month == budget_month.month) &
                (df["category"] == category) &
                (df["currency"] == curr)
            ]

            spent = float(monthly_expenses["amount"].sum())

            budget_summary.append({
                "month": str(budget_month),
                "category": category,
                "currency": curr,
                "budget": limit,
                "spent": spent,
                "remaining": limit - spent,
                "over_budget": spent > limit
            })

        analysis_summary = {
            "language": language,
            "analysis_period": period_choice,
            "number_of_expenses": int(len(insight_df)),
            "category_spending": category_summary,
            "top_products": top_product_summary,
            "frequently_purchased_products": frequent_summary,
            "monthly_budgets": budget_summary
        }

        try:
            with st.spinner(T["ai_loading"]):
                explanation = generate_spending_analysis(
                    analysis_summary
                )

            st.session_state["gemini_spending_result"] = explanation
            st.session_state["gemini_spending_language"] = language

        except Exception as error:
            st.error(T["ai_error"])
            st.caption(str(error))

    if (
        st.session_state.get("gemini_spending_result")
        and st.session_state.get("gemini_spending_language") == language
    ):
        st.markdown(
            st.session_state["gemini_spending_result"]
        )
