"""Client menu and client actions"""

from screenings.screening_search import run_screening_search
from ticketing.booking import handle_buy_tickets
from ticketing.payment_methods import manage_payment_methods
from ticketing.purchase_history import view_previous_purchases


CLIENT_MENU = """
Client menu
1. Search movie screenings
2. Buy tickets
3. View previous purchases
4. Manage payment methods
5. Exit"""


def not_available():
    print("This option is not available yet")


def client_menu(connection, user):
    """Show the client menu until the client chooses Exit"""
    customer_id = user["user_id"]
    while True:
        print(CLIENT_MENU)
        choice = input("Choice: ").strip()

        if choice == "1":
            run_screening_search(connection=connection)
        elif choice == "2":
            handle_buy_tickets(connection, user)
        elif choice == "3":
            view_previous_purchases(connection, customer_id)
        elif choice == "4":
            manage_payment_methods(connection, customer_id)
        elif choice == "5":
            print("Goodbye")
            return
        else:
            print("Invalid choice. Enter a number from 1 to 5")
            