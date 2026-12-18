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

# Indicative GBP-to-INR display rate; source values remain denominated in GBP.
GBP_TO_INR = 118.05456
RATE_DATE = "18 Dec 2026"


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
    """Convert GBP to INR and format using Indian digit grouping."""
    return f"₹{value * GBP_TO_INR:,.0f}"


def show_chart(figure) -> None:
    figure.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Arial, sans-serif", color="#253047", size=12),
        title_font=dict(size=16, color="#17233b"),
        margin=dict(l=12, r=12, t=24, b=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    figure.update_xaxes(showgrid=True, gridcolor="#edf0f5", zeroline=False)
    figure.update_yaxes(showgrid=False, zeroline=False)
    st.plotly_chart(figure, use_container_width=True)


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

    :root { --ink: #17233b; --muted: #778198; --accent: #d5ff62; --violet: #6657e8; }
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp { background: #f5f6fa; color: var(--ink); }
    [data-testid="stHeader"] { background: rgba(245,246,250,.88); }
    [data-testid="stSidebar"] { background: #17233b; }
    [data-testid="stSidebar"] * { color: #f4f6fc !important; }
    [data-testid="stSidebar"] [data-baseweb="select"] div { color: #17233b !important; }
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p { color: #c2c9d8 !important; }
    .block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1440px; }
    .hero {
        background: linear-gradient(118deg, #17233b 0%, #29375a 72%, #5147a9 100%);
        padding: 30px 34px; border-radius: 22px; color: white;
        margin: 0 0 24px 0; position: relative; overflow: hidden;
        box-shadow: 0 14px 34px rgba(25,35,62,.13);
    }
    .hero:after {
        content: ''; position: absolute; width: 230px; height: 230px;
        border: 1px solid rgba(213,255,98,.25); border-radius: 50%;
        right: 7%; top: -115px; box-shadow: 0 0 0 28px rgba(213,255,98,.035), 0 0 0 58px rgba(213,255,98,.025);
    }
    .eyebrow { color: #d5ff62; text-transform: uppercase; letter-spacing: 2px;
        font-size: 11px; font-weight: 700; margin-bottom: 10px; }
    .hero h1 { font-family: 'Manrope', sans-serif; color: #fff; font-size: clamp(27px, 3vw, 38px);
        font-weight: 800; margin: 0 0 8px 0; letter-spacing: -1.2px; }
    .hero p { color: #cbd2e1; margin: 0; font-size: 14px; max-width: 650px; }
    div[data-testid="stMetric"] {
        background: white; border: 1px solid #e9ecf3; padding: 18px 20px;
        border-radius: 16px; box-shadow: 0 5px 18px rgba(28,39,68,.035);
    }
    div[data-testid="stMetricLabel"] { color: #7c8498; font-size: 12px; font-weight: 600; }
    div[data-testid="stMetricValue"] { color: #17233b; font-family: 'Manrope', sans-serif; font-weight: 800; }
    div[data-testid="stTabs"] button { font-weight: 700; color: #778198; }
    div[data-testid="stTabs"] button[aria-selected="true"] { color: #5147c8; border-bottom-color: #6657e8; }
    div[data-testid="stPlotlyChart"], div[data-testid="stDataFrame"] {
        background: white; border: 1px solid #e9ecf3; border-radius: 16px;
        padding: 10px; box-shadow: 0 5px 18px rgba(28,39,68,.035);
    }
    h2, h3 { font-family: 'Manrope', sans-serif !important; color: #17233b !important; letter-spacing: -.3px; }
    .stButton button, .stDownloadButton button {
        background: #17233b; color: white; border: 0; border-radius: 10px; font-weight: 700;
    }
    .stButton button:hover, .stDownloadButton button:hover { background: #5147c8; color: white; border: 0; }
    [data-testid="stCaptionContainer"] { color: #8790a3; }
    hr { border-color: #e7eaf1; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <section class="hero">
      <div class="eyebrow">Retail intelligence · 2010—2011 dataset</div>
      <h1>Know what’s selling.<br>See where growth comes from.</h1>
      <p>Explore order patterns, product performance and customer activity in one place.
      Adjust the filters to make the numbers tell a more useful story.</p>
    </section>
    """,
    unsafe_allow_html=True,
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

filtered["sales_inr"] = filtered["sales"] * GBP_TO_INR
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
    f"Displayed values are converted from GBP at an indicative rate of "
    f"₹{GBP_TO_INR:.2f} per £1 (reference: {RATE_DATE}). "
    "The original dataset is denominated in GBP; INR values are for display."
)

st.divider()

monthly_sales = (
    filtered.assign(month=filtered["invoice_date"].dt.to_period("M").dt.to_timestamp())
    .groupby("month", as_index=False)["sales"].sum()
)
monthly_sales["sales_inr"] = monthly_sales["sales"] * GBP_TO_INR
country_sales = (
    filtered.groupby("country", as_index=False)["sales"]
    .sum().nlargest(10, "sales").sort_values("sales")
)
country_sales["sales_inr"] = country_sales["sales"] * GBP_TO_INR

sales_tab, products_tab, customers_tab, records_tab = st.tabs(
    ["Sales", "Products", "Customers", "Transactions"]
)

with st.expander("Recruiter view · Business performance brief", expanded=True):
    st.markdown("### A quick read of the business")
    total_matching = transactions[
        transactions["invoice_date"].dt.date.between(
            filtered["invoice_date"].min().date(), filtered["invoice_date"].max().date()
        )
        & transactions["country"].isin(selected_countries)
    ]
    return_share = total_matching["is_return"].mean() * 100 if len(total_matching) else 0
    product_mix = filtered.groupby("product")["sales"].sum().sort_values(ascending=False)
    top_product_share = (
        product_mix.iloc[0] / product_mix.sum() * 100
        if len(product_mix) and product_mix.sum() else 0
    )
    known_customers = filtered.dropna(subset=["customer_id"])
    if known_customers.empty:
        repeat_share = 0.0
    else:
        order_counts = known_customers.groupby("customer_id")["invoice"].nunique()
        repeat_share = order_counts.gt(1).mean() * 100
    peak_month = (
        monthly_sales.loc[monthly_sales["sales"].idxmax(), "month"].strftime("%B %Y")
        if not monthly_sales.empty else "Not available"
    )
    insight_cols = st.columns(3)
    insight_cols[0].metric("Top product sales share", f"{top_product_share:.1f}%")
    insight_cols[1].metric("Customers with repeat orders", f"{repeat_share:.1f}%")
    insight_cols[2].metric("Return / cancellation lines", f"{return_share:.1f}%")
    leading_product = product_mix.index[0] if len(product_mix) else "Not available"
    st.markdown(f"**Peak sales month:** {peak_month}  \n**Leading product:** {leading_product}")
    st.caption(
        "These indicators are calculated from the selected historical records. "
        "They are descriptive findings, not forecasts or proof of cause and effect."
    )

with sales_tab:
    left, right = st.columns(2)
    with left:
        st.subheader("Sales over time")
        chart = px.line(
            monthly_sales, x="month", y="sales_inr", markers=True,
            labels={"month": "Month", "sales_inr": "Sales (₹)"},
        )
        chart.update_layout(margin=dict(l=10, r=10, t=20, b=10))
        show_chart(chart)
    with right:
        st.subheader("Top countries")
        chart = px.bar(
            country_sales, x="sales_inr", y="country", orientation="h",
            labels={"sales_inr": "Sales (₹)", "country": ""},
        )
        chart.update_layout(margin=dict(l=10, r=10, t=20, b=10))
        show_chart(chart)
    st.metric("Average invoice value", money(average_order))

with products_tab:
    product_sales = (
        filtered.groupby("product", as_index=False)
         .agg(sales_inr=("sales_inr", "sum"), units=("quantity", "sum"))
    )
    left, right = st.columns(2)
    with left:
        st.subheader("Products by sales")
        top_sales = product_sales.nlargest(10, "sales_inr").sort_values("sales_inr")
        show_chart(px.bar(
            top_sales, x="sales_inr", y="product", orientation="h",
            labels={"sales_inr": "Sales (₹)", "product": ""},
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
            sales=("sales_inr", "sum"),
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
            .agg(customers=("customer_id", "count"), sales_inr=("sales", "sum"))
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
