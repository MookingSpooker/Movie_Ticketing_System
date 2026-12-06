"""Buy tickets for one screening in a single transaction."""

from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .payment_methods import MAX_PAYMENT_METHOD_ID, list_payment_methods
from .pricing import ticket_price


MAX_SCREENING_ID = 4_294_967_295 # MYSQL INT UNSIGNED max num


class BookingRejected(Exception):
    """The purchase request did not meet a booking rule"""


def purchase_tickets(
        connection, user, screening_id, quantity, payment_method_id, *, now=None
):
    """Return (purchase_id, totla _amount) after committing a successful booking"""
    if user['role'] != "customer":
        raise BookingRejected("Only customers can buy tickets")
    if type(screening_id) is not int or not 1 <= screening_id <= MAX_SCREENING_ID:
        raise BookingRejected("Enter a valid screening ID")
    if type(quantity) is not int or quantity < 1:
        raise BookingRejected("Enter a positive whole-number ticket quantity")
    if (
        type(payment_method_id) is not int
        or not 1 <= payment_method_id <= MAX_PAYMENT_METHOD_ID
    ):
        raise BookingRejected("Enter a valid payment method ID")

    customer_id = user['user_id']
    cinema_zone = ZoneInfo('Europe/Rome')
    if now is not None and now.utcoffset() is None:
        raise ValueError("The test time must include a time zone")

    connection.start_transaction()
    try:
        with connection.cursor(dictionary=True, buffered=True) as cursor:
            cursor.execute(
                """
                SELECT starts_at, tickets_sold
                FROM screenings
                WHERE screening_id = %s
                FOR UPDATE
                """,
                (screening_id,),
            )
            screening = cursor.fetchone()
            if screening is None:
                raise BookingRejected("Screening not found.")

            cursor.execute(
                """
                SELECT t.capacity, t.supports_3d, t.enhanced_sound, m.release_date
                FROM screenings AS s
                JOIN theaters AS t ON t.theater_id = s.theater_id
                JOIN movies AS m ON m.movie_id = s.movie_id
                WHERE s.screening_id = %s
                """,
                (screening_id,),
            )
            details = cursor.fetchone()
            if details is None:
                raise BookingRejected("Screening details are unavailable")

            remaining = details['capacity'] - screening['tickets_sold']
            if quantity > remaining:
                raise BookingRejected(f"Tickets remaining: {max(remaining, 0)}")

            cursor.execute(
                """
                SELECT card_number, billing_address
                FROM payment_methods
                WHERE payment_method_id = %s
                    AND user_id = %s
                    AND is_active = TRUE
                    AND payment_type IN ('credit_card', 'debit_card')
                FOR SHARE
                """,
                (payment_method_id, customer_id),
            )
            method = cursor.fetchone()
            if method is None or (
                not method['card_number'].isascii()
                or not method['card_number'].isdecimal()
                or not method['billing_address'].strip()
            ):
                raise BookingRejected("Choose an active, usable payment method from your account")

            starts_at = screening['starts_at']
            unit_price = ticket_price(
                supports_3d=details['supports_3d'],
                enhanced_sound=details['enhanced_sound'],
                release_date=details['release_date'],
                screening_start=starts_at,
            )
            total_amount = unit_price * quantity

            # MySQL stores starts_at as a timezone-free Rome wall-clock time.
            current_time = (
                datetime.now(cinema_zone) if now is None else now.astimezone(cinema_zone)
            )
            if current_time.replace(tzinfo=None) >= starts_at:
                raise BookingRejected("Ticket Sales have closed for this screening")

            cursor.execute(
                """
                INSERT INTO purchases
                    (user_id, screening_id, payment_method_id,
                    ticket_quantity, unit_price, total_amount)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (customer_id, screening_id, payment_method_id,
                 quantity, unit_price, total_amount),
            )
            purchase_id = cursor.lastrowid

            cursor.execute(
                """
                UPDATE screenings
                SET tickets_sold = tickets_sold + %s
                WHERE screening_id = %s
                """,
                (quantity, screening_id),
            )
            if cursor.rowcount != 1:
                raise BookingRejected("Could not update the screening's sold ticket count")

        connection.commit()
    except BaseException:
        connection.rollback()
        raise

    return purchase_id, total_amount

def handle_buy_tickets(connection, user):
    """Read the customer's choices and report the purchase results."""
    try:
        screening_id = int(input("Screening ID from search: "))
        quantity = int(input("Number of tickets: "))
    except ValueError:
        print("Enter whole numbers for the screening ID and ticket quantity")
        return

    list_payment_methods(connection, user['user_id'])
    method_input = input("Payment method ID (Enter to go back): ").strip()
    if not method_input:
        return

    try:
        payment_method_id = int(method_input)
    except ValueError:
        print("Enter a whole number for the payment method ID")
        return

    try:
        purchase_id, total_amount = purchase_tickets(
            connection, user, screening_id, quantity, payment_method_id
        )
    except BookingRejected as error:
        print(f"Purchase rejected. {error}")
    except ZoneInfoNotFoundError:
        print("Purchase unavailable. INstall the project's timezone data dependancy.")
    else:
        print(
            f"Purchase #{purchase_id} confirmed. "
            f"Tickets: {quantity}. Total: EUR {total_amount:.2f}."
        )