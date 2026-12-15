
import streamlit as st
import plotly.express as px


def show_dashboard(T, df, currencies, PASTEL_COLORS, display_category):

    if df.empty:
        st.info(T["empty"])
        return

    # TOTALS
    st.subheader(T["total"])
    metric_cols = st.columns(min(len(currencies), 3))

    for index, curr in enumerate(currencies):
        total = df.loc[
            df["currency"] == curr,
            "amount"
        ].sum()

        with metric_cols[index % len(metric_cols)]:
            st.metric(
                f'{T["total"]} ({curr})',
                f"{total:,.2f} {curr}"
            )

    st.divider()

    # SPENDING BY ITEM
    st.subheader(T["items"])

    for curr in currencies:
        currency_df = df[df["currency"] == curr]

        item_totals = (
            currency_df.groupby("display_item", as_index=False)["amount"]
            .sum()
            .sort_values("amount")
        )

        fig = px.bar(
            item_totals,
            x="amount",
            y="display_item",
            orientation="h",
            text="amount",
            color="display_item",
            color_discrete_sequence=PASTEL_COLORS
        )

        fig.update_traces(
            texttemplate="%{text:,.2f}",
            textposition="outside"
        )

        fig.update_layout(
            showlegend=False,
            height=max(300, len(item_totals) * 45),
            plot_bgcolor="white",
            paper_bgcolor="white",
            xaxis_title=T["amount"],
            yaxis_title=""
        )

        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # CATEGORY BREAKDOWN
    st.subheader(T["category_breakdown"])

    for curr in currencies:
        category_totals = (
            df[df["currency"] == curr]
            .groupby("category", as_index=False)["amount"]
            .sum()
        )

        category_totals["display_category"] = (
            category_totals["category"].apply(display_category)
        )

        if len(category_totals) > 1:
            fig = px.pie(
                category_totals,
                names="display_category",
                values="amount",
                hole=0.55,
                color_discrete_sequence=PASTEL_COLORS
            )

            fig.update_traces(
                textposition="inside",
                textinfo="label+percent"
            )

            st.plotly_chart(fig, use_container_width=True)

        elif len(category_totals) == 1:
            st.info(
                f'{T["all_under"]} '
                f'{display_category(category_totals.iloc[0]["category"])}.'
            )

    st.divider()

    # MONTHLY TREND
    st.subheader(T["monthly"])

    df = df.copy()
    df["month"] = (
        df["expense_date"]
        .dt.to_period("M")
        .astype(str)
    )

    for curr in currencies:
        monthly = (
            df[df["currency"] == curr]
            .groupby("month", as_index=False)["amount"]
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
                line=dict(color="#8EAD85", width=3),
                marker=dict(color="#E8AEB7", size=10)
            )

            fig.update_layout(
                xaxis_title="",
                yaxis_title=T["amount"]
            )

            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info(T["trend_info"])
