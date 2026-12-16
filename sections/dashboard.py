
import streamlit as st
import plotly.express as px


def show_dashboard(T, df, currencies, PASTEL_COLORS, display_category):

    # -----------------------------
    # EMPTY DATA CHECK
    # -----------------------------
    if df.empty:
        st.info(T["empty"])
        return

    # -----------------------------
    # SOFT LUXURY THEME
    # -----------------------------
    COLORS = [
        "#819675",
        "#A8B59B",
        "#C5D0B9",
        "#D9CBB7",
        "#B8C5C0",
        "#E5DCCB",
        "#64745C"
    ]

    # -----------------------------
    # CUSTOM CSS
    # -----------------------------
    st.markdown("""
    <style>

    /* TOTAL SPENDING CARDS */
    div[data-testid="stMetric"] {
        background-color: #E8EDE3 !important;
        background: #E8EDE3 !important;
        border: 1px solid #D5DDCD !important;
        border-radius: 16px !important;
        padding: 18px !important;
        box-shadow: none !important;
    }

    /* INNER ELEMENTS */
    div[data-testid="stMetric"] > div {
        background: transparent !important;
    }

    /* METRIC LABEL */
    div[data-testid="stMetricLabel"],
    div[data-testid="stMetricLabel"] p {
        color: #64745C !important;
        background: transparent !important;
    }

    /* METRIC VALUE */
    div[data-testid="stMetricValue"],
    div[data-testid="stMetricValue"] div {
        color: #3F493D !important;
        background: transparent !important;
        font-weight: 650 !important;
    }

    /* METRIC DELTA */
    div[data-testid="stMetricDelta"] {
        color: #64745C !important;
        background: transparent !important;
    }

    /* CHART CONTAINERS */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 16px;
    }

    </style>
    """, unsafe_allow_html=True)

    # -----------------------------
    # TOTAL SPENDING
    # -----------------------------
    st.subheader(T["total"])

    if currencies:
        metric_cols = st.columns(min(len(currencies), 3))

        for index, curr in enumerate(currencies):
            total = df.loc[
                df["currency"] == curr,
                "amount"
            ].sum()

            with metric_cols[index % len(metric_cols)]:
                with st.container(border=True):
                    st.metric(
                        label=f"{T['total']} ({curr})",
                        value=f"{total:,.2f} {curr}"
                    )

    st.divider()

    # -----------------------------
    # SPENDING BY ITEM
    # -----------------------------
    st.subheader(T["items"])

    for curr in currencies:
        currency_df = df[df["currency"] == curr]

        item_totals = (
            currency_df.groupby("display_item", as_index=False)["amount"]
            .sum()
            .sort_values("amount")
        )

        if item_totals.empty:
            continue

        fig = px.bar(
            item_totals,
            x="amount",
            y="display_item",
            orientation="h",
            text="amount",
            color="display_item",
            color_discrete_sequence=COLORS
        )

        fig.update_traces(
            texttemplate="%{text:,.2f}",
            textposition="outside",
            marker_line_width=0,
            cliponaxis=False
        )

        fig.update_layout(
            showlegend=False,
            height=max(320, len(item_totals) * 48),
            plot_bgcolor="#FDFCF9",
            paper_bgcolor="#FDFCF9",
            font=dict(family="Arial", color="#3F493D"),
            margin=dict(l=10, r=45, t=20, b=30),
            xaxis_title=T["amount"],
            yaxis_title="",
            xaxis=dict(
                showgrid=True,
                gridcolor="#EAEDE5",
                zeroline=False
            ),
            yaxis=dict(
                showgrid=False,
                automargin=True
            )
        )

        with st.container(border=True):
            st.caption(f"{curr} · Spending by item")
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False}
            )

    st.divider()

    # -----------------------------
    # CATEGORY BREAKDOWN
    # -----------------------------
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
                hole=0.62,
                color_discrete_sequence=COLORS
            )

            fig.update_traces(
                textposition="inside",
                textinfo="percent",
                marker=dict(
                    line=dict(color="#FDFCF9", width=3)
                )
            )

            fig.update_layout(
                height=380,
                paper_bgcolor="#FDFCF9",
                font=dict(color="#3F493D"),
                margin=dict(l=10, r=10, t=25, b=25),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.15,
                    xanchor="center",
                    x=0.5
                )
            )

            with st.container(border=True):
                st.caption(f"{curr} · Category distribution")
                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={"displayModeBar": False}
                )

        elif len(category_totals) == 1:
            st.info(
                f'{T["all_under"]} '
                f'{display_category(category_totals.iloc[0]["category"])}.'
            )

    st.divider()

    # -----------------------------
    # MONTHLY TREND
    # -----------------------------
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
                line=dict(color="#64745C", width=3),
                marker=dict(
                    color="#A8B59B",
                    size=10,
                    line=dict(color="#FDFCF9", width=2)
                ),
                hovertemplate="%{x}<br>%{y:,.2f}<extra></extra>"
            )

            fig.update_layout(
                height=350,
                paper_bgcolor="#FDFCF9",
                plot_bgcolor="#FDFCF9",
                font=dict(color="#3F493D"),
                margin=dict(l=10, r=20, t=25, b=30),
                xaxis_title="",
                yaxis_title=T["amount"],
                xaxis=dict(
                    showgrid=False,
                    automargin=True
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor="#EAEDE5",
                    zeroline=False
                )
            )

            with st.container(border=True):
                st.caption(f"{curr} · Monthly spending")
                st.plotly_chart(
                    fig,
                    use_container_width=True,
                    config={"displayModeBar": False}
                )

        else:
            st.info(T["trend_info"])
