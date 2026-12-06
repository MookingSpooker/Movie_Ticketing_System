"""Check that Python can connect to MySQL and read the agreed schema"""

import argparse
from pathlib import Path
import sys

import mysql.connector

from database import CONFIG_FILE, get_connection


HINTS = {
    1044: "Check the user's permissions on the configured database",
    1045: "Check the MySQL username and password in your local configuration",
    1049: "Check that the configured database exists",
    1146: "Load the agreed schema into the configured database",
    2003: "Check that MySQL is running and that the host and port are correct",
}


def print_database_error(error):
    """Print a MySQL error with a hint about what to check"""
    hint = HINTS.get(
        error.errno,
        "Check the MySQL server, configuration, and agreed schema",
    )
    print(f"Database error ({error.errno}). {hint}", file=sys.stderr)


def check_database(connection, title=None):
    """Read the agreed schema and print diagnostics using an open connection."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT VERSION(), DATABASE(), CURRENT_USER()")
        version, database, user = cursor.fetchone()

        cursor.execute("SELECT COUNT(*) FROM movies")
        movie_count = cursor.fetchone()[0]

        matches = []
        if title is not None:
            cursor.execute(
                "SELECT movie_id, title FROM movies "
                "WHERE title = %s ORDER BY movie_id",
                (title,),
            )
            matches = cursor.fetchall()

    connection.rollback()

    print(f"Connected to MySQL {version}")
    print(f"Database: {database}")
    print(f"User: {user}")
    print(f"Movies in database: {movie_count}")

    if title is not None:
        print(f"Matches for {title!r}: {len(matches)}")

        for movie_id, match in matches:
            print(f"    {movie_id}: {match}")


def check_connection(config_file=CONFIG_FILE, title=None):
    """Open a connection for the standalone database check."""
    try:
        with get_connection(config_file) as connection:
            check_database(connection, title)
    except (OSError, ValueError) as error:
        print(f"configuration error: {error}", file=sys.stderr)
        return False
    except mysql.connector.Error as error:
        print_database_error(error)
        return False

    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=CONFIG_FILE)
    parser.add_argument("--title", default="Schindler's List")
    args = parser.parse_args()

    if check_connection(args.config, args.title):
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
