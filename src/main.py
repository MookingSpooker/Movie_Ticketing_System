"""Check shared database access against the agreed cinema schema"""

import argparse
from pathlib import Path
import sys

import mysql.connector

from database import CONFIG_FILE, get_connection


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=CONFIG_FILE)
    parser.add_argument("--title", default="Schindler's List")
    args = parser.parse_args()

    try:
        with get_connection(args.config) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT VERSION(), DATABASE(), CURRENT_USER()"
                )
                version, database, user = cursor.fetchone()

                cursor.execute("SELECT COUNT(*) FROM movies")
                movie_count = cursor.fetchone()[0]

                cursor.execute(
                    "SELECT movie_id, title FROM movies "
                    "WHERE title = %s ORDER BY movie_id",
                    (args.title,),
                )
                matches = cursor.fetchall()

            connection.rollback()
    except (OSError, ValueError) as error:
        print(f"configuration error: {error}", file=sys.stderr)
        return 1

    except mysql.connector.Error as error:
        hints = {
            1044: "Check the user's permissions on the configured database",
            1045: (
                "Check the MySQL username and password "
                "in your local configuration"
            ),
            1049: "Check that the configured database exists",
            1146: "Load the agreed schema into the configured database",
            2003: (
                "Check that MySQL is running "
                "and that the host and port are correct"
            ),
        }
        hint = hints.get(
            error.errno,
            "Check the MySQL server, configuration, and agreed schema",
        )
        print(
            f"Database error ({error.errno}). {hint}",
            file=sys.stderr,
        )
        return 1

    print(f"Connected to MySQL {version}")
    print(f"Database: {database}")
    print(f"User: {user}")
    print(f"Movies in database: {movie_count}")
    print(f"Matches for {args.title!r}: {len(matches)}")

    for movie_id, title in matches:
        print(f"    {movie_id}: {title}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
