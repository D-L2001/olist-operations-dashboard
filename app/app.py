from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from scipy import stats


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Olist Operations Dashboard",
    page_icon="📦",
    layout="wide",
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    /* =====================================
       MAIN PAGE
    ====================================== */

    .stApp,
    [data-testid="stAppViewContainer"] {
        background-color: #F3F6FA !important;
    }

    .block-container {
        max-width: 1500px !important;
        padding-top: 3rem !important;
        padding-bottom: 2rem !important;
    }


    /* =====================================
       MAIN TITLE
    ====================================== */

    .stApp h1,
    [data-testid="stAppViewContainer"] h1,
    [data-testid="stHeadingWithActionElements"] h1 {
        color: #173B70 !important;
        -webkit-text-fill-color: #173B70 !important;

        font-size: 3.2rem !important;
        font-weight: 800 !important;
        line-height: 1.1 !important;

        margin-top: 0 !important;
        margin-bottom: 0.6rem !important;
    }


    /* =====================================
       OTHER HEADINGS
    ====================================== */

    .stApp h2,
    .stApp h3 {
        color: #173B70 !important;
        -webkit-text-fill-color: #173B70 !important;
        font-weight: 700 !important;
    }


    /* =====================================
       SIDEBAR - WHITE BACKGROUND
    ====================================== */

    [data-testid="stSidebar"] {
        background-color: #FFFFFF !important;
        border-right: 1px solid #E1E8F0 !important;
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


    /* =====================================
       DATE RANGE - LIGHT BLUE
    ====================================== */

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

        background-color: transparent !important;
        color: #294E78 !important;
    }


    /* =====================================
       STATE + CATEGORY SELECT BOX
    ====================================== */

    [data-testid="stSidebar"]
    [data-testid="stSelectbox"]
    [data-baseweb="select"] > div,

    [data-testid="stSidebar"]
    [data-testid="stMultiSelect"]
    [data-baseweb="select"] > div {

        background-color: #EAF3FB !important;
        border: 1px solid #BFD4E8 !important;
        border-radius: 12px !important;
    }


    /* inner input of select */
    [data-testid="stSidebar"]
    [data-testid="stSelectbox"] input,

    [data-testid="stSidebar"]
    [data-testid="stMultiSelect"] input {

        background-color: transparent !important;
        color: #294E78 !important;
    }


    /* =====================================
       FORCE ALL FILTER BOX INNER AREAS BLUE
    ====================================== */

    [data-testid="stSidebar"]
    div[data-baseweb="select"] {

        background-color: #EAF3FB !important;
        border-radius: 12px !important;
    }


    [data-testid="stSidebar"]
    div[data-baseweb="input"] {

        background-color: #EAF3FB !important;
        border-radius: 12px !important;
    }


    /* =====================================
       RADIO MENU
    ====================================== */

    [data-testid="stSidebar"]
    [role="radiogroup"] label {

        padding: 0.45rem 0.65rem !important;
        border-radius: 10px !important;
    }


    [data-testid="stSidebar"]
    [role="radiogroup"] label:hover {

        background-color: #EAF3FB !important;
    }


    /* =====================================
       KPI CARDS
    ====================================== */

    [data-testid="stMetric"] {

        background-color: #FFFFFF !important;
        border: 1px solid #DDE7F0 !important;

        border-radius: 18px !important;

        padding: 20px 24px !important;

        min-height: 125px;

        box-shadow:
            0px 4px 14px
            rgba(23, 59, 112, 0.06);
    }


    [data-testid="stMetricLabel"] {

        color: #697689 !important;
    }


    [data-testid="stMetricValue"] {

        color: #173B70 !important;
        -webkit-text-fill-color: #173B70 !important;

        font-weight: 800 !important;
    }


    /* =====================================
       PLOTLY CARDS
    ====================================== */

    [data-testid="stPlotlyChart"] {

        background-color: white !important;

        border:
            1px solid #DDE7F0 !important;

        border-radius:
            18px !important;

        padding:
            10px !important;

        box-shadow:
            0px 4px 14px
            rgba(23, 59, 112, 0.05);
    }


    /* =====================================
       BUTTONS
    ====================================== */

    .stButton button,
    .stDownloadButton button {

        background-color:
            #5E8FC2 !important;

        color:
            #FFFFFF !important;

        border:
            none !important;

        border-radius:
            12px !important;

        font-weight:
            650 !important;
    }


    .stButton button:hover,
    .stDownloadButton button:hover {

        background-color:
            #4779AA !important;

        color:
            white !important;
    }


    footer {
        visibility: hidden;
    }

    </style>
    """,
    unsafe_allow_html=True,
)
# ============================================================
# DATA PATH
# ============================================================

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


# ============================================================
# LOAD DATA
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
            "Please place app_data.csv or app_data.csv.gz "
            "inside the data/ folder."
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
        c for c in required_columns
        if c not in df.columns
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

    df["is_late"] = (
        df["is_late"]
        .fillna(False)
        .astype(bool)
    )

    df["category"] = (
        df["category"]
        .fillna("unknown")
    )

    df["month"] = (
        df["order_purchase_timestamp"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    return df


# ============================================================
# ONE ROW PER ORDER
# ============================================================

def make_order_table(items):

    if items.empty:
        return pd.DataFrame()

    result = (
        items
        .groupby(
            "order_id",
            as_index=False
        )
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

    return result


# ============================================================
# DELAY BAND
# ============================================================

def delay_band(days_late):

    if pd.isna(days_late):
        return "Unknown"

    if days_late <= 0:
        return "On time"

    if days_late <= 7:
        return "1-7 days late"

    if days_late <= 30:
        return "8-30 days late"

    return "30+ days late"


DELAY_ORDER = [
    "On time",
    "1-7 days late",
    "8-30 days late",
    "30+ days late",
]


# ============================================================
# AI SUMMARY
# ============================================================

def ai_summary(facts):

    try:
        api_key = st.secrets["GEMINI_API_KEY"]

    except Exception:
        return (
            "Gemini API key is not configured. "
            "Add GEMINI_API_KEY in Streamlit Secrets."
        )

    try:
        from google import genai

        model_name = st.secrets.get(
            "GEMINI_MODEL",
            "gemini-3.8-flash"
        )

        client = genai.Client(
            api_key=api_key
        )

        prompt = f"""
You are a business analyst supporting the COO of Olist,
a Brazilian e-commerce marketplace.

Use ONLY the figures provided below.
Do not invent any number.

Write a concise executive summary in simple English.

Use four bullet points:
1. Main finding
2. Main operational risk
3. Recommended action
4. Interpretation caution

Important:
Late deliveries are associated with lower reviews,
but this does not prove that late delivery is the only cause.

Current dashboard figures:

{facts}
"""

        response = client.models.generate_content(
            model=model_name,
            contents=prompt
        )

        return response.text

    except Exception as e:

        return (
            "AI analysis unavailable.\n\n"
            f"Error: {e}"
        )


# ============================================================
# LOAD
# ============================================================

DATA = load_data()
ALL_ORDERS = make_order_table(DATA)


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

st.sidebar.markdown("## 📦 Olist Operations")

page = st.sidebar.radio(
    "Page",
    [
        "Dashboard",
        "Statistical Test",
        "Seller Lookup",
        "Data Cleaning",
    ]
)


# ============================================================
# DASHBOARD
# ============================================================

if page == "Dashboard":

    st.title("Olist Operations Dashboard")

    st.caption(
        "Late Deliveries, Low Stars · "
        "Delivery performance, revenue and customer experience"
    )

    # --------------------------------------------------------
    # FILTERS
    # --------------------------------------------------------

    st.sidebar.markdown("## Filters")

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
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    state_options = sorted(
        DATA["customer_state"]
        .dropna()
        .astype(str)
        .unique()
    )

    selected_states = st.sidebar.multiselect(
        "State",
        state_options,
        placeholder="All states",
    )

    category_options = sorted(
        DATA["category"]
        .dropna()
        .astype(str)
        .unique()
    )

    selected_categories = st.sidebar.multiselect(
        "Product category",
        category_options,
        placeholder="All categories",
    )

    # --------------------------------------------------------
    # FILTER DATA
    # --------------------------------------------------------

    filtered = DATA.copy()

    if (
        isinstance(selected_dates, (list, tuple))
        and len(selected_dates) == 2
    ):

        start = pd.Timestamp(
            selected_dates[0]
        )

        end = (
            pd.Timestamp(
                selected_dates[1]
            )
            + pd.Timedelta(days=1)
        )

        filtered = filtered[
            (
                filtered["order_purchase_timestamp"]
                >= start
            )
            &
            (
                filtered["order_purchase_timestamp"]
                < end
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
            "No data matches the current filters."
        )

        st.stop()

    orders = make_order_table(filtered)

    reviewed = orders.dropna(
        subset=["review_score"]
    )

    # --------------------------------------------------------
    # KPI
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

    c1, c2, c3, c4 = st.columns(
        4,
        gap="medium"
    )

    c1.metric(
        "Orders",
        f"{total_orders:,}"
    )

    c2.metric(
        "Revenue",
        f"{total_revenue / 1_000_000:.1f}M BRL"
    )

    c3.metric(
        "On-time rate",
        f"{on_time_rate:.1f}%"
    )

    c4.metric(
        "Avg review",
        (
            f"{avg_review:.2f}"
            if pd.notna(avg_review)
            else "N/A"
        )
    )

    st.write("")

    # --------------------------------------------------------
    # MONTHLY DATA
    # --------------------------------------------------------

    monthly = (
        orders
        .groupby(
            "month",
            as_index=False
        )
        .agg(
            orders=(
                "order_id",
                "count"
            ),
            revenue=(
                "revenue",
                "sum"
            ),
        )
        .sort_values("month")
    )

    monthly = monthly[
        monthly["month"]
        >= pd.Timestamp("2017-01-01")
    ]

    monthly["3-month average"] = (
        monthly["orders"]
        .rolling(3)
        .mean()
    )

    # --------------------------------------------------------
    # STATE DATA
    # --------------------------------------------------------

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

    state_chart = (
        state_summary[
            state_summary["orders"]
            >= 100
        ]
        .sort_values(
            "late_rate",
            ascending=False
        )
        .head(10)
    )

    # --------------------------------------------------------
    # REVIEW DATA
    # --------------------------------------------------------

    review_delay = reviewed.copy()

    review_delay["delay_group"] = (
        review_delay["days_late"]
        .apply(delay_band)
    )

    review_summary = (
        review_delay
        .groupby(
            "delay_group",
            as_index=False,
            observed=False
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

    # --------------------------------------------------------
    # CATEGORY DATA
    # --------------------------------------------------------

    category_summary = (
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

    # ========================================================
    # ROW 1
    # ========================================================

    left, right = st.columns(
        2,
        gap="medium"
    )

    fig_month = px.line(
        monthly,
        x="month",
        y=[
            "orders",
            "3-month average"
        ],
        markers=True,
        title="Monthly trend",
        labels={
            "month": "",
            "value": "Orders",
            "variable": "",
        },
        color_discrete_sequence=[
            "#193B70",
            "#5E86B8"
        ],
    )

    fig_month.update_traces(
        line=dict(width=3)
    )

    fig_month.update_layout(
        height=390,
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(
            l=30,
            r=20,
            t=60,
            b=30
        ),
        legend=dict(
            orientation="h",
            y=1.12,
            x=0,
        ),
    )

    left.plotly_chart(
        fig_month,
        use_container_width=True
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
            "#37699B"
        ],
    )

    fig_state.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside",
    )

    fig_state.update_layout(
        height=390,
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(
            l=30,
            r=40,
            t=60,
            b=30
        ),
    )

    right.plotly_chart(
        fig_state,
        use_container_width=True
    )

    # ========================================================
    # ROW 2
    # ========================================================

    left, right = st.columns(
        2,
        gap="medium"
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
            "#4C7FB3"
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
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(
            l=30,
            r=20,
            t=60,
            b=30
        ),
    )

    left.plotly_chart(
        fig_review,
        use_container_width=True
    )

    fig_category = px.bar(
        category_summary.sort_values(
            "price"
        ),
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
            "#234A7C"
        ],
    )

    fig_category.update_layout(
        height=390,
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(
            l=30,
            r=20,
            t=60,
            b=30
        ),
    )

    right.plotly_chart(
        fig_category,
        use_container_width=True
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
                ascending=False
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
            "Gemini is analysing the dashboard..."
        ):

            ai_result = ai_summary(
                "\n".join(facts)
            )

        st.markdown(ai_result)

        st.caption(
            "AI-generated interpretation. "
            "Check it against the charts "
            "before using it in the report."
        )

    # ========================================================
    # DOWNLOAD
    # ========================================================

    st.sidebar.divider()

    download_data = (
        filtered
        .drop(
            columns=["month"],
            errors="ignore"
        )
        .to_csv(index=False)
        .encode("utf-8")
    )

    st.sidebar.download_button(
        "⬇ Download CSV",
        data=download_data,
        file_name="olist_filtered_data.csv",
        mime="text/csv",
        use_container_width=True,
    )


# ============================================================
# STATISTICAL TEST
# ============================================================

elif page == "Statistical Test":

    st.title("Statistical Test")

    st.caption(
        "Does late delivery relate to lower customer review scores?"
    )

    review_data = (
        ALL_ORDERS
        .dropna(
            subset=["review_score"]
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

    t_stat, p_value = stats.ttest_ind(
        late_scores,
        ontime_scores,
        equal_var=False,
        nan_policy="omit",
    )

    c1, c2, c3 = st.columns(
        3,
        gap="medium"
    )

    c1.metric(
        "On-time review",
        f"{ontime_mean:.2f}"
    )

    c2.metric(
        "Late review",
        f"{late_mean:.2f}"
    )

    c3.metric(
        "Review gap",
        f"{gap:.2f} stars"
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
            "significantly lower review scores "
            "(Welch t-test, p < 0.001)."
        )

    st.warning(
        "Association does not prove causation. "
        "Other issues such as product damage or "
        "service quality may also affect reviews."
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

    fig = px.bar(
        comparison,
        x="Delivery",
        y="Average review",
        text="Average review",
        title="Review score: on-time vs late",
        color_discrete_sequence=[
            "#234A7C"
        ],
    )

    fig.update_traces(
        texttemplate="%{text:.2f}",
        textposition="outside",
    )

    fig.update_yaxes(
        range=[0, 5]
    )

    fig.update_layout(
        height=420,
        plot_bgcolor="white",
        paper_bgcolor="white",
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# ============================================================
# SELLER LOOKUP
# ============================================================

elif page == "Seller Lookup":

    st.title("Seller Lookup")

    st.caption(
        "Compare an individual seller with "
        "the Olist platform average."
    )

    seller_orders = (
        DATA
        .groupby(
            [
                "seller_id",
                "order_id"
            ],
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

    eligible = (
        seller_counts[
            seller_counts
            >= min_orders
        ]
        .index
        .tolist()
    )

    if not eligible:

        st.warning(
            "No seller meets this threshold."
        )

        st.stop()

    selected_seller = st.selectbox(
        "Select seller",
        eligible,
        format_func=lambda x: (
            f"{x[:10]}... "
            f"({seller_counts[x]} orders)"
        ),
    )

    seller = seller_orders[
        seller_orders["seller_id"]
        == selected_seller
    ]

    seller_order_count = len(seller)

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
        ALL_ORDERS["review_score"]
        .mean()
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Orders",
        f"{seller_order_count:,}"
    )

    c2.metric(
        "Revenue",
        f"{seller_revenue:,.0f} BRL"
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
        gap="medium"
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
            "#234A7C"
        ],
    )

    fig_late.update_traces(
        texttemplate="%{text:.1f}%"
    )

    left.plotly_chart(
        fig_late,
        use_container_width=True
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

    fig_review = px.bar(
        review_compare,
        x="Group",
        y="Average review",
        text="Average review",
        title="Review comparison",
        color_discrete_sequence=[
            "#4C7FB3"
        ],
    )

    fig_review.update_traces(
        texttemplate="%{text:.2f}"
    )

    fig_review.update_yaxes(
        range=[0, 5]
    )

    right.plotly_chart(
        fig_review,
        use_container_width=True
    )

    st.subheader(
        "Late orders"
    )

    seller_late = (
        seller[
            seller["is_late"]
        ]
        .sort_values(
            "days_late",
            ascending=False
        )
    )

    if seller_late.empty:

        st.success(
            "This seller has no late orders."
        )

    else:

        st.dataframe(
            seller_late[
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
# DATA CLEANING
# ============================================================

elif page == "Data Cleaning":

    st.title("Data Cleaning")

    st.caption(
        "Cleaning and preparation decisions used "
        "for the Olist analysis."
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Raw orders",
        "99,441"
    )

    c2.metric(
        "Delivered orders analysed",
        f"{len(ALL_ORDERS):,}"
    )

    c3.metric(
        "Late orders",
        f"{int(ALL_ORDERS['is_late'].sum()):,}"
    )

    cleaning_log = pd.DataFrame(
        [
            [
                1,
                "Convert date columns",
                "Needed for date calculations",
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
                "Remove missing delivery date",
                "Cannot calculate delivery performance",
                "96,478",
                "96,470",
            ],
            [
                4,
                "Aggregate item prices",
                "Prevent duplicated revenue",
                "96,470",
                "96,470",
            ],
            [
                5,
                "Check extreme delays",
                "Keep valid extreme observations",
                "96,470",
                "96,470",
            ],
            [
                6,
                "Start trend from Jan 2017",
                "2016 is almost empty",
                "24 months",
                "20 months",
            ],
            [
                7,
                "Keep one review per order",
                "Avoid duplicated reviews",
                "99,224",
                "98,673",
            ],
            [
                8,
                "Fill category names",
                "Avoid missing categories",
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
        "Late-order definition"
    )

    st.info(
        "An order is late when days_late > 0, "
        "meaning it arrived after Olist's "
        "estimated delivery date."
    )

    st.subheader(
        "Important data decisions"
    )

    st.markdown(
        """
        - One order can contain several items.
        - Order KPIs are calculated only after collapsing item rows to one order.
        - Revenue is item price only and excludes freight.
        - Extreme delivery delays are retained.
        - Orders without reviews remain in delivery analysis.
        - Review averages exclude missing reviews.
        """
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "Team 2 · Pandas Pioneers · "
    "Programming for Business Analytics · "
    "Olist Brazilian E-commerce Dataset"
)
