"""Add screenings and show the schedule and remaining capacity for administrators"""

from datetime import date, datetime, time, timedelta, timezone

from mysql.connector import Error

from .screening_search import parse_date, parse_time


OPENING_TIME = time(10, 0)
CLOSING_TIME = time(23, 59)
MAX_ID = 4_294_967_295  # Maximum value of a MySQL INT UNSIGNED

SCHEDULE_SELECT = """
SELECT s.screening_id, s.theater_id, m.title, l.name, s.starts_at,
        m.duration_min, t.capacity, s.tickets_sold,
        t.capacity - s.tickets_sold AS remaining
FROM screenings AS s
JOIN movies AS m ON m.movie_id = s.movie_id
JOIN theaters AS t ON t.theater_id = s.theater_id
JOIN languages AS l ON l.language_id = s.language_id
"""

# Every screening fits inside one day (10:00-23:59), so only screenings
# on the same day in the same theater can overlap a new one.
SAME_DAY_SELECT = """
SELECT s.screening_id, m.title, s.starts_at, m.duration_min
FROM screenings AS s
JOIN movies AS m ON m.movie_id = s.movie_id
WHERE s.theater_id = %s
    AND s.starts_at >= %s
    AND s.starts_at < %s
ORDER BY s.starts_at
"""


def last_sunday(year, month):
    """Return the last Sunday of March or October"""
    last_day = date(year, month + 1, 1) - timedelta(days=1)
    # weekday() is 0 on Monday and 6 on Sunday
    return last_day - timedelta(days=(last_day.weekday() - 6) % 7)


def cinema_now():
    """Return the current time in Rome, calculated from UTC

    Rome is UTC+1 in winter and UTC+2 in summer. Summer time runs from
    01:00 UTC on the last Sunday of March to 01:00 UTC on the last
    Sunday of October.
    """
    utc_now = datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)
    summer_start = datetime.combine(last_sunday(utc_now.year, 3), time(1, 0))
    summer_end = datetime.combine(last_sunday(utc_now.year, 10), time(1, 0))

    if summer_start <= utc_now < summer_end:
        return utc_now + timedelta(hours=2)
    return utc_now + timedelta(hours=1)


def check_opening_hours(starts_at, duration_min):
    """Return an error message, or None if the screening fits 10:00-23:59"""
    ends_at = starts_at + timedelta(minutes=duration_min)
    closing = datetime.combine(starts_at.date(), CLOSING_TIME)

    if starts_at.time() < OPENING_TIME:
        return "Screenings cannot start before 10:00"
    if ends_at > closing:
        return (
            f"The screening would end at {ends_at:%Y-%m-%d %H:%M}. "
            "It must end by 23:59 on the same day"
        )
    return None


def find_overlap(cursor, theater_id, starts_at, ends_at):
    """Return a message about an overlapping screening, or None"""
    day_start = datetime.combine(starts_at.date(), time(0, 0))
    cursor.execute(
        SAME_DAY_SELECT, (theater_id, day_start, day_start + timedelta(days=1))
    )

    for screening_id, title, other_start, duration_min in cursor.fetchall():
        other_end = other_start + timedelta(minutes=duration_min)
        # Two screenings overlap when each one starts before the other ends.
        # Starting exactly when the other ends is allowed.
        if other_start < ends_at and starts_at < other_end:
            return (
                f"Theater {theater_id} is busy with screening #{screening_id} "
                f"{title} from {other_start:%Y-%m-%d %H:%M} to {other_end:%H:%M}"
            )
    return None


def create_screening(
        connection, movie_id, theater_id, language_id, starts_at, now=None,
):
    """Check and insert a screening in one transaction

    Return None when the screening is saved, or the reason it was rejected.
    Pass now to check against a fixed reference time instead of the clock.
    """
    if now is None:
        now = cinema_now()

    if starts_at <= now:
        return "New screenings must start in the future"

    # End any earlier read. Autocommit is off, so the next statement
    # starts a new transaction.
    connection.rollback()

    try:
        with connection.cursor() as cursor:
            # Lock the theater before any other read in this transaction.
            # A second administrator adding to the same theater waits here,
            # then sees the screening this transaction inserts.
            cursor.execute(
                "SELECT theater_id FROM theaters WHERE theater_id = %s FOR UPDATE",
                (theater_id,),
            )
            if cursor.fetchone() is None:
                connection.rollback()
                return f"Theater {theater_id} does not exist"

            cursor.execute(
                "SELECT title, duration_min FROM movies WHERE movie_id = %s",
                (movie_id,),
            )
            movie = cursor.fetchone()
            if movie is None:
                connection.rollback()
                return f"Movie {movie_id} does not exist"
            title, duration_min = movie

            cursor.execute(
                """
                SELECT language_id FROM movie_languages
                WHERE movie_id = %s AND language_id = %s
                """,
                (movie_id, language_id),
            )
            if cursor.fetchone() is None:
                connection.rollback()
                return f"Language {language_id} is not available for {title}"

            message = check_opening_hours(starts_at, duration_min)
            if message is None:
                ends_at = starts_at + timedelta(minutes=duration_min)
                message = find_overlap(cursor, theater_id, starts_at, ends_at)
            if message is not None:
                connection.rollback()
                return message

            cursor.execute(
                """
                INSERT INTO screenings (movie_id, theater_id, language_id, starts_at)
                VALUES (%s, %s, %s, %s)
                """,
                (movie_id, theater_id, language_id, starts_at),
            )

        connection.commit()
        return None
    except Error:
        connection.rollback()
        raise


def fetch_schedule(connection, screening_date=None):
    """Return screenings ordered by start time, optionally for one date"""
    sql = SCHEDULE_SELECT
    values = ()
    if screening_date is not None:
        day_start = datetime.combine(screening_date, time(0, 0))
        sql += "WHERE s.starts_at >= %s AND s.starts_at < %s\n"
        values = (day_start, day_start + timedelta(days=1))
    sql += "ORDER BY s.starts_at, s.theater_id"

    with connection.cursor() as cursor:
        cursor.execute(sql, values)
        rows = cursor.fetchall()

    connection.rollback()
    return rows


def parse_id(value, label):
    """Return a positive MySQL INT UNSIGNED id, or raise ValueError"""
    try:
        number = int(value)
    except ValueError:
        number = 0

    if not 1 <= number <= MAX_ID:
        raise ValueError(f"Enter a valid {label} ID")
    return number


def fetch_movies(connection):
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT movie_id, title, duration_min FROM movies ORDER BY movie_id"
        )
        movies = cursor.fetchall()
    connection.rollback()
    return movies


def print_movies(connection):
    movies = fetch_movies(connection)
    print("\nMovies")
    for movie_id, title, duration_min in movies:
        print(f"#{movie_id} {title} ({duration_min} min)")


def fetch_movie_languages(connection, movie_id):
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT l.language_id, l.name, ml.is_original
            FROM movie_languages AS ml
            JOIN languages AS l ON l.language_id = ml.language_id
            WHERE ml.movie_id = %s
            ORDER BY l.language_id
            """,
            (movie_id,),
        )
        languages = cursor.fetchall()
    connection.rollback()
    return languages


def print_movie_languages(connection, movie_id):
    """Print the movie's languages and return False if it has none"""
    languages = fetch_movie_languages(connection, movie_id)
    if not languages:
        return False

    print("\nAvailable languages")
    for language_id, name, is_original in languages:
        original = " (original)" if is_original else ""
        print(f"#{language_id} {name}{original}")
    return True


def fetch_theaters(connection):
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT theater_id, capacity, supports_3d, enhanced_sound
            FROM theaters
            ORDER BY theater_id
            """
        )
        theaters = cursor.fetchall()
    connection.rollback()
    return theaters


def print_theaters(connection):
    theaters = fetch_theaters(connection)
    print("\nTheaters")
    for theater_id, capacity, supports_3d, enhanced_sound in theaters:
        has_3d = "Yes" if supports_3d else "No"
        has_sound = "Yes" if enhanced_sound else "No"
        print(
            f"#{theater_id} | {capacity} seats | 3D {has_3d} | "
            f"Enhanced sound {has_sound}"
        )


def add_screening_prompt(connection):
    """Ask for the screening details and try to add it"""
    try:
        print_movies(connection)
        movie_id = parse_id(input("Movie ID: ").strip(), "movie")

        if not print_movie_languages(connection, movie_id):
            print(f"Movie {movie_id} does not exist")
            return

        language_id = parse_id(input("Language ID: ").strip(), "language")

        print_theaters(connection)
        theater_id = parse_id(input("Theater ID: ").strip(), "theater")

        print("Times are local to the cinema (Europe/Rome)")
        screening_date = parse_date(input("Date (YYYY-MM-DD): ").strip())
        screening_time = parse_time(input("Start time (HH:MM): ").strip())
        if screening_date is None or screening_time is None:
            raise ValueError("Enter both a date and a start time")
    except ValueError as error:
        print(error)
        return

    starts_at = datetime.combine(screening_date, screening_time)
    message = create_screening(
        connection, movie_id, theater_id, language_id, starts_at,
    )

    if message is None:
        print(f"Screening added for {starts_at:%Y-%m-%d %H:%M}")
    else:
        print(f"Screening not added. {message}")


def ask_schedule_date():
    """Return a date to filter by, None for all dates, or raise ValueError"""
    return parse_date(input("Date (YYYY-MM-DD, Enter for all): ").strip())


def view_schedule_prompt(connection):
    try:
        rows = fetch_schedule(connection, ask_schedule_date())
    except ValueError as error:
        print(error)
        return

    if not rows:
        print("No screenings found")
        return

    print("\nScreening schedule (Europe/Rome)")
    for (screening_id, theater_id, title, language, starts_at,
            duration_min, capacity, tickets_sold, remaining) in rows:
        ends_at = starts_at + timedelta(minutes=duration_min)
        print(
            f"#{screening_id} | Theater {theater_id} | "
            f"{starts_at:%Y-%m-%d %H:%M}-{ends_at:%H:%M} | {title} | {language}"
        )


def view_capacity_prompt(connection):
    try:
        rows = fetch_schedule(connection, ask_schedule_date())
    except ValueError as error:
        print(error)
        return

    if not rows:
        print("No screenings found")
        return

    print("\nRemaining capacity (Europe/Rome)")
    for (screening_id, theater_id, title, language, starts_at,
            duration_min, capacity, tickets_sold, remaining) in rows:
        print(
            f"#{screening_id} | {starts_at:%Y-%m-%d %H:%M} | "
            f"Theater {theater_id} | {title} | "
            f"Sold {tickets_sold}/{capacity} | Remaining {remaining}"
        )
