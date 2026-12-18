from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st
from ucimlrepo import fetch_ucirepo

st.set_page_config(
    page_title="Online Retail | Sales Analysis",
    page_icon="📈",
    layout="wide",
)

DATA_URL = (
    "https://archive.ics.uci.edu/ml/machine-learning-databases/"
    "00352/Online%20Retail.xlsx"
)


@st.cache_data(ttl=24 * 60 * 60, show_spinner="Getting the retail data…")
def load_transactions() -> pd.DataFrame:
    """Load the original UCI workbook and prepare the transaction fields we use."""
    # The repository API can leave ID columns out of its features table.
    # Reading the original workbook keeps invoice and product codes intact.
    try:
        source = fetch_ucirepo(id=352)
        original = getattr(source.data, "original", None)
        if original is not None and not original.empty:
            raw = original.copy()
        else:
            raw = source.data.features.copy()
    except Exception:
        raw = pd.DataFrame()

    def clean_name(value: object) -> str:
        return "".join(char.lower() for char in str(value) if char.isalnum())

    available = {clean_name(column) for column in raw.columns}
    if not {"invoiceno", "stockcode"}.issubset(available):
        raw = pd.read_excel(DATA_URL, engine="openpyxl")

    columns = {
        "invoiceno": "invoice",
        "stockcode": "stock_code",
        "description": "product",
        "quantity": "quantity",
        "invoicedate": "invoice_date",
        "unitprice": "unit_price",
        "customerid": "customer_id",
        "country": "country",
    }
    rename = {column: columns[clean_name(column)]
              for column in raw.columns if clean_name(column) in columns}
    data = raw.rename(columns=rename)

    required = [
        "invoice", "stock_code", "product", "quantity",
        "invoice_date", "unit_price", "country",
    ]
    missing = [column for column in required if column not in data.columns]
    if missing:
        raise ValueError("The source file is missing: " + ", ".join(missing))

    data = data.dropna(subset=required).copy()
    data["invoice"] = data["invoice"].astype(str).str.strip()
    data["invoice_date"] = pd.to_datetime(data["invoice_date"], errors="coerce")
    data["quantity"] = pd.to_numeric(data["quantity"], errors="coerce")
    data["unit_price"] = pd.to_numeric(data["unit_price"], errors="coerce")
    data = data.dropna(subset=["invoice_date", "quantity", "unit_price"])

    if "customer_id" in data.columns:
        data["customer_id"] = pd.to_numeric(
            data["customer_id"], errors="coerce"
        ).astype("Int64").astype("string")
    else:
        data["customer_id"] = pd.Series(pd.NA, index=data.index, dtype="string")

    data["product"] = data["product"].astype(str).str.strip()
    data["country"] = data["country"].astype(str).str.strip()
    data["is_return"] = (
        data["invoice"].str.upper().str.startswith("C")
        | data["quantity"].lt(0)
    )
    data["sales"] = data["quantity"] * data["unit_price"]
    return data


def money(value: float) -> str:
    return f"£{value:,.2f}"


def show_chart(figure) -> None:
    st.plotly_chart(figure, use_container_width=True)


st.title("Online Retail Sales")
st.caption(
    "A closer look at orders, products and customer activity "
    "in the UCI Online Retail dataset."
)

try:
    transactions = load_transactions()
except Exception:
    st.error(
        "I couldn't load the UCI dataset just now. Please refresh the page "
        "and try again. The source workbook may be temporarily unavailable."
    )
    st.stop()

with st.sidebar:
    st.header("Filters")
    first_day = transactions["invoice_date"].min().date()
    last_day = transactions["invoice_date"].max().date()
    selected_dates = st.date_input(
        "Invoice dates",
        value=(first_day, last_day),
        min_value=first_day,
        max_value=last_day,
    )
    country_options = sorted(transactions["country"].dropna().unique())
    selected_countries = st.multiselect(
        "Countries",
        options=country_options,
        default=country_options,
    )
    show_returns = st.checkbox("Include returns and cancellations", value=False)

filtered = transactions.copy()
if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
    filtered = filtered[
        filtered["invoice_date"].dt.date.between(start_date, end_date)
    ]
filtered = filtered[filtered["country"].isin(selected_countries)]

if not show_returns:
    filtered = filtered[
        ~filtered["is_return"]
        & filtered["quantity"].gt(0)
        & filtered["unit_price"].gt(0)
    ]

if filtered.empty:
    st.info("There are no rows for these filters. Try widening the date range or country selection.")
    st.stop()

sales_total = filtered["sales"].sum()
invoice_count = filtered["invoice"].nunique()
customer_count = filtered["customer_id"].nunique()
units_sold = filtered["quantity"].sum()
average_order = sales_total / invoice_count if invoice_count else 0

metric_cols = st.columns(4)
metric_cols[0].metric("Sales", money(sales_total))
metric_cols[1].metric("Invoices", f"{invoice_count:,}")
metric_cols[2].metric("Customers", f"{customer_count:,}")
metric_cols[3].metric("Units", f"{units_sold:,.0f}")
st.caption(
    "Sales are quantity × unit price and are shown in GBP. "
    "Customer count includes only rows with a CustomerID."
)

st.divider()

monthly_sales = (
    filtered.assign(month=filtered["invoice_date"].dt.to_period("M").dt.to_timestamp())
    .groupby("month", as_index=False)["sales"].sum()
)
country_sales = (
    filtered.groupby("country", as_index=False)["sales"]
    .sum().nlargest(10, "sales").sort_values("sales")
)

sales_tab, products_tab, customers_tab, records_tab = st.tabs(
    ["Sales", "Products", "Customers", "Transactions"]
)

with sales_tab:
    left, right = st.columns(2)
    with left:
        st.subheader("Sales over time")
        chart = px.line(
            monthly_sales, x="month", y="sales", markers=True,
            labels={"month": "Month", "sales": "Sales (£)"},
        )
        chart.update_layout(margin=dict(l=10, r=10, t=20, b=10))
        show_chart(chart)
    with right:
        st.subheader("Top countries")
        chart = px.bar(
            country_sales, x="sales", y="country", orientation="h",
            labels={"sales": "Sales (£)", "country": ""},
        )
        chart.update_layout(margin=dict(l=10, r=10, t=20, b=10))
        show_chart(chart)
    st.metric("Average invoice value", money(average_order))

with products_tab:
    product_sales = (
        filtered.groupby("product", as_index=False)
        .agg(sales=("sales", "sum"), units=("quantity", "sum"))
    )
    left, right = st.columns(2)
    with left:
        st.subheader("Products by sales")
        top_sales = product_sales.nlargest(10, "sales").sort_values("sales")
        show_chart(px.bar(
            top_sales, x="sales", y="product", orientation="h",
            labels={"sales": "Sales (£)", "product": ""},
        ))
    with right:
        st.subheader("Products by units sold")
        top_units = product_sales.nlargest(10, "units").sort_values("units")
        show_chart(px.bar(
            top_units, x="units", y="product", orientation="h",
            labels={"units": "Units", "product": ""},
        ))

with customers_tab:
    customer_rows = filtered.dropna(subset=["customer_id"]).copy()
    if customer_rows.empty:
        st.info("Customer IDs are not available for the selected records.")
    else:
        snapshot_date = customer_rows["invoice_date"].max() + pd.Timedelta(days=1)
        rfm = customer_rows.groupby("customer_id").agg(
            last_order=("invoice_date", "max"),
            orders=("invoice", "nunique"),
            sales=("sales", "sum"),
        ).reset_index()
        rfm["days_since_order"] = (snapshot_date - rfm["last_order"]).dt.days

        recent_cutoff = rfm["days_since_order"].quantile(0.25)
        frequent_cutoff = rfm["orders"].quantile(0.75)
        rfm["segment"] = "Regular"
        rfm.loc[rfm["orders"].eq(1), "segment"] = "One-time"
        rfm.loc[rfm["days_since_order"].ge(
            rfm["days_since_order"].quantile(0.75)
        ), "segment"] = "Needs attention"
        rfm.loc[
            rfm["days_since_order"].le(recent_cutoff)
            & rfm["orders"].ge(frequent_cutoff),
            "segment",
        ] = "Frequent and recent"

        segment_summary = (
            rfm.groupby("segment", as_index=False)
            .agg(customers=("customer_id", "count"), sales=("sales", "sum"))
            .sort_values("customers", ascending=False)
        )
        st.subheader("Customer groups")
        st.caption(
            "A simple RFM-style view based on how recently customers ordered, "
            "how often they ordered and their recorded spend."
        )
        show_chart(px.bar(
            segment_summary, x="segment", y="customers", color="segment",
            labels={"segment": "", "customers": "Customers"},
        ))
        st.dataframe(
            rfm.sort_values(["sales", "orders"], ascending=False),
            use_container_width=True,
            hide_index=True,
        )

with records_tab:
    st.subheader("Filtered transaction lines")
    st.dataframe(
        filtered.sort_values("invoice_date", ascending=False),
        use_container_width=True,
        hide_index=True,
    )
    st.download_button(
        "Download these rows as CSV",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name="online_retail_transactions.csv",
        mime="text/csv",
    )

st.divider()
st.caption(
    "Dataset: Chen, D. (2015), Online Retail, UCI Machine Learning Repository. "
    "DOI: 10.24432/C5BW33 · CC BY 4.0. "
    "These are historical third-party transactions from 2010–2011, "
    "not live sales or data from a business owned by the dashboard author."
)
