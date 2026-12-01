# Analysis notebook

`olist_analysis.ipynb` is the full analysis for the Late Deliveries, Low Stars project
(Team 2, Pandas Pioneers). It answers the COO's question: are late deliveries the cause of
falling review scores?

## How to run
1. Open the notebook in Google Colab or Jupyter.
2. Choose **Run All** (in Colab: Runtime, then Run all). The notebook runs from top to bottom.
3. The first cell installs `kagglehub` and downloads the Olist dataset from Kaggle
   automatically, so an internet connection is needed (a Kaggle login may be asked for).

Libraries: pandas, plotly, scipy, seaborn, matplotlib, kagglehub.

## What is in the notebook
1. Setup and loading
2. Data cleaning (8 logged steps)
3. Delay columns (what counts as a late order)
4. Q1: Orders and revenue over time (3-month rolling average)
5. Q2: Late orders by state
6. Q3: Late deliveries and review scores (Welch t-test)
7. Q4: Categories, revenue and reviews
8. Q5: Sellers
9. When and where is lateness worst? (heatmap)
10. Cleaning log
11. Recommendations
12. Limitations

## Key results
- 96,470 delivered orders analysed; 8.11% arrived late (7,826 orders).
- Late orders average 2.57 stars against 4.29 for on-time orders (t = -89.4, p < 0.001).
- Four peak months hold 51.7% of all late orders.
- Three recommendations: fix routes into Rio first, put the worst sellers on an
  improvement plan, and plan capacity for peak months.

## Notes
- An order is **late** if it was delivered after the estimated delivery date, measured in exact days.
- Revenue means item prices only (no freight).
- The cleaned data used by the dashboard is in the `data/` folder, and the dashboard is in `app/`.
