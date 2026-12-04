CREATE DATABASE IF NOT EXISTS smartmart_store;
USE smartmart_store;

DROP TABLE IF EXISTS sales_items;
DROP TABLE IF EXISTS sales_bills;
DROP TABLE IF EXISTS inventory_products;
DROP TABLE IF EXISTS app_users;


-- ================= USERS =================

CREATE TABLE app_users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(30) NOT NULL UNIQUE,
    password_hash VARCHAR(200) NOT NULL,
    role ENUM('ADMIN','CASHIER') NOT NULL
);


-- ================= PRODUCTS =================

CREATE TABLE inventory_products (
    product_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    price DECIMAL(10,2) NOT NULL
        CHECK (price > 0),

    stock_qty INT NOT NULL
        CHECK (stock_qty >= 0),

    reorder_level INT NOT NULL DEFAULT 10,

    is_active TINYINT(1) NOT NULL DEFAULT 1
);


-- ================= BILLS =================

CREATE TABLE sales_bills (
    bill_id INT PRIMARY KEY AUTO_INCREMENT,

    cashier_id INT NOT NULL,

    customer_name VARCHAR(60) NULL,

    bill_date DATETIME NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    subtotal DECIMAL(10,2) NOT NULL,

    discount DECIMAL(10,2) NOT NULL
        DEFAULT 0,

    total DECIMAL(10,2) NOT NULL,

    pay_mode ENUM('CASH','UPI','CARD') NOT NULL,

    CONSTRAINT fk_sales_cashier
        FOREIGN KEY (cashier_id)
        REFERENCES app_users(user_id)
);


-- ================= BILL ITEMS =================

CREATE TABLE sales_items (
    item_id INT PRIMARY KEY AUTO_INCREMENT,

    bill_id INT NOT NULL,

    product_id INT NOT NULL,

    qty INT NOT NULL
        CHECK (qty > 0),

    unit_price DECIMAL(10,2) NOT NULL,

    line_total DECIMAL(10,2) NOT NULL,

    CONSTRAINT fk_sales_bill
        FOREIGN KEY (bill_id)
        REFERENCES sales_bills(bill_id),

    CONSTRAINT fk_sales_product
        FOREIGN KEY (product_id)
        REFERENCES inventory_products(product_id)
);


-- ================= INDEXES =================

CREATE INDEX idx_inventory_name
ON inventory_products(name);

CREATE INDEX idx_sales_date
ON sales_bills(bill_date);

CREATE INDEX idx_sales_items_bill
ON sales_items(bill_id);


-- ================= SAMPLE PRODUCTS =================

INSERT INTO inventory_products
(name, price, stock_qty, reorder_level)
VALUES

('Rice 5 kg', 310.00, 30, 10),

('Milk 1 L', 56.00, 25, 10),

('Biscuits 100 g', 30.00, 40, 10),

('Salt 1 kg', 25.00, 35, 10),

('Eggs 12 Pack', 72.00, 20, 5),

('Sugar 1 kg', 48.00, 30, 10),

('Tea Powder 250 g', 120.00, 18, 5),

('Coffee 100 g', 90.00, 15, 5),

('Soap 100 g', 38.00, 50, 10),

('Shampoo 180 ml', 110.00, 12, 5),

('Oil 1 L', 150.00, 20, 7),

('Bread 400 g', 45.00, 25, 8),

('Toothpaste 100 g', 85.00, 20, 5),

('Detergent 1 kg', 95.00, 18, 5),

('Water Bottle 1 L', 20.00, 50, 10);