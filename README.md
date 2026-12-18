# E-Commerce Business Intelligence – Sales Analytics

An interactive **Streamlit** dashboard built with Python, Pandas and Plotly using a published real-world transaction dataset.

## Data source (not synthetic)
This project loads the **Online Retail** dataset directly from the UCI Machine Learning Repository using `ucimlrepo` (dataset ID: 352).

- 541,909 transaction-line records
- Historical transactions from 1 December 2010 to 9 December 2011
- UK-based non-store online retailer
- Includes invoice, product, quantity, invoice date, unit price, customer ID and country
- Currency: GBP (£)
- License: Creative Commons Attribution 4.0 (CC BY 4.0)

**Important:** These are historical third-party research records, not live transactions from your own business and not a current customer database. Customer IDs are dataset identifiers, not names or contact details.

Citation: Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33.

## Dashboard features
- Net sales, invoice count, identified customer count and units sold
- Date, country and returns/cancellations filters
- Monthly sales trends
- Sales by country and top products
- RFM-style customer segmentation
- Transaction table and filtered CSV export

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

The app downloads the dataset from UCI on first load and caches it for 24 hours. Internet access is required.

## Deploy on Streamlit Community Cloud
- Repository: `Venkatakishore125/E-Commerce-Business-Intelligence-Sales-Analytics`
- Branch: `main`
- Main file: `app.py`
- Dependencies are listed in `requirements.txt`

## Data handling
The dashboard excludes cancellations/returns by default. Enable the sidebar option to include them. Sales are calculated as quantity × unit price; values are in GBP, not INR. Customer metrics exclude rows with missing CustomerID.
