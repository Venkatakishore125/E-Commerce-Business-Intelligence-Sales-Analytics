import streamlit as st
import pandas as pd
import plotly.express as px
from ucimlrepo import fetch_ucirepo

st.set_page_config(page_title="Online Retail Business Intelligence", page_icon="📊", layout="wide")
st.title("📊 E-Commerce Business Intelligence")
st.caption("Analysis of published, historical online retail transactions | UCI Online Retail dataset")

@st.cache_data(ttl=86400, show_spinner="Loading the published UCI transaction dataset...")
def load_data():
    dataset = fetch_ucirepo(id=352)
    # Use the original dataframe: UCI marks InvoiceNo and StockCode as ID
    # variables, so they may be omitted from data.features by ucimlrepo.
    original = getattr(dataset.data, "original", None)
    if original is not None and not original.empty:
        raw = original.copy()
    else:
        raw = dataset.data.features.copy()

    # Normalize column names to handle case, spaces and punctuation differences.
    def normalize(name):
        return "".join(ch.lower() for ch in str(name) if ch.isalnum())

    # ucimlrepo may omit ID-role fields from .features. If the original
    # dataframe is unavailable or incomplete, load UCI's original Excel file.
    normalized_columns = {normalize(column) for column in raw.columns}
    if not {"invoiceno", "stockcode"}.issubset(normalized_columns):
        source_url = (
            "https://archive.ics.uci.edu/ml/machine-learning-databases/"
            "00352/Online%20Retail.xlsx"
        )
        raw = pd.read_excel(source_url, engine="openpyxl")

    aliases = {
        "invoiceno": "order_id", "invoice": "order_id", "invoicenumber": "order_id",
        "stockcode": "product_id", "productcode": "product_id", "itemcode": "product_id",
        "description": "product", "product": "product",
        "quantity": "quantity", "invoicedate": "order_date", "date": "order_date",
        "unitprice": "unit_price", "price": "unit_price",
        "customerid": "customer_id", "country": "country",
    }
    rename_map = {}
    for column in raw.columns:
        key = normalize(column)
        if key in aliases:
            rename_map[column] = aliases[key]
    df = raw.rename(columns=rename_map)

    required = ["order_id", "product_id", "product", "quantity", "order_date", "unit_price", "country"]
    missing = [column for column in required if column not in df.columns]
    if missing:
        raise ValueError(
            "The UCI loader did not return required transaction columns: "
            + ", ".join(missing)
            + ". Available columns: " + ", ".join(map(str, raw.columns))
            + ". The app needs the original dataset, including InvoiceNo and StockCode."
        )
    df = df.dropna(subset=required).copy()
    df["order_id"] = df["order_id"].astype(str).str.strip()
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df = df.dropna(subset=["order_date", "quantity", "unit_price"])
    df["customer_id"] = df["customer_id"].astype("Int64").astype("string")
    df["country"] = df["country"].astype(str)
    df["product"] = df["product"].astype(str).str.strip()
    df["is_cancellation"] = df["order_id"].str.upper().str.startswith("C") | (df["quantity"] < 0)
    df["line_revenue"] = df["quantity"] * df["unit_price"]
    return df

try:
    raw = load_data()
except Exception as exc:
    st.error("The UCI dataset could not be loaded. Please refresh the app and try again.")
    st.exception(exc)
    st.stop()

st.sidebar.header("Dashboard Filters")
min_date, max_date = raw["order_date"].min().date(), raw["order_date"].max().date()
date_range = st.sidebar.date_input("Invoice date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
countries = st.sidebar.multiselect("Country", sorted(raw["country"].unique()), default=sorted(raw["country"].unique()))
include_returns = st.sidebar.checkbox("Include cancellations and returns", value=False)

df = raw.copy()
if isinstance(date_range, tuple) and len(date_range) == 2:
    df = df[df["order_date"].dt.date.between(date_range[0], date_range[1])]
df = df[df["country"].isin(countries)]
if not include_returns:
    df = df[~df["is_cancellation"] & (df["quantity"] > 0) & (df["unit_price"] > 0)]

if df.empty:
    st.warning("No transactions match the selected filters. Adjust the filters and try again.")
    st.stop()

# Revenue is calculated from observed quantity × unit price and is denominated in GBP.
revenue = df["line_revenue"].sum()
orders = df["order_id"].nunique()
customers = df["customer_id"].nunique()
units = df["quantity"].sum()
aov = revenue / orders if orders else 0

m1, m2, m3, m4 = st.columns(4)
m1.metric("Net Sales", f"£{revenue:,.2f}")
m2.metric("Invoices", f"{orders:,}")
m3.metric("Identified Customers", f"{customers:,}")
m4.metric("Units Sold", f"{units:,.0f}")
st.caption("Customer count excludes transactions where the original dataset has no CustomerID. Figures reflect the selected filters.")

monthly = df.assign(month=df["order_date"].dt.to_period("M").astype(str)).groupby("month", as_index=False)["line_revenue"].sum()
left, right = st.columns(2)
with left:
    st.subheader("Monthly Sales Trend")
    st.plotly_chart(px.line(monthly, x="month", y="line_revenue", markers=True,
        labels={"month":"Month", "line_revenue":"Sales (£)"}), use_container_width=True)
with right:
    st.subheader("Sales by Country")
    country_sales = df.groupby("country", as_index=False)["line_revenue"].sum().nlargest(12, "line_revenue")
    st.plotly_chart(px.bar(country_sales.sort_values("line_revenue"), x="line_revenue", y="country",
        orientation="h", labels={"line_revenue":"Sales (£)", "country":"Country"}), use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Top Products by Sales")
    top_products = df.groupby("product", as_index=False)["line_revenue"].sum().nlargest(10, "line_revenue")
    st.plotly_chart(px.bar(top_products.sort_values("line_revenue"), x="line_revenue", y="product",
        orientation="h", labels={"line_revenue":"Sales (£)", "product":"Product"}), use_container_width=True)
with right:
    st.subheader("Top Products by Quantity")
    top_qty = df.groupby("product", as_index=False)["quantity"].sum().nlargest(10, "quantity")
    st.plotly_chart(px.bar(top_qty.sort_values("quantity"), x="quantity", y="product",
        orientation="h", labels={"quantity":"Units", "product":"Product"}), use_container_width=True)

st.subheader("Customer Segmentation (RFM)")
identified = df.dropna(subset=["customer_id"]).copy()
if not identified.empty:
    snapshot = identified["order_date"].max() + pd.Timedelta(days=1)
    rfm = identified.groupby("customer_id").agg(
        recency=("order_date", lambda x: (snapshot - x.max()).days),
        frequency=("order_id", "nunique"),
        monetary=("line_revenue", "sum")
    ).reset_index()
    rfm["segment"] = "Regular"
    rfm.loc[(rfm["recency"] <= rfm["recency"].quantile(.25)) & (rfm["frequency"] >= rfm["frequency"].quantile(.75)), "segment"] = "Best customers"
    rfm.loc[rfm["recency"] >= rfm["recency"].quantile(.75), "segment"] = "At risk"
    rfm.loc[(rfm["frequency"] == 1), "segment"] = "One-time"
    seg = rfm.groupby("segment", as_index=False).agg(customers=("customer_id", "count"), sales=("monetary", "sum"))
    st.plotly_chart(px.bar(seg, x="segment", y="customers", color="segment",
        labels={"segment":"Customer segment", "customers":"Customers"}), use_container_width=True)
else:
    st.info("Customer IDs are unavailable for the selected transactions.")

st.subheader("Business Insights")
best_country = df.groupby("country")["line_revenue"].sum().idxmax()
best_product = df.groupby("product")["line_revenue"].sum().idxmax()
st.markdown(f"- **Leading market:** {best_country} has the highest sales in the selected period.")
st.markdown(f"- **Top product:** {best_product} has the highest sales in the selected period.")
st.markdown(f"- **Average invoice value:** £{aov:,.2f} across {orders:,} invoices.")

with st.expander("Explore transaction records"):
    st.dataframe(df.sort_values("order_date", ascending=False), use_container_width=True)
st.download_button("Download filtered transactions", df.to_csv(index=False).encode("utf-8"),
    "uci_online_retail_filtered.csv", "text/csv")

st.divider()
st.caption("Source: Chen, D. (2015). Online Retail. UCI Machine Learning Repository. DOI: 10.24432/C5BW33. Licensed under CC BY 4.0. Historical UK online retail data, 1 Dec 2010–9 Dec 2011. This is third-party research data, not your own company's live customer database.")
