# Retail Operations Intelligence Dashboard

A modern Streamlit dashboard for retail operations, sales analytics, and inventory monitoring.

## Features

- Upload CSV or Excel sales/inventory data
- KPI cards: Total Revenue, Total Orders, Total Products, Low Stock Count, Average Order Value
- Inventory monitoring with low stock alerts and reorder guidance
- Sales analytics: daily trend, monthly revenue, top/worst products, category revenue
- Product operations insights: slow-moving inventory, declining sales, return risk
- Search/filter products and download filtered CSV reports
- Light/dark professional theme

## Requirements

- Python 3.10+
- streamlit
- pandas
- plotly
- openpyxl

## Install

```bash
python -m pip install -r [requirements.txt](http://_vscodecontentref_/0)

```

## Sample Data
Upload a CSV or Excel file using these columns:

- product_id
- product_name
- category
- stock
- sales
- revenue
- orders
- date
- Notes
The app validates required columns and date formats
Use the sidebar to load sample data, choose theme, set the stock threshold, and filter products
