"""
Synthetic E-commerce Data Generator
Generates realistic e-commerce datasets using faker and built-in Python modules.
"""

import os
import csv
import random
from datetime import datetime, timedelta
from faker import Faker

# Initialize Faker
fake = Faker()

# Set random seed for reproducibility
random.seed(42)
Faker.seed(42)

# Create data directory if it doesn't exist
os.makedirs('data', exist_ok=True)

# Constants
NUM_USERS = 50
NUM_PRODUCTS = 30
NUM_ORDERS = 100
NUM_REVIEWS = 60

# Product categories
CATEGORIES = ["Electronics", "Clothing", "Books", "Home", "Sports"]

print("=" * 60)
print("Generating Synthetic E-commerce Data")
print("=" * 60)
print(f"\nGenerating {NUM_USERS} users, {NUM_PRODUCTS} products, "
      f"{NUM_ORDERS} orders, and {NUM_REVIEWS} reviews...\n")

# ============================================================================
# 1. Generate users.csv
# ============================================================================
print("Generating users.csv...")
users_data = []
user_signup_dates = {}  # Store signup dates for later use

for user_id in range(1, NUM_USERS + 1):
    signup_date = fake.date_between(start_date='-2y', end_date='today')
    users_data.append({
        'user_id': user_id,
        'name': fake.name(),
        'email': fake.email(),
        'country': fake.country(),
        'signup_date': signup_date.strftime('%Y-%m-%d')
    })
    user_signup_dates[user_id] = signup_date

# Write users.csv
with open('data/users.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['user_id', 'name', 'email', 'country', 'signup_date'])
    writer.writeheader()
    writer.writerows(users_data)

print(f"✓ Created data/users.csv with {len(users_data)} rows")

# Get list of user IDs for foreign key relationships
user_ids = list(range(1, NUM_USERS + 1))

# ============================================================================
# 2. Generate products.csv
# ============================================================================
print("Generating products.csv...")
products_data = []
product_prices = {}  # Store prices for later use

for product_id in range(1, NUM_PRODUCTS + 1):
    price = round(random.uniform(10, 500), 2)
    products_data.append({
        'product_id': product_id,
        'name': fake.word().title() + ' ' + fake.word().title(),
        'category': random.choice(CATEGORIES),
        'price': price,
        'stock_quantity': random.randint(10, 200)
    })
    product_prices[product_id] = price

# Write products.csv
with open('data/products.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['product_id', 'name', 'category', 'price', 'stock_quantity'])
    writer.writeheader()
    writer.writerows(products_data)

print(f"✓ Created data/products.csv with {len(products_data)} rows")

# Get list of product IDs for foreign key relationships
product_ids = list(range(1, NUM_PRODUCTS + 1))

# ============================================================================
# 3. Generate orders.csv (initial - total_amount will be updated later)
# ============================================================================
print("Generating orders.csv...")
orders_data = []
order_ids = list(range(1, NUM_ORDERS + 1))

for order_id in order_ids:
    user_id = random.choice(user_ids)
    # Order date should be after user signup date and within past year
    user_signup = user_signup_dates[user_id]
    # Ensure order date is within past year
    one_year_ago = datetime.now().date() - timedelta(days=365)
    start_date = max(user_signup, one_year_ago)
    order_date = fake.date_between(start_date=start_date, end_date='today')
    
    orders_data.append({
        'order_id': order_id,
        'user_id': user_id,
        'order_date': order_date.strftime('%Y-%m-%d'),
        'total_amount': 0.0  # Will be calculated from order_items
    })

# ============================================================================
# 4. Generate order_items.csv
# ============================================================================
print("Generating order_items.csv...")
order_items_data = []
order_totals = {}  # Track total amount per order
order_item_id = 1

for order_id in order_ids:
    # Each order should have between 1 and 5 items
    num_items = random.randint(1, 5)
    
    for _ in range(num_items):
        product_id = random.choice(product_ids)
        quantity = random.randint(1, 3)
        price = product_prices[product_id]
        subtotal = round(price * quantity, 2)
        
        order_items_data.append({
            'order_item_id': order_item_id,
            'order_id': order_id,
            'product_id': product_id,
            'quantity': quantity,
            'subtotal': subtotal
        })
        
        # Update order total
        if order_id not in order_totals:
            order_totals[order_id] = 0.0
        order_totals[order_id] += subtotal
        
        order_item_id += 1

# Write order_items.csv
with open('data/order_items.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['order_item_id', 'order_id', 'product_id', 'quantity', 'subtotal'])
    writer.writeheader()
    writer.writerows(order_items_data)

print(f"✓ Created data/order_items.csv with {len(order_items_data)} rows")

# Update orders with calculated total amounts
for order in orders_data:
    order_id = order['order_id']
    order['total_amount'] = round(order_totals.get(order_id, 0.0), 2)

# Write orders.csv
with open('data/orders.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['order_id', 'user_id', 'order_date', 'total_amount'])
    writer.writeheader()
    writer.writerows(orders_data)

print(f"✓ Created data/orders.csv with {len(orders_data)} rows")

# ============================================================================
# 5. Generate reviews.csv
# ============================================================================
print("Generating reviews.csv...")
reviews_data = []

for review_id in range(1, NUM_REVIEWS + 1):
    product_id = random.choice(product_ids)
    user_id = random.choice(user_ids)
    rating = random.randint(1, 5)
    
    # Review date should be after user signup and within past year
    user_signup = user_signup_dates[user_id]
    one_year_ago = datetime.now().date() - timedelta(days=365)
    start_date = max(user_signup, one_year_ago)
    review_date = fake.date_between(start_date=start_date, end_date='today')
    
    # Use Faker for review text
    review_text = fake.text(max_nb_chars=200)
    
    reviews_data.append({
        'review_id': review_id,
        'product_id': product_id,
        'user_id': user_id,
        'rating': rating,
        'review_text': review_text,
        'review_date': review_date.strftime('%Y-%m-%d')
    })

# Write reviews.csv
with open('data/reviews.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['review_id', 'product_id', 'user_id', 'rating', 'review_text', 'review_date'])
    writer.writeheader()
    writer.writerows(reviews_data)

print(f"✓ Created data/reviews.csv with {len(reviews_data)} rows")

# ============================================================================
# Summary
# ============================================================================
print("\n" + "=" * 60)
print("Data Generation Complete!")
print("=" * 60)
print(f"\nGenerated files in 'data/' folder:")
print(f"  - users.csv: {NUM_USERS} rows")
print(f"  - products.csv: {NUM_PRODUCTS} rows")
print(f"  - orders.csv: {NUM_ORDERS} rows")
print(f"  - order_items.csv: {len(order_items_data)} rows")
print(f"  - reviews.csv: {NUM_REVIEWS} rows")
print("\nAll relationships have been maintained (foreign keys are valid).")
