from database import fetch_all


# ================= LOW STOCK =================

def low_stock_report():
    rows = fetch_all(
        """
        SELECT product_id,
               name,
               stock_qty,
               reorder_level
        FROM inventory_products
        WHERE stock_qty <= reorder_level
        ORDER BY stock_qty, name
        """
    )

    print("\n========== LOW STOCK PRODUCTS ==========")

    if not rows:
        print("No low-stock products.")
        return

    for row in rows:
        print(
            f"ID: {row['product_id']} | "
            f"{row['name']} | "
            f"Stock: {row['stock_qty']} | "
            f"Reorder Level: {row['reorder_level']}"
        )


# ================= DAILY SALES =================

def daily_sales_report():
    rows = fetch_all(
        """
        SELECT
            DATE(bill_date) AS sale_date,
            COUNT(*) AS bill_count,
            SUM(subtotal) AS subtotal,
            SUM(discount) AS discount,
            SUM(total) AS total
        FROM sales_bills
        GROUP BY DATE(bill_date)
        ORDER BY sale_date DESC
        """
    )

    print("\n========== DAILY SALES ==========")

    if not rows:
        print("No sales found.")
        return

    print(
        f"{'Date':12}"
        f"{'Bills':8}"
        f"{'Subtotal':14}"
        f"{'Discount':14}"
        f"{'Total':14}"
    )

    print("-" * 62)

    for row in rows:
        print(
            f"{str(row['sale_date']):12}"
            f"{row['bill_count']:8}"
            f"{float(row['subtotal']):14.2f}"
            f"{float(row['discount']):14.2f}"
            f"{float(row['total']):14.2f}"
        )


# ================= TOP 5 PRODUCTS =================

def top_selling_products():
    rows = fetch_all(
        """
        SELECT
            p.product_id,
            p.name,
            SUM(si.qty) AS total_qty,
            SUM(si.line_total) AS total_sales
        FROM sales_items si
        JOIN inventory_products p
            ON si.product_id = p.product_id
        GROUP BY p.product_id, p.name
        ORDER BY total_qty DESC
        LIMIT 5
        """
    )

    print("\n========== TOP 5 SELLING PRODUCTS ==========")

    if not rows:
        print("No sales found.")
        return

    print(
        f"{'ID':<6}"
        f"{'Product':<25}"
        f"{'Qty Sold':>10}"
        f"{'Sales':>12}"
    )

    print("-" * 53)

    for row in rows:
        print(
            f"{row['product_id']:<6}"
            f"{row['name'][:25]:<25}"
            f"{row['total_qty']:>10}"
            f"{float(row['total_sales']):>12.2f}"
        )
# ================= REPORTS MENU =================

def reports_menu():

    while True:

        print("""
========== REPORTS ==========

1. Low-stock products
2. Daily sales
3. Top 5 selling products
0. Back

==============================
""")

        choice = input("Choice: ").strip()

        if choice == "1":
            low_stock_report()

        elif choice == "2":
            daily_sales_report()

        elif choice == "3":
            top_selling_products()

        elif choice == "0":
            return

        else:
            print("Invalid choice.")