# E-Commerce Business Intelligence – Sales Analytics

This project is a small sales analysis dashboard built with Python. It uses transaction records from the UCI Online Retail dataset to explore sales over time, product performance, country-level sales and repeat customer activity.

I built it as a practical way to work through a business dataset: clean the records, calculate a few useful measures, and make the results easy to explore.

## What the dashboard covers

- Sales, invoice count, customer count and units sold
- Filters for invoice date, country and returns
- Monthly sales trend
- Countries with the highest recorded sales
- Products ranked by sales and quantity
- A simple RFM-style customer grouping
- A table of filtered transaction lines with CSV export

## Dataset

The dashboard uses the **Online Retail** dataset from the UCI Machine Learning Repository.

- 541,909 transaction-line records in the published dataset
- Historical records dated 1 December 2010 to 9 December 2011
- Includes invoice number, product code, description, quantity, invoice date, unit price, customer ID and country
- The source values are in British pounds (GBP). Dashboard sales figures are converted to INR using an indicative GBP/INR rate (₹118.05456 per £1, reference 18 Dec 2026); this is a display conversion, not the retailer's original accounting currency.
- Licensed under **CC BY 4.0**

This is real historical transaction data published for research and learning. It is not live data, and it does not belong to a business operated by me. Customer IDs are dataset identifiers; the file does not provide customer names or contact details.

**Dataset citation:** Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33.

## Run it locally

Use Python 3.10 or newer.

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app retrieves the dataset from UCI when it starts and caches it for 24 hours. An internet connection is required for the initial load and whenever the cache expires.

## Deploy with Streamlit Community Cloud

1. Open Streamlit Community Cloud and sign in.
2. Choose **New app**.
3. Select this repository and the `main` branch.
4. Set the main file path to `app.py`.
5. Deploy.

## Notes on the calculations

- Sales are calculated as `Quantity × UnitPrice`.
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
