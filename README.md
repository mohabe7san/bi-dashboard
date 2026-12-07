# 📊 Executive Sales Dashboard

Interactive BI dashboard built with **Streamlit + Plotly** on the public
[UCI Online Retail dataset](https://archive.ics.uci.edu/dataset/352/online+retail)
(a UK online gift retailer, Dec 2010 to Dec 2011).

**🔗 Live app:** <https://mohabehsan-bi-dashboard.streamlit.app/>

![Dashboard](screenshots/dashboard.png)

## Features
- **3 sidebar filters** plus a Top-N slider: date range, country, product keyword. Empty results show a friendly message instead of crashing.
- **5 KPI cards** with deltas vs the previous period (revenue, orders, average order value, customers) and revenue vs a pro-rated target.
- **4 interactive Plotly charts:** weekly trend, top products (comparison), customers orders-vs-revenue (relationship), country drill-down.
- **Automated insight callout** that rewrites itself from the filtered data.
- **Download** the filtered rows as CSV.

| Filtered by "heart" | Empty state |
|---|---|
| ![Filtered](screenshots/filtered_heart.png) | ![Empty](screenshots/empty_state.png) |

## Data
`data/online_retail_clean.csv` (391,149 rows) is created by `prepare_data.py` from the raw Excel file.
Cleaning: removed cancelled invoices, zero or negative quantity/price, rows without a customer ID, duplicates, non-product lines (postage, manual adjustments, bank charges), and one mistaken 80,995-unit order (invoice 581483, cancelled the next minute). Revenue = quantity x unit price.

## Run locally
```bash
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy
Push to GitHub, then on [share.streamlit.io](https://share.streamlit.io) choose the repo, branch `main`, main file `app.py`.

## 3 business recommendations
1. **Prepare for Q4 early.** Sep to Nov 2011 brought 37% of the revenue of the whole Dec 2010 to Nov 2011 year, and November alone was £1.14M versus about £0.6M in a normal month. Build stock and run marketing from August.
2. **Protect and grow the best customers.** The top 10% of customers generate about 61% of revenue, and 65% of customers order more than once. Launch a loyalty or early-access programme for repeat buyers.
3. **Grow outside the UK.** The UK is 83% of sales; the Netherlands, EIRE, Germany and France together are only about 11%. Test targeted shipping offers and campaigns in those four markets.

## Project structure
```
app.py                 dashboard
prepare_data.py        raw Excel -> clean CSV
data/                  cleaned dataset
.streamlit/config.toml custom theme
requirements.txt  .gitignore  README.md  screenshots/
```
Data: Chen, D. (2015). Online Retail. UCI Machine Learning Repository. CC BY 4.0.
