# Olist Operations Dashboard

**Team 2 · Pandas Pioneers**  
Programming for Business Analytics final group project.

## Business question
Olist's COO wants evidence on whether late deliveries are associated with lower customer review scores, where the problem is concentrated, and what actions should be taken.

## App features
- 3 interactive filters: purchase date, state, product category
- 4 KPI cards: orders, revenue, on-time rate, average review
- 6+ interactive Plotly charts
- 3-month rolling averages for orders and revenue
- Welch t-test for late vs on-time review scores
- Seller lookup with platform comparison
- Data-cleaning log with 8 documented steps
- Filtered CSV download
- Optional Gemini AI summary using Streamlit Secrets
- Recommendations and limitations page

## Dataset
Brazilian E-Commerce Public Dataset by Olist (Kaggle).

The app uses a cleaned item-level file at:

```text
data/app_data.csv.gz
```

One order may have multiple item rows. Order-level metrics are therefore calculated only after collapsing to one row per `order_id`.

## Run locally

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Then open:

```text
http://localhost:8501
```

## Gemini AI feature
Create `.streamlit/secrets.toml` locally or add the same values in Streamlit Community Cloud Secrets:

```toml
GEMINI_API_KEY = "your-new-api-key"
GEMINI_MODEL = "gemini-3.5-flash-lite"
```

Do **not** commit the real key to GitHub.

## Streamlit Community Cloud deployment
1. Push this repository to GitHub.
2. Open Streamlit Community Cloud.
3. Create a new app from the GitHub repository.
4. Main file path: `app.py`.
5. Add Gemini secrets if using the AI feature.
6. Deploy and test all filters, charts, seller lookup and CSV download.

## Core reference numbers
- 96,470 delivered orders analysed
- 8.11% late-delivery rate (7,826 orders)
- 13,220,249 BRL item revenue
- Average review: about 4.16
- Late orders: about 2.57 stars vs 4.29 for on-time orders

## AI-use policy reminder
AI may assist with coding and debugging, but every team member should be able to explain the code and validate the outputs against the notebook.
