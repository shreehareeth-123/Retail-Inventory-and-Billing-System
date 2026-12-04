import getpass
import hashlib
import heapq
import os
import time


def get_text(message, max_length):
    while True:
        value = input(message).strip()
        if value and len(value) <= max_length:
            return value
        print(f"Enter 1 to {max_length} characters.")


def get_positive_int(message):
    while True:
        try:
            value = int(input(message).strip())
            if value > 0:
                return value
        except ValueError:
            pass
        print("Enter a positive whole number.")


def get_non_negative_int(message):
    while True:
        try:
            value = int(input(message).strip())
            if value >= 0:
                return value
        except ValueError:
            pass
        print("Enter 0 or a positive whole number.")


def get_price(message):
    while True:
        try:
            value = float(input(message).strip())
            if value > 0:
                return value
        except ValueError:
            pass
        print("Enter a price greater than 0.")


def get_password(message):
    while True:
        value = getpass.getpass(message)
        if len(value) >= 4:
            return value
        print("Password must contain at least 4 characters.")


def hash_password(password, salt=None):
    if salt is None:
        salt = os.urandom(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, 100_000
    )
    return salt.hex() + ":" + password_hash.hex()


def verify_password(password, stored_hash):
    try:
        salt_hex, hash_hex = stored_hash.split(":", 1)
        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt_hex),
            100_000,
        )
        return password_hash.hex() == hash_hex
    except (ValueError, TypeError):
        return False


def print_table(rows, columns):
    if not rows:
        print("No records found.")
        return

    widths = {}
    for key, title in columns:
        values = [str(row.get(key, "")) for row in rows]
        widths[key] = max(len(title), max(map(len, values)))

    separator = "-+-".join("-" * widths[key] for key, _ in columns)
    print(separator)
    print(" | ".join(title.ljust(widths[key]) for key, title in columns))
    print(separator)

    for row in rows:
        print(" | ".join(str(row.get(key, "")).ljust(widths[key])
                           for key, _ in columns))

    print(separator)


def show_cart(cart):
    print("\n================ CART ================")
    print(f"{'Item':25}{'Qty':>6}{'Price':>12}{'Amount':>14}")
    print("-" * 57)

    for item in cart.values():
        amount = item["qty"] * item["price"]
        print(
            f"{item['name'][:25]:25}"
            f"{item['qty']:>6}"
            f"{item['price']:>12.2f}"
            f"{amount:>14.2f}"
        )

    print("-" * 57)


def show_dsa_demo():
    import random

    count = 100_000
    products = [(i, random.randint(1, 1_000_000)) for i in range(1, count + 1)]

    start = time.perf_counter()
    heap_result = heapq.nlargest(5, products, key=lambda item: item[1])
    heap_time = time.perf_counter() - start

    start = time.perf_counter()
    sorted_result = sorted(products, key=lambda item: item[1], reverse=True)[:5]
    sort_time = time.perf_counter() - start

    print("\n========== DSA DEMONSTRATION ==========")
    print(f"Heap top-5 : {heap_time:.6f} seconds")
    print(f"Full sort  : {sort_time:.6f} seconds")
    print("Heap       : O(n log k)")
    print("Full sort  : O(n log n)")
    print("Top 5 heap result:", heap_result)
    print("Top 5 sort result:", sorted_result)
