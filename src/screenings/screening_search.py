"""Search cinema screenings using optional filters."""

import argparse
from contextlib import nullcontext
from datetime import date, time
from pathlib import Path
import sys

import mysql.connector

from database import CONFIG_FILE, get_connection
from ticketing.pricing import ticket_price


SCREENING_SELECT = """
SELECT s.screening_id, m.title, m.description, m.release_date, s.starts_at,
        t.theater_id, l.name AS screening_language, 
        t.capacity - s.tickets_sold AS available_seats,
        t.supports_3d, t.enhanced_sound, s.movie_id
FROM screenings AS s
JOIN movies AS m ON m.movie_id = s.movie_id
JOIN theaters AS t ON t.theater_id = s.theater_id
JOIN languages AS l ON l.language_id = s.language_id
"""

GENRE_FILTER = """EXISTS (
SELECT 1
FROM movie_genres AS mg
JOIN genres AS g ON g.genre_id = mg.genre_id
WHERE mg.movie_id = s.movie_id AND g.name = %s
)"""


def find_screening(
        connection, *, title="", genre="", language="", screening_date=None,
        screening_time=None,
):
    conditions = []
    values = []

    if title:
        literal_title = title.replace("!", "!!").replace("%", "!%").replace("_", "!_")
        conditions.append("m.title LIKE %s ESCAPE '!'")
        values.append(f"%{literal_title}%")

    if genre:
        conditions.append(GENRE_FILTER)
        values.append(genre)

    if language:
        conditions.append("l.name = %s")
        values.append(language)

    if screening_date is not None:
        conditions.append("DATE(s.starts_at) = %s")
        values.append(screening_date)

    if screening_time is not None:
        conditions.append("HOUR(s.starts_at) = %s AND MINUTE(s.starts_at) = %s")
        values.extend((screening_time.hour, screening_time.minute))

    sql = SCREENING_SELECT
    if conditions:
        sql += "WHERE " + "\n AND ".join(conditions) + "\n"
    sql += "ORDER BY s.starts_at, s.screening_id"

    with connection.cursor(dictionary=True) as cursor:
        cursor.execute(sql, tuple(values))
        return cursor.fetchall()


def parse_date(value):
    if not value:
        return None

    message = "Enter a valid date in YYYY-MM-DD format (year 1000 or later)"
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        raise ValueError(message) from None

    if parsed.isoformat() != value or parsed.year < 1000:
        raise ValueError(message)
    return parsed


def parse_time(value):
    if not value:
        return None

    message = "Enter a valid time in 24-hour HH:MM format"
    try:
        parsed = time.fromisoformat(value)
    except ValueError:
        raise ValueError(message) from None

    if parsed.tzinfo is not None or parsed.isoformat(timespec="minutes") != value:
        raise ValueError(message)
    return parsed


def format_screening(row):
    price = ticket_price(
        supports_3d=row["supports_3d"],
        enhanced_sound=row["enhanced_sound"],
        release_date=row["release_date"],
        screening_start=row["starts_at"],
    )
    has_3d = "Yes" if row["supports_3d"] else "No"
    has_enhanced_sound = "Yes" if row["enhanced_sound"] else "No"
    return (
        f"#{row['screening_id']} {row['title']} | Theater {row['theater_id']} | "
        f"{row['starts_at']:%Y-%m-%d %H:%M} | {row['screening_language']} | "
        f"EUR {price:.2f} per ticket | {row['available_seats']} seats available | "
        f"3D {has_3d} | Enhanced sound {has_enhanced_sound}"
    )

def run_screening_search(config_path=CONFIG_FILE, *, connection=None):
    print("Press Enter to skip any filter. Times are local to the cinema (Europe)")
    try:
        title = input("Movie title: ").strip()
        genre = input("Genre: ").strip()
        language = input("Language: ").strip()
        screening_date = parse_date(input("Date (YYYY-MM-DD): ").strip())
        screening_time = parse_time(input("Time (HH:MM): ").strip())
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    except (EOFError, KeyboardInterrupt):
        print("\nSearch cancelled")
        return 0

    try:
        if connection is None:
            connection_context = get_connection(config_path)
        else:
            connection_context = nullcontext(connection)

        with connection_context as search_connection:
            try:
                rows = find_screening(
                    search_connection,
                    title=title,
                    genre=genre,
                    language=language,
                    screening_date=screening_date,
                    screening_time=screening_time,
                )
            finally:
                search_connection.rollback()  
    except (OSError, ValueError) as error:
        print(f"Unable to run search. {error}", file=sys.stderr)
        return 1
    except mysql.connector.Error as error:
        print(
            f"Database error ({error.errno}). Check the MySQL setup and loaded schema",
            file=sys.stderr,
        )
        return 1

    if not rows:
        print("No screenings match your filters.")
        return 0

    for row in rows:
        print(format_screening(row))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=CONFIG_FILE)
    args = parser.parse_args()
    return run_screening_search(args.config)


if __name__ == "__main__":
    raise SystemExit(main())
