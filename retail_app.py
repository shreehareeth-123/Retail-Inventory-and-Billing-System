from common_utils import get_password, get_text, show_dsa_demo
from core_features import (
    add_product,
    add_stock,
    authenticate,
    create_bill,
    create_user_menu,
    deactivate_product,
    ensure_first_admin,
    search_product,
    update_price,
    view_bill,
    view_products,
)
from database import close_db
from sales_reports import reports_menu


def login():
    for attempt in range(3):
        print(f"\nLogin attempt {attempt + 1} of 3")
        username = get_text("Username: ", 30)
        password = get_password("Password: ")

        user = authenticate(username, password)
        if user:
            print("Login successful.")
            return user

        print("Invalid username or password.")

    print("Too many failed attempts.")
    return None


def admin_menu(user):
    while True:
        print("""
========== ADMIN MENU ==========
1. Add product
2. View products
3. Search product
4. Update price
5. Add stock
6. Deactivate product
7. Create user
8. Create bill
9. View bill
10. Reports
11. DSA demonstration
0. Logout
""")

        choice = input("Choice: ").strip()

        if choice == "1":
            add_product()
        elif choice == "2":
            view_products()
        elif choice == "3":
            search_product()
        elif choice == "4":
            update_price()
        elif choice == "5":
            add_stock()
        elif choice == "6":
            deactivate_product()
        elif choice == "7":
            create_user_menu()
        elif choice == "8":
            create_bill(user)
        elif choice == "9":
            view_bill()
        elif choice == "10":
            reports_menu()
        elif choice == "11":
            show_dsa_demo()
        elif choice == "0":
            print("Logged out.")
            return
        else:
            print("Invalid choice.")


def cashier_menu(user):
    while True:
        print("""
========== CASHIER MENU ==========
1. Search product
2. View products
3. Create bill
4. View bill
0. Logout
""")

        choice = input("Choice: ").strip()

        if choice == "1":
            search_product()
        elif choice == "2":
            view_products()
        elif choice == "3":
            create_bill(user)
        elif choice == "4":
            view_bill()
        elif choice == "0":
            print("Logged out.")
            return
        else:
            print("Invalid choice.")


def main():
    try:
        ensure_first_admin()
        user = login()

        if user is None:
            return

        if user["role"] == "ADMIN":
            admin_menu(user)
        else:
            cashier_menu(user)
    finally:
        close_db()


if __name__ == "__main__":
    main()
