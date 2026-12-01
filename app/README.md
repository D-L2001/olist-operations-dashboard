# Operations Dashboard (Streamlit app)

Interactive dashboard for the Late Deliveries, Low Stars project (Team 2, Pandas Pioneers).
It lets the COO explore Olist delivery performance, customer reviews and sellers.

**Live app:** (add the Streamlit Community Cloud link here)

## Files
- `app.py`: the Streamlit app
- `requirements.txt`: Python libraries (streamlit, pandas, plotly)
- Data: `../data/app_data.csv.gz`, one row per item of a delivered order (96,470 orders)

## What the app does
**Dashboard page**
- Filters: purchase date range, state, product category
- KPI cards: orders, revenue (BRL, item prices only), on-time rate, average review score
- Charts: monthly orders and revenue with a 3-month rolling average, how late late orders are,
  average review by delay, late rate by state, top 10 categories by revenue
- Button to download the filtered data as CSV

**Seller look-up page**
- Pick one seller (IDs are anonymised) to see their orders, late rate and average review
  compared with the platform average, plus a list of their late orders

## Run locally
1. `pip install -r app/requirements.txt`
2. `streamlit run app/app.py`
(Run these from the repository root so the app finds the `data/` folder.)

## Notes
- "Late" means delivered after the estimated delivery date, measured in exact days.
- Orders are counted once per order, even when an order has several items.
