"""Client menu and client actions"""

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
    while True:
        print(CLIENT_MENU)
        choice = input("Choice: ").strip()

        if choice == "1":
            not_available()
        elif choice == "2":
            not_available()
        elif choice == "3":
            not_available()
        elif choice == "4":
            not_available()
        elif choice == "5":
            print("Goodbye")
            return
        else:
            print("Invalid choice. Enter a number from 1 to 5")
            