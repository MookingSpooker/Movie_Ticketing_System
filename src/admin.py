"""Administrator menu and administrator actions"""

from analytics import view_movie_revenue, view_occupancy_by_slot, view_sold_out_by_movie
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

ANALYTICS_MENU = """
Analytics menu
1. Revenue by movie
2. Occupancy by weekday and time
3. Sold-out screenings by movie
4. Back"""


def is_admin(user):
    """Return True for administrators, otherwise print a refusal"""
    if user["role"] == "administrator":
        return True

    print("Only administrators can use this option")
    return False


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


def show_analytics_submenu(connection, user):
    if not is_admin(user):
        return

    while True:
        print(ANALYTICS_MENU)
        choice = input("Choice: ").strip()

        if choice == "1":
            view_movie_revenue(connection)
        elif choice == "2":
            view_occupancy_by_slot(connection)
        elif choice == "3":
            view_sold_out_by_movie(connection)
        elif choice == "4":
            return
        else:
            print("Invalid choice. Enter a number from 1 to 4")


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
            show_analytics_submenu(connection, user)
        elif choice == "5":
            print("Goodbye")
            return
        else:
            print("Invalid choice. Enter a number from 1 to 5")
            
