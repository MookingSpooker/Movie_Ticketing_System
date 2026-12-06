"""Verify commit and rollback in a dedicated movie_ticketing_test database"""

import argparse
from pathlib import Path
import sys
from uuid import uuid4

import mysql.connector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from database import get_connection


def count_genre(connection, name):
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) FROM genres WHERE name = %s",
            (name,),
        )
        return cursor.fetchone()[0]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()

    name = f"connection_check_{uuid4().hex}"

    try:
        with get_connection(args.config) as connection:
            if connection.database != "movie_ticketing_test":
                raise ValueError(
                    "Use a dedicated database names movie_ticketing_test"
                )

            connection.rollback()

            try:
                connection.start_transaction()

                with connection.cursor() as cursor:
                    cursor.execute(
                        "INSERT INTO genres (name) VALUES (%s)",
                        (name,),
                    )

                if count_genre(connection, name) != 1:
                    raise RuntimeError(
                        "The test insert was not visible"
                    )

                connection.rollback()

                if count_genre(connection, name) != 0:
                    raise RuntimeError(
                        "ROLLBACK did not remove the test row"
                    )

                connection.rollback()

                connection.start_transaction()

                with connection.cursor() as cursor:
                    cursor.execute(
                        "INSERT INTO genres (name) VALUES (%s)",
                        (name,),
                    )

                connection.commit()

                with get_connection(args.config) as observer:
                    if count_genre(observer, name) != 1:
                        raise RuntimeError(
                            "Another connection cannot see the committed row"
                        )

                    observer.rollback()

            finally:
                # Remove only this check's uniquely named record
                connection.rollback()

                with connection.cursor() as cursor:
                    cursor.execute(
                        "DELETE FROM genres WHERE name = %s",
                        (name,),
                    )

                connection.commit()
    except (OSError, ValueError, RuntimeError) as error:
        print(
            f"Transaction check failed: {error}",
            file=sys.stderr,
        )
        return 1
    
    except mysql.connector.Error as error:
        print(
            f"Transaction check database error ({error.errno}). "
            "Check the test database configuration and schema.",
            file=sys.stderr,
        )
        return 1

    print("PASS: ROLLBACK removed the uncommitted row")
    print("PASS: COMMIT made the row visible to another connection")
    print("PASS: The committed test row was cleaned up.")
    return 0


if __name__ == "__main__":
    sys.exit(main())