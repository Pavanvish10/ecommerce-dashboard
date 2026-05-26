import random
from datetime import datetime, timedelta

import pandas as pd


def create_sample_dataset(rows=500, output_csv='sample_retail_dataset.csv', output_excel='sample_retail_dataset.xlsx'):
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

    df = pd.DataFrame(rows_data)
    df.to_csv(output_csv, index=False)
    df.to_excel(output_excel, index=False, engine='openpyxl')
    return df


if __name__ == '__main__':
    print('Generating sample dataset...')
    dataset = create_sample_dataset()
    print('Generated sample dataset with', len(dataset), 'rows')
    print('Saved to sample_retail_dataset.csv and sample_retail_dataset.xlsx')
