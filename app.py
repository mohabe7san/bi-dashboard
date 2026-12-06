"""Executive BI Dashboard: UCI Online Retail (UK gift retailer, Dec 2010 - Dec 2011)."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Executive Sales Dashboard", page_icon="📊", layout="wide")

# Relative to this file, so it works on any machine and on Streamlit Cloud.
DATA_PATH = Path(__file__).parent / "data" / "online_retail_clean.csv"


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["date"])
    df["week"] = df["date"].dt.to_period("W").dt.start_time
    return df


def kpis(d: pd.DataFrame) -> dict:
    orders = d["invoice"].nunique()
    revenue = d["revenue"].sum()
    return {
        "revenue": revenue,
        "orders": orders,
        "aov": revenue / orders if orders else 0,
        "customers": d["customer_id"].nunique(),
        "units": int(d["quantity"].sum()),
    }


def delta_pct(now: float, before: float):
    """Percent change vs the previous period, or None if there is nothing to compare."""
    if before in (0, None) or pd.isna(before):
        return None
    return f"{(now - before) / before:+.1%}"


df = load_data()

# ---------------------------------------------------------------- sidebar
st.sidebar.header("Filters")
min_d, max_d = df["date"].min().date(), df["date"].max().date()
default_start = max(min_d, max_d - pd.Timedelta(days=90))
date_range = st.sidebar.date_input("Date range", (default_start, max_d), min_value=min_d, max_value=max_d)
countries = sorted(df["country"].unique())
sel_countries = st.sidebar.multiselect("Country", countries, default=countries)
keyword = st.sidebar.text_input("Product contains", placeholder="e.g. heart, lantern, bag")
top_n = st.sidebar.slider("Top N products", 5, 20, 10)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = date_range
else:  # user is still picking the second date
    st.info("Pick an end date to apply the date range.")
    st.stop()

# ---------------------------------------------------------------- filtering
base = df[df["country"].isin(sel_countries)]
if keyword.strip():
    base = base[base["product"].str.contains(keyword.strip(), case=False, regex=False)]
mask = (base["date"].dt.date >= start) & (base["date"].dt.date <= end)
data = base[mask]

st.title("📊 Executive Sales Dashboard")
st.caption("Source: UCI Online Retail dataset (UK online gift retailer, Dec 2010 to Dec 2011). "
           "Cancelled orders, returns and rows without a customer were removed.")

# Empty-state handling: stop early with a helpful message.
if data.empty:
    st.warning("No data matches your filters. Try a wider date range, add countries, "
               "or clear the product search.")
    st.stop()

# ---------------------------------------------------------------- KPIs
cur = kpis(data)
span = (end - start).days + 1
prev_start, prev_end = pd.Timestamp(start) - pd.Timedelta(days=span), pd.Timestamp(start) - pd.Timedelta(days=1)
prev_data = base[(base["date"] >= prev_start) & (base["date"] <= prev_end)]
prev = kpis(prev_data) if not prev_data.empty else None
st.subheader("Key metrics")
st.caption(f"Deltas compare with the previous {span} days"
           + ("" if prev else " (no earlier data available for this selection)."))

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Revenue", f"£{cur['revenue']:,.0f}", delta_pct(cur["revenue"], prev and prev["revenue"]))
c2.metric("Orders", f"{cur['orders']:,}", delta_pct(cur["orders"], prev and prev["orders"]))
c3.metric("Avg order value", f"£{cur['aov']:,.2f}", delta_pct(cur["aov"], prev and prev["aov"]))
c4.metric("Customers", f"{cur['customers']:,}", delta_pct(cur["customers"], prev and prev["customers"]))
target = 10_000_000 * span / 365
c5.metric("Revenue vs target", f"{cur['revenue'] / target:.0%}",
          f"£{cur['revenue'] - target:+,.0f}", help="Target: £10M revenue per year (illustrative), pro-rated to the selected period.")

# ---------------------------------------------------------------- insight
by_prod = data.groupby("product")["revenue"].sum().sort_values(ascending=False)
by_country = data.groupby("country")["revenue"].sum().sort_values(ascending=False)
by_week = data.groupby("week")["revenue"].sum()
share_top = by_prod.head(10).sum() / cur["revenue"]
insight = (f"**Insight:** *{by_prod.index[0]}* is the best seller (£{by_prod.iloc[0]:,.0f}). "
           f"The top 10 products make {share_top:.0%} of revenue. "
           f"**{by_country.index[0]}** brings {by_country.iloc[0] / cur['revenue']:.0%} of sales")
if len(by_week) > 1:
    insight += f", and the strongest week starts **{by_week.idxmax():%d %b %Y}** (£{by_week.max():,.0f})."
else:
    insight += "."
st.success(insight, icon="💡")

# ---------------------------------------------------------------- charts
left, right = st.columns(2)

with left:  # 1) TREND
    trend = by_week.reset_index()
    fig = px.line(trend, x="week", y="revenue", markers=True, title="Weekly revenue trend")
    fig.update_layout(yaxis_title="Revenue (£)", xaxis_title=None)
    st.plotly_chart(fig, width="stretch")

with right:  # 2) COMPARISON
    top = by_prod.head(top_n).sort_values().reset_index()
    fig = px.bar(top, x="revenue", y="product", orientation="h", title=f"Top {top_n} products by revenue")
    fig.update_layout(xaxis_title="Revenue (£)", yaxis_title=None)
    st.plotly_chart(fig, width="stretch")

left, right = st.columns(2)

with left:  # 3) RELATIONSHIP
    cust = data.groupby("customer_id").agg(orders=("invoice", "nunique"), revenue=("revenue", "sum"),
                                           units=("quantity", "sum")).reset_index()
    fig = px.scatter(cust, x="orders", y="revenue", size="units", hover_name="customer_id",
                     log_y=True, title="Customers: orders vs revenue (bubble = units bought)")
    fig.update_layout(xaxis_title="Number of orders", yaxis_title="Revenue (£, log scale)")
    st.plotly_chart(fig, width="stretch")

with right:  # 4) DRILLDOWN: country -> top products inside it
    country_pick = st.selectbox("Drill down: choose a country", list(by_country.index),
                                help="Countries are sorted by revenue within your filters.")
    sub = data[data["country"] == country_pick].groupby("product")["revenue"].sum().nlargest(8).reset_index()
    fig = px.pie(sub, names="product", values="revenue", hole=0.45,
                 title=f"Top products in {country_pick}")
    st.plotly_chart(fig, width="stretch")

# ---------------------------------------------------------------- download
st.download_button("⬇️ Download filtered data (CSV)",
                   data.drop(columns="week").to_csv(index=False).encode("utf-8"),
                   file_name="filtered_sales.csv", mime="text/csv")
st.caption(f"{len(data):,} rows after filters.")
