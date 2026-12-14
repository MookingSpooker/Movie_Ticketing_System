"""Manage payment methods for the signed-in customer."""

from getpass import getpass

from mysql.connector import Error

PAYMENT_MENU = """
Payment methods
1. List payment methods
2. Add a payment method
3. Deactivate a payment method
4. Back"""

PAYMENT_TYPES = {"1": "credit_card", "2": "debit_card"}
MAX_PAYMENT_METHOD_ID = 4_294_967_295 # Maximum value of a MySQL INT UNSIGNED


def fetch_payment_methods(connection, customer_id):
    """Share only masked numbers with either interface."""
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT payment_method_id, payment_type, card_number, is_active
            FROM payment_methods
            WHERE user_id = %s
            ORDER BY payment_method_id
            """,
            (customer_id,),
        )
        methods = cursor.fetchall()

    connection.rollback()

    result = []
    for method_id, payment_type, card_number, is_active in methods:
        masked_number = "****"
        if len(card_number) > 4:
            masked_number += f" {card_number[-4:]}"
        result.append((method_id, payment_type, masked_number, bool(is_active)))
    return result


def list_payment_methods(connection, customer_id):
    methods = fetch_payment_methods(connection, customer_id)
    if not methods:
        print("You have no payment methods.")
        return

    for method_id, payment_type, masked_number, is_active in methods:
        status = "Active" if is_active else "Inactive"
        label = payment_type.replace("_", " ").capitalize()
        print(f"#{method_id} | {label} | {masked_number} | {status}")


def add_payment_method(connection, customer_id):
    print("1. Credit card\n2. Debit card")
    payment_type = PAYMENT_TYPES.get(input("Payment type: ").strip())
    if payment_type is None:
        print("Choose 1 for credit or 2 for debit.")
        return

    card_number = getpass("Fictional card number: ").strip()
    if not card_number.isascii() or not card_number.isdecimal() or len(card_number) > 19:
        print("Enter a fictional card number with 1 to 19 digits.")
        return

    billing_address = input("Billing address: ").strip()
    if not 1 <= len(billing_address) <= 255:
        print("Enter a billing address with 1 to 255 characters.")
        return

    save_payment_method(connection, customer_id, payment_type, card_number, billing_address)
    print("Payment method added.")


def save_payment_method(connection, customer_id, payment_type, card_number, billing_address):
    """Save a validated fictional card for this customer."""
    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO payment_methods
                (user_id, payment_type, card_number, billing_address)
            VALUES (%s, %s, %s, %s)
            """,
            (customer_id, payment_type, card_number, billing_address),
        )

        connection.commit()
        return cursor.lastrowid


def deactivate_payment_method(connection, customer_id):
    try:
        method_id = int(input("Payment method ID: "))
    except ValueError:
        method_id = 0

    if not 1 <= method_id <= MAX_PAYMENT_METHOD_ID:
        print("Enter a valid payment method ID.")
        return

    if disable_payment_method(connection, customer_id, method_id):
        print("Payment method deactivated.")
    else:
        print("No active payment method matched that ID.")


def disable_payment_method(connection, customer_id, method_id):
    """Only an active method belonging to this customer can be changed."""
    with connection.cursor() as cursor:
        cursor.execute(
            """
            UPDATE payment_methods
            SET is_active = FALSE
            WHERE payment_method_id = %s
                AND user_id = %s
                AND is_active = TRUE
            """,
            (method_id, customer_id),
        )
        changed = cursor.rowcount

    if changed == 0:
        connection.rollback()
        return False

    connection.commit()
    return True


def manage_payment_methods(connection, customer_id):
    try:
        while True:
            print(PAYMENT_MENU)
            choice = input("Choice: ").strip()

            if choice == "1":
                list_payment_methods(connection, customer_id)
            elif choice == "2":
                add_payment_method(connection, customer_id)
            elif choice == "3":
                deactivate_payment_method(connection, customer_id)
            elif choice == "4":
                return
            else:
                print("Invalid choice. Enter a number from 1 to 4.")
    except Error:
        connection.rollback()
        raise
