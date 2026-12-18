# E-Commerce Business Intelligence & Sales Analytics

I built this project to explore how everyday retail transactions can be turned into useful business information. The dashboard brings sales, products, countries and customer activity into one place, making it easier to spot patterns and ask better questions about the data.

**Live dashboard:** [Open the app](https://venkatakishore125-e-commerce-business-intelligence-s-app-gtfaad.streamlit.app/)

## What you can explore

- Key figures such as sales, invoices, customers and units sold.
- Date and country filters, with an option to include returns.
- Sales trends over time, along with top-performing countries and products.
- Customer groups using a straightforward RFM-style approach.
- A filtered transaction table with CSV export.
- Two datasets: UCI Online Retail and Global Superstore.

This is a learning and exploratory analytics project. It is not a forecasting system, and the sample data should not be treated as current company performance.

## Data sources

You can switch between these two historical datasets in the dashboard.

### UCI Online Retail

- 541,909 transaction-line records.
- Covers 1 December 2010 to 9 December 2011.
- Includes invoice, product, quantity, date, unit price, customer ID and country fields.
- Original currency: GBP.
- Source: [UCI Machine Learning Repository – Online Retail](https://doi.org/10.24432/C5BW33).
- Licence: CC BY 4.0.

### Global Superstore

- Loaded from the community-maintained [Global Superstore dataset repository](https://github.com/abhiverma9756/Global_Superstore_dataset).
- Includes order, customer, product, country, sales, profit and shipping information.
- The dashboard uses the countries available in the source file.
- Original currency: USD.
- Historical sample data, not a live store feed. Check the source repository for its dataset terms.

For easier comparison, the dashboard displays converted values in INR using indicative reference rates (GBP ₹118.05456 and USD ₹92.30, dated 18 December 2026). These conversions are for display only; the source currencies remain GBP and USD.

## Tools used

- Python
- Streamlit
- Pandas
- Plotly
- ucimlrepo

## Run it locally

Python 3.10 or newer is supported. Python 3.11.9 is a suitable version to use.

1. Clone the repository:

~~~bash
git clone https://github.com/Venkatakishore125/E-Commerce-Business-Intelligence-Sales-Analytics.git
cd E-Commerce-Business-Intelligence-Sales-Analytics
~~~

2. Install the dependencies:

~~~bash
pip install -r requirements.txt
~~~

3. Start the dashboard:

~~~bash
streamlit run app.py
~~~

The app downloads the selected dataset when needed and caches it for 24 hours. An internet connection is required for the initial download and after the cache expires.

## A few calculation notes

- UCI Online Retail sales are calculated as quantity multiplied by unit price.
- Global Superstore sales use the Sales field provided in that dataset.
- Returns and cancellations are excluded by default where the source provides the relevant information. The sidebar lets you change the returns setting.
- Customer counts and customer groupings use records with a customer ID.
- The RFM-style grouping is descriptive analysis, not a machine-learning prediction.
- Charts and totals respond to the filters selected in the dashboard.

## Project structure

~~~text
.
├── app.py
├── requirements.txt
└── README.md
~~~

## About the data

These public datasets are historical examples used for practice and analysis. They are not live sales records, and customer identifiers are dataset IDs rather than personal contact information.

**UCI dataset reference:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33.
