"""One-off script: turns the raw UCI Online Retail Excel file into a clean CSV.
Run once locally:  python prepare_data.py "Online Retail.xlsx"
Source: https://archive.ics.uci.edu/dataset/352/online+retail (CC BY 4.0)
"""
import sys
import pandas as pd

raw = pd.read_excel(sys.argv[1] if len(sys.argv) > 1 else "Online Retail.xlsx")
df = raw.rename(columns={
    "InvoiceNo": "invoice", "StockCode": "stock_code", "Description": "product",
    "Quantity": "quantity", "InvoiceDate": "date", "UnitPrice": "unit_price",
    "CustomerID": "customer_id", "Country": "country"})

df["invoice"] = df["invoice"].astype(str)
df = df[~df["invoice"].str.startswith("C")]          # cancelled orders
df = df[(df["quantity"] > 0) & (df["unit_price"] > 0)]  # bad / free rows
df = df.dropna(subset=["customer_id", "product"])      # need customer + product name
df["product"] = df["product"].str.strip().str.title()
df["customer_id"] = df["customer_id"].astype(int)
df = df.drop_duplicates()
# Non-product service lines (postage, manual adjustments, bank charges, fees...)
NOT_PRODUCTS = ["POST", "DOT", "M", "D", "S", "B", "CRUK", "C2", "BANK CHARGES", "AMAZONFEE", "PADS"]
df = df[~df["stock_code"].astype(str).isin(NOT_PRODUCTS)]
# Invoice 581483 (80,995 units, GBP 168k) was entered by mistake and cancelled the next minute
# (C581484). It would distort every chart, so it is removed.
df = df[df["invoice"] != "581483"]
df["revenue"] = (df["quantity"] * df["unit_price"]).round(2)
df["date"] = pd.to_datetime(df["date"]).dt.date
df = df[["invoice", "date", "customer_id", "country", "stock_code", "product",
         "quantity", "unit_price", "revenue"]]
df.to_csv("data/online_retail_clean.csv", index=False)
print(len(raw), "->", len(df), "rows")
