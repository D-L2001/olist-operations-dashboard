from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from scipy import stats

# ============================================================
# Page setup
# ============================================================
st.set_page_config(
    page_title="Olist Operations Dashboard",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


REQUIRED_COLUMNS = {
    "order_id",
    "order_purchase_timestamp",
    "customer_state",
    "category",
    "seller_id",
    "price",
    "is_late",
    "days_late",
    "review_score",
}

BAND_ORDER = ["On time", "1-7 days late", "8-30 days late", "30+ days late"]

# ============================================================
# Styling
# ============================================================
st.markdown(
    """
    <style>
    .block-container {padding-top: 1.2rem; padding-bottom: 2rem; max-width: 1450px;}
    .hero {
        padding: 1.25rem 1.4rem;
        border: 1px solid #dbe4f0;
        border-radius: 18px;
        background: linear-gradient(135deg, #f8fbff 0%, #eef5ff 100%);
        margin-bottom: 1rem;
    }
    .hero h1 {margin:0; color:#19345f; font-size:2.15rem;}
    .hero p {margin:.35rem 0 0 0; color:#52657f; font-size:1rem;}
    .small-note {color:#667085; font-size:.9rem;}
    div[data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e5eaf1;
        padding: 14px 16px;
        border-radius: 14px;
        box-shadow: 0 2px 8px rgba(25,52,95,.05);
    }
    div[data-testid="stMetricLabel"] {font-weight: 600;}
    .insight-box {
        border-left: 4px solid #3d73a8;
        background:#f7faff;
        padding:.85rem 1rem;
        border-radius:10px;
        margin:.35rem 0 .9rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# Data helpers
# ============================================================
@st.cache_data
def load_data():
    csv_file = DATA_DIR / "app_data.csv"
    gz_file = DATA_DIR / "app_data.csv.gz"

    if csv_file.exists():
        df = pd.read_csv(csv_file)
    elif gz_file.exists():
        df = pd.read_csv(gz_file)
    else:
        st.error(
            "Data file not found. Put app_data.csv or app_data.csv.gz "
            "inside the data/ folder."
        )
        st.stop()

    df["order_purchase_timestamp"] = pd.to_datetime(
        df["order_purchase_timestamp"]
    )

    return df
    file_path = next((p for p in candidates if p.exists()), None)
    if file_path is None:
        st.error("Data file not found. Put app_data.csv or app_data.csv.gz inside the data/ folder.")
        st.stop()

    df = pd.read_csv(file_path)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        st.error("The data file is missing required columns: " + ", ".join(sorted(missing)))
        st.stop()

    df["order_purchase_timestamp"] = pd.to_datetime(df["order_purchase_timestamp"], errors="coerce")
    df = df.dropna(subset=["order_purchase_timestamp"]).copy()

    # Normalise is_late in case CSV readers treat it as text.
    if df["is_late"].dtype == object:
        mapping = {"true": True, "false": False, "1": True, "0": False}
        df["is_late"] = df["is_late"].astype(str).str.lower().map(mapping)
    df["is_late"] = df["is_late"].astype(bool)

    df["month"] = df["order_purchase_timestamp"].dt.to_period("M").dt.to_timestamp()
    return df


def order_table(items: pd.DataFrame) -> pd.DataFrame:
    """Collapse item rows to one row per order before order-level calculations."""
    if items.empty:
        return pd.DataFrame(
            columns=["order_id", "purchased", "month", "state", "is_late", "days_late", "review_score", "revenue"]
        )
    return (
        items.groupby("order_id", as_index=False)
        .agg(
            purchased=("order_purchase_timestamp", "first"),
            month=("month", "first"),
            state=("customer_state", "first"),
            is_late=("is_late", "first"),
            days_late=("days_late", "first"),
            review_score=("review_score", "first"),
            revenue=("price", "sum"),
        )
    )


def delay_band(days_late: float) -> str:
    if pd.isna(days_late):
        return "Unknown"
    if days_late <= 0:
        return "On time"
    if days_late <= 7:
        return "1-7 days late"
    if days_late <= 30:
        return "8-30 days late"
    return "30+ days late"


def welch_ttest(orders: pd.DataFrame):
    reviewed = orders.dropna(subset=["review_score"])
    late = reviewed.loc[reviewed["is_late"], "review_score"]
    on_time = reviewed.loc[~reviewed["is_late"], "review_score"]
    if len(late) < 2 or len(on_time) < 2:
        return None
    t_stat, p_value = stats.ttest_ind(late, on_time, equal_var=False)
    return {
        "late_n": len(late),
        "ontime_n": len(on_time),
        "late_mean": late.mean(),
        "ontime_mean": on_time.mean(),
        "gap": on_time.mean() - late.mean(),
        "t": t_stat,
        "p": p_value,
    }


def format_p(p: float) -> str:
    if p < 0.001:
        return "< 0.001"
    return f"{p:.3f}"


def filtered_frames(data: pd.DataFrame, dates, states, cats):
    f = data[
        (data["order_purchase_timestamp"].dt.date >= dates[0])
        & (data["order_purchase_timestamp"].dt.date <= dates[1])
    ].copy()
    if states:
        f = f[f["customer_state"].isin(states)]
    if cats:
        f = f[f["category"].isin(cats)]
    return f, order_table(f)


def ai_summary(facts: str) -> str:
    """Generate optional AI commentary. Only aggregate facts are sent."""
    try:
        key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        return "Gemini API key not configured. Add GEMINI_API_KEY in Streamlit Secrets."

    model = st.secrets.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
    prompt = (
        "You are an operations analyst writing for the COO of Olist. "
        "Use ONLY the facts supplied below. Never invent numbers. "
        "Write exactly four concise bullet points in plain English: "
        "(1) strongest finding, (2) customer-experience risk, "
        "(3) operational priority, and (4) one action. "
        "State that association does not prove causation where relevant.\n\n"
        + facts
    )
    try:
        from google import genai

        client = genai.Client(api_key=key)
        response = client.models.generate_content(model=model, contents=prompt)
        return response.text
    except Exception as exc:
        return f"AI request failed: {exc}"


DATA = load_data()
ALL_ORDERS = order_table(DATA)

# ============================================================
# Sidebar navigation
# ============================================================
st.sidebar.markdown("## 📦 Olist Operations")
st.sidebar.caption("Team 2 · Pandas Pioneers")
page = st.sidebar.radio(
    "Navigate",
    ["Executive Dashboard", "Statistical Test", "Seller Lookup", "Data Cleaning", "Recommendations"],
)

# ============================================================
# Reusable filters
# ============================================================
def sidebar_filters():
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Filters")

    min_date = DATA["order_purchase_timestamp"].min().date()
    max_date = DATA["order_purchase_timestamp"].max().date()
    dates = st.sidebar.date_input(
        "Purchase date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    if not isinstance(dates, (list, tuple)) or len(dates) != 2:
        st.sidebar.warning("Select both a start and end date.")
        st.stop()

    states = st.sidebar.multiselect(
        "State",
        sorted(DATA["customer_state"].dropna().astype(str).unique()),
        placeholder="All states",
    )
    cats = st.sidebar.multiselect(
        "Product category",
        sorted(DATA["category"].dropna().astype(str).unique()),
        placeholder="All categories",
    )
    return dates, states, cats

# ============================================================
# Page: Executive Dashboard
# ============================================================
def executive_dashboard():
    st.markdown(
        """
        <div class="hero">
          <h1>Late Deliveries, Low Stars</h1>
          <p>Interactive Olist operations dashboard · delivered orders, 2016–2018</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    dates, states, cats = sidebar_filters()
    min_orders = st.sidebar.slider("Minimum orders per state", 10, 500, 100, 10)
    f, orders = filtered_frames(DATA, dates, states, cats)

    if f.empty or orders.empty:
        st.warning("No orders match the selected filters. Widen the filters.")
        st.stop()

    reviewed = orders.dropna(subset=["review_score"])

    # KPI cards
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Orders", f"{len(orders):,}")
    k2.metric("Revenue", f"{f['price'].sum()/1_000_000:.2f}M BRL")
    k3.metric("On-time rate", f"{(1-orders['is_late'].mean())*100:.1f}%")
    k4.metric("Average review", f"{reviewed['review_score'].mean():.2f}" if len(reviewed) else "n/a")
    st.caption(
        "Revenue = item price only, excluding freight. With a category filter, revenue covers only items in the selected category."
    )

    # Quick insight
    test = welch_ttest(orders)
    if test:
        st.markdown(
            f'<div class="insight-box"><b>Filtered snapshot:</b> Late orders average '
            f'{test["late_mean"]:.2f} stars vs {test["ontime_mean"]:.2f} for on-time orders '
            f'(gap {test["gap"]:.2f} stars).</div>',
            unsafe_allow_html=True,
        )

    # Monthly trends
    st.subheader("1 · Orders and revenue over time")
    monthly_orders = orders.groupby("month").size().rename("orders")
    monthly_revenue = f.groupby("month")["price"].sum().rename("revenue")
    monthly = pd.concat([monthly_orders, monthly_revenue], axis=1).fillna(0)
    monthly = monthly[monthly.index >= pd.Timestamp("2017-01-01")].copy()
    monthly["Orders · 3-month avg"] = monthly["orders"].rolling(3).mean()
    monthly["Revenue · 3-month avg"] = monthly["revenue"].rolling(3).mean()
    monthly = monthly.reset_index()

    c1, c2 = st.columns(2)
    fig = px.line(
        monthly,
        x="month",
        y=["orders", "Orders · 3-month avg"],
        title="Monthly orders with 3-month rolling average",
        labels={"month": "Month", "value": "Orders", "variable": ""},
    )
    c1.plotly_chart(fig, use_container_width=True)

    fig = px.line(
        monthly,
        x="month",
        y=["revenue", "Revenue · 3-month avg"],
        title="Monthly revenue with 3-month rolling average",
        labels={"month": "Month", "value": "Revenue (BRL)", "variable": ""},
    )
    c2.plotly_chart(fig, use_container_width=True)

    # Delay / review
    st.subheader("2 · Delivery delay and customer reviews")
    c1, c2 = st.columns(2)
    late_vis = orders[orders["is_late"] & (orders["days_late"] <= 30)]
    fig = px.histogram(
        late_vis,
        x="days_late",
        nbins=30,
        title="How late are late orders? (up to 30 days)",
        labels={"days_late": "Days late"},
    )
    fig.update_layout(yaxis_title="Orders")
    c1.plotly_chart(fig, use_container_width=True)

    if len(reviewed):
        rb = reviewed.assign(delay_band=reviewed["days_late"].apply(delay_band))
        by_band = (
            rb.groupby("delay_band")["review_score"]
            .agg(average_review="mean", orders="count")
            .reindex(BAND_ORDER)
            .dropna()
            .reset_index()
        )
        fig = px.bar(
            by_band,
            x="delay_band",
            y="average_review",
            text=by_band["average_review"].round(2),
            hover_data=["orders"],
            range_y=[0, 5],
            title="Average review score by delay band",
            labels={"delay_band": "Delivery status", "average_review": "Average review"},
        )
        c2.plotly_chart(fig, use_container_width=True)
    else:
        c2.info("No reviewed orders in the current selection.")

    # Geography and categories
    st.subheader("3 · Where is lateness worst, and what earns revenue?")
    c1, c2 = st.columns(2)
    by_state = (
        orders.groupby("state")
        .agg(orders=("order_id", "count"), late_rate=("is_late", "mean"), late_orders=("is_late", "sum"))
        .query("orders >= @min_orders")
        .sort_values("late_rate", ascending=False)
        .head(10)
        .reset_index()
    )
    if len(by_state):
        by_state["late_rate_pct"] = by_state["late_rate"] * 100
        plot_state = by_state.sort_values("late_rate_pct")
        fig = px.bar(
            plot_state,
            x="late_rate_pct",
            y="state",
            orientation="h",
            text=plot_state["late_rate_pct"].round(1),
            hover_data=["orders", "late_orders"],
            title=f"Top states by late rate (minimum {min_orders} orders)",
            labels={"late_rate_pct": "Late rate (%)", "state": "State"},
        )
        c1.plotly_chart(fig, use_container_width=True)
    else:
        c1.info("No state has enough orders. Lower the minimum-order threshold.")

    top_cat = f.groupby("category", as_index=False)["price"].sum().sort_values("price", ascending=False).head(10)
    fig = px.bar(
        top_cat.iloc[::-1],
        x="price",
        y="category",
        orientation="h",
        title="Top 10 categories by revenue",
        labels={"price": "Revenue (BRL)", "category": "Category"},
    )
    c2.plotly_chart(fig, use_container_width=True)

    # Review distribution vs delivery status (additional chart type)
    st.subheader("4 · Review distribution")
    if len(reviewed):
        review_dist = reviewed.copy()
        review_dist["Delivery"] = np.where(review_dist["is_late"], "Late", "On time")
        review_share = (
            review_dist.groupby(["Delivery", "review_score"]).size().rename("count").reset_index()
        )
        review_share["share"] = review_share.groupby("Delivery")["count"].transform(lambda s: s / s.sum() * 100)
        fig = px.bar(
            review_share,
            x="review_score",
            y="share",
            color="Delivery",
            barmode="group",
            title="Star-rating distribution: late vs on-time",
            labels={"review_score": "Review stars", "share": "Share of orders (%)"},
        )
        st.plotly_chart(fig, use_container_width=True)

    # Download
    st.subheader("Download filtered data")
    csv_bytes = f.drop(columns=["month"], errors="ignore").to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download filtered CSV",
        data=csv_bytes,
        file_name="olist_filtered_data.csv",
        mime="text/csv",
    )
    st.caption(f"{len(f):,} item rows from {len(orders):,} distinct orders.")

    # AI bonus
    st.subheader("AI analysis · optional stretch goal")
    st.caption("Only aggregate figures are sent to Gemini; raw order-level data is not sent.")
    if st.button("✨ Explain current results with AI"):
        facts = [
            f"Orders: {len(orders):,}",
            f"Revenue: {f['price'].sum():,.0f} BRL",
            f"Late rate: {orders['is_late'].mean()*100:.1f}%",
            f"On-time rate: {(1-orders['is_late'].mean())*100:.1f}%",
        ]
        if len(reviewed):
            facts.append(f"Average review: {reviewed['review_score'].mean():.2f}")
        if test:
            facts.append(
                f"Late review mean: {test['late_mean']:.2f}; on-time review mean: {test['ontime_mean']:.2f}; "
                f"Welch t-test p-value: {format_p(test['p'])}"
            )
        if len(by_state):
            top3 = by_state.sort_values("late_rate", ascending=False).head(3)
            facts.append(
                "Highest late-rate states: "
                + ", ".join(f"{r.state} {r.late_rate*100:.1f}% ({r.orders} orders)" for r in top3.itertuples())
            )
        with st.spinner("Generating AI summary..."):
            st.markdown(ai_summary("\n".join(facts)))
        st.caption("AI-generated text must be checked against the KPI cards and charts before presentation.")

# ============================================================
# Page: Statistical Test
# ============================================================
def statistical_test_page():
    st.title("Statistical Test · Late vs On-time Reviews")
    st.caption("Required method: Welch independent-samples t-test using SciPy.")

    dates, states, cats = sidebar_filters()
    _, orders = filtered_frames(DATA, dates, states, cats)
    result = welch_ttest(orders)

    if result is None:
        st.warning("Not enough reviewed late and on-time orders for a t-test under these filters.")
        return

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("On-time review", f"{result['ontime_mean']:.2f}", f"n={result['ontime_n']:,}")
    c2.metric("Late review", f"{result['late_mean']:.2f}", f"n={result['late_n']:,}")
    c3.metric("Review gap", f"{result['gap']:.2f} stars")
    c4.metric("p-value", format_p(result["p"]))

    st.markdown("### Hypotheses")
    st.latex(r"H_0: \mu_{late} = \mu_{on-time}")
    st.latex(r"H_1: \mu_{late} \ne \mu_{on-time}")

    st.markdown("### Result")
    st.write(f"Welch t-statistic: **{result['t']:.2f}**")
    if result["p"] < 0.05:
        st.success(
            f"Late deliveries are associated with significantly lower review scores "
            f"({result['late_mean']:.2f} vs {result['ontime_mean']:.2f}; p {format_p(result['p'])})."
        )
    else:
        st.info("The filtered data does not show a statistically significant review-score difference at α = 0.05.")

    st.warning("Interpretation: this is evidence of association, not proof that lateness is the only cause of low reviews.")

    reviewed = orders.dropna(subset=["review_score"]).copy()
    reviewed["Delivery"] = np.where(reviewed["is_late"], "Late", "On time")
    fig = px.box(
        reviewed,
        x="Delivery",
        y="review_score",
        points=False,
        title="Review-score distribution by delivery status",
        labels={"review_score": "Review score (1–5)"},
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Manager-ready sentence")
    st.info(
        f"Customers whose orders arrive late rate Olist about {result['gap']:.2f} stars lower on average, "
        "and the difference is statistically significant."
    )

# ============================================================
# Page: Seller Lookup
# ============================================================
@st.cache_data(show_spinner=False)
def seller_pairs(data: pd.DataFrame) -> pd.DataFrame:
    return (
        data.groupby(["seller_id", "order_id"], as_index=False)
        .agg(
            is_late=("is_late", "first"),
            review_score=("review_score", "first"),
            revenue=("price", "sum"),
            purchased=("order_purchase_timestamp", "first"),
            days_late=("days_late", "first"),
        )
    )


def seller_lookup_page():
    st.title("Seller Lookup")
    st.caption("Compare one anonymised seller with the platform average.")

    pairs = seller_pairs(DATA)
    counts = pairs.groupby("seller_id")["order_id"].count().sort_values(ascending=False)
    min_orders = st.slider("Only list sellers with at least this many orders", 1, 150, 30)
    valid_ids = counts[counts >= min_orders].index.tolist()
    if not valid_ids:
        st.warning("No seller meets that threshold.")
        return

    seller = st.selectbox(
        "Seller",
        valid_ids,
        format_func=lambda s: f"{s[:10]}… · {counts[s]} orders",
    )
    s = pairs[pairs["seller_id"] == seller].copy()

    seller_late = s["is_late"].mean() * 100
    seller_review = s["review_score"].mean()
    platform_late = ALL_ORDERS["is_late"].mean() * 100
    platform_review = ALL_ORDERS["review_score"].mean()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Orders", f"{len(s):,}")
    c2.metric("Revenue", f"{s['revenue'].sum():,.0f} BRL")
    c3.metric("Late rate", f"{seller_late:.1f}%", f"{seller_late-platform_late:+.1f} pts vs platform", delta_color="inverse")
    if pd.notna(seller_review):
        c4.metric("Average review", f"{seller_review:.2f}", f"{seller_review-platform_review:+.2f} vs platform")
    else:
        c4.metric("Average review", "n/a")

    c1, c2 = st.columns(2)
    comp_late = pd.DataFrame({"Group": ["Selected seller", "Platform"], "Late rate (%)": [seller_late, platform_late]})
    c1.plotly_chart(
        px.bar(comp_late, x="Group", y="Late rate (%)", text=comp_late["Late rate (%)"].round(1), title="Late rate comparison"),
        use_container_width=True,
    )
    comp_review = pd.DataFrame(
        {
            "Group": ["Selected seller", "Platform"],
            "Average review": [seller_review if pd.notna(seller_review) else 0, platform_review],
        }
    )
    c2.plotly_chart(
        px.bar(comp_review, x="Group", y="Average review", text=comp_review["Average review"].round(2), range_y=[0, 5], title="Review comparison"),
        use_container_width=True,
    )

    st.subheader("Late orders for this seller")
    late = s[s["is_late"]].sort_values("days_late", ascending=False)
    if late.empty:
        st.success("No late orders for this seller.")
    else:
        st.dataframe(
            late[["order_id", "purchased", "days_late", "review_score", "revenue"]].rename(
                columns={"days_late": "days late", "review_score": "review", "revenue": "revenue (BRL)"}
            ),
            use_container_width=True,
            hide_index=True,
        )

# ============================================================
# Page: Data Cleaning
# ============================================================
CLEANING_LOG = pd.DataFrame(
    [
        (1, "Convert date columns to datetime", "Needed to subtract and resample dates", "orders", 99441, 99441),
        (2, "Keep delivered orders only", "Only delivered orders can be late", "orders", 99441, 96478),
        (3, "Drop orders with no delivery date", "Cannot calculate delivery time", "orders", 96478, 96470),
        (4, "Merge item prices into orders", "Needed revenue per order; sum item prices first", "orders", 96470, 96470),
        (5, "Check extreme delays (>30 days)", "Keep real outliers; cap only the delay chart", "orders", 96470, 96470),
        (6, "Start monthly trend from Jan 2017", "Sep–Dec 2016 is an incomplete start period", "months", 24, 20),
        (7, "Keep one review per order", "Avoid counting repeated reviews twice", "reviews", 99224, 98673),
        (8, "Fill missing category names", "English → Portuguese → unknown", "missing item names", 1559, 0),
    ],
    columns=["Step", "What we did", "Why", "Counts", "Before", "After"],
)
CLEANING_LOG["Removed"] = CLEANING_LOG["Before"] - CLEANING_LOG["After"]


def data_cleaning_page():
    st.title("Data Cleaning & Preparation")
    st.caption("Eight documented steps with reasons and before/after counts.")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Raw orders", "99,441")
    c2.metric("Delivered analysed", f"{len(ALL_ORDERS):,}")
    c3.metric("Late orders", f"{int(ALL_ORDERS['is_late'].sum()):,}")
    c4.metric("Late rate", f"{ALL_ORDERS['is_late'].mean()*100:.2f}%")

    display_log = CLEANING_LOG.copy()
    for col in ["Before", "After", "Removed"]:
        display_log[col] = display_log[col].map(lambda x: f"{x:,}")
    st.dataframe(display_log, use_container_width=True, hide_index=True)

    st.subheader("Why one row per order matters")
    st.write(
        "The app dataset is item-level, so an order may appear more than once. Before calculating order counts, late rate, or average review, "
        "the app collapses item rows to one row per order. Revenue remains the sum of item prices."
    )

    steps = CLEANING_LOG.iloc[:3]
    fig = px.bar(
        steps,
        x="What we did",
        y="After",
        text=steps["After"].map("{:,}".format),
        title="Orders remaining after the first three cleaning steps",
        labels={"After": "Orders", "What we did": "Step"},
    )
    fig.update_yaxes(range=[90000, 100000])
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Validation checks")
    total_revenue = DATA["price"].sum()
    st.markdown(
        f"- Delivered orders analysed: **{len(ALL_ORDERS):,}**\n"
        f"- Exact late rate: **{ALL_ORDERS['is_late'].mean()*100:.2f}%**\n"
        f"- Total item revenue: **{total_revenue:,.0f} BRL**\n"
        f"- Orders with a review: **{ALL_ORDERS['review_score'].notna().sum():,}**\n"
        "- Extreme late orders are retained because they are real observations."
    )

# ============================================================
# Page: Recommendations
# ============================================================
def recommendations_page():
    st.title("Key Findings & Recommendations")
    st.caption("Project recommendations tied to quantified evidence from the full dataset.")

    test = welch_ttest(ALL_ORDERS)
    c1, c2, c3 = st.columns(3)
    c1.metric("Overall late rate", f"{ALL_ORDERS['is_late'].mean()*100:.2f}%")
    c2.metric("Review gap", f"{test['gap']:.2f} stars" if test else "n/a")
    c3.metric("Revenue on late orders", f"{ALL_ORDERS.loc[ALL_ORDERS['is_late'], 'revenue'].sum()/1_000_000:.2f}M BRL")

    st.markdown("### 1 · Fix delivery routes into Rio de Janeiro first")
    st.write(
        "Rio has about 662 excess late orders above the national-rate benchmark. Prioritise route and carrier investigation in RJ, then BA, CE, MA and ES."
    )
    st.markdown("### 2 · Put the worst sellers on an improvement plan")
    st.write(
        "The worst 10% of sellers with at least 30 orders have about a 19.0% late rate versus 8.1% platform-wide. Monitor SLA performance and require corrective actions."
    )
    st.markdown("### 3 · Add capacity for peak months")
    st.write(
        "Nov–Dec 2017 and Feb–Mar 2018 contain about 27% of orders but 51.7% of late orders. Reserve extra carrier capacity and recalibrate delivery estimates before these periods."
    )

    st.warning(
        "Impact estimates are upper bounds. The t-test shows association between lateness and low reviews, not proof that lateness is the only cause."
    )

    st.subheader("Limitations")
    st.markdown(
        "- Revenue excludes freight.\n"
        "- The dataset covers Sep 2016–Aug 2018; trend charts start Jan 2017 because late 2016 is sparse.\n"
        "- Some delivered orders have no review and are excluded only from review averages.\n"
        "- Seller IDs are anonymised.\n"
        "- Geographic and seasonal spikes are findings to investigate, not proven causes."
    )

# ============================================================
# Router
# ============================================================
if page == "Executive Dashboard":
    executive_dashboard()
elif page == "Statistical Test":
    statistical_test_page()
elif page == "Seller Lookup":
    seller_lookup_page()
elif page == "Data Cleaning":
    data_cleaning_page()
else:
    recommendations_page()
