"""Check the local MySQL connection before building the cinema application."""

import sys

import mysql.connector

from database import get_connection


def main():
    """Print connection details and return a nonzero exit code on failure."""
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT VERSION(), DATABASE(), CURRENT_USER(), 1 + 1")
                version, database, user, result = cursor.fetchone()
    except (OSError, ValueError) as error:
        print(f"Configuration error: {error}", file=sys.stderr)
        return 1
    except mysql.connector.Error as error:
        print(
            f"MySQL connection failed (error {error.errno}). "
            "Check that MySQL is running, the database exists, and the host, port, "
            "user and password in config.ini match your local MySQL setup.",
            file=sys.stderr,
        )
        return 1

    print(f"Connected to MySQL {version}")
    print(f"Database: {database}")
    print(f"User: {user}")
    print(f"Connection check: 1 + 1 = {result}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
