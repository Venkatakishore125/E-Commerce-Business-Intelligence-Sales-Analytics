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
    """Convert source currency to INR and format with Indian digit grouping."""
    amount = f"{value * SOURCE_TO_INR:.0f}"
    if len(amount) > 3:
        last_three = amount[-3:]
        leading = amount[:-3]
        groups = []
        while leading:
            groups.insert(0, leading[-2:])
            leading = leading[:-2]
        amount = ",".join(groups + [last_three])
    return f"₹{amount}"



GLOBAL_DATA_URL = "https://raw.githubusercontent.com/abhiverma9756/Global_Superstore_dataset/main/cleaned_superstore.csv"
USD_TO_INR = 92.30
GLOBAL_RATE_DATE = "18 Dec 2026"
SOURCE_CURRENCY = "GBP"
SOURCE_TO_INR = GBP_TO_INR


@st.cache_data(ttl=24 * 60 * 60, show_spinner="Loading Global Superstore data…")
def load_global_superstore() -> pd.DataFrame:
    """Load community-published Global Superstore records and normalize columns."""
    raw = pd.read_csv(GLOBAL_DATA_URL, low_memory=False)
    required_map = {
        "Order.Date": "invoice_date",
        "Order.ID": "invoice",
        "Customer.ID": "customer_id",
        "Product.Name": "product",
        "Quantity": "quantity",
        "Sales": "sales",
        "Country": "country",
    }
    missing = [column for column in required_map if column not in raw.columns]
    if missing:
        raise ValueError("Global Superstore is missing columns: " + ", ".join(missing))

    data = raw.rename(columns=required_map).copy()
    data["invoice_date"] = pd.to_datetime(
        data["invoice_date"], dayfirst=True, errors="coerce"
    )
    for column in ["quantity", "sales"]:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    data["invoice"] = data["invoice"].astype(str).str.strip()
    data["customer_id"] = data["customer_id"].astype("string")
    data["product"] = data["product"].astype(str).str.strip()
    data["country"] = data["country"].astype(str).str.strip()
    data = data.dropna(
        subset=["invoice_date", "invoice", "customer_id", "product",
                "quantity", "sales", "country"]
    )
    # Keep every country in the Global Superstore source dataset.
    data = data.copy()
    data["unit_price"] = data["sales"].div(data["quantity"].replace(0, pd.NA))
    data["is_return"] = False
    data["stock_code"] = data.get("Product.ID", data["product"]).astype(str)
    data["sales"] = data["sales"].astype(float)
    data["quantity"] = data["quantity"].astype(float)
    return data


def show_chart(figure) -> None:
    figure.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Arial, sans-serif", color="#253047", size=12),
        title_font=dict(size=16, color="#17233b"),
        margin=dict(l=12, r=12, t=24, b=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        colorway=["#6558d9", "#c8f169", "#263a5b", "#f0a35e", "#6bb7ad"],
    )
    figure.update_xaxes(showgrid=True, gridcolor="#edf0f5", zeroline=False)
    figure.update_yaxes(showgrid=False, zeroline=False)
    st.plotly_chart(figure, use_container_width=True)


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root { --navy:#101a2c; --ink:#1b2940; --muted:#77849a; --paper:#f3f5f9; --line:#e6eaf1; --lime:#c8f169; --violet:#6558d9; }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
    .stApp { background:var(--paper); color:var(--ink); }
    [data-testid="stHeader"] { background:rgba(243,245,249,.92); }
    .block-container { max-width:1500px; padding:2.6rem 2.5rem 3rem; }
    [data-testid="stSidebar"] { background:var(--navy); border-right:1px solid #25324a; }
    [data-testid="stSidebar"] * { color:#eef2fa !important; }
    [data-testid="stSidebar"] [data-baseweb="select"] div { color:#18243a !important; }
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p { color:#aebbd0 !important; font-size:12px; }
    [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color:#fff !important; }
    .brandline { display:flex; align-items:center; gap:10px; min-height:34px; margin:0 0 13px; padding-top:2px; color:#738099; font-size:10px; font-weight:800; letter-spacing:2px; text-transform:uppercase; line-height:1.4; }
    .brand-meta { margin-left:auto; color:#7f8ba0; font-size:10px; letter-spacing:.8px; font-weight:700; }
    .brandmark { display:inline-flex; flex:0 0 30px; width:30px; height:30px; border-radius:9px; align-items:center; justify-content:center; background:var(--lime); color:#17233b; font-weight:900; font-size:16px; }
    .hero { display:flex; justify-content:space-between; align-items:center; gap:20px; min-height:190px; padding:25px 30px; border-radius:18px; color:#fff; background:radial-gradient(circle at 85% 10%,rgba(101,88,217,.45),transparent 27%),linear-gradient(120deg,#101a2c,#1d2c49 72%,#29365c); box-shadow:0 12px 30px rgba(16,26,44,.10); margin-bottom:18px; position:relative; overflow:hidden; }
    .hero:after { content:''; position:absolute; width:250px; height:250px; border:1px solid rgba(200,241,105,.22); border-radius:50%; right:11%; top:-155px; box-shadow:0 0 0 30px rgba(200,241,105,.035),0 0 0 62px rgba(200,241,105,.025); }
    .hero-kicker { color:var(--lime); font-size:10px; font-weight:800; letter-spacing:2px; text-transform:uppercase; margin-bottom:9px; }
    .hero h1 { color:#fff; font:800 clamp(27px,2.7vw,36px)/1.12 'Manrope',sans-serif; letter-spacing:-1.2px; margin:0 0 9px; }
    .hero p { color:#c1cad9; font-size:12px; line-height:1.55; max-width:650px; margin:0; }
    .hero-side { position:relative; z-index:1; min-width:155px; text-align:right; }
    .hero-side strong { display:block; color:var(--lime); font:800 23px 'Manrope',sans-serif; }
    .hero-side span { color:#aebbd0; font-size:10px; letter-spacing:1px; text-transform:uppercase; }
    .hero-pill { display:inline-flex; align-items:center; gap:7px; color:#dce7f7; background:rgba(255,255,255,.09); border:1px solid rgba(255,255,255,.13); border-radius:999px; padding:6px 10px; font-size:10px; font-weight:700; margin-top:15px; }
    .hero-dot { width:6px; height:6px; border-radius:50%; background:#c8f169; display:inline-block; }
    .kpi-grid { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:13px; margin:0 0 8px; }
    .kpi-card { background:#fff; border:1px solid #e6eaf1; border-radius:14px; padding:16px 17px 14px; min-height:112px; box-shadow:0 5px 16px rgba(22,34,57,.035); position:relative; overflow:hidden; }
    .kpi-card:before { content:''; position:absolute; left:0; top:0; bottom:0; width:3px; background:#c8f169; }
    .kpi-top { display:flex; justify-content:space-between; align-items:center; color:#77849a; font-size:11px; font-weight:700; }
    .kpi-icon { width:27px; height:27px; display:grid; place-items:center; border-radius:8px; color:#5145c5; background:#f0efff; font-size:13px; }
    .kpi-value { color:#17233b; font:800 clamp(19px,1.8vw,25px) 'Manrope',sans-serif; letter-spacing:-.6px; margin-top:11px; white-space:nowrap; }
    .kpi-foot { color:#9aa4b3; font-size:10px; margin-top:4px; }
    .workspace-head { display:flex; align-items:center; justify-content:space-between; margin:21px 0 7px; }
    .workspace-title { color:#17233b; font:800 17px 'Manrope',sans-serif; letter-spacing:-.3px; }
    .workspace-note { color:#8994a6; font-size:10px; }
    .section-label { color:#8792a5; font-size:10px; font-weight:800; letter-spacing:1.7px; text-transform:uppercase; margin:7px 0 10px; }
    div[data-testid="stMetric"] { background:#fff; border:1px solid var(--line); border-radius:13px; padding:13px 16px; box-shadow:0 4px 14px rgba(22,34,57,.03); min-height:88px; }
    div[data-testid="stMetricLabel"] { color:#7d899c; font-size:11px; font-weight:700; }
    div[data-testid="stMetricValue"] { color:var(--navy); font:800 clamp(21px,2vw,28px) 'Manrope',sans-serif; }
    div[data-testid="stTabs"] { margin-top:8px; }
    div[data-testid="stTabs"] button { font-weight:700; color:#7c879a; padding:10px 16px; }
    div[data-testid="stTabs"] button[aria-selected="true"] { color:#17233b; border-bottom:3px solid #9bc94b; }
    div[data-testid="stPlotlyChart"], div[data-testid="stDataFrame"] { background:#fff; border:1px solid var(--line); border-radius:16px; padding:10px; box-shadow:0 5px 18px rgba(22,34,57,.035); }
    h2,h3 { color:var(--ink) !important; font-family:'Manrope',sans-serif !important; letter-spacing:-.4px; }
    [data-testid="stExpander"] { background:#fff; border:1px solid var(--line); border-radius:15px; }
    .stButton button,.stDownloadButton button { background:var(--navy); color:#fff; border:0; border-radius:9px; font-weight:700; padding:.55rem 1rem; }
    .stButton button:hover,.stDownloadButton button:hover { background:var(--violet); color:#fff; border:0; }
    [data-testid="stCaptionContainer"] { color:#8a95a7; font-size:11px; }
    hr { border-color:var(--line); }
    @media(max-width:800px) { .block-container{padding:1.5rem 1rem 2rem;} .hero{padding:21px;min-height:165px;}.hero-side{display:none;} .hero h1{font-size:28px;} .kpi-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:9px;} .kpi-card{padding:13px;min-height:100px;} .kpi-value{font-size:18px;} .brand-meta{display:none;} }
    @media(max-width:430px) { .kpi-grid{grid-template-columns:1fr 1fr;} .kpi-value{font-size:16px;} }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="brandline"><span class="brandmark">N</span> NORTHSTAR / COMMERCE INTELLIGENCE <span class="brand-meta">BUSINESS INTELLIGENCE SUITE&nbsp; · &nbsp;DATA STORYTELLING</span></div>
    <section class="hero">
      <div>
        <div class="hero-kicker">Executive analytics workspace</div>
        <h1>Retail performance,<br>made clear.</h1>
        <p>Explore revenue performance, product demand and customer behaviour across
        historical retail transactions with interactive market-level analysis.</p>
        <div class="hero-pill"><span class="hero-dot"></span> HISTORICAL DATA · INTERACTIVE ANALYSIS</div>
      </div>
      <div class="hero-side"><strong>GLOBAL</strong><span>All available countries</span></div>
    </section>
    """,
    unsafe_allow_html=True,
)


with st.sidebar:
    dataset_choice = st.selectbox(
        "Data source",
        ["UCI Online Retail · UK", "Global Superstore · All countries"],
        help="Switch between the original UK retail dataset and the global dataset covering all available countries."
    )

try:
    if dataset_choice.startswith("Global"):
        transactions = load_global_superstore()
        SOURCE_CURRENCY = "USD"
        SOURCE_TO_INR = USD_TO_INR
    else:
        transactions = load_transactions()
        SOURCE_CURRENCY = "GBP"
        SOURCE_TO_INR = GBP_TO_INR
except Exception:
    st.error(
        "I couldn't load the selected dataset just now. Please refresh the page "
        "and try again. The source may be temporarily unavailable."
    )
    st.stop()

with st.sidebar:
    st.markdown("### NORTHSTAR")
    st.caption("COMMERCE INTELLIGENCE")
    st.divider()
    st.header("Explore data")
    st.caption("Adjust the controls to update every view.")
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
    if dataset_choice.startswith("Global"):
        show_returns = False
        st.caption("Returns are not included in this Global Superstore extract.")
    else:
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

filtered["sales_inr"] = filtered["sales"] * SOURCE_TO_INR
sales_total = filtered["sales"].sum()
invoice_count = filtered["invoice"].nunique()
customer_count = filtered["customer_id"].nunique()
units_sold = filtered["quantity"].sum()
average_order = sales_total / invoice_count if invoice_count else 0

st.markdown('<div class="section-label">Performance snapshot</div>', unsafe_allow_html=True)
kpi_html = f"""
<div class="kpi-grid">
  <div class="kpi-card"><div class="kpi-top">NET SALES <span class="kpi-icon">₹</span></div><div class="kpi-value">{money(sales_total)}</div><div class="kpi-foot">Converted display value · INR</div></div>
  <div class="kpi-card"><div class="kpi-top">INVOICES <span class="kpi-icon">▤</span></div><div class="kpi-value">{invoice_count:,}</div><div class="kpi-foot">Unique invoice references</div></div>
  <div class="kpi-card"><div class="kpi-top">CUSTOMERS <span class="kpi-icon">◎</span></div><div class="kpi-value">{customer_count:,}</div><div class="kpi-foot">Customers with recorded IDs</div></div>
  <div class="kpi-card"><div class="kpi-top">UNITS SOLD <span class="kpi-icon">▦</span></div><div class="kpi-value">{units_sold:,.0f}</div><div class="kpi-foot">Total units in selected records</div></div>
</div>
"""
st.markdown(kpi_html, unsafe_allow_html=True)
st.caption(
    f"Displayed values are converted from GBP at an indicative rate of "
    f"₹{SOURCE_TO_INR:.2f} per 1 {SOURCE_CURRENCY} "
    f"(reference: {GLOBAL_RATE_DATE if SOURCE_CURRENCY == 'USD' else RATE_DATE}). "
    f"Source values are denominated in {SOURCE_CURRENCY}; INR values are for display."
)

st.markdown('<div class="workspace-head"><span class="workspace-title">Analytics workspace</span><span class="workspace-note">FILTERED VIEW&nbsp; · &nbsp;LIVE INTERACTION</span></div>', unsafe_allow_html=True)

monthly_sales = (
    filtered.assign(month=filtered["invoice_date"].dt.to_period("M").dt.to_timestamp())
    .groupby("month", as_index=False)["sales"].sum()
)
monthly_sales["sales_inr"] = monthly_sales["sales"] * SOURCE_TO_INR
country_sales = (
    filtered.groupby("country", as_index=False)["sales"]
    .sum().nlargest(10, "sales").sort_values("sales")
)
country_sales["sales_inr"] = country_sales["sales"] * SOURCE_TO_INR

sales_tab, products_tab, customers_tab, records_tab = st.tabs(
    ["01  Overview", "02  Product mix", "03  Customer intelligence", "04  Raw transactions"]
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
        st.subheader("Revenue trend")
        chart = px.line(
            monthly_sales, x="month", y="sales_inr", markers=True,
            labels={"month": "Month", "sales_inr": "Sales (₹)"},
        )
        chart.update_layout(margin=dict(l=10, r=10, t=20, b=10))
        show_chart(chart)
    with right:
        st.subheader("Markets by revenue")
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
        st.subheader("Revenue leaders")
        top_sales = product_sales.nlargest(10, "sales_inr").sort_values("sales_inr")
        show_chart(px.bar(
            top_sales, x="sales_inr", y="product", orientation="h",
            labels={"sales_inr": "Sales (₹)", "product": ""},
        ))
    with right:
        st.subheader("Demand by quantity")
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
        st.subheader("Customer segments")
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
    (
    "Dataset: Global Superstore community dataset (GitHub: abhiverma9756/Global_Superstore_dataset) "
    "when Global Superstore is selected. Values are historical sample records, not live sales. "
    if SOURCE_CURRENCY == "USD"
    else "Dataset: Chen, D. (2015), Online Retail, UCI Machine Learning Repository. "
         "DOI: 10.24432/C5BW33 · CC BY 4.0. Historical 2010–2011 sample records, not live sales. "
)
+ "Neither dataset represents a business owned by the dashboard author."
)
