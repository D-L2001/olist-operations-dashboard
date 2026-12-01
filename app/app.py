"""Olist Operations Dashboard - Team 2: Pandas Pioneers.

Run locally:  streamlit run app/app.py
The app reads the cleaned item-level file from data/app_data.csv.gz.
One row = one item of a delivered order, so everything that counts ORDERS
first collapses the rows to one row per order (see order_table below).
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Olist Operations Dashboard", layout="wide")

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


# ---------------------------------------------------------------- data ----
@st.cache_data
def load_data():
    """Load the cleaned item-level data (one row per item of a delivered order)."""
    files = sorted(DATA_DIR.glob("app_data*.gz"))
    if not files:
        st.error("Data file not found. Put app_data.csv.gz in the data/ folder.")
        st.stop()
    df = pd.read_csv(files[0], parse_dates=["order_purchase_timestamp"])
    df["month"] = df["order_purchase_timestamp"].dt.to_period("M").dt.to_timestamp()
    return df


def order_table(items):
    """Collapse item rows to one row per order (an order can have several items)."""
    return (items.groupby("order_id")
            .agg(purchased=("order_purchase_timestamp", "first"),
                 month=("month", "first"),
                 state=("customer_state", "first"),
                 is_late=("is_late", "first"),
                 days_late=("days_late", "first"),
                 review_score=("review_score", "first"),
                 revenue=("price", "sum"))
            .reset_index())


def delay_band(days_late):
    """Group an order by how late it arrived (same function as in the notebook)."""
    if days_late <= 0:
        return "On time"
    elif days_late <= 7:
        return "1-7 days late"
    elif days_late <= 30:
        return "8-30 days late"
    else:
        return "30+ days late"


BAND_ORDER = ["On time", "1-7 days late", "8-30 days late", "30+ days late"]

def ai_summary(facts):
    """Ask Gemini for a short summary. Only summary numbers are sent, never raw data."""
    try:
        key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        return "No API key found. Add GEMINI_API_KEY in the app Secrets."
    model = st.secrets.get("GEMINI_MODEL", "gemini-3.5-flash")
    prompt = (
        "You are an analyst writing for the COO of Olist, a Brazilian online marketplace. "
        "Use ONLY the numbers below and do not invent any other number. "
        "Write 4 short bullet points in simple English: what stands out, "
        "one possible risk, and one suggested action. "
        "Late delivery is associated with low reviews, but this does not prove it is the only cause.\n\n"
        + facts
    )
    try:
        from google import genai
        client = genai.Client(api_key=key)
        return client.models.generate_content(model=model, contents=prompt).text
    except Exception as e:
        return f"The AI request failed: {e}"
        
data = load_data()
all_orders = order_table(data)

# ------------------------------------------------------------- sidebar ----
st.sidebar.title("Olist Operations")
page = st.sidebar.radio("Page", ["Dashboard", "Data cleaning", "Seller look-up"])


# ----------------------------------------------------------- dashboard ----
def dashboard():
    st.title("Late Deliveries, Low Stars: Operations Dashboard")
    st.caption("Olist, Brazilian e-commerce, delivered orders 2016-2018. "
               "Use the filters in the sidebar; every number and chart updates.")
    
    st.sidebar.header("Filters")
    min_d = data["order_purchase_timestamp"].min().date()
    max_d = data["order_purchase_timestamp"].max().date()
    dates = st.sidebar.date_input("Purchase date range", value=(min_d, max_d),
                                  min_value=min_d, max_value=max_d)
    if not isinstance(dates, (list, tuple)) or len(dates) != 2:
        st.info("Pick both a start and an end date.")
        st.stop()
    states = st.sidebar.multiselect("State (empty = all)", sorted(data["customer_state"].unique()))
    cats = st.sidebar.multiselect("Product category (empty = all)", sorted(data["category"].unique()))
    min_orders = st.sidebar.slider("Minimum orders per state (late-rate chart)", 10, 300, 100, 10)

    f = data[(data["order_purchase_timestamp"].dt.date >= dates[0])
             & (data["order_purchase_timestamp"].dt.date <= dates[1])]
    if states:
        f = f[f["customer_state"].isin(states)]
    if cats:
        f = f[f["category"].isin(cats)]
    if f.empty:
        st.warning("No orders match these filters. Widen the filters.")
        st.stop()

    orders = order_table(f)
    reviewed = orders.dropna(subset=["review_score"])

    # KPI cards
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Orders", f"{len(orders):,}")
    c2.metric("Revenue (BRL)", f"{f['price'].sum():,.0f}")
    c3.metric("On-time rate", f"{(1 - orders['is_late'].mean()) * 100:.1f}%")
    c4.metric("Average review", f"{reviewed['review_score'].mean():.2f}" if len(reviewed) else "n/a")
    st.caption("Revenue = item prices only (no freight). With a category filter, "
               "revenue and orders count only the items of that category.")

    # Chart 1 + 2: monthly trend
    st.subheader("1. Orders and revenue over time")
    monthly = (orders.groupby("month").agg(orders=("order_id", "count"))
               .join(f.groupby("month")["price"].sum().rename("revenue")))
    monthly = monthly[monthly.index >= "2017-01-01"]          # 2016 is almost empty
    monthly["Orders: 3-month average"] = monthly["orders"].rolling(3).mean()
    monthly["Revenue: 3-month average"] = monthly["revenue"].rolling(3).mean()
    monthly = monthly.reset_index()
    left, right = st.columns(2)
    fig = px.line(monthly, x="month", y=["orders", "Orders: 3-month average"],
                  title="Monthly orders", labels={"month": "Month", "value": "Orders", "variable": ""})
    left.plotly_chart(fig, use_container_width=True)
    fig = px.line(monthly, x="month", y=["revenue", "Revenue: 3-month average"],
                  title="Monthly revenue (BRL)", labels={"month": "Month", "value": "Revenue (BRL)", "variable": ""})
    right.plotly_chart(fig, use_container_width=True)

    # Chart 3 + 4: delivery delay
    st.subheader("2. Delivery delays and reviews")
    left, right = st.columns(2)
    late_only = orders[orders["is_late"] & (orders["days_late"] <= 30)]
    fig = px.histogram(late_only, x="days_late", nbins=30,
                       title="How late are late orders? (up to 30 days)",
                       labels={"days_late": "Days late"})
    fig.update_layout(yaxis_title="Number of orders")
    left.plotly_chart(fig, use_container_width=True)

    if len(reviewed):
        rb = reviewed.assign(band=reviewed["days_late"].apply(delay_band))
        by_band = (rb.groupby("band")["review_score"].agg(["mean", "count"]).reindex(BAND_ORDER)
                   .dropna().reset_index())
        fig = px.bar(by_band, x="band", y="mean", text=by_band["mean"].round(2),
                     hover_data=["count"], range_y=[0, 5],
                     title="Average review score by delay",
                     labels={"band": "Delivery", "mean": "Average review (1-5)"})
        right.plotly_chart(fig, use_container_width=True)
    else:
        right.info("No reviews for this selection.")

    # Chart 5: late rate by state
    st.subheader("3. Where is lateness worst?")
    by_state = (orders.groupby("state").agg(orders=("order_id", "count"), late_rate=("is_late", "mean"))
                .query("orders >= @min_orders").sort_values("late_rate", ascending=False).head(10)
                .reset_index())
    by_state["late_rate"] = by_state["late_rate"] * 100
    left, right = st.columns(2)
    if len(by_state):
        fig = px.bar(by_state.sort_values("late_rate"), x="late_rate", y="state", orientation="h",
                     text=by_state.sort_values("late_rate")["late_rate"].round(1),
                     title=f"Late rate by state (states with at least {min_orders} orders)",
                     labels={"late_rate": "Late delivery rate (%)", "state": "State"})
        left.plotly_chart(fig, use_container_width=True)
    else:
        left.info("No state has enough orders. Lower the minimum in the sidebar.")

    # Chart 6: categories
    top_cat = (f.groupby("category")["price"].sum().sort_values(ascending=False).head(10).reset_index())
    fig = px.bar(top_cat.iloc[::-1], x="price", y="category", orientation="h",
                 title="Top 10 categories by revenue",
                 labels={"price": "Revenue (BRL)", "category": "Category"})
    right.plotly_chart(fig, use_container_width=True)

    # CSV download of the filtered data
    st.subheader("Download")
    st.download_button("Download filtered data (CSV)",
                       data=f.drop(columns=["month"]).to_csv(index=False).encode("utf-8"),
                       file_name="olist_filtered_data.csv", mime="text/csv")
    st.caption(f"{len(f):,} item rows from {len(orders):,} orders in this download.")


    # AI analysis
    st.subheader("4. AI analysis")
    st.caption("Sends only the summary numbers for the current filters to Gemini (no raw data).")
    if st.button("Explain these results"):
        top3 = by_state.sort_values("late_rate", ascending=False).head(3)
        facts = [
            f"Orders: {len(orders):,}",
            f"Revenue (BRL): {f['price'].sum():,.0f}",
            f"On-time rate: {(1 - orders['is_late'].mean()) * 100:.1f}%",
        ]
        if len(reviewed):
            facts.append(f"Average review: {reviewed['review_score'].mean():.2f}")
            facts.append("Average review by delay: " + ", ".join(
                f"{r.band} {r.mean:.2f}" for r in by_band.itertuples()))
        if len(top3):
            facts.append("States with the highest late rate: " + ", ".join(
                f"{r.state} {r.late_rate:.1f}% ({r.orders} orders)" for r in top3.itertuples()))
        with st.spinner("Asking Gemini..."):
            st.write(ai_summary("\n".join(facts)))
        st.caption("AI-written summary. Check it against the charts and KPIs above before using it.")

# ------------------------------------------------------- cleaning page ----
# The cleaning log is copied from section 10 of the notebook (olist_analysis.ipynb).
CLEANING_LOG = pd.DataFrame([
    ("1", "Convert date columns to datetime", "Needed to subtract and resample dates", "orders", 99441, 99441),
    ("2", "Keep delivered orders only", "Only delivered orders can be late", "orders", 99441, 96478),
    ("3", "Drop orders with no delivery date", "Cannot calculate delivery time", "orders", 96478, 96470),
    ("4", "Merge item prices into orders", "Needed revenue per order (sum of item prices)", "orders", 96470, 96470),
    ("5", "Check extreme delays (>30 days late)", "360 real late orders kept in all calculations; delay-size charts capped at 30 days", "orders", 96470, 96470),
    ("6", "Start monthly trend from Jan 2017", "Sep-Dec 2016 have almost no orders (incomplete start of data)", "months", 24, 20),
    ("7", "Keep one review per order", "Some orders have several reviews", "reviews", 99224, 98673),
    ("8", "Fill missing category names", "1,537 items have no category, 22 have no English name", "items missing a name", 1559, 0),
], columns=["Step", "What we did", "Why", "Counts", "Before", "After"])
CLEANING_LOG["Removed"] = CLEANING_LOG["Before"] - CLEANING_LOG["After"]


def cleaning_page():
    st.title("Data cleaning")
    st.caption("Every cleaning step is logged with a reason and the counts before and after, "
               "so any number in this app can be traced back to the raw data. "
               "The full code is in the notebook (notebook/olist_analysis.ipynb).")

    c1, c2, c3 = st.columns(3)
    c1.metric("Raw orders", "99,441")
    c2.metric("Delivered orders analysed", f"{len(all_orders):,}")
    c3.metric("Removed", f"{99441 - len(all_orders):,}")

    st.subheader("Cleaning log")
    log = CLEANING_LOG.copy()
    for col in ["Before", "After", "Removed"]:
        log[col] = log[col].map(lambda v: f"{v:,}")
    st.dataframe(log, use_container_width=True, hide_index=True)
    st.caption("Steps 1-5 count orders. Step 6 counts months, step 7 counts reviews and "
               "step 8 counts items with a missing category name.")

    steps = CLEANING_LOG.iloc[:3]
    fig = px.bar(steps, x="What we did", y="After", text=steps["After"].map("{:,}".format),
                 title="Orders left after each cleaning step",
                 labels={"After": "Orders", "What we did": "Cleaning step"})
    fig.update_yaxes(range=[90000, 100000])
    st.plotly_chart(fig, use_container_width=True)
    st.caption("The vertical axis starts at 90,000 so the small drops are visible. "
               "Cancelled, shipped and unavailable orders (2,963) and 8 delivered orders without a delivery date were removed.")

    st.subheader("How we define a late order")
    late_n = int(all_orders["is_late"].sum())
    st.write(f"An order is **late** if it was delivered after its estimated delivery date, measured in "
             f"exact days (`days_late > 0`). This gives **{late_n:,} late orders, "
             f"{all_orders['is_late'].mean() * 100:.2f}%** of {len(all_orders):,}. "
             "Counting whole days only would treat an order that arrives a few hours late as on time "
             "and give 6.77%, so we use the exact difference.")

    st.subheader("Other choices")
    st.markdown(
        "- **One row per order.** An order can have several items and several reviews, so item prices are "
        "added up per order and only the latest review is kept before merging. This stops revenue and counts "
        "from being repeated. The row count stays at 96,470 after the merge.\n"
        "- **Extreme delays are kept.** 360 orders (0.37%) were more than 30 days late. They are real, so they "
        "stay in every calculation. Only the delay histogram is cut at 30 days.\n"
        "- **Revenue is item price only.** Freight is not included.\n"
        "- **Orders without a review (646, 0.7%)** are left out of review averages only. "
        "They still count in the late-rate figures.\n"
        "- **No invented numbers.** Missing values are filled only for category names (English name, then "
        "Portuguese name, then \"unknown\"); no other value is filled in.")

    with st.expander("Columns used in this app"):
        st.markdown(
            "- `order_id`, `seller_id`: keys that link the tables\n"
            "- `order_purchase_timestamp`: when the order was placed (used for the date filter and monthly trend)\n"
            "- `customer_state`: Brazilian state of the customer\n"
            "- `category`: English product category (or \"unknown\")\n"
            "- `price`: item price in BRL (revenue = sum of item prices)\n"
            "- `days_late`: delivered date minus estimated date, in days; negative means early\n"
            "- `is_late`: True when `days_late` is above 0\n"
            "- `review_score`: the order's latest review, 1 to 5 stars")

# ----------------------------------------------------------- seller page ----
def seller_page():
    st.title("Seller look-up")
    st.caption("One seller's orders, late rate and review score against the platform average "
               "(all delivered orders; the dashboard filters do not apply here). "
               "Seller IDs are anonymised.")

    pairs = (data.groupby(["seller_id", "order_id"])
             .agg(is_late=("is_late", "first"), review_score=("review_score", "first"),
                  revenue=("price", "sum"), purchased=("order_purchase_timestamp", "first"),
                  days_late=("days_late", "first"))
             .reset_index())
    counts = pairs.groupby("seller_id")["order_id"].count().sort_values(ascending=False)
    min_o = st.slider("Only list sellers with at least this many orders", 1, 100, 30)
    ids = counts[counts >= min_o].index.tolist()
    if not ids:
        st.warning("No seller has that many orders.")
        st.stop()
    seller = st.selectbox("Seller (type to search; sorted by number of orders)", ids,
                          format_func=lambda s: f"{s[:8]}  ({counts[s]} orders)")

    s = pairs[pairs["seller_id"] == seller]
    seller_late = s["is_late"].mean() * 100
    seller_rev = s["review_score"].mean()
    plat_late = all_orders["is_late"].mean() * 100
    plat_rev = all_orders["review_score"].mean()

    c1, c2, c3 = st.columns(3)
    c1.metric("Orders", f"{len(s):,}", f"{s['revenue'].sum():,.0f} BRL revenue", delta_color="off")
    c2.metric("Late rate", f"{seller_late:.1f}%", f"{seller_late - plat_late:+.1f} pts vs platform {plat_late:.1f}%",
              delta_color="inverse")
    c3.metric("Average review", f"{seller_rev:.2f}" if pd.notna(seller_rev) else "n/a",
              f"{seller_rev - plat_rev:+.2f} vs platform {plat_rev:.2f}" if pd.notna(seller_rev) else None)

    left, right = st.columns(2)
    comp = pd.DataFrame({"Group": ["This seller", "Platform average"], "Late rate (%)": [seller_late, plat_late]})
    left.plotly_chart(px.bar(comp, x="Group", y="Late rate (%)", text=comp["Late rate (%)"].round(1),
                             title="Late rate: seller vs platform"), use_container_width=True)
    comp = pd.DataFrame({"Group": ["This seller", "Platform average"],
                         "Average review": [seller_rev if pd.notna(seller_rev) else 0, plat_rev]})
    right.plotly_chart(px.bar(comp, x="Group", y="Average review", range_y=[0, 5],
                              text=comp["Average review"].round(2),
                              title="Average review: seller vs platform"), use_container_width=True)

    st.subheader("This seller's late orders")
    late = s[s["is_late"]].sort_values("days_late", ascending=False)
    if late.empty:
        st.success("No late orders for this seller.")
    else:
        st.dataframe(late[["order_id", "purchased", "days_late", "review_score", "revenue"]]
                     .rename(columns={"days_late": "days late", "review_score": "review", "revenue": "revenue (BRL)"}),
                     use_container_width=True)


if page == "Dashboard":
    dashboard()
elif page == "Data cleaning":
    cleaning_page()
else:
    seller_page()
