"""
SQLite Database Loader
Loads CSV files from data/ folder into an SQLite database.
"""

import os
import csv
import sqlite3

# Database file name
DB_FILE = 'ecom.db'

# CSV files to load
CSV_FILES = [
    'users.csv',
    'products.csv',
    'orders.csv',
    'order_items.csv',
    'reviews.csv'
]

# Table schemas
TABLE_SCHEMAS = {
    'users': """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            name TEXT,
            email TEXT,
            country TEXT,
            signup_date TEXT
        )
    """,
    'products': """
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY,
            name TEXT,
            category TEXT,
            price REAL,
            stock_quantity INTEGER
        )
    """,
    'orders': """
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            user_id INTEGER,
            order_date TEXT,
            total_amount REAL
        )
    """,
    'order_items': """
        CREATE TABLE IF NOT EXISTS order_items (
            order_item_id INTEGER PRIMARY KEY,
            order_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            subtotal REAL
        )
    """,
    'reviews': """
        CREATE TABLE IF NOT EXISTS reviews (
            review_id INTEGER PRIMARY KEY,
            product_id INTEGER,
            user_id INTEGER,
            rating INTEGER,
            review_text TEXT,
            review_date TEXT
        )
    """
}

# Map CSV filenames to table names
CSV_TO_TABLE = {
    'users.csv': 'users',
    'products.csv': 'products',
    'orders.csv': 'orders',
    'order_items.csv': 'order_items',
    'reviews.csv': 'reviews'
}


def drop_table_if_exists(cursor, table_name):
    """Drop table if it exists."""
    cursor.execute(f"DROP TABLE IF EXISTS {table_name}")


def create_table(cursor, table_name):
    """Create table with the specified schema."""
    if table_name in TABLE_SCHEMAS:
        cursor.execute(TABLE_SCHEMAS[table_name])


def load_csv_to_table(cursor, csv_file_path, table_name):
    """
    Load data from CSV file into SQLite table.
    
    Args:
        cursor: SQLite cursor object
        csv_file_path: Path to the CSV file
        table_name: Name of the target table
    """
    if not os.path.exists(csv_file_path):
        print(f"⚠️  Warning: {csv_file_path} not found. Skipping...")
        return 0
    
    # Read CSV file and get column names
    with open(csv_file_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames
        
        if not columns:
            print(f"⚠️  Warning: {csv_file_path} has no columns. Skipping...")
            return 0
        
        # Prepare insert statement
        placeholders = ','.join(['?' for _ in columns])
        column_names = ','.join(columns)
        insert_sql = f"INSERT INTO {table_name} ({column_names}) VALUES ({placeholders})"
        
        # Insert rows
        row_count = 0
        for row in reader:
            values = [row[col] for col in columns]
            cursor.execute(insert_sql, values)
            row_count += 1
    
    return row_count


def main():
    """Main function to load all CSV files into SQLite database."""
    print("=" * 60)
    print("Loading CSV files into SQLite database")
    print("=" * 60)
    print(f"\nDatabase: {DB_FILE}\n")
    
    # Connect to SQLite database (creates if doesn't exist)
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    try:
        # Process each CSV file
        for csv_file in CSV_FILES:
            table_name = CSV_TO_TABLE.get(csv_file)
            
            if not table_name:
                print(f"⚠️  Warning: No table mapping for {csv_file}. Skipping...")
                continue
            
            csv_path = os.path.join('data', csv_file)
            
            print(f"Processing {csv_file} -> {table_name}...")
            
            # Drop existing table if it exists
            drop_table_if_exists(cursor, table_name)
            
            # Create table with schema
            create_table(cursor, table_name)
            
            # Load data from CSV
            row_count = load_csv_to_table(cursor, csv_path, table_name)
            
            # Commit changes for this table
            conn.commit()
            
            if row_count > 0:
                print(f"✅ Loaded {row_count} rows into {table_name}\n")
            else:
                print(f"⚠️  No rows loaded into {table_name}\n")
        
        print("=" * 60)
        print("✅ All CSV files have been successfully loaded into ecom.db")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        conn.rollback()
        raise
    
    finally:
        conn.close()


if __name__ == '__main__':
    main()

