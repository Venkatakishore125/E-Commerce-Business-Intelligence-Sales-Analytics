# E-Commerce Business Intelligence – Sales Analytics

This project is a small sales analysis dashboard built with Python. It uses transaction records from the UCI Online Retail dataset to explore sales over time, product performance, country-level sales and repeat customer activity.

I built it as a practical way to work through a business dataset: clean the records, calculate a few useful measures, and make the results easy to explore.

## Live dashboard

**[Open the live E-Commerce Business Intelligence Dashboard](https://venkatakishore125-e-commerce-business-intelligence-s-app-gtfaad.streamlit.app/)**

## What the dashboard covers

- Sales, invoice count, customer count and units sold
- Filters for invoice date, country and returns
- Monthly sales trend
- Countries with the highest recorded sales
- Products ranked by sales and quantity
- A simple RFM-style customer grouping
- A table of filtered transaction lines with CSV export

## Dataset

The dashboard supports two data sources:

1. **UCI Online Retail** — the original UK historical transaction dataset.
2. **Global Superstore** — a separate community-published global retail dataset, including all countries available in the source file.

**UCI Online Retail**
- 541,909 transaction-line records in the published dataset
- Historical records dated 1 December 2010 to 9 December 2011
- Includes invoice number, product code, description, quantity, invoice date, unit price, customer ID and country
- Source currency: British pounds (GBP)

**Global Superstore**
- Loaded from the community-hosted [Global Superstore dataset repository](https://github.com/abhiverma9756/Global_Superstore_dataset)
- Includes country, order, customer, product, sales, profit and shipping fields; the dashboard uses all countries present in the source file
- Source currency: US dollars (USD)
- Historical sample data, not live business data

Both datasets are converted to INR for display using indicative rates (GBP ₹118.05456 and USD ₹92.30, reference 18 Dec 2026). These are display conversions, not the datasets' original accounting currencies. The UCI Online Retail dataset is licensed under **CC BY 4.0**; check the Global Superstore repository for its own dataset terms.

Both sources contain historical sample transactions for learning and analysis. They are not live data and do not belong to a business operated by me. Customer identifiers are dataset IDs, not contact details.

**Dataset citation:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33.

## Run it locally

Use Python 3.10 or newer.

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app retrieves the selected dataset from UCI or the community-hosted Global Superstore CSV and caches it for 24 hours. An internet connection is required for the initial load and whenever the cache expires.

## Deploy with Streamlit Community Cloud

1. Open Streamlit Community Cloud and sign in.
2. Choose **New app**.
3. Select this repository and the `main` branch.
4. Set the main file path to `app.py`.
5. Deploy.

## Notes on the calculations

- UCI sales are calculated as `Quantity × UnitPrice`; Global Superstore sales use the source `Sales` field.
- Returns and cancellations are excluded by default. Use the sidebar option to include them.
- Customer counts and customer grouping use records with a CustomerID.
- The customer grouping is a simple RFM-style analysis, not a predictive model.
- Results change when the date, country or returns filters change.

## Project structure

```text
.
├── app.py
├── requirements.txt
└── README.md
```
