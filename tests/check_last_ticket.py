"""Check two concurrent purchases of the last ticket on a fresh demo database."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
import sys
from threading import Barrier, BrokenBarrierError
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import mysql.connector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from database import get_connection
from ticketing.booking import BookingRejected, purchase_tickets


SCREENING_ID = 15
BUYERS = ((2, 1), (3, 3))  # (customer ID, payment method ID)


def read_screening_state(connection):
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT t.capacity, s.tickets_sold
            FROM screenings AS s
            JOIN theaters AS t ON t.theater_id = s.theater_id
            WHERE s.screening_id = %s
            """,
            (SCREENING_ID,),
        )
        screening = cursor.fetchone()

        cursor.execute(
            """
            SELECT purchase_id, ticket_quantity
            FROM purchases
            WHERE screening_id = %s
            ORDER BY purchase_id
            """,
            (SCREENING_ID,),
        )
        purchases = cursor.fetchall()

    connection.rollback()
    if screening is None:
        raise RuntimeError(f"Screening {SCREENING_ID} is missing. Load the demo data.")
    return screening, purchases


def attempt_purchase(connection, ready, buyer, now):
    customer_id, method_id = buyer
    customer = {"user_id": customer_id, "role": "customer"}
    ready.wait(timeout=10)
    try:
        purchase_id, total = purchase_tickets(
            connection, customer, SCREENING_ID, 1, method_id, now=now
        )
    except BookingRejected as error:
        return connection.connection_id, None, str(error)
    return connection.connection_id, purchase_id, f"Purchase #{purchase_id}, EUR {total:.2f}"


def attempt_on_second_connection(config_path, ready, now):
    try:
        with get_connection(config_path) as connection:
            return attempt_purchase(connection, ready, BUYERS[1], now)
    except (OSError, ValueError, mysql.connector.Error):
        ready.abort()
        raise


def check_last_ticket(config_path):
    now = datetime(2027, 1, 10, 12, 0, tzinfo=ZoneInfo("Europe/Rome"))
    with get_connection(config_path) as connection:
        screening, purchases_before = read_screening_state(connection)
        if screening != (10, 9) or len(purchases_before) != 2 or (
            sum(quantity for _, quantity in purchases_before) != 9
        ):
            raise RuntimeError(
                f"Screening {SCREENING_ID} must start with 9 of 10 tickets sold "
                "in two purchases. Reload schema.sql and data.sql in an empty test database."
            )

        print(f"Before ({connection.database}, screening {SCREENING_ID}): 9/10 sold, 2 purchases")
        ready = Barrier(2)
        with ThreadPoolExecutor(max_workers=1) as executor:
            second_attempt = executor.submit(
                attempt_on_second_connection, config_path, ready, now
            )
            try:
                first_result = attempt_purchase(connection, ready, BUYERS[0], now)
            except BrokenBarrierError:
                second_attempt.result()
                raise
            results = (first_result, second_attempt.result())

        screening, purchases_after = read_screening_state(connection)

    for (customer_id, _), (connection_id, purchase_id, message) in zip(BUYERS, results):
        status = "Confirmed" if purchase_id is not None else "Rejected"
        print(f"Customer {customer_id} (connection {connection_id}): {status}. {message}")

    confirmed = [purchase_id for _, purchase_id, _ in results if purchase_id is not None]
    rejected = [message for _, purchase_id, message in results if purchase_id is None]
    if results[0][0] == results[1][0]:
        raise RuntimeError("Expected two independent MySQL connections.")
    if len(confirmed) != 1 or rejected != ["Tickets remaining: 0"]:
        raise RuntimeError("Expected one successful purchase and one sold-out rejection.")

    expected_purchases = sorted(purchases_before + [(confirmed[0], 1)])
    if screening != (10, 10) or purchases_after != expected_purchases:
        raise RuntimeError("Expected 10 tickets sold and exactly one new one-ticket purchase.")

    print("After: 10/10 sold, 3 purchases (exactly 1 new purchase)")
    print("PASS: only one customer bought the last ticket.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config", type=Path, required=True, help="Config for the disposable test database"
    )
    args = parser.parse_args()

    try:
        check_last_ticket(args.config)
    except BrokenBarrierError:
        print(
            "Last-ticket check failed: the two buyers did not reach the start together.",
            file=sys.stderr,
        )
        return 1
    except (
        OSError, ValueError, RuntimeError, ZoneInfoNotFoundError, mysql.connector.Error
    ) as error:
        print(f"Last-ticket check failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
