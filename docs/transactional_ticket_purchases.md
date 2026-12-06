# Transactional ticket purchases

Booking locks the selected screening with `SELECT ... FOR UPDATE` and checks capacity against the locked sold count. A competing buyer waits for that lock and then reads the updated count. The transaction verifies an active payment method owned by the customer, inserts the purchase, and updates `screenings.tickets_sold`. Commit saves both writes, and rollback undoes both. [Booking implementation](../src/booking.py)

## Test databases

Create a fresh disposable database for each demonstration. Follow the main setup instructions using the database name below, grant the local MySQL user access, and load the listed files in order. Create the Git-ignored `private/` directory if needed. Copy the configuration template to the listed path and set the connection fields to match the test database. Run the demonstration commands from the repository root. [Database setup](../README.md#set-up-the-demo) · [Configuration template](../config.example.ini)

| Demonstration | Database | SQL files | Configuration |
| --- | --- | --- | --- |
| Booking rollback and success | `movie_ticketing_booking` | `sql/schema.sql`, `sql/data.sql` | `private/config.booking.ini` |
| Last-ticket race | `movie_ticketing_race` | `sql/schema.sql`, `sql/data.sql` | `private/config.race.ini` |
| CLI input checks | `movie_ticketing_cli_test` | `sql/schema.sql`, `sql/data.sql` | `private/config.cli-test.ini` |
| Transaction smoke test | `movie_ticketing_test` | `sql/schema.sql` | `private/config.connection-test.ini` |

## Booking rollback and success

Save this example as `private/check_booking_rollback.py`. It buys two tickets for screening 8 as customer 2 using payment method 1. A fixed Rome time keeps the scenario reproducible. The first attempt raises an error at commit, after both writes. The example checks the sold count and purchase count from the buyer connection and a separate observer. The second attempt runs normally and saves the purchase.

```python
from datetime import datetime
from decimal import Decimal
from pathlib import Path
import sys
from unittest.mock import patch
from zoneinfo import ZoneInfo

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))

from booking import purchase_tickets
from database import get_connection


def screening_state(connection):
    with connection.cursor() as cursor:
        cursor.execute(
            """
            SELECT s.tickets_sold, COUNT(p.purchase_id)
            FROM screenings AS s
            LEFT JOIN purchases AS p ON p.screening_id = s.screening_id
            WHERE s.screening_id = %s
            GROUP BY s.screening_id, s.tickets_sold
            """,
            (8,),
        )
        state = cursor.fetchone()
    connection.rollback()
    return state


config = root / "private" / "config.booking.ini"
customer = {"user_id": 2, "role": "customer"}
now = datetime(2027, 1, 10, 12, 0, tzinfo=ZoneInfo("Europe/Rome"))
failure = RuntimeError("Injected failure before commit")

with get_connection(config) as buyer, get_connection(config) as observer:
    assert screening_state(observer) == (5, 1), "Load a fresh demo database"
    with patch.object(buyer, "commit", side_effect=failure):
        try:
            purchase_tickets(buyer, customer, 8, 2, 1, now=now)
        except RuntimeError as error:
            if error is not failure:
                raise
        else:
            raise AssertionError("Expected the booking to fail before commit")

    assert screening_state(buyer) == screening_state(observer) == (5, 1)
    print("After rollback: 5 sold, 1 purchase")

    purchase_id, total = purchase_tickets(buyer, customer, 8, 2, 1, now=now)
    assert screening_state(observer) == (7, 2)
    assert total == Decimal("36.80")
    print(f"After commit: 7 sold, 2 purchases. Purchase #{purchase_id} cost EUR {total:.2f}")
```

| Platform | Command |
| --- | --- |
| Windows (PowerShell) | `.\.venv\Scripts\python.exe -B private/check_booking_rollback.py` |
| macOS / Linux | `.venv/bin/python -B private/check_booking_rollback.py` |

Load the schema and seed into a fresh database before repeating the example.

## Race for the last ticket

Screening 15 starts at 9 of 10 sold with two purchase rows. Two independent connections each try to buy one ticket. The check requires one success, one rejection with `Tickets remaining: 0`, and exactly one new one-ticket purchase. The final state is 10 of 10 sold with three purchase rows. Use a fresh seed for each run. [Last-ticket check](../tests/check_last_ticket.py)

| Platform | Command |
| --- | --- |
| Windows (PowerShell) | `.\.venv\Scripts\python.exe -B tests/check_last_ticket.py --config private/config.race.ini` |
| macOS / Linux | `.venv/bin/python -B tests/check_last_ticket.py --config private/config.race.ini` |

## CLI input checks

Launch the app with `--config private/config.cli-test.ini`. Use the demo credentials from the main README and restart the app after the invalid login check. [Run and sign in](../README.md#run-and-sign-in)

| Check | Steps | Expected result |
| --- | --- | --- |
| Invalid login | Enter the demo customer's email with an incorrect password three times. | Each attempt is rejected. The app exits after three failures. |
| Wrong payment method | Sign in as the demo customer and choose **2. Buy tickets**. Enter screening `8`, quantity `1`, and method `3`, which belongs to another customer. | The booking is rejected and the sold count and purchases stay the same. |
| Too many tickets | As the demo customer, choose **2. Buy tickets** and enter screening `8`, quantity `36`, and method `1`. | The booking is rejected with `Tickets remaining: 35`. |
| Screening outside opening hours | Sign in as the demo administrator. Choose **1. Add a movie screening**, select movie `1`, language `1`, and theater `1`. Use a future date and start time `09:59`. | The app rejects the screening because it starts before 10:00. |
| Overlapping screening | On a future date when theater 1 is empty, add movie `1` in language `1` in theater `1` at `10:00`. Try to add the same movie, language, and theater at `10:30` on that date. | The first screening saves. The second is rejected because the theater is busy until 11:40. |

## Transaction smoke test

The smoke test inserts and rolls back a temporary genre, then commits a second insert and verifies that another connection can see it. It removes the committed test row before exiting. [Smoke test](../tests/check_transactions.py)

| Platform | Command |
| --- | --- |
| Windows (PowerShell) | `.\.venv\Scripts\python.exe -B tests/check_transactions.py --config private/config.connection-test.ini` |
| macOS / Linux | `.venv/bin/python -B tests/check_transactions.py --config private/config.connection-test.ini` |
