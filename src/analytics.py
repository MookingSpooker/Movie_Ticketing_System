"""Display the administrator's revenue, occupancy, and sold-out screening reports."""

from datetime import datetime, time

from screening_management import cinema_now
from screening_search import parse_date

MOVIE_REVENUE_SQL = """
SELECT m.title,
       COALESCE(SUM(p.ticket_quantity), 0) AS tickets_sold,
       COALESCE(SUM(p.total_amount), 0.00) AS revenue
FROM movies AS m
LEFT JOIN screenings AS s ON s.movie_id = m.movie_id
LEFT JOIN purchases AS p ON p.screening_id = s.screening_id
GROUP BY m.movie_id, m.title
ORDER BY revenue DESC, m.title, m.movie_id
"""


OCCUPANCY_BY_SLOT_SQL = """
SELECT WEEKDAY(s.starts_at) AS weekday_index,
       (HOUR(s.starts_at) DIV 3) * 3 AS slot_hour,
       COUNT(*) AS screening_count,
       SUM(s.tickets_sold) AS tickets_sold,
       SUM(t.capacity) AS total_seats,
       ROUND(100.00 * SUM(s.tickets_sold) / SUM(t.capacity), 1) AS occupancy_percent
FROM screenings AS s
JOIN theaters AS t ON t.theater_id = s.theater_id
JOIN movies AS m ON m.movie_id = s.movie_id
WHERE s.starts_at >= %s
  AND s.starts_at <= %s
  AND TIMESTAMPADD(MINUTE, m.duration_min, s.starts_at) <= %s
GROUP BY weekday_index, slot_hour
ORDER BY occupancy_percent DESC, screening_count DESC, weekday_index, slot_hour
"""

SOLD_OUT_BY_MOVIE_SQL = """
SELECT m.movie_id, m.title,
       COUNT(s.screening_id) AS screening_count,
       COUNT(CASE WHEN s.tickets_sold = t.capacity THEN 1 END) AS sold_out_count,
       ROUND(
           100.00 * COUNT(CASE WHEN s.tickets_sold = t.capacity THEN 1 END)
           / NULLIF(COUNT(s.screening_id), 0),
           1
       ) AS sold_out_percent
FROM movies AS m
LEFT JOIN screenings AS s ON s.movie_id = m.movie_id
  AND s.starts_at >= %s
  AND s.starts_at <= %s
  AND TIMESTAMPADD(MINUTE, m.duration_min, s.starts_at) <= %s
LEFT JOIN theaters AS t ON t.theater_id = s.theater_id
GROUP BY m.movie_id, m.title
ORDER BY sold_out_percent DESC, sold_out_count DESC, m.title, m.movie_id
"""

WEEKDAY_NAMES = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def view_movie_revenue(connection):
    """Show total ticket sales and recorded revenue for every catalog movie."""
    with connection.cursor() as cursor:
        cursor.execute(MOVIE_REVENUE_SQL)
        movies = cursor.fetchall()

    connection.rollback()

    if not movies:
        print("No movies found.")
        return

    print("\nRevenue by movie")
    for title, tickets_sold, revenue in movies:
        print(f"{title} | Tickets sold: {tickets_sold} | Revenue: EUR {revenue:.2f}")


def read_report_period():
    """Prompt for inclusive dates, returning None if canceled or invalid."""
    try:
        start_date = parse_date(input("Start date (YYYY-MM-DD, Enter to go back): ").strip())
        if start_date is None:
            return None

        end_date = parse_date(input("End date (YYYY-MM-DD, Enter to go back): ").strip())
        if end_date is None:
            return None
    except ValueError as error:
        print(error)
        return None

    if end_date < start_date:
        print("End date must be on or after the start date.")
        return None

    return start_date, end_date


def fetch_completed_screening_report(connection, sql, start_date, end_date):
    """Run a report with inclusive screening dates and the cinema's current time."""
    period_start = datetime.combine(start_date, time.min)
    period_end = datetime.combine(end_date, time(23, 59, 59))
    with connection.cursor() as cursor:
        cursor.execute(sql, (period_start, period_end, cinema_now()))
        rows = cursor.fetchall()

    connection.rollback()
    return rows


def view_occupancy_by_slot(connection):
    """Show occupancy by weekday and three-hour start time for completed screenings."""
    period = read_report_period()
    if period is None:
        return

    start_date, end_date = period
    rows = fetch_completed_screening_report(
        connection, OCCUPANCY_BY_SLOT_SQL, start_date, end_date
    )

    if not rows:
        print("No completed screenings in that period.")
        return

    print(f"\nScreening occupancy from {start_date} to {end_date} (Europe/Rome)")
    print(
        f"{'Day':<3}  {'Start time':<11}  {'Screenings':>10}  "
        f"{'Tickets sold':>12}  {'Total seats':>11}  {'Occupancy':>9}"
    )
    for weekday, slot_hour, screening_count, tickets_sold, total_seats, occupancy in rows:
        slot_end = (slot_hour + 3) % 24
        time_slot = f"{slot_hour:02d}:00-{slot_end:02d}:00"
        print(
            f"{WEEKDAY_NAMES[weekday]:<3}  {time_slot}  {screening_count:>10}  "
            f"{tickets_sold:>12}  {total_seats:>11}  {occupancy:>8.1f}%"
        )


def view_sold_out_by_movie(connection):
    """Show completed screenings, sellouts, and the sellout share for each movie."""
    period = read_report_period()
    if period is None:
        return

    start_date, end_date = period
    movies = fetch_completed_screening_report(
        connection, SOLD_OUT_BY_MOVIE_SQL, start_date, end_date
    )
    if not movies:
        print("No movies found.")
        return

    print(f"\nSold-out screenings by movie from {start_date} to {end_date} (Europe/Rome)")
    for movie_id, title, screening_count, sold_out_count, sold_out_percent in movies:
        sold_out_rate = "N/A" if sold_out_percent is None else f"{sold_out_percent:.1f}%"
        print(
            f"#{movie_id} {title} | Completed screenings: {screening_count} | "
            f"Sold out: {sold_out_count} | Sold-out rate: {sold_out_rate}"
        )
