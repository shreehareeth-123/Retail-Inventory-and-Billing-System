# Retail Inventory and Billing System

## Files

- `retail_app.py` - application entry point and menus
- `core_features.py` - login, products, cart and billing logic
- `sales_reports.py` - three required SQL reports
- `common_utils.py` - validation, password hashing, table formatting and DSA demo
- `database.py` - MySQL connection and database helper functions
- `retail_schema.sql` - database, four tables, indexes and 15 sample products
- `.env.example` - database settings template
- `requirements.txt` - Python packages

## Setup

```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
mysql -u root -p < retail_schema.sql
copy .env.example .env
```

Edit `.env` with the actual MySQL password.

Run:

```cmd
python retail_app.py
```

## Business rules implemented

- Quantity cannot exceed available stock.
- Same product is merged in the cart using a dictionary.
- 5% discount applies when subtotal is Rs 2,000 or more.
- Total = subtotal - discount.
- Sale price is stored in `bill_items.unit_price`.
- Deactivated products cannot be sold.
- Low stock means `stock_qty <= reorder_level`.
- Bill creation uses one transaction with rollback.
- Parameterized SQL is used throughout.
- Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes.
- Admin and cashier menus are separated.

## Required reports

1. Low-stock products
2. Daily sales
3. Top 5 selling products

## DSA demonstration

The program creates 100,000 fake product records and compares:

- `heapq.nlargest(5, ...)` - O(n log k)
- Full sorting - O(n log n)

## Important test cases

- Quantity greater than stock -> rejected.
- Subtotal Rs 2,500 -> discount Rs 125 and total Rs 2,375.
- Same product twice -> one cart line with merged quantity.
- Insufficient stock in second item -> complete rollback.
- Price changed after a sale -> old bill keeps old unit price.
- Deactivated product -> rejected.
- Zero/negative quantity -> rejected.
- CASHIER opening ADMIN-only menu -> not available.
