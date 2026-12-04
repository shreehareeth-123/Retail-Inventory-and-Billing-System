from decimal import Decimal

import mysql.connector

from common_utils import (
    get_non_negative_int,
    get_password,
    get_positive_int,
    get_price,
    get_text,
    hash_password,
    print_table,
    show_cart,
    verify_password,
)

from database import (
    execute,
    execute_transaction,
    fetch_all,
    fetch_one,
    rollback_transaction,
    start_transaction,
    commit_transaction,
)


DISCOUNT_LIMIT = Decimal("2000.00")
DISCOUNT_PERCENT = Decimal("0.05")


# ================= LOGIN =================

def authenticate(username, password):
    user = fetch_one(
        """
        SELECT user_id, username, password_hash, role
        FROM app_users
        WHERE username = %s
        """,
        (username,),
    )

    if user and verify_password(password, user["password_hash"]):
        return user

    return None


# ================= CREATE USER =================

def create_user(username, password, role):
    try:
        execute(
            """
            INSERT INTO app_users
            (username, password_hash, role)
            VALUES (%s, %s, %s)
            """,
            (username, hash_password(password), role),
        )

        print("User created successfully.")

    except mysql.connector.IntegrityError:
        print("Username already exists.")

    except mysql.connector.Error as error:
        print("Could not create user.")
        print("Reason:", error.msg)


# ================= FIRST ADMIN =================

def ensure_first_admin():
    row = fetch_one(
        "SELECT COUNT(*) AS user_count FROM app_users"
    )

    if row["user_count"] == 0:
        print("\nNo user found. Create the first ADMIN account.")

        username = get_text("Username: ", 30)
        password = get_password("Password: ")

        create_user(username, password, "ADMIN")

        print("First ADMIN account created.")


# ================= CREATE USER MENU =================

def create_user_menu():
    username = get_text("Username: ", 30)
    password = get_password("Password: ")

    while True:
        role = input("Role (ADMIN/CASHIER): ").strip().upper()

        if role in ("ADMIN", "CASHIER"):
            break

        print("Enter ADMIN or CASHIER.")

    create_user(username, password, role)


# ================= ADD PRODUCT =================

def add_product():
    name = get_text("Product name: ", 100)
    price = get_price("Price: ")
    stock = get_non_negative_int("Stock quantity: ")
    reorder = get_non_negative_int("Reorder level: ")

    try:
        execute(
            """
            INSERT INTO inventory_products
            (name, price, stock_qty, reorder_level)
            VALUES (%s, %s, %s, %s)
            """,
            (name, price, stock, reorder),
        )

        print("Product added successfully.")

    except mysql.connector.Error as error:
        print("Could not add product.")
        print("Reason:", error.msg)


# ================= VIEW PRODUCTS =================

def view_products():
    print("\n========== VIEW PRODUCTS ==========")
    print("1. Active products")
    print("2. All products")
    print("0. Back")

    choice = input("Choice: ").strip()

    if choice == "1":
        rows = fetch_all(
            """
            SELECT product_id,
                   name,
                   price,
                   stock_qty,
                   reorder_level,
                   is_active
            FROM inventory_products
            WHERE is_active = 1
            ORDER BY product_id
            """
        )

    elif choice == "2":
        rows = fetch_all(
            """
            SELECT product_id,
                   name,
                   price,
                   stock_qty,
                   reorder_level,
                   is_active
            FROM inventory_products
            ORDER BY product_id
            """
        )

    elif choice == "0":
        return

    else:
        print("Invalid choice.")
        return

    print_table(
        rows,
        [
            ("product_id", "ID"),
            ("name", "Product"),
            ("price", "Price"),
            ("stock_qty", "Stock"),
            ("reorder_level", "Reorder"),
            ("is_active", "Active"),
        ],
    )


# ================= SEARCH PRODUCT =================

def search_product():
    name = get_text("Search name: ", 100)

    rows = fetch_all(
        """
        SELECT product_id,
               name,
               price,
               stock_qty,
               reorder_level,
               is_active
        FROM inventory_products
        WHERE name LIKE %s
        ORDER BY name
        """,
        (f"%{name}%",),
    )

    print_table(
        rows,
        [
            ("product_id", "ID"),
            ("name", "Product"),
            ("price", "Price"),
            ("stock_qty", "Stock"),
            ("reorder_level", "Reorder"),
            ("is_active", "Active"),
        ],
    )


# ================= UPDATE PRICE =================

def update_price():
    product_id = get_positive_int("Product ID: ")

    product = fetch_one(
        """
        SELECT product_id
        FROM inventory_products
        WHERE product_id = %s
        """,
        (product_id,),
    )

    if not product:
        print("Product not found.")
        return

    price = get_price("New price: ")

    try:
        execute(
            """
            UPDATE inventory_products
            SET price = %s
            WHERE product_id = %s
            """,
            (price, product_id),
        )

        print("Price updated successfully.")

    except mysql.connector.Error as error:
        print("Could not update price.")
        print("Reason:", error.msg)


# ================= ADD STOCK =================

def add_stock():
    product_id = get_positive_int("Product ID: ")

    product = fetch_one(
        """
        SELECT product_id
        FROM inventory_products
        WHERE product_id = %s
        """,
        (product_id,),
    )

    if not product:
        print("Product not found.")
        return

    quantity = get_positive_int("Quantity to add: ")

    execute(
        """
        UPDATE inventory_products
        SET stock_qty = stock_qty + %s
        WHERE product_id = %s
        """,
        (quantity, product_id),
    )

    print("Stock updated successfully.")


# ================= DEACTIVATE PRODUCT =================

def deactivate_product():
    product_id = get_positive_int("Product ID: ")

    product = fetch_one(
        """
        SELECT product_id, is_active
        FROM inventory_products
        WHERE product_id = %s
        """,
        (product_id,),
    )

    if not product:
        print("Product not found.")
        return

    execute(
        """
        UPDATE inventory_products
        SET is_active = 0
        WHERE product_id = %s
        """,
        (product_id,),
    )

    print("Product deactivated.")


# ================= ADD TO CART =================

def add_to_cart(cart):
    product_id = get_positive_int("Product ID: ")

    product = fetch_one(
        """
        SELECT product_id,
               name,
               price,
               stock_qty,
               is_active
        FROM inventory_products
        WHERE product_id = %s
        """,
        (product_id,),
    )

    if not product:
        print("Product not found.")
        return

    if product["is_active"] != 1:
        print("Deactivated product cannot be sold.")
        return

    quantity = get_positive_int("Quantity: ")

    old_quantity = cart.get(product_id, {}).get("qty", 0)

    if old_quantity + quantity > product["stock_qty"]:
        print(f"Only {product['stock_qty']} available.")
        return

    cart[product_id] = {
        "name": product["name"],
        "qty": old_quantity + quantity,
        "price": Decimal(str(product["price"])),
    }

    print("Item added/merged into cart.")


# ================= REMOVE FROM CART =================

def remove_from_cart(cart):
    if not cart:
        print("Cart is empty.")
        return

    product_id = get_positive_int("Product ID to remove: ")

    if product_id in cart:
        del cart[product_id]
        print("Item removed.")
    else:
        print("Product is not in the cart.")


# ================= CALCULATE BILL =================

def calculate_bill(cart):
    subtotal = sum(
        (
            item["price"] * item["qty"]
            for item in cart.values()
        ),
        Decimal("0.00"),
    )

    discount = (
        subtotal * DISCOUNT_PERCENT
        if subtotal >= DISCOUNT_LIMIT
        else Decimal("0.00")
    )

    total = subtotal - discount

    return subtotal, discount, total


# ================= PRINT BILL =================

def print_bill(bill_id):
    bill = fetch_one(
        """
        SELECT
            b.bill_id,
            b.bill_date,
            b.customer_name,
            b.subtotal,
            b.discount,
            b.total,
            b.pay_mode,
            u.username
        FROM sales_bills b
        JOIN app_users u
            ON b.cashier_id = u.user_id
        WHERE b.bill_id = %s
        """,
        (bill_id,),
    )

    if not bill:
        print("Bill not found.")
        return

    items = fetch_all(
        """
        SELECT
            p.name,
            si.qty,
            si.unit_price,
            si.line_total
        FROM sales_items si
        JOIN inventory_products p
            ON si.product_id = p.product_id
        WHERE si.bill_id = %s
        ORDER BY si.item_id
        """,
        (bill_id,),
    )

    print("\n================ SMART MART ================")

    print(
        f"Bill No: {bill['bill_id']}    "
        f"{bill['bill_date']}"
    )

    print(
        f"Cashier: {bill['username']}    "
        f"Customer: {bill['customer_name'] or 'Walk-in'}"
    )

    print("-" * 57)

    print(
        f"{'Item':25}"
        f"{'Qty':>6}"
        f"{'Price':>12}"
        f"{'Amount':>14}"
    )

    print("-" * 57)

    for item in items:
        print(
            f"{item['name'][:25]:25}"
            f"{item['qty']:>6}"
            f"{float(item['unit_price']):>12.2f}"
            f"{float(item['line_total']):>14.2f}"
        )

    print("-" * 57)

    print(
        f"{'Subtotal':>43}"
        f"{float(bill['subtotal']):>14.2f}"
    )

    print(
        f"{'Discount':>43}"
        f"{float(bill['discount']):>14.2f}"
    )

    print(
        f"{'TOTAL':>43}"
        f"{float(bill['total']):>14.2f}"
    )

    print(f"Paid by: {bill['pay_mode']}")

    print("============== Thank you ===================")


# ================= SAVE BILL =================

def save_bill(user_id, customer_name, cart, pay_mode):

    subtotal, discount, total = calculate_bill(cart)

    try:
        start_transaction()

        _, bill_id = execute_transaction(
            """
            INSERT INTO sales_bills
            (
                cashier_id,
                customer_name,
                subtotal,
                discount,
                total,
                pay_mode
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                user_id,
                customer_name or None,
                subtotal,
                discount,
                total,
                pay_mode,
            ),
        )

        for product_id, item in cart.items():

            line_total = item["price"] * item["qty"]

            execute_transaction(
                """
                INSERT INTO sales_items
                (
                    bill_id,
                    product_id,
                    qty,
                    unit_price,
                    line_total
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    bill_id,
                    product_id,
                    item["qty"],
                    item["price"],
                    line_total,
                ),
            )

            row_count, _ = execute_transaction(
                """
                UPDATE inventory_products
                SET stock_qty = stock_qty - %s
                WHERE product_id = %s
                  AND stock_qty >= %s
                  AND is_active = 1
                """,
                (
                    item["qty"],
                    product_id,
                    item["qty"],
                ),
            )

            if row_count == 0:
                raise ValueError(
                    f"Insufficient stock or inactive product: ID {product_id}"
                )

        commit_transaction()

        return bill_id

    except (mysql.connector.Error, ValueError) as error:

        rollback_transaction()

        print("\nBill creation failed.")
        print("Transaction rolled back.")

        print(
            "Reason:",
            error.msg if hasattr(error, "msg") else error
        )

        return None


# ================= CREATE BILL =================

def create_bill(user):

    cart = {}

    customer_name = input(
        "Customer name (Enter for Walk-in): "
    ).strip()[:60]

    while True:

        print("\n1. Add item")
        print("2. Remove item")
        print("3. Review cart")
        print("4. Confirm bill")
        print("0. Cancel")

        choice = input("Choice: ").strip()

        if choice == "1":

            add_to_cart(cart)

        elif choice == "2":

            remove_from_cart(cart)

        elif choice == "3":

            if cart:
                show_cart(cart)
            else:
                print("Cart is empty.")

        elif choice == "4":

            if not cart:
                print("Cart is empty.")
                continue

            show_cart(cart)

            subtotal, discount, total = calculate_bill(cart)

            print(f"\nSubtotal : Rs {subtotal:.2f}")
            print(f"Discount : Rs {discount:.2f}")
            print(f"TOTAL    : Rs {total:.2f}")

            while True:

                pay_mode = input(
                    "Payment Mode (CASH/UPI/CARD): "
                ).strip().upper()

                if pay_mode in ("CASH", "UPI", "CARD"):
                    break

                print("Enter CASH, UPI or CARD.")

            bill_id = save_bill(
                user["user_id"],
                customer_name,
                cart,
                pay_mode,
            )

            if bill_id:
                print_bill(bill_id)

            return

        elif choice == "0":

            print("Bill cancelled.")
            return

        else:

            print("Invalid choice.")


# ================= VIEW BILL =================

def view_bill():

    bill_id = get_positive_int("Bill number: ")

    print_bill(bill_id)