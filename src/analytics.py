"""Display ticket sales and revenue by movie."""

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
