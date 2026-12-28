# Sales BI Dashboard

A Python-based Sales Business Intelligence dashboard scaffold for exploring sales performance and presenting business insights.

## Technology stack

- Python 3.12
- Streamlit
- Pandas and NumPy
- Plotly
- Excel support with openpyxl and XlsxWriter
- Report generation with ReportLab
- SQLAlchemy and python-dotenv for planned data integrations

## Project structure

```text
sales-bi-dashboard/
├── app.py
├── requirements.txt
├── README.md
├── .streamlit/
│   └── config.toml
├── assets/
│   └── Kodekrib.jpg
├── data/
│   └── sales_data.xlsx
├── reports/
└── src/
    ├── __init__.py
    ├── data_loader.py
    ├── analytics.py
    └── charts.py
```

## Python environment setup

From this project directory, activate the existing virtual environment:

```bash
source ../../venv/bin/activate
```

Install the project dependencies when needed:

```bash
pip install -r requirements.txt
```

## Launch the dashboard

```bash
streamlit run app.py
```

## Dashboard features

- Date, region, category, and payment method filters
- Responsive dashboard layout with a one-click filter reset
- Color-coded KPI cards with prior-period comparisons when available
- Revenue, order, profit, and customer KPI summaries
- Six charts arranged in two responsive rows, including sales trend, category mix, regional and product rankings, order status, and payment method
- Interactive chart selections that narrow the recent-sales table
- Order status breakdown, recent transactions, and data-driven key insights
- CSV download for the currently filtered transactions


## Synthetic dataset

`data/sales_data.xlsx` and `data/sales_data.csv` contain deterministic synthetic Nigerian retail transactions for dashboard development, testing, and demonstration. They are not actual company sales data and are not official Nigerian retail statistics. Pending and cancelled transactions have zero recognised revenue, cost, and profit; only completed orders contribute recognised sales.

Dataset summary (seeded generation):

- Transactions: 12,160
- Date coverage: January 2024 to December 2026
- Unique customers: 1,995
- Unique products: 38
- Categories: Electronics, Fashion, Home & Living, Health & Beauty, Food & Beverages, and Office Supplies
- Regions: 20 Nigerian states and Abuja (FCT)
- Order statuses: Completed, Pending, and Cancelled
- Monetary values: Nigerian Naira (NGN)
- Excel worksheets: `Sales` and `Data Dictionary`
