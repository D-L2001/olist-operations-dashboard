# Data

- `app_data.csv.gz`: cleaned data used by the Streamlit app. One row per item of a delivered
  order (110,189 rows, 96,470 orders, Sep 2016 to Aug 2018).
- Raw data: "Brazilian E-Commerce Public Dataset by Olist" on Kaggle.

## Cleaning steps (full code in notebook/olist_analysis.ipynb, sections 2 to 7; the log table is in section 10)
1. Convert date columns to datetime (99,441 to 99,441 orders)
2. Keep delivered orders only (99,441 to 96,478)
3. Drop orders with no delivery date (96,478 to 96,470)
4. Merge item prices into orders to get revenue (96,470 to 96,470)
5. Check extreme delays over 30 days late; 360 real orders kept (96,470 to 96,470)
6. Start the monthly trend in Jan 2017 (24 to 20 months)
7. Keep one review per order (99,224 to 98,673 reviews)
8. Fill missing category names (1,559 to 0)
