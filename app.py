import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="E-Commerce Sales Intelligence", page_icon="📊", layout="wide")
st.title("📊 E-Commerce Business Intelligence")
st.caption("Interactive sales analytics dashboard | Sample dataset for demonstration")

DATA_PATH = Path(__file__).parent / "data" / "ecommerce_sales.csv"

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH, parse_dates=["order_date"])
    df["sales_amount"] = pd.to_numeric(df["sales_amount"], errors="coerce")
    return df.dropna(subset=["order_date", "sales_amount"])

df = load_data()
st.sidebar.header("Dashboard Filters")
min_date, max_date = df["order_date"].min().date(), df["order_date"].max().date()
date_range = st.sidebar.date_input("Order date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
categories = st.sidebar.multiselect("Category", sorted(df["category"].unique()), default=sorted(df["category"].unique()))
states = st.sidebar.multiselect("State", sorted(df["state"].unique()), default=sorted(df["state"].unique()))
payments = st.sidebar.multiselect("Payment method", sorted(df["payment_method"].unique()), default=sorted(df["payment_method"].unique()))

filtered = df.copy()
if isinstance(date_range, tuple) and len(date_range) == 2:
    filtered = filtered[filtered["order_date"].dt.date.between(date_range[0], date_range[1])]
filtered = filtered[filtered["category"].isin(categories) & filtered["state"].isin(states) & filtered["payment_method"].isin(payments)]

if filtered.empty:
    st.warning("No records match the selected filters. Please adjust the filters.")
    st.stop()

revenue = filtered["sales_amount"].sum()
orders = filtered["order_id"].nunique()
customers = filtered["customer_id"].nunique()
aov = revenue / orders if orders else 0
m1,m2,m3,m4 = st.columns(4)
m1.metric("Total Revenue", f"₹{revenue:,.0f}")
m2.metric("Orders", f"{orders:,}")
m3.metric("Unique Customers", f"{customers:,}")
m4.metric("Average Order Value", f"₹{aov:,.0f}")

st.divider()
monthly = filtered.assign(month=filtered["order_date"].dt.to_period("M").astype(str)).groupby("month", as_index=False)["sales_amount"].sum()
left,right = st.columns(2)
with left:
    st.subheader("Monthly Revenue Trend")
    st.plotly_chart(px.line(monthly, x="month", y="sales_amount", markers=True, labels={"month":"Month","sales_amount":"Revenue (₹)"}), use_container_width=True)
with right:
    st.subheader("Revenue by Category")
    cat = filtered.groupby("category", as_index=False)["sales_amount"].sum().sort_values("sales_amount", ascending=False)
    st.plotly_chart(px.pie(cat, names="category", values="sales_amount", hole=.45), use_container_width=True)

left,right = st.columns(2)
with left:
    st.subheader("Top 10 Products")
    top = filtered.groupby("product", as_index=False)["sales_amount"].sum().nlargest(10,"sales_amount")
    st.plotly_chart(px.bar(top.sort_values("sales_amount"), x="sales_amount", y="product", orientation="h", labels={"sales_amount":"Revenue (₹)","product":"Product"}), use_container_width=True)
with right:
    st.subheader("Revenue by State")
    region = filtered.groupby("state", as_index=False)["sales_amount"].sum().sort_values("sales_amount", ascending=False)
    st.plotly_chart(px.bar(region, x="state", y="sales_amount", color="state", labels={"sales_amount":"Revenue (₹)","state":"State"}), use_container_width=True)

st.subheader("Payment Method Mix")
pay = filtered.groupby("payment_method", as_index=False)["sales_amount"].sum()
st.plotly_chart(px.bar(pay, x="payment_method", y="sales_amount", color="payment_method", labels={"payment_method":"Payment Method","sales_amount":"Revenue (₹)"}), use_container_width=True)

st.subheader("Business Insights")
best_category = cat.iloc[0]["category"]
best_product = top.sort_values("sales_amount", ascending=False).iloc[0]["product"]
best_state = region.iloc[0]["state"]
st.markdown(f"- **Leading category:** {best_category} contributes the highest revenue in the selected view.")
st.markdown(f"- **Top product:** {best_product} is the highest-revenue product in the selected view.")
st.markdown(f"- **Leading state:** {best_state} generates the most revenue in the selected view.")
st.caption("Dataset note: This repository includes generated sample transactions. Replace the CSV with verified business data before making real business decisions.")

with st.expander("View filtered transaction data"):
    st.dataframe(filtered.sort_values("order_date", ascending=False), use_container_width=True)
st.download_button("Download filtered data as CSV", filtered.to_csv(index=False).encode("utf-8"), "filtered_ecommerce_sales.csv", "text/csv")
