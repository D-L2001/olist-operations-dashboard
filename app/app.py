# ============================================================
# OLIST OPERATIONS DASHBOARD
# Team 2 - Pandas Pioneers
# ============================================================

from pathlib import Path
import time
import random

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
# 2. CUSTOM UI / CSS
# ============================================================

st.markdown(
    """
    <style>

    /* ---------- MAIN PAGE ---------- */

    .stApp,
    [data-testid="stAppViewContainer"] {
        background-color: #F3F6FA !important;
    }

    .block-container {
        max-width: 1500px !important;
        padding-top: 3rem !important;
        padding-bottom: 2rem !important;
    }


    /* ---------- MAIN TITLE ---------- */

    .stApp h1,
    [data-testid="stAppViewContainer"] h1,
    [data-testid="stHeadingWithActionElements"] h1 {
        color: #173B70 !important;
        -webkit-text-fill-color: #173B70 !important;
        font-size: 3.25rem !important;
        font-weight: 800 !important;
        line-height: 1.08 !important;
        margin-top: 0 !important;
        margin-bottom: 0.6rem !important;
        letter-spacing: -0.7px;
    }

    .stApp h2,
    .stApp h3 {
        color: #173B70 !important;
        -webkit-text-fill-color: #173B70 !important;
        font-weight: 700 !important;
    }


    /* ---------- SIDEBAR ---------- */

    [data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #E1E8F0 !important;
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.5rem !important;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #173B70 !important;
        -webkit-text-fill-color: #173B70 !important;
    }

    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p {
        color: #294E78 !important;
    }


    /* ---------- RADIO NAVIGATION ---------- */

    [data-testid="stSidebar"] [role="radiogroup"] label {
        padding: 0.48rem 0.65rem !important;
        border-radius: 10px !important;
        transition: 0.2s;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background-color: #EAF3FB !important;
    }


    /* ---------- DATE FILTER ---------- */

    [data-testid="stSidebar"]
    [data-testid="stDateInput"]
    [data-baseweb="input"] {
        background-color: #EAF3FB !important;
        border: 1px solid #BFD4E8 !important;
        border-radius: 12px !important;
    }

    [data-testid="stSidebar"]
    [data-testid="stDateInput"]
    input {
        background-color: #EAF3FB !important;
        color: #294E78 !important;
    }


    /* ---------- SELECT / MULTISELECT FILTER ---------- */

    [data-testid="stSidebar"]
    div[data-baseweb="select"] {
        background-color: #EAF3FB !important;
        border-radius: 12px !important;
    }

    [data-testid="stSidebar"]
    [data-baseweb="select"] > div {
        background-color: #EAF3FB !important;
        border: 1px solid #BFD4E8 !important;
        border-radius: 12px !important;
    }

    [data-testid="stSidebar"]
    [data-baseweb="select"] input {
        background-color: #EAF3FB !important;
        color: #294E78 !important;
    }

    [data-testid="stSidebar"]
    span[data-baseweb="tag"] {
        background-color: #D8EAF9 !important;
        color: #173B70 !important;
    }


    /* ---------- KPI CARDS ---------- */

    [data-testid="stMetric"] {
        background-color: #FFFFFF !important;
        border: 1px solid #DDE7F0 !important;
        border-radius: 18px !important;
        padding: 20px 24px !important;
        min-height: 125px !important;
        box-shadow: 0 4px 14px rgba(23, 59, 112, 0.06);
    }

    [data-testid="stMetricLabel"] {
        color: #697689 !important;
        font-size: 16px !important;
    }

    [data-testid="stMetricValue"] {
        color: #173B70 !important;
        -webkit-text-fill-color: #173B70 !important;
        font-weight: 800 !important;
        font-size: 30px !important;
    }


    /* ---------- CHART CARDS ---------- */

    [data-testid="stPlotlyChart"] {
        background-color: #FFFFFF !important;
        border: 1px solid #DDE7F0 !important;
        border-radius: 18px !important;
        padding: 10px !important;
        box-shadow: 0 4px 14px rgba(23, 59, 112, 0.05);
    }


    /* ---------- BUTTONS ---------- */

    .stButton button,
    .stDownloadButton button {
        background-color: #5E8FC2 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 650 !important;
        min-height: 46px;
    }

    .stButton button:hover,
    .stDownloadButton button:hover {
        background-color: #4779AA !important;
        color: #FFFFFF !important;
    }


    /* ---------- TABLE ---------- */

    [data-testid="stDataFrame"] {
        border-radius: 14px;
        overflow: hidden;
    }


    footer {
        visibility: hidden;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 3. DATA PATH
# Repo structure:
#
# root/
# ├── app/
# │   └── app.py
# └── data/
#     └── app_data.csv.gz
# ============================================================

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


# ============================================================
# 4. LOAD DATA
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
            "inside the data folder."
        )
        st.stop()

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

    missing = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing:
        st.error(
            "Missing columns: "
            + ", ".join(missing)
        )

        st.write(
            "Columns found:",
            list(df.columns)
        )

        st.stop()

    # Dates
    df["order_purchase_timestamp"] = pd.to_datetime(
        df["order_purchase_timestamp"],
        errors="coerce",
    )

    # Numeric columns
    for column in [
        "price",
        "days_late",
        "review_score",
    ]:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        )

    # Boolean column
    if df["is_late"].dtype == "object":

        df["is_late"] = (
            df["is_late"]
            .astype(str)
            .str.strip()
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

    df["is_late"] = (
        df["is_late"]
        .fillna(False)
        .astype(bool)
    )

    df["category"] = (
        df["category"]
        .fillna("unknown")
        .astype(str)
    )

    # Month
    df["month"] = (
        df["order_purchase_timestamp"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    return df


# ============================================================
# 5. COLLAPSE ITEM ROWS TO ONE ROW PER ORDER
# ============================================================

def make_order_table(items):

    if items.empty:
        return pd.DataFrame()

    return (
        items
        .groupby(
            "order_id",
            as_index=False,
        )
        .agg(
            order_purchase_timestamp=(
                "order_purchase_timestamp",
                "first",
            ),
            month=(
                "month",
                "first",
            ),
            customer_state=(
                "customer_state",
                "first",
            ),
            is_late=(
                "is_late",
                "first",
            ),
            days_late=(
                "days_late",
                "first",
            ),
            review_score=(
                "review_score",
                "first",
            ),
            revenue=(
                "price",
                "sum",
            ),
        )
    )


# ============================================================
# 6. DELAY BAND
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
# 7. GEMINI AI
# ============================================================

def ai_summary(facts):

    try:
        api_key = st.secrets["GEMINI_API_KEY"]

    except Exception:
        return (
            "AI is not configured yet. "
            "Please add GEMINI_API_KEY in Streamlit Secrets."
        )

    try:
        from google import genai

    except ImportError:
        return (
            "google-genai is not installed. "
            "Add google-genai to requirements.txt."
        )

    model_name = st.secrets.get(
        "GEMINI_MODEL",
        "gemini-3.7-flash",
    )

    client = genai.Client(
        api_key=api_key
    )

    prompt = f"""
You are a business analyst supporting the COO of Olist,
a Brazilian e-commerce marketplace.

Use ONLY the figures below.
Do not invent any values.

Write exactly four concise bullet points in simple English:

1. Main finding
2. Main operational risk
3. Recommended action
4. Interpretation caution

Important:
Late delivery is associated with lower reviews,
but this does not prove causation.

CURRENT DASHBOARD DATA

{facts}
"""

    max_retries = 3

    for attempt in range(max_retries):

        try:

            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
            )

            if response.text:
                return response.text

            return (
                "Gemini returned an empty response. "
                "Please try again."
            )

        except Exception as e:

            error_text = str(e)

            is_temporary = (
                "503" in error_text
                or "UNAVAILABLE" in error_text
                or "high demand" in error_text.lower()
            )

            if (
                is_temporary
                and attempt < max_retries - 1
            ):

                wait_seconds = (
                    2 ** attempt
                    + random.uniform(0.2, 0.8)
                )

                time.sleep(wait_seconds)
                continue

            if is_temporary:
                return (
                    "Gemini is temporarily busy because of high demand. "
                    "Please click the AI button again later."
                )

            return (
                "AI analysis unavailable.\n\n"
                f"Technical detail: {e}"
            )


# ============================================================
# 8. LOAD MAIN DATA
# ============================================================

DATA = load_data()
ALL_ORDERS = make_order_table(DATA)


# ============================================================
# 9. SIDEBAR NAVIGATION
# ============================================================

st.sidebar.markdown(
    "## 📦 Olist Operations"
)

page = st.sidebar.radio(
    "Page",
    [
        "Dashboard",
        "Statistical Test",
        "Seller Lookup",
        "Data Cleaning",
    ],
)


# ============================================================
# 10. DASHBOARD
# ============================================================

if page == "Dashboard":

    # --------------------------------------------------------
    # HEADER
    # --------------------------------------------------------

    st.title(
        "Olist Operations Dashboard"
    )

    st.caption(
        "Late Deliveries, Low Stars · "
        "Delivery performance, revenue and customer experience"
    )

    # --------------------------------------------------------
    # SIDEBAR FILTERS
    # --------------------------------------------------------

    st.sidebar.markdown(
        "## Filters"
    )

    min_date = (
        DATA["order_purchase_timestamp"]
        .min()
        .date()
    )

    max_date = (
        DATA["order_purchase_timestamp"]
        .max()
        .date()
    )

    selected_dates = st.sidebar.date_input(
        "Date range",
        value=(
            min_date,
            max_date,
        ),
        min_value=min_date,
        max_value=max_date,
    )

    state_options = sorted(
        DATA["customer_state"]
        .dropna()
        .astype(str)
        .unique()
    )

    selected_states = (
        st.sidebar.multiselect(
            "State",
            state_options,
            placeholder="All states",
        )
    )

    category_options = sorted(
        DATA["category"]
        .dropna()
        .astype(str)
        .unique()
    )

    selected_categories = (
        st.sidebar.multiselect(
            "Product category",
            category_options,
            placeholder="All categories",
        )
    )

    # --------------------------------------------------------
    # APPLY FILTERS
    # --------------------------------------------------------

    filtered = DATA.copy()

    if (
        isinstance(
            selected_dates,
            (list, tuple),
        )
        and len(selected_dates) == 2
    ):

        start_date = pd.Timestamp(
            selected_dates[0]
        )

        end_date = (
            pd.Timestamp(
                selected_dates[1]
            )
            + pd.Timedelta(days=1)
        )

        filtered = filtered[
            (
                filtered[
                    "order_purchase_timestamp"
                ]
                >= start_date
            )
            &
            (
                filtered[
                    "order_purchase_timestamp"
                ]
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
            "No orders match the current filters."
        )

        st.stop()

    orders = make_order_table(
        filtered
    )

    reviewed = orders.dropna(
        subset=["review_score"]
    )

    # --------------------------------------------------------
    # KPIs
    # --------------------------------------------------------

    total_orders = len(orders)

    total_revenue = (
        filtered["price"]
        .sum()
    )

    late_rate = (
        orders["is_late"]
        .mean()
        * 100
    )

    on_time_rate = (
        100 - late_rate
    )

    avg_review = (
        reviewed["review_score"]
        .mean()
    )

    k1, k2, k3, k4 = st.columns(
        4,
        gap="medium",
    )

    k1.metric(
        "Orders",
        f"{total_orders:,}",
    )

    k2.metric(
        "Revenue",
        f"{total_revenue / 1_000_000:.1f}M BRL",
    )

    k3.metric(
        "On-time rate",
        f"{on_time_rate:.1f}%",
    )

    k4.metric(
        "Avg review",
        (
            f"{avg_review:.2f}"
            if pd.notna(avg_review)
            else "N/A"
        ),
    )

    st.write("")

    # --------------------------------------------------------
    # MONTHLY TREND
    # --------------------------------------------------------

    monthly = (
        orders
        .groupby(
            "month",
            as_index=False,
        )
        .agg(
            orders=(
                "order_id",
                "count",
            ),
            revenue=(
                "revenue",
                "sum",
            ),
        )
        .sort_values("month")
    )

    # 2016 is almost empty
    monthly = monthly[
        monthly["month"]
        >= pd.Timestamp(
            "2017-01-01"
        )
    ]

    monthly[
        "3-month average"
    ] = (
        monthly["orders"]
        .rolling(3)
        .mean()
    )

    # --------------------------------------------------------
    # STATE SUMMARY
    # --------------------------------------------------------

    state_summary = (
        orders
        .groupby(
            "customer_state",
            as_index=False,
        )
        .agg(
            orders=(
                "order_id",
                "count",
            ),
            late_orders=(
                "is_late",
                "sum",
            ),
            late_rate=(
                "is_late",
                "mean",
            ),
        )
    )

    state_summary[
        "late_rate"
    ] *= 100

    state_chart = (
        state_summary[
            state_summary["orders"]
            >= 100
        ]
        .sort_values(
            "late_rate",
            ascending=False,
        )
        .head(10)
    )

    # --------------------------------------------------------
    # REVIEW BY DELAY
    # --------------------------------------------------------

    review_delay = reviewed.copy()

    review_delay[
        "delay_group"
    ] = (
        review_delay[
            "days_late"
        ]
        .apply(delay_band)
    )

    review_summary = (
        review_delay
        .groupby(
            "delay_group",
            as_index=False,
        )
        .agg(
            average_review=(
                "review_score",
                "mean",
            ),
            orders=(
                "order_id",
                "count",
            ),
        )
    )

    review_summary[
        "delay_group"
    ] = pd.Categorical(
        review_summary[
            "delay_group"
        ],
        categories=DELAY_ORDER,
        ordered=True,
    )

    review_summary = (
        review_summary
        .sort_values(
            "delay_group"
        )
    )

    # --------------------------------------------------------
    # CATEGORY SUMMARY
    # --------------------------------------------------------

    category_summary = (
        filtered
        .groupby(
            "category",
            as_index=False,
        )["price"]
        .sum()
        .sort_values(
            "price",
            ascending=False,
        )
        .head(10)
    )

    # ========================================================
    # CHART ROW 1
    # ========================================================

    left, right = st.columns(
        2,
        gap="medium",
    )

    fig_month = px.line(
        monthly,
        x="month",
        y=[
            "orders",
            "3-month average",
        ],
        markers=True,
        title="Monthly trend",
        labels={
            "month": "",
            "value": "Orders",
            "variable": "",
        },
        color_discrete_sequence=[
            "#173B70",
            "#6995C7",
        ],
    )

    fig_month.update_traces(
        line=dict(
            width=3
        )
    )

    fig_month.update_layout(
        height=390,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        margin=dict(
            l=35,
            r=20,
            t=65,
            b=35,
        ),
        legend=dict(
            orientation="h",
            y=1.12,
            x=0,
        ),
        title_font=dict(
            color="#173B70",
            size=21,
        ),
    )

    left.plotly_chart(
        fig_month,
        use_container_width=True,
    )

    fig_state = px.bar(
        state_chart.sort_values(
            "late_rate"
        ),
        x="late_rate",
        y="customer_state",
        orientation="h",
        text="late_rate",
        title="Late rate by state",
        labels={
            "late_rate":
                "Late delivery rate (%)",
            "customer_state":
                "",
        },
        color_discrete_sequence=[
            "#5E8FC2"
        ],
    )

    fig_state.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside",
    )

    fig_state.update_layout(
        height=390,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        margin=dict(
            l=35,
            r=45,
            t=65,
            b=35,
        ),
        title_font=dict(
            color="#173B70",
            size=21,
        ),
    )

    right.plotly_chart(
        fig_state,
        use_container_width=True,
    )

    # ========================================================
    # CHART ROW 2
    # ========================================================

    left, right = st.columns(
        2,
        gap="medium",
    )

    fig_review = px.bar(
        review_summary,
        x="delay_group",
        y="average_review",
        text="average_review",
        title="Review by delay",
        labels={
            "delay_group": "",
            "average_review":
                "Average review",
        },
        color_discrete_sequence=[
            "#6995C7"
        ],
    )

    fig_review.update_traces(
        texttemplate="%{text:.2f}",
        textposition="outside",
    )

    fig_review.update_yaxes(
        range=[0, 5]
    )

    fig_review.update_layout(
        height=390,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        margin=dict(
            l=35,
            r=20,
            t=65,
            b=35,
        ),
        title_font=dict(
            color="#173B70",
            size=21,
        ),
    )

    left.plotly_chart(
        fig_review,
        use_container_width=True,
    )

    fig_category = px.bar(
        category_summary
        .sort_values("price"),
        x="price",
        y="category",
        orientation="h",
        title="Top categories",
        labels={
            "price":
                "Revenue (BRL)",
            "category":
                "",
        },
        color_discrete_sequence=[
            "#173B70"
        ],
    )

    fig_category.update_layout(
        height=390,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        margin=dict(
            l=35,
            r=20,
            t=65,
            b=35,
        ),
        title_font=dict(
            color="#173B70",
            size=21,
        ),
    )

    right.plotly_chart(
        fig_category,
        use_container_width=True,
    )

    # ========================================================
    # AI ANALYSIS
    # ========================================================

    st.write("")

    st.subheader(
        "✨ AI analysis · optional stretch goal"
    )

    st.caption(
        "Only aggregate figures are sent to Gemini; "
        "raw order-level data is not sent."
    )

    if st.button(
        "✨ Explain current results with AI"
    ):

        top_states = (
            state_summary
            .sort_values(
                "late_rate",
                ascending=False,
            )
            .head(3)
        )

        facts = [
            f"Orders: {total_orders:,}",
            (
                f"Revenue: "
                f"{total_revenue:,.0f} BRL"
            ),
            (
                f"On-time rate: "
                f"{on_time_rate:.1f}%"
            ),
            (
                f"Late rate: "
                f"{late_rate:.1f}%"
            ),
        ]

        if pd.notna(avg_review):

            facts.append(
                f"Average review: "
                f"{avg_review:.2f}"
            )

        if not top_states.empty:

            top_state_text = ", ".join(
                [
                    (
                        f"{row.customer_state}: "
                        f"{row.late_rate:.1f}%"
                    )
                    for row
                    in top_states.itertuples()
                ]
            )

            facts.append(
                "Highest late-rate states: "
                + top_state_text
            )

        with st.spinner(
            "Gemini is analysing the current results..."
        ):

            result = ai_summary(
                "\n".join(facts)
            )

        st.markdown(result)

        st.caption(
            "AI-generated interpretation. "
            "Always verify it against the charts "
            "before using it in the report."
        )

    # ========================================================
    # CSV DOWNLOAD
    # ========================================================

    st.sidebar.divider()

    csv_data = (
        filtered
        .drop(
            columns=["month"],
            errors="ignore",
        )
        .to_csv(
            index=False
        )
        .encode("utf-8")
    )

    st.sidebar.download_button(
        "⬇ Download CSV",
        data=csv_data,
        file_name=(
            "olist_filtered_data.csv"
        ),
        mime="text/csv",
        use_container_width=True,
    )


# ============================================================
# 11. STATISTICAL TEST
# ============================================================

elif page == "Statistical Test":

    st.title(
        "Statistical Test"
    )

    st.caption(
        "Do late deliveries receive significantly lower customer reviews?"
    )

    review_data = (
        ALL_ORDERS
        .dropna(
            subset=[
                "review_score"
            ]
        )
    )

    late_scores = (
        review_data[
            review_data["is_late"]
        ]["review_score"]
    )

    ontime_scores = (
        review_data[
            ~review_data["is_late"]
        ]["review_score"]
    )

    late_mean = (
        late_scores.mean()
    )

    ontime_mean = (
        ontime_scores.mean()
    )

    gap = (
        ontime_mean
        - late_mean
    )

    t_stat, p_value = (
        stats.ttest_ind(
            late_scores,
            ontime_scores,
            equal_var=False,
            nan_policy="omit",
        )
    )

    c1, c2, c3 = st.columns(
        3,
        gap="medium",
    )

    c1.metric(
        "On-time review",
        f"{ontime_mean:.2f}",
    )

    c2.metric(
        "Late review",
        f"{late_mean:.2f}",
    )

    c3.metric(
        "Review gap",
        f"{gap:.2f} stars",
    )

    st.write("")

    result_table = pd.DataFrame(
        {
            "Measure": [
                "On-time orders with review",
                "Late orders with review",
                "Welch t-statistic",
                "p-value",
            ],
            "Result": [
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
            "Late deliveries are associated with "
            "significantly lower customer review scores "
            "(Welch t-test, p < 0.001)."
        )

    st.warning(
        "Association does not prove causation. "
        "Other factors may also affect review scores."
    )

    comparison = pd.DataFrame(
        {
            "Delivery": [
                "On time",
                "Late",
            ],
            "Average review": [
                ontime_mean,
                late_mean,
            ],
        }
    )

    fig_test = px.bar(
        comparison,
        x="Delivery",
        y="Average review",
        text="Average review",
        title=(
            "Average review: "
            "on-time vs late"
        ),
        color_discrete_sequence=[
            "#5E8FC2"
        ],
    )

    fig_test.update_traces(
        texttemplate="%{text:.2f}",
        textposition="outside",
    )

    fig_test.update_yaxes(
        range=[0, 5]
    )

    fig_test.update_layout(
        height=420,
        plot_bgcolor="white",
        paper_bgcolor="white",
        title_font=dict(
            color="#173B70"
        ),
    )

    st.plotly_chart(
        fig_test,
        use_container_width=True,
    )


# ============================================================
# 12. SELLER LOOKUP
# ============================================================

elif page == "Seller Lookup":

    st.title(
        "Seller Lookup"
    )

    st.caption(
        "Compare one seller's delivery and review performance "
        "with the overall platform."
    )

    # One row per seller/order
    seller_orders = (
        DATA
        .groupby(
            [
                "seller_id",
                "order_id",
            ],
            as_index=False,
        )
        .agg(
            is_late=(
                "is_late",
                "first",
            ),
            review_score=(
                "review_score",
                "first",
            ),
            revenue=(
                "price",
                "sum",
            ),
            days_late=(
                "days_late",
                "first",
            ),
            purchase_date=(
                "order_purchase_timestamp",
                "first",
            ),
        )
    )

    seller_counts = (
        seller_orders
        .groupby("seller_id")[
            "order_id"
        ]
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
            seller_counts
            >= min_orders
        ]
        .index
        .tolist()
    )

    if not eligible_sellers:

        st.warning(
            "No seller meets this minimum order threshold."
        )

        st.stop()

    selected_seller = st.selectbox(
        "Select seller",
        eligible_sellers,
        format_func=lambda seller_id: (
            f"{seller_id[:10]}... "
            f"({seller_counts[seller_id]} orders)"
        ),
    )

    seller = seller_orders[
        seller_orders["seller_id"]
        == selected_seller
    ]

    seller_total = len(seller)

    seller_revenue = (
        seller["revenue"]
        .sum()
    )

    seller_late_rate = (
        seller["is_late"]
        .mean()
        * 100
    )

    seller_review = (
        seller["review_score"]
        .mean()
    )

    platform_late_rate = (
        ALL_ORDERS["is_late"]
        .mean()
        * 100
    )

    platform_review = (
        ALL_ORDERS[
            "review_score"
        ]
        .mean()
    )

    c1, c2, c3, c4 = st.columns(
        4,
        gap="medium",
    )

    c1.metric(
        "Orders",
        f"{seller_total:,}",
    )

    c2.metric(
        "Revenue",
        f"{seller_revenue:,.0f} BRL",
    )

    c3.metric(
        "Late rate",
        f"{seller_late_rate:.1f}%",
        (
            f"{seller_late_rate - platform_late_rate:+.1f} pts "
            "vs platform"
        ),
        delta_color="inverse",
    )

    c4.metric(
        "Avg review",
        (
            f"{seller_review:.2f}"
            if pd.notna(seller_review)
            else "N/A"
        ),
        (
            f"{seller_review - platform_review:+.2f} "
            "vs platform"
            if pd.notna(seller_review)
            else None
        ),
    )

    left, right = st.columns(
        2,
        gap="medium",
    )

    late_compare = pd.DataFrame(
        {
            "Group": [
                "Seller",
                "Platform",
            ],
            "Late rate (%)": [
                seller_late_rate,
                platform_late_rate,
            ],
        }
    )

    fig_late = px.bar(
        late_compare,
        x="Group",
        y="Late rate (%)",
        text="Late rate (%)",
        title="Late rate comparison",
        color_discrete_sequence=[
            "#173B70"
        ],
    )

    fig_late.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside",
    )

    left.plotly_chart(
        fig_late,
        use_container_width=True,
    )

    review_compare = pd.DataFrame(
        {
            "Group": [
                "Seller",
                "Platform",
            ],
            "Average review": [
                seller_review,
                platform_review,
            ],
        }
    )

    fig_seller_review = px.bar(
        review_compare,
        x="Group",
        y="Average review",
        text="Average review",
        title="Review score comparison",
        color_discrete_sequence=[
            "#6995C7"
        ],
    )

    fig_seller_review.update_traces(
        texttemplate="%{text:.2f}",
        textposition="outside",
    )

    fig_seller_review.update_yaxes(
        range=[0, 5]
    )

    right.plotly_chart(
        fig_seller_review,
        use_container_width=True,
    )

    st.subheader(
        "Late orders for this seller"
    )

    late_seller_orders = (
        seller[
            seller["is_late"]
        ]
        .sort_values(
            "days_late",
            ascending=False,
        )
    )

    if late_seller_orders.empty:

        st.success(
            "This seller has no late orders."
        )

    else:

        st.dataframe(
            late_seller_orders[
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
# 13. DATA CLEANING
# ============================================================

elif page == "Data Cleaning":

    st.title(
        "Data Cleaning"
    )

    st.caption(
        "Cleaning and preparation steps used "
        "for the Olist analysis."
    )

    c1, c2, c3 = st.columns(
        3,
        gap="medium",
    )

    c1.metric(
        "Raw orders",
        "99,441",
    )

    c2.metric(
        "Delivered orders analysed",
        f"{len(ALL_ORDERS):,}",
    )

    c3.metric(
        "Late orders",
        f"{int(ALL_ORDERS['is_late'].sum()):,}",
    )

    cleaning_log = pd.DataFrame(
        [
            [
                1,
                "Convert date columns",
                "Dates are needed for delivery calculations",
                "99,441",
                "99,441",
            ],
            [
                2,
                "Keep delivered orders",
                "Only delivered orders can be late",
                "99,441",
                "96,478",
            ],
            [
                3,
                "Remove missing delivery dates",
                "Cannot calculate delivery performance",
                "96,478",
                "96,470",
            ],
            [
                4,
                "Aggregate item prices per order",
                "Prevent duplicated revenue",
                "96,470",
                "96,470",
            ],
            [
                5,
                "Check extreme delays",
                "Valid extreme observations are retained",
                "96,470",
                "96,470",
            ],
            [
                6,
                "Start monthly trend in Jan 2017",
                "2016 contains almost no orders",
                "24 months",
                "20 months",
            ],
            [
                7,
                "Keep one review per order",
                "Prevent duplicated review scores",
                "99,224",
                "98,673",
            ],
            [
                8,
                "Fill missing category names",
                "Avoid missing product categories",
                "1,559 missing",
                "0 missing",
            ],
        ],
        columns=[
            "Step",
            "Action",
            "Reason",
            "Before",
            "After",
        ],
    )

    st.subheader(
        "Cleaning log"
    )

    st.dataframe(
        cleaning_log,
        use_container_width=True,
        hide_index=True,
    )

    st.subheader(
        "Definition of a late order"
    )

    st.info(
        "An order is late when `days_late > 0`, "
        "meaning that it arrived after Olist's "
        "estimated delivery date."
    )

    st.subheader(
        "Important data decisions"
    )

    st.markdown(
        """
        - One order may contain several products.
        - Order-level KPIs are calculated after collapsing item rows to one order.
        - Revenue is the sum of item prices and excludes freight.
        - Extreme delivery delays are kept because they are valid observations.
        - Orders without reviews remain in delivery analysis.
        - Missing reviews are excluded only from review-score calculations.
        """
    )


# ============================================================
# 14. FOOTER
# ============================================================

st.divider()

st.caption(
    "Team 2 · Pandas Pioneers · "
    "Programming for Business Analytics · "
    "Olist Brazilian E-commerce Dataset"
)
