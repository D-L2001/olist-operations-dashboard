# ============================================================
# OLIST OPERATIONS DASHBOARD
# Team 2 - Pandas Pioneers
# ============================================================

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from scipy import stats


# ============================================================
# 1. PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Olist Operations Dashboard",
    page_icon="📦",
    layout="wide",
)


# ============================================================
# 2. FILE PATH
# ============================================================

# app.py is inside /app
# data folder is one level above /app
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


# ============================================================
# 3. LOAD DATA
# ============================================================

@st.cache_data
def load_data():

    csv_file = DATA_DIR / "app_data.csv"
    gz_file = DATA_DIR / "app_data.csv.gz"

    if gz_file.exists():
        df = pd.read_csv(gz_file)

    elif csv_file.exists():
        df = pd.read_csv(csv_file)

    else:
        st.error(
            "Data file not found. "
            "Please put app_data.csv or app_data.csv.gz "
            "inside the data/ folder."
        )
        st.stop()

    # --------------------------------------------------------
    # Check required columns
    # --------------------------------------------------------

    required_columns = [
        "order_id",
        "order_purchase_timestamp",
        "customer_state",
        "category",
        "seller_id",
        "price",
        "is_late",
        "days_late",
        "review_score",
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        st.error(
            "The data file is missing these columns: "
            + ", ".join(missing_columns)
        )

        st.write("Columns found in the file:")
        st.write(list(df.columns))

        st.stop()

    # --------------------------------------------------------
    # Convert data types
    # --------------------------------------------------------

    df["order_purchase_timestamp"] = pd.to_datetime(
        df["order_purchase_timestamp"],
        errors="coerce"
    )

    df["price"] = pd.to_numeric(
        df["price"],
        errors="coerce"
    )

    df["days_late"] = pd.to_numeric(
        df["days_late"],
        errors="coerce"
    )

    df["review_score"] = pd.to_numeric(
        df["review_score"],
        errors="coerce"
    )

    # Handle is_late if CSV loads it as text
    if df["is_late"].dtype == "object":

        df["is_late"] = (
            df["is_late"]
            .astype(str)
            .str.lower()
            .map(
                {
                    "true": True,
                    "false": False,
                    "1": True,
                    "0": False,
                }
            )
        )

    df["is_late"] = df["is_late"].fillna(False).astype(bool)

    # Month column
    df["month"] = (
        df["order_purchase_timestamp"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    # Missing categories
    df["category"] = df["category"].fillna("unknown")

    return df


# ============================================================
# 4. ONE ROW PER ORDER
# ============================================================

def make_order_table(items_df):

    if items_df.empty:
        return pd.DataFrame()

    orders = (
        items_df
        .groupby("order_id", as_index=False)
        .agg(
            order_purchase_timestamp=(
                "order_purchase_timestamp",
                "first"
            ),
            month=(
                "month",
                "first"
            ),
            customer_state=(
                "customer_state",
                "first"
            ),
            is_late=(
                "is_late",
                "first"
            ),
            days_late=(
                "days_late",
                "first"
            ),
            review_score=(
                "review_score",
                "first"
            ),
            revenue=(
                "price",
                "sum"
            ),
        )
    )

    return orders


# ============================================================
# 5. DELAY BAND FUNCTION
# ============================================================

def delay_band(days_late):

    if pd.isna(days_late):
        return "Unknown"

    if days_late <= 0:
        return "On time"

    elif days_late <= 7:
        return "1-7 days late"

    elif days_late <= 30:
        return "8-30 days late"

    else:
        return "30+ days late"


DELAY_ORDER = [
    "On time",
    "1-7 days late",
    "8-30 days late",
    "30+ days late",
]


# ============================================================
# 6. LOAD MAIN DATA
# ============================================================

DATA = load_data()
ALL_ORDERS = make_order_table(DATA)


# ============================================================
# 7. SIDEBAR NAVIGATION
# ============================================================

st.sidebar.title("📦 Olist Operations")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Statistical Test",
        "Seller Lookup",
        "Data Cleaning",
    ]
)


# ============================================================
# 8. DASHBOARD PAGE
# ============================================================

if page == "Dashboard":

    st.title("📦 Late Deliveries, Low Stars")
    st.subheader("Olist Operations Dashboard")

    st.caption(
        "Analyze delivery performance, revenue and customer reviews "
        "across Brazilian e-commerce orders."
    )

    # --------------------------------------------------------
    # FILTERS
    # --------------------------------------------------------

    st.sidebar.header("Dashboard Filters")

    min_date = DATA["order_purchase_timestamp"].min().date()
    max_date = DATA["order_purchase_timestamp"].max().date()

    selected_dates = st.sidebar.date_input(
        "Purchase date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    state_list = sorted(
        DATA["customer_state"]
        .dropna()
        .astype(str)
        .unique()
    )

    selected_states = st.sidebar.multiselect(
        "Customer state",
        state_list,
    )

    category_list = sorted(
        DATA["category"]
        .dropna()
        .astype(str)
        .unique()
    )

    selected_categories = st.sidebar.multiselect(
        "Product category",
        category_list,
    )

    # --------------------------------------------------------
    # APPLY FILTERS
    # --------------------------------------------------------

    filtered = DATA.copy()

    if isinstance(selected_dates, (list, tuple)) \
            and len(selected_dates) == 2:

        start_date = pd.Timestamp(selected_dates[0])
        end_date = pd.Timestamp(selected_dates[1]) \
            + pd.Timedelta(days=1)

        filtered = filtered[
            (
                filtered["order_purchase_timestamp"]
                >= start_date
            )
            &
            (
                filtered["order_purchase_timestamp"]
                < end_date
            )
        ]

    if selected_states:
        filtered = filtered[
            filtered["customer_state"]
            .isin(selected_states)
        ]

    if selected_categories:
        filtered = filtered[
            filtered["category"]
            .isin(selected_categories)
        ]

    if filtered.empty:
        st.warning(
            "No data matches the selected filters."
        )
        st.stop()

    orders = make_order_table(filtered)

    reviewed_orders = orders.dropna(
        subset=["review_score"]
    )

    # --------------------------------------------------------
    # KPI CARDS
    # --------------------------------------------------------

    total_orders = len(orders)

    total_revenue = filtered["price"].sum()

    late_rate = (
        orders["is_late"].mean() * 100
    )

    on_time_rate = 100 - late_rate

    avg_review = reviewed_orders[
        "review_score"
    ].mean()

    k1, k2, k3, k4 = st.columns(4)

    k1.metric(
        "Orders",
        f"{total_orders:,}"
    )

    k2.metric(
        "Revenue",
        f"{total_revenue:,.0f} BRL"
    )

    k3.metric(
        "On-time Rate",
        f"{on_time_rate:.1f}%"
    )

    k4.metric(
        "Average Review",
        f"{avg_review:.2f}"
        if pd.notna(avg_review)
        else "N/A"
    )

    st.divider()

    # ========================================================
    # MONTHLY ORDERS
    # ========================================================

    st.subheader(
        "1. Orders and Revenue Over Time"
    )

    monthly_orders = (
        orders
        .groupby("month", as_index=False)
        .agg(
            orders=("order_id", "count"),
            revenue=("revenue", "sum"),
        )
        .sort_values("month")
    )

    # Remove almost-empty 2016 months
    monthly_orders = monthly_orders[
        monthly_orders["month"]
        >= pd.Timestamp("2017-01-01")
    ]

    monthly_orders[
        "3-month average"
    ] = (
        monthly_orders["orders"]
        .rolling(3)
        .mean()
    )

    monthly_orders[
        "Revenue 3-month average"
    ] = (
        monthly_orders["revenue"]
        .rolling(3)
        .mean()
    )

    c1, c2 = st.columns(2)

    fig_orders = px.line(
        monthly_orders,
        x="month",
        y=[
            "orders",
            "3-month average",
        ],
        markers=True,
        title="Monthly Orders",
        labels={
            "month": "Month",
            "value": "Orders",
            "variable": "",
        },
    )

    c1.plotly_chart(
        fig_orders,
        use_container_width=True
    )

    fig_revenue = px.line(
        monthly_orders,
        x="month",
        y=[
            "revenue",
            "Revenue 3-month average",
        ],
        markers=True,
        title="Monthly Revenue",
        labels={
            "month": "Month",
            "value": "Revenue (BRL)",
            "variable": "",
        },
    )

    c2.plotly_chart(
        fig_revenue,
        use_container_width=True
    )

    # ========================================================
    # DELIVERY DELAY
    # ========================================================

    st.subheader(
        "2. Delivery Performance"
    )

    c1, c2 = st.columns(2)

    late_orders = orders[
        orders["is_late"] == True
    ].copy()

    late_for_chart = late_orders[
        late_orders["days_late"] <= 30
    ]

    fig_delay = px.histogram(
        late_for_chart,
        x="days_late",
        nbins=30,
        title=(
            "Distribution of Late Deliveries "
            "(up to 30 days)"
        ),
        labels={
            "days_late": "Days Late"
        },
    )

    fig_delay.update_layout(
        yaxis_title="Orders"
    )

    c1.plotly_chart(
        fig_delay,
        use_container_width=True
    )

    # --------------------------------------------------------
    # REVIEW BY DELAY
    # --------------------------------------------------------

    if not reviewed_orders.empty:

        review_delay = reviewed_orders.copy()

        review_delay["delay_group"] = (
            review_delay["days_late"]
            .apply(delay_band)
        )

        review_summary = (
            review_delay
            .groupby(
                "delay_group",
                as_index=False
            )
            .agg(
                average_review=(
                    "review_score",
                    "mean"
                ),
                orders=(
                    "order_id",
                    "count"
                ),
            )
        )

        review_summary[
            "delay_group"
        ] = pd.Categorical(
            review_summary["delay_group"],
            categories=DELAY_ORDER,
            ordered=True,
        )

        review_summary = (
            review_summary
            .sort_values("delay_group")
        )

        fig_review = px.bar(
            review_summary,
            x="delay_group",
            y="average_review",
            text="average_review",
            hover_data=["orders"],
            title=(
                "Average Review by Delivery Delay"
            ),
            labels={
                "delay_group":
                    "Delivery Status",
                "average_review":
                    "Average Review",
            },
        )

        fig_review.update_traces(
            texttemplate="%{text:.2f}",
            textposition="outside",
        )

        fig_review.update_yaxes(
            range=[0, 5]
        )

        c2.plotly_chart(
            fig_review,
            use_container_width=True
        )

    # ========================================================
    # STATES
    # ========================================================

    st.subheader(
        "3. Where Is Delivery Performance Worst?"
    )

    state_summary = (
        orders
        .groupby(
            "customer_state",
            as_index=False
        )
        .agg(
            orders=(
                "order_id",
                "count"
            ),
            late_orders=(
                "is_late",
                "sum"
            ),
            late_rate=(
                "is_late",
                "mean"
            ),
        )
    )

    state_summary["late_rate"] *= 100

    # Same minimum used in notebook
    state_chart = state_summary[
        state_summary["orders"] >= 100
    ].copy()

    state_chart = (
        state_chart
        .sort_values(
            "late_rate",
            ascending=False
        )
        .head(10)
    )

    fig_state = px.bar(
        state_chart.sort_values(
            "late_rate"
        ),
        x="late_rate",
        y="customer_state",
        orientation="h",
        text="late_rate",
        title=(
            "Top States by Late-Delivery Rate "
            "(100+ Orders)"
        ),
        labels={
            "late_rate":
                "Late Delivery Rate (%)",
            "customer_state":
                "State",
        },
    )

    fig_state.update_traces(
        texttemplate="%{text:.1f}%"
    )

    st.plotly_chart(
        fig_state,
        use_container_width=True
    )

    # ========================================================
    # PRODUCT CATEGORIES
    # ========================================================

    st.subheader(
        "4. Product Categories"
    )

    category_revenue = (
        filtered
        .groupby(
            "category",
            as_index=False
        )["price"]
        .sum()
        .sort_values(
            "price",
            ascending=False
        )
        .head(10)
    )

    fig_category = px.bar(
        category_revenue.sort_values(
            "price"
        ),
        x="price",
        y="category",
        orientation="h",
        title="Top 10 Categories by Revenue",
        labels={
            "price": "Revenue (BRL)",
            "category": "Category",
        },
    )

    st.plotly_chart(
        fig_category,
        use_container_width=True
    )

    # ========================================================
    # DOWNLOAD
    # ========================================================

    st.subheader(
        "Download Filtered Data"
    )

    csv_download = filtered.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇️ Download CSV",
        data=csv_download,
        file_name="olist_filtered_data.csv",
        mime="text/csv",
    )

    st.caption(
        f"Download contains "
        f"{len(filtered):,} item rows from "
        f"{len(orders):,} unique orders."
    )


# ============================================================
# 9. STATISTICAL TEST PAGE
# ============================================================

elif page == "Statistical Test":

    st.title("📊 Statistical Test")
    st.subheader(
        "Do Late Deliveries Receive Lower Reviews?"
    )

    review_data = ALL_ORDERS.dropna(
        subset=["review_score"]
    )

    late_scores = (
        review_data[
            review_data["is_late"] == True
        ]["review_score"]
    )

    ontime_scores = (
        review_data[
            review_data["is_late"] == False
        ]["review_score"]
    )

    late_mean = late_scores.mean()

    ontime_mean = ontime_scores.mean()

    gap = ontime_mean - late_mean

    # Welch t-test
    t_stat, p_value = stats.ttest_ind(
        late_scores,
        ontime_scores,
        equal_var=False,
        nan_policy="omit",
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "On-time Review",
        f"{ontime_mean:.2f}"
    )

    c2.metric(
        "Late Review",
        f"{late_mean:.2f}"
    )

    c3.metric(
        "Review Gap",
        f"{gap:.2f} stars"
    )

    st.subheader("Welch Independent T-test")

    result_table = pd.DataFrame(
        {
            "Measure": [
                "On-time orders with review",
                "Late orders with review",
                "t-statistic",
                "p-value",
            ],
            "Value": [
                f"{len(ontime_scores):,}",
                f"{len(late_scores):,}",
                f"{t_stat:.2f}",
                (
                    "< 0.001"
                    if p_value < 0.001
                    else f"{p_value:.4f}"
                ),
            ],
        }
    )

    st.dataframe(
        result_table,
        use_container_width=True,
        hide_index=True,
    )

    if p_value < 0.001:

        st.success(
            "The difference is statistically significant "
            "(p < 0.001). Late deliveries are associated "
            "with significantly lower customer review scores."
        )

    st.warning(
        "This test shows association, not causation. "
        "Late delivery may not be the only reason "
        "for a poor review."
    )

    comparison = pd.DataFrame(
        {
            "Delivery": [
                "On time",
                "Late",
            ],
            "Average Review": [
                ontime_mean,
                late_mean,
            ],
        }
    )

    fig_test = px.bar(
        comparison,
        x="Delivery",
        y="Average Review",
        text="Average Review",
        title=(
            "Average Review: "
            "On-time vs Late Orders"
        ),
    )

    fig_test.update_traces(
        texttemplate="%{text:.2f}",
        textposition="outside",
    )

    fig_test.update_yaxes(
        range=[0, 5]
    )

    st.plotly_chart(
        fig_test,
        use_container_width=True
    )


# ============================================================
# 10. SELLER LOOKUP PAGE
# ============================================================

elif page == "Seller Lookup":

    st.title("🔎 Seller Lookup")

    st.caption(
        "Compare an individual seller's performance "
        "with the overall Olist platform."
    )

    # One row per seller/order
    seller_orders = (
        DATA
        .groupby(
            ["seller_id", "order_id"],
            as_index=False
        )
        .agg(
            is_late=(
                "is_late",
                "first"
            ),
            review_score=(
                "review_score",
                "first"
            ),
            revenue=(
                "price",
                "sum"
            ),
            days_late=(
                "days_late",
                "first"
            ),
            purchase_date=(
                "order_purchase_timestamp",
                "first"
            ),
        )
    )

    seller_counts = (
        seller_orders
        .groupby("seller_id")
        ["order_id"]
        .nunique()
        .sort_values(
            ascending=False
        )
    )

    min_orders = st.slider(
        "Minimum seller orders",
        min_value=1,
        max_value=100,
        value=30,
    )

    eligible_sellers = (
        seller_counts[
            seller_counts >= min_orders
        ]
        .index
        .tolist()
    )

    if not eligible_sellers:

        st.warning(
            "No sellers meet this minimum."
        )

        st.stop()

    selected_seller = st.selectbox(
        "Select seller",
        eligible_sellers,
        format_func=lambda x: (
            f"{x[:10]}... "
            f"({seller_counts[x]} orders)"
        ),
    )

    selected = seller_orders[
        seller_orders["seller_id"]
        == selected_seller
    ]

    seller_total = len(selected)

    seller_late_rate = (
        selected["is_late"].mean()
        * 100
    )

    seller_review = (
        selected["review_score"]
        .mean()
    )

    seller_revenue = (
        selected["revenue"]
        .sum()
    )

    platform_late_rate = (
        ALL_ORDERS["is_late"]
        .mean()
        * 100
    )

    platform_review = (
        ALL_ORDERS["review_score"]
        .mean()
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Orders",
        f"{seller_total:,}"
    )

    c2.metric(
        "Revenue",
        f"{seller_revenue:,.0f} BRL"
    )

    c3.metric(
        "Late Rate",
        f"{seller_late_rate:.1f}%",
        delta=(
            f"{seller_late_rate - platform_late_rate:+.1f} pts "
            "vs platform"
        ),
        delta_color="inverse",
    )

    c4.metric(
        "Average Review",
        (
            f"{seller_review:.2f}"
            if pd.notna(seller_review)
            else "N/A"
        ),
        delta=(
            f"{seller_review - platform_review:+.2f} "
            "vs platform"
            if pd.notna(seller_review)
            else None
        ),
    )

    c1, c2 = st.columns(2)

    late_comparison = pd.DataFrame(
        {
            "Group": [
                "Selected seller",
                "Platform",
            ],
            "Late Rate (%)": [
                seller_late_rate,
                platform_late_rate,
            ],
        }
    )

    fig_seller_late = px.bar(
        late_comparison,
        x="Group",
        y="Late Rate (%)",
        text="Late Rate (%)",
        title="Late Rate Comparison",
    )

    fig_seller_late.update_traces(
        texttemplate="%{text:.1f}%"
    )

    c1.plotly_chart(
        fig_seller_late,
        use_container_width=True
    )

    review_comparison = pd.DataFrame(
        {
            "Group": [
                "Selected seller",
                "Platform",
            ],
            "Average Review": [
                seller_review,
                platform_review,
            ],
        }
    )

    fig_seller_review = px.bar(
        review_comparison,
        x="Group",
        y="Average Review",
        text="Average Review",
        title="Review Score Comparison",
    )

    fig_seller_review.update_yaxes(
        range=[0, 5]
    )

    fig_seller_review.update_traces(
        texttemplate="%{text:.2f}"
    )

    c2.plotly_chart(
        fig_seller_review,
        use_container_width=True
    )

    st.subheader(
        "Late Orders for This Seller"
    )

    seller_late_orders = (
        selected[
            selected["is_late"] == True
        ]
        .sort_values(
            "days_late",
            ascending=False
        )
    )

    if seller_late_orders.empty:

        st.success(
            "This seller has no late orders."
        )

    else:

        st.dataframe(
            seller_late_orders[
                [
                    "order_id",
                    "purchase_date",
                    "days_late",
                    "review_score",
                    "revenue",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )


# ============================================================
# 11. DATA CLEANING PAGE
# ============================================================

elif page == "Data Cleaning":

    st.title("🧹 Data Cleaning")

    st.caption(
        "Summary of the cleaning and preparation steps "
        "used for the Olist analysis."
    )

    cleaning_log = pd.DataFrame(
        [
            [
                1,
                "Convert date columns to datetime",
                "Dates needed for delivery calculations",
                "99,441",
                "99,441",
            ],
            [
                2,
                "Keep delivered orders only",
                "Only delivered orders can be classified as late",
                "99,441",
                "96,478",
            ],
            [
                3,
                "Drop delivered orders with no delivery date",
                "Cannot calculate delivery time",
                "96,478",
                "96,470",
            ],
            [
                4,
                "Aggregate item prices per order",
                "Avoid duplicated revenue",
                "96,470",
                "96,470",
            ],
            [
                5,
                "Check extreme delivery delays",
                "Keep real extreme observations",
                "96,470",
                "96,470",
            ],
            [
                6,
                "Start monthly trend from January 2017",
                "2016 has almost no observations",
                "24 months",
                "20 months",
            ],
            [
                7,
                "Keep one review per order",
                "Avoid duplicate reviews",
                "99,224",
                "98,673",
            ],
            [
                8,
                "Fill missing product category names",
                "Prevent missing categories in charts",
                "1,559 missing",
                "0 missing",
            ],
        ],
        columns=[
            "Step",
            "Cleaning / Preparation",
            "Reason",
            "Before",
            "After",
        ],
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Raw Orders",
        "99,441"
    )

    c2.metric(
        "Delivered Orders Analyzed",
        f"{len(ALL_ORDERS):,}"
    )

    c3.metric(
        "Late Orders",
        f"{int(ALL_ORDERS['is_late'].sum()):,}"
    )

    st.subheader("Cleaning Log")

    st.dataframe(
        cleaning_log,
        use_container_width=True,
        hide_index=True,
    )

    st.subheader(
        "Definition of a Late Order"
    )

    st.info(
        "An order is classified as late when "
        "`days_late > 0`, meaning the customer received "
        "the order after Olist's estimated delivery date."
    )

    st.subheader(
        "Important Data Decisions"
    )

    st.markdown(
        """
        - One order may contain multiple products.
        - Order-level KPIs are calculated only after grouping to one row per order.
        - Revenue is the sum of item prices and excludes freight.
        - Extreme delays are kept because they are valid observations.
        - Orders without reviews remain in delivery calculations but are excluded from review averages.
        - Product category names are shown in English where available.
        """
    )


# ============================================================
# 12. FOOTER
# ============================================================

st.divider()

st.caption(
    "Team 2 · Pandas Pioneers · "
    "Programming for Business Analytics · "
    "Olist Brazilian E-commerce Dataset"
)
