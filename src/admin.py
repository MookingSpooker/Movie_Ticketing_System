"""Administrator menu and administrator actions"""

from screening_management import (
    add_screening_prompt,
    view_capacity_prompt,
    view_schedule_prompt,
)

ADMIN_MENU = """
Administrator menu
1. Add a movie screening
2. View the screening schedule
3. View remaining capacity
4. View analytics
5. Exit"""


def is_admin(user):
    """Return True for administrators, otherwise print a refusal"""
    if user["role"] == "administrator":
        return True

    print("Only administrators can use this option")
    return False


def not_available():
    print("This option is not available yet")


def add_screening(connection, user):
    if not is_admin(user):
        return

    add_screening_prompt(connection)


def view_schedule(connection, user):
    if not is_admin(user):
        return

    view_schedule_prompt(connection)


def view_capacity(connection, user):
    if not is_admin(user):
        return

    view_capacity_prompt(connection)


def view_analytics(connection, user):
    if not is_admin(user):
        return

    not_available()


def admin_menu(connection, user):
    """Show the administrator menu until the administrator chooses Exit"""
    if not is_admin(user):
        return

    while True:
        print(ADMIN_MENU)
        choice = input("Choice: ").strip()

        if choice == "1":
            add_screening(connection, user)
        elif choice == "2":
            view_schedule(connection, user)
        elif choice == "3":
            view_capacity(connection, user)
        elif choice == "4":
            view_analytics(connection, user)
        elif choice == "5":
            print("Goodbye")
            return
        else:
            print("Invalid choice. Enter a number from 1 to 5")
            