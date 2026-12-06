"""Start the cinema application: check the database, log in, open the menu"""

import argparse
from pathlib import Path
import sys

import mysql.connector

from admin import admin_menu
from database_diagnostics import check_database, print_database_error
from client import client_menu
from database import CONFIG_FILE, get_connection
from login import login


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=CONFIG_FILE)
    args = parser.parse_args()

    try:
        try:
            connection = get_connection(args.config)
        except (OSError, ValueError) as error:
            print(f"configuration error: {error}", file=sys.stderr)
            return 1

        with connection:
            check_database(connection)
            user = login(connection)

            if user is None:
                return 1

            if user["role"] == "customer":
                client_menu(connection, user)
            elif user["role"] == "administrator":
                admin_menu(connection, user)
    except mysql.connector.Error as error:
        print_database_error(error)
        return 1

    except (EOFError, KeyboardInterrupt):
        print("\nGoodbye")
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
