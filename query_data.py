"""
E-commerce Data Analytics
Runs analytical SQL queries on the ecom.db SQLite database.
"""

import os
import sqlite3

DB_FILE = 'ecom.db'


def check_database_exists():
    """Check if the database file exists."""
    if not os.path.exists(DB_FILE):
        print(f"❌ Error: Database file '{DB_FILE}' not found.")
        print("   Please run 'load_to_sqlite.py' first to create the database.")
        return False
    return True


def print_table_header(title, width=80):
    """Print a formatted table header."""
    print("\n" + "=" * width)
    print(f"  {title}")
    print("=" * width)


def print_results(rows, column_names, column_widths=None):
    """
    Print query results in a formatted table.
    
    Args:
        rows: List of row tuples
        column_names: List of column header names
        column_widths: Optional list of column widths (auto-calculated if None)
    """
    if not rows:
        print("  No results found.")
        return
    
    # Calculate column widths if not provided
    if column_widths is None:
        column_widths = []
        for i, col_name in enumerate(column_names):
            max_width = len(col_name)
            for row in rows:
                if row[i] is not None:
                    max_width = max(max_width, len(str(row[i])))
            column_widths.append(max(max_width, 10))  # Minimum width of 10
    
    # Print header
    header = " | ".join(str(col_name).ljust(column_widths[i]) 
                        for i, col_name in enumerate(column_names))
    print(f"\n  {header}")
    print("  " + "-" * (sum(column_widths) + 3 * (len(column_names) - 1)))
    
    # Print rows
    for row in rows:
        row_str = " | ".join(str(row[i] if row[i] is not None else '').ljust(column_widths[i])
                            for i in range(len(column_names)))
        print(f"  {row_str}")


def query_top_customers(cursor):
    """
    Query 1: Top 10 Customers by Total Spend
    
    Joins: users, orders, order_items, products
    """
    query = """
        SELECT 
            u.name AS Customer_Name,
            u.email AS Email,
            COUNT(DISTINCT o.order_id) AS Total_Orders,
            ROUND(SUM(oi.quantity * p.price), 2) AS Total_Spent
        FROM 
            users u
        INNER JOIN 
            orders o ON u.user_id = o.user_id
        INNER JOIN 
            order_items oi ON o.order_id = oi.order_id
        INNER JOIN 
            products p ON oi.product_id = p.product_id
        GROUP BY 
            u.user_id, u.name, u.email
        ORDER BY 
            Total_Spent DESC
        LIMIT 10
    """
    
    cursor.execute(query)
    rows = cursor.fetchall()
    
    print_table_header("Top 10 Customers by Total Spend")
    print_results(rows, 
                  ["Customer Name", "Email", "Total Orders", "Total Spent"],
                  [25, 30, 15, 15])


def query_product_ratings(cursor):
    """
    Query 2: Product Ratings Summary
    
    Joins: products, reviews
    """
    query = """
        SELECT 
            p.name AS Product_Name,
            p.category AS Category,
            ROUND(AVG(r.rating), 2) AS Average_Rating,
            COUNT(r.review_id) AS Total_Reviews
        FROM 
            products p
        LEFT JOIN 
            reviews r ON p.product_id = r.product_id
        GROUP BY 
            p.product_id, p.name, p.category
        HAVING 
            Total_Reviews > 0
        ORDER BY 
            Average_Rating DESC, Total_Reviews DESC
        LIMIT 10
    """
    
    cursor.execute(query)
    rows = cursor.fetchall()
    
    print_table_header("Top 10 Products by Average Rating")
    print_results(rows,
                  ["Product Name", "Category", "Avg Rating", "Total Reviews"],
                  [30, 15, 12, 15])


def main():
    """Main function to execute all analytical queries."""
    print("=" * 80)
    print("  E-commerce Data Analytics")
    print("=" * 80)
    
    # Check if database exists
    if not check_database_exists():
        return
    
    # Connect to database
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        cursor = conn.cursor()
        
        print(f"\n✓ Connected to database: {DB_FILE}\n")
        
        # Execute Query 1: Top 10 Customers by Total Spend
        query_top_customers(cursor)
        
        # Execute Query 2: Product Ratings Summary
        query_product_ratings(cursor)
        
        print("\n" + "=" * 80)
        print("  Analytics Complete")
        print("=" * 80 + "\n")
        
    except sqlite3.Error as e:
        print(f"\n❌ Database Error: {e}")
    except Exception as e:
        print(f"\n❌ Error: {e}")
    finally:
        if conn:
            conn.close()


if __name__ == '__main__':
    main()

