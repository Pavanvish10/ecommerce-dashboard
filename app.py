import io
from datetime import datetime, timedelta

import pandas as pd
import plotly.express as px
import streamlit as st

REQUIRED_COLUMNS = [
	"product_id",
	"product_name",
	"category",
	"stock",
	"sales",
	"revenue",
	"orders",
	"date",
]


def format_currency(amount):
	return f"${amount:,.2f}"


def load_dataset(uploaded_file):
	try:
		if uploaded_file.name.lower().endswith(".csv"):
			df = pd.read_csv(uploaded_file)
		elif uploaded_file.name.lower().endswith(('.xls', '.xlsx')):
			df = pd.read_excel(uploaded_file, engine='openpyxl')
		else:
			raise ValueError("Unsupported file type. Upload CSV or Excel.")
	except Exception as exc:
		raise ValueError(f"Unable to read file: {exc}") from exc

	df.columns = df.columns.str.strip().str.lower()
	missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
	if missing:
		raise ValueError(f"Missing required columns: {', '.join(missing)}")

	df = df.copy()
	df['date'] = pd.to_datetime(df['date'], errors='coerce')
	if df['date'].isna().any():
		raise ValueError("One or more dates could not be parsed. Use YYYY-MM-DD format.")

	numeric_cols = ['stock', 'sales', 'revenue', 'orders']
	for col in numeric_cols:
		df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
	return df


def compute_kpis(df, low_stock_threshold):
	total_revenue = df['revenue'].sum()
	total_orders = int(df['orders'].sum())
	total_products = df['product_id'].nunique()
	low_stock = int((df['stock'] < low_stock_threshold).sum())
	average_order_value = total_revenue / total_orders if total_orders else 0.0
	return {
		'total_revenue': total_revenue,
		'total_orders': total_orders,
		'total_products': total_products,
		'low_stock': low_stock,
		'average_order_value': average_order_value,
	}


def inventory_insights(df, low_stock_threshold):
	low_stock_products = df[df['stock'] < low_stock_threshold].copy()
	low_stock_products['reorder_quantity'] = low_stock_threshold * 2 - low_stock_products['stock']
	low_stock_products['reorder_quantity'] = low_stock_products['reorder_quantity'].clip(lower=1)

	slow_moving = df.copy()
	slow_moving['stock_to_sales'] = slow_moving['stock'] / (slow_moving['sales'] + 1)
	slow_moving = slow_moving.sort_values('stock_to_sales', ascending=False).head(10)

	today = df['date'].max()
	cutoff_recent = today - timedelta(days=30)
	cutoff_previous = today - timedelta(days=60)
	recent = df[df['date'] >= cutoff_recent]
	previous = df[(df['date'] >= cutoff_previous) & (df['date'] < cutoff_recent)]
	recent_sales = recent.groupby('product_id')['revenue'].sum()
	previous_sales = previous.groupby('product_id')['revenue'].sum()
	declining_sales = (recent_sales - previous_sales).sort_values().head(10).reset_index()
	declining_sales = declining_sales.merge(df[['product_id', 'product_name', 'category']].drop_duplicates(), on='product_id', how='left')
	declining_sales['change'] = declining_sales['revenue'] - previous_sales.reindex(declining_sales['product_id']).fillna(0).values

	avg_order_value = df.assign(avg_order_value=lambda x: x['revenue'] / x['orders'].replace(0, 1))
	avg_order_value['risk_score'] = 1 - (avg_order_value['avg_order_value'] / avg_order_value['avg_order_value'].max())
	high_return_risk = avg_order_value.sort_values('risk_score', ascending=False).head(10)
	high_return_risk = high_return_risk[['product_id', 'product_name', 'category', 'stock', 'orders', 'revenue', 'avg_order_value', 'risk_score']]

	health_score = int(
		max(0, min(100,
				80
				- (low_stock_products.shape[0] / max(df.shape[0], 1)) * 100
				- (slow_moving.shape[0] / max(df.shape[0], 1)) * 20
		))
	)

	return {
		'low_stock_products': low_stock_products,
		'slow_moving': slow_moving,
		'declining_sales': declining_sales,
		'high_return_risk': high_return_risk,
		'inventory_health_score': health_score,
	}


# ...existing code...
def build_charts(df):
    daily_sales = df.groupby('date', as_index=False)['revenue'].sum()
    monthly_revenue = df.resample('ME', on='date')['revenue'].sum().reset_index()
    category_revenue = df.groupby('category', as_index=False)['revenue'].sum().sort_values('revenue', ascending=False)
    top_products = df.groupby(['product_id', 'product_name'], as_index=False)['revenue'].sum().sort_values('revenue', ascending=False).head(10)
    worst_products = df.groupby(['product_id', 'product_name'], as_index=False)['revenue'].sum().sort_values('revenue', ascending=True).head(10)
    return {
        'daily_sales': daily_sales,
        'monthly_revenue': monthly_revenue,
        'category_revenue': category_revenue,
        'top_products': top_products,
        'worst_products': worst_products,
    }
# ...existing code...


def filter_dataframe(df, product_search, selected_category):
	filtered = df.copy()
	if selected_category and selected_category != 'All Categories':
		filtered = filtered[filtered['category'] == selected_category]
	if product_search:
		filtered = filtered[filtered['product_name'].str.contains(product_search, case=False, na=False)]
	return filtered


def create_download_link(df):
	csv_buffer = io.StringIO()
	df.to_csv(csv_buffer, index=False)
	return csv_buffer.getvalue().encode('utf-8')


def render_theme(theme_choice):
	if theme_choice == 'Professional Dark':
		st.markdown(
			"""
			<style>
			.reportview-container, .main, .block-container {background-color: #0e1117; color: #e7e6e6;}
			.stSidebar {background-color:#111827;}
			.stButton>button, .stDownloadButton>button {background-color:#2563eb; color:#fff;}
			.stMetricLabel, .stMetricValue {color:#f8fafc;}
			</style>
			""",
			unsafe_allow_html=True,
		)


def render_header():
	st.title('Retail Operations Intelligence Dashboard')
	st.markdown(
		'A modern product operations dashboard for retail analytics, inventory health, and sales performance.'
	)


def create_sample_dataset(rows=350):
	import random

	categories = ['Home', 'Beauty', 'Electronics', 'Apparel', 'Toys', 'Grocery']
	products = [
		'Smart Speaker', 'Running Shoes', 'Coffee Grinder', 'Wireless Charger', 'Organic Shampoo',
		'LED Desk Lamp', 'Gaming Mouse', 'Yoga Mat', 'Kitchen Knife Set', 'Bluetooth Headphones',
		'Travel Backpack', 'Pet Treats', 'Desk Organizer', 'Water Bottle', 'Air Purifier'
	]

	rows_data = []
	start_date = datetime.now() - timedelta(days=180)
	for i in range(rows):
		date = start_date + timedelta(days=random.randint(0, 179))
		product = random.choice(products)
		category = random.choice(categories)
		stock = random.randint(0, 250)
		orders = random.randint(1, 40)
		revenue = round(orders * random.uniform(18.0, 145.0), 2)
		sales = int(revenue / random.uniform(12.0, 60.0))
		rows_data.append({
			'product_id': f'P{1000 + (i % len(products))}',
			'product_name': product,
			'category': category,
			'stock': stock,
			'sales': sales,
			'revenue': revenue,
			'orders': orders,
			'date': date.strftime('%Y-%m-%d'),
		})
	return pd.DataFrame(rows_data)


def main():
	st.set_page_config(
		page_title='Retail Operations Intelligence Dashboard',
		layout='wide',
		initial_sidebar_state='expanded',
	)
	render_header()

	with st.sidebar:
		st.header('Dataset & Filters')
		uploaded_file = st.file_uploader('Upload sales or inventory file', type=['csv', 'xlsx'])
		sample_mode = st.button('Load sample dataset')
		stock_threshold = st.slider('Stock threshold for low stock', min_value=1, max_value=100, value=25)
		theme_choice = st.selectbox('Theme', ['Professional Light', 'Professional Dark'])
		st.markdown('---')
		st.subheader('Search & Category')
		product_search = st.text_input('Search products')
		category_options = ['All Categories']
		category_options.extend(sorted({}) if uploaded_file is None else [])

	if theme_choice == 'Professional Dark':
		render_theme(theme_choice)

	if uploaded_file is not None:
		try:
			df = load_dataset(uploaded_file)
		except ValueError as exc:
			st.error(str(exc))
			st.stop()
	elif sample_mode:
		df = create_sample_dataset()
		st.success('Sample dataset loaded. Use filters and visualizations to explore product operations.')
	else:
		st.info('Upload a CSV/Excel dataset or click "Load sample dataset" to start.')
		st.stop()

	categories = ['All Categories'] + sorted(df['category'].dropna().unique())
	selected_category = st.sidebar.selectbox('Product category', categories)

	filtered_df = filter_dataframe(df, product_search, selected_category)
	filtered_df['avg_order_value'] = filtered_df.apply(lambda row: row['revenue'] / row['orders'] if row['orders'] else 0, axis=1)

	kpis = compute_kpis(filtered_df, stock_threshold)
	insights = inventory_insights(filtered_df, stock_threshold)
	charts = build_charts(filtered_df)

	kpi_col1, kpi_col2, kpi_col3, kpi_col4, kpi_col5 = st.columns(5)
	kpi_col1.metric('Total Revenue', format_currency(kpis['total_revenue']))
	kpi_col2.metric('Total Orders', f"{kpis['total_orders']:,}")
	kpi_col3.metric('Total Products', f"{kpis['total_products']:,}")
	kpi_col4.metric('Low Stock Count', f"{kpis['low_stock']:,}")
	kpi_col5.metric('Average Order Value', format_currency(kpis['average_order_value']))

	st.markdown('## Inventory Monitoring')
	st.markdown('Track products that require restocking, stock risk, and operational readiness.')

	inv_col1, inv_col2 = st.columns([2, 1])
	with inv_col1:
		fig_low_stock = px.bar(
			insights['low_stock_products'].sort_values('stock'),
			x='product_name', y='stock', color='category', title='Low Stock Products',
			labels={'product_name': 'Product', 'stock': 'Stock Level'},
		)
		fig_low_stock.update_layout(xaxis_tickangle=-45)
		st.plotly_chart(fig_low_stock, use_container_width=True)
	with inv_col2:
		st.metric('Inventory Health Score', f"{insights['inventory_health_score']} / 100")
		st.write('##### Reorder Alerts')
		st.dataframe(insights['low_stock_products'][['product_name', 'category', 'stock', 'reorder_quantity']].rename(
			columns={'product_name': 'Product', 'stock': 'Stock', 'reorder_quantity': 'Reorder Qty'}
		).reset_index(drop=True))

	st.markdown('## Sales Analytics')
	sales_tab1, sales_tab2 = st.tabs(['Performance', 'Category & Products'])
	with sales_tab1:
		st.plotly_chart(
			px.line(charts['daily_sales'], x='date', y='revenue', title='Daily Revenue Trend', labels={'date': 'Date', 'revenue': 'Revenue'}),
			use_container_width=True,
		)
		st.plotly_chart(
			px.bar(charts['monthly_revenue'], x='date', y='revenue', title='Monthly Revenue', labels={'date': 'Month', 'revenue': 'Revenue'}),
			use_container_width=True,
		)
	with sales_tab2:
		col1, col2 = st.columns(2)
		with col1:
			st.plotly_chart(
				px.bar(charts['top_products'], x='product_name', y='revenue', title='Top-Selling Products', labels={'product_name': 'Product', 'revenue': 'Revenue'}),
				use_container_width=True,
			)
		with col2:
			st.plotly_chart(
				px.bar(charts['worst_products'], x='product_name', y='revenue', title='Worst-Performing Products', labels={'product_name': 'Product', 'revenue': 'Revenue'}),
				use_container_width=True,
			)
		st.plotly_chart(
			px.pie(charts['category_revenue'], names='category', values='revenue', title='Category Revenue Share'),
			use_container_width=True,
		)

	st.markdown('## Product Operations Insights')
	insight_tab1, insight_tab2, insight_tab3 = st.tabs(['Slow-Moving', 'Declining Sales', 'Return Risk'])
	with insight_tab1:
		st.write('Products with high inventory relative to sales velocity.')
		st.dataframe(insights['slow_moving'][['product_name', 'category', 'stock', 'sales', 'stock_to_sales']].rename(
			columns={'product_name': 'Product', 'stock_to_sales': 'Stock/Sales Ratio'}
		).reset_index(drop=True))
	with insight_tab2:
		st.write('Products with falling sales compared to the prior 30-day interval.')
		st.dataframe(insights['declining_sales'][['product_name', 'category', 'revenue']].rename(
			columns={'product_name': 'Product', 'revenue': 'Recent Revenue'}
		).reset_index(drop=True))
	with insight_tab3:
		st.write('Products with low average order value and potential risk for returns.')
		st.dataframe(insights['high_return_risk'].rename(
			columns={
				'product_name': 'Product',
				'avg_order_value': 'Avg Order Value',
				'risk_score': 'Return Risk Score',
			}
		).reset_index(drop=True))

	st.markdown('## Product Search & Export')
	st.write('Refine the product list and export the current view for reporting or operations handoff.')
	st.dataframe(filtered_df[['product_id', 'product_name', 'category', 'stock', 'sales', 'revenue', 'orders', 'date']].sort_values('date', ascending=False).reset_index(drop=True))

	csv_data = create_download_link(filtered_df)
	st.download_button('Download filtered report as CSV', csv_data, file_name='retail_operations_report.csv', mime='text/csv')


if __name__ == '__main__':
	main()
