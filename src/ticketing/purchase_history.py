"""Display the signed-in customer's purchases."""

PURCHASE_HISTORY_SQL = """
    SELECT p.purchase_id, m.title, s.theater_id, s.starts_at,
            l.name AS screening_language, p.ticket_quantity, p.total_amount
    FROM purchases AS p
    JOIN screenings AS s ON s.screening_id = p.screening_id
    JOIN movies AS m ON m.movie_id = s.movie_id
    JOIN languages AS l ON l.language_id = s.language_id
    WHERE p.user_id = %s
    ORDER BY s.starts_at DESC, p.purchase_id DESC
"""


def fetch_purchases(connection, customer_id):
    with connection.cursor(dictionary=True) as cursor:
        cursor.execute(PURCHASE_HISTORY_SQL, (customer_id,))
        purchases = cursor.fetchall()

    connection.rollback()
    return purchases


def view_previous_purchases(connection, customer_id):
    purchases = fetch_purchases(connection, customer_id)
    if not purchases:
        print("You have no previous purchases.")
        return

    print("\nPrevious purchases (Europe)")
    for purchase in purchases:
        print(
            f"#{purchase['purchase_id']} | {purchase['title']} | "
            f"Theater {purchase['theater_id']} | "
            f"{purchase['starts_at']:%Y-%m-%d %H:%M} | "
            f"{purchase['screening_language']} | "
            f"Tickets: {purchase['ticket_quantity']} | "
            f"Total: EUR {purchase['total_amount']:.2f}"
        )
