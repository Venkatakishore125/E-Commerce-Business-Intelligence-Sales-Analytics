# E-Commerce Business Intelligence – Sales Analytics

An interactive sales analytics dashboard built with **Python, Streamlit, Pandas and Plotly**.

## Features
- Revenue, order, customer and average-order-value KPIs
- Interactive date, category, state and payment filters
- Monthly revenue trend
- Revenue by category, product, state and payment method
- Automatically generated business insights
- Filtered transaction table and CSV download

## Project structure
```
.
├── app.py
├── data/
│   └── ecommerce_sales.csv
├── requirements.txt
└── README.md
```

## Run locally
1. Clone this repository.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the dashboard:
   ```bash
   streamlit run app.py
   ```

## Dataset
The included 1,200-row CSV is **synthetic sample data** created for learning and demonstration. It does not represent real customers, orders, or company performance. Replace it with authorized real data before using the dashboard for business decisions.

## Deploy
Deploy on [Streamlit Community Cloud](https://share.streamlit.io/):
- Select this GitHub repository
- Choose branch `main`
- Set main file path to `app.py`
- Click **Deploy**
