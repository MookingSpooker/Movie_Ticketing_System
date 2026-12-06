"""Check that a failed booking rolls back both writes on a fresh demo database."""

import argparse
from datetime import datetime
from decimal import Decimal
from pathlib import Path
import sys
from unittest.mock import patch
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import mysql.connector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from database import get_connection
from ticketing.booking import BookingRejected, purchase_tickets


SCREENING_ID = 8
INITIAL_STATE = (5, 1)
BOOKED_STATE = (7, 2)


def read_screening_state(connection):
    """Read the sold count and purchase count in the current transaction."""
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT s.tickets_sold, COUNT(p.purchase_id)
            FROM screenings AS s
            LEFT JOIN purchases AS p ON p.screening_id = s.screening_id
            WHERE s.screening_id = %s
            GROUP BY s.screening_id, s.tickets_sold
            """,
            (SCREENING_ID,),
        )
        return cursor.fetchone()


def check_booking_rollback(config_path):
    customer = {"user_id": 2, "role": "customer"}
    now = datetime(2027, 1, 10, 12, 0, tzinfo=ZoneInfo("Europe/Rome"))
    failure = RuntimeError("Injected failure before commit")

    with get_connection(config_path) as buyer, get_connection(config_path) as observer:
        if read_screening_state(observer) != INITIAL_STATE:
            raise RuntimeError(
                f"Screening {SCREENING_ID} must start with 5 sold tickets and 1 purchase. "
                "Load schema.sql and data.sql in a fresh test database."
            )
        observer.rollback()

        def fail_commit():
            if read_screening_state(buyer) != BOOKED_STATE:
                raise RuntimeError("Expected both booking writes before the injected failure.")
            raise failure

        with patch.object(buyer, "commit", side_effect=fail_commit):
            try:
                purchase_tickets(buyer, customer, SCREENING_ID, 2, 1, now=now)
            except RuntimeError as error:
                if error is not failure:
                    raise
            else:
                raise RuntimeError("Expected the booking to fail before commit.")

        buyer_state = read_screening_state(buyer)
        observer_state = read_screening_state(observer)
        if buyer_state != INITIAL_STATE or observer_state != INITIAL_STATE:
            raise RuntimeError("The failed booking left a purchase or a changed sold count.")
        buyer.rollback()
        observer.rollback()
        print("After rollback: 5 sold, 1 purchase")

        purchase_id, total = purchase_tickets(buyer, customer, SCREENING_ID, 2, 1, now=now)
        if read_screening_state(observer) != BOOKED_STATE or total != Decimal("36.80"):
            raise RuntimeError("Expected 7 sold tickets, 2 purchases, and a total of EUR 36.80.")

    print(f"After commit: 7 sold, 2 purchases. Purchase #{purchase_id} cost EUR {total:.2f}")
    print("PASS: rollback removed both writes and the retry committed them.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--config", type=Path, required=True, help="Config for the disposable booking database"
    )
    args = parser.parse_args()

    try:
        check_booking_rollback(args.config)
    except (
        BookingRejected, OSError, ValueError, RuntimeError, ZoneInfoNotFoundError, mysql.connector.Error
    ) as error:
        print(f"Booking rollback check failed. {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
