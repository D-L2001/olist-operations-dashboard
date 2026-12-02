# Late Deliveries, Low Stars (Team 2, Pandas Pioneers)

Olist e-commerce operations analysis and dashboard for Programming for Business Analytics.
The COO thinks late deliveries are the cause of falling review scores. We test this on
about 100,000 Olist orders (2016-2018) and recommend actions.

## Key findings
- 96,470 delivered orders analysed; 8.11% arrived late (7,826 orders).
- Late orders average 2.57 stars against 4.29 for on-time orders (Welch t-test: t = -89.4, p < 0.001).
- Four peak months (Nov-Dec 2017, Feb-Mar 2018) hold 51.7% of all late orders.
- We recommend three actions: fix routes into Rio first, put the worst sellers on an improvement plan, and plan capacity for peak months.

## Repository structure
- `notebook/`: the analysis notebook `olist_analysis.ipynb`
- `app/`: the Streamlit dashboard (`app.py`, `requirements.txt`)
- `data/`: cleaned data used by the app (`app_data.csv.gz`, one row per item of a delivered order). The code that creates it is in the last section of the notebook.
- `report.pdf`, `slides.pdf`, `ai_log.pdf` and the contribution sheet

## Data
The dataset is "Brazilian E-Commerce Public Dataset by Olist" on Kaggle. The notebook
downloads it automatically with `kagglehub` (a Kaggle account may be needed).

## How to run
1. Notebook: open `notebook/olist_analysis.ipynb` in Google Colab or Jupyter and choose Run All.
2. App: `pip install -r app/requirements.txt`, then `streamlit run app/app.py`
3. Live app: (https://olist-operations-dashboard.streamlit.app/?fbclid=PAVERFWAV9FWJleHRuA2FlbQIxMABwZG9mAmZkaWQWUTXUKcrDbTeKqDiFE0q9l9t0wfxGNnNydGMGYXBwX2lkDzEyNDAyNDU3NDI4NzQxNAABp8dgFPs2OzSzn__lJNZN5ab3v-J2du3THe165YiGmWV3Eu8SuzkMHqXl0mqV_aem_pNS0308xoCkcjEfZg3a8Aw))

## Team
Toe Toe Hsu Zin, Mirzamadinov Asrorjon Anvarjon Ugli, Bobomurodova Shakhnozabonu Askarali Ki, Bui Thi Dieu Linh
