# Transactional ticket purchases for issue #12

**Buy tickets** is option 2 in the customer menu. A signed-in customer chooses
one screening, a positive whole-number ticket quantity, and an active payment
method they own. A successful purchase saves one row in `purchases` and
increments `screenings.tickets_sold` by that quantity. Both writes commit
together, and a failed attempt rolls back both. This implements the booking
transaction in assignment Step 6 on p. 6 and the rollback check on p. 7.
[Assignment](../project_requirements.pdf) · [Acceptance criteria](acceptance_criterias.md)

## Why the transaction needs locks

The search result shows how many seats were available when the search ran.
Two customers can both see the last seat. Booking uses an exclusive lock
(`SELECT ... FOR UPDATE`) on the screening row so the second buyer waits.
When the first transaction commits or rolls back, the second buyer acquires
the lock and checks the current sold count. If the first buyer took the last
seat, the second sees no remaining capacity and the purchase is rejected.

Booking also takes a shared lock (`FOR SHARE`) on the chosen payment method.
Other bookings can check the same active card, and an update to deactivate it
waits until the bookings holding the shared lock finish. The screening lock
protects the availability decision. The transaction makes the purchase row
and the counter update atomic.
[Team assumptions A08–A14](assumptions.md)

## How booking works

1. `client.py` calls `handle_buy_tickets()` with the signed-in user and the
   existing MySQL connection. The handler gathers input and shows masked
   payment methods before starting the purchase. Listing methods ends its own
   read transaction, so it runs before booking takes any locks.
2. `purchase_tickets()` checks the customer role, ID ranges, and quantity.
   It starts an explicit transaction, locks the screening by ID, and reads
   `starts_at` and the current `tickets_sold` from the locking query. It then
   reads the theater capacity and pricing inputs and checks that the quantity
   fits within `capacity - tickets_sold`.
3. The payment lookup binds both the selected ID and the authenticated customer
   ID. It requires an active credit or debit card and checks the stored test
   card number and billing address. Invalid or foreign methods get the same
   rejection.
4. The shared `ticket_price()` function calculates a `Decimal` unit price,
   which booking multiplies by the quantity. The time check compares the
   current `Europe/Rome` time with
   the screening start, after any lock wait. Sales close exactly at the start.
   The `tzdata` dependency supplies Rome time zone data on Windows, and
   the optional `now` argument makes time-sensitive tests repeatable.
5. Booking stores the unit price and total with the customer, screening, and
   payment method IDs. It saves the generated purchase ID, updates the sold
   count for that screening, and checks that the update affected exactly one row.
6. The cursor closes before commit. If an exception occurs inside the
   transaction, booking rolls back and passes the exception back to the caller.
   Commit or rollback releases the locks. The menu displays the receipt after
   commit, or the reason for an expected rejection. Purchase history displays
   the stored total.

[Booking code](../src/booking.py) · [Customer menu](../src/client.py) · [Payment methods](../src/payment_methods.py) · [Shared pricing](pricing.md) · [Schema](../sql/schema.sql)

## Prepare a clean booking test database

1. Start MySQL and create an empty disposable database named
   `movie_ticketing_booking_test`. Select it and load
   [`sql/schema.sql`](../sql/schema.sql), then [`data.sql`](../data.sql).
   Give the local application account `SELECT`, `INSERT`, and `UPDATE`
   access on this test database. Follow the [README setup and reset
   instructions](../README.md#load-and-reset-the-demo-data).
2. From the project root, copy [`config.example.ini`](../config.example.ini)
   to `private/config.booking-test.ini`. Set `database` to
   `movie_ticketing_booking_test` and fill in the local connection settings.
   The `private/` folder is Git-ignored.
3. In PowerShell, install the pinned dependencies and check the connection.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B src/check_connection.py --config private/config.booking-test.ini
```

The connection check should report `movie_ticketing_booking_test` and eight
movies. Run the rollback and commit check before any menu purchases. Its
successful case adds two tickets to the fixture, so start with a fresh seed
again for a repeat run.

## Verify rollback and commit

Paste the whole block into PowerShell from the project root. It runs the
booking function with customer `2`, screening `8`, payment method `1`,
and a fixed clock of January 10, 2027 at 12:00 in `Europe/Rome`.

The first attempt confirms that both writes are visible inside the booking
transaction and then forces a failure immediately before commit. A fresh
connection checks that neither change was saved. The second attempt commits
the same purchase, and a fresh connection checks both saved changes.

```powershell
@'
import sys
from datetime import datetime
from decimal import Decimal
from unittest.mock import patch
from zoneinfo import ZoneInfo

sys.path.insert(0, "src")
from booking import purchase_tickets
from database import get_connection

config = "private/config.booking-test.ini"
customer = {"user_id": 2, "role": "customer"}
test_time = datetime(2027, 1, 10, 12, tzinfo=ZoneInfo("Europe/Rome"))

def screening_state(connection):
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT s.tickets_sold, COUNT(p.purchase_id), SUM(p.ticket_quantity)
            FROM screenings AS s
            LEFT JOIN purchases AS p ON p.screening_id = s.screening_id
            WHERE s.screening_id = %s
            GROUP BY s.screening_id, s.tickets_sold
            """, (8,))
        return cursor.fetchone()

def committed_state():
    with get_connection(config) as observer:
        return screening_state(observer)

with get_connection(config) as connection:
    if connection.database != "movie_ticketing_booking_test":
        raise SystemExit("Use the disposable movie_ticketing_booking_test database.")

    before = committed_state()
    assert before == (5, 1, 5), f"Expected a fresh seed. Found {before}."

    failure = RuntimeError("Injected failure before COMMIT")

    def fail_before_commit():
        assert screening_state(connection) == (7, 2, 7)
        raise failure

    with patch.object(connection, "commit", side_effect=fail_before_commit):
        try:
            purchase_tickets(connection, customer, 8, 2, 1, now=test_time)
        except RuntimeError as error:
            if error is not failure:
                raise
        else:
            raise AssertionError("Expected the injected failure.")

    assert committed_state() == before
    print("PASS: rollback left 5 sold and 1 purchase.")

    purchase_id, total = purchase_tickets(
        connection, customer, 8, 2, 1, now=test_time
    )
    assert total == Decimal("36.80"), total
    assert committed_state() == (7, 2, 7)
    print(f"PASS: purchase #{purchase_id} committed for EUR {total:.2f}, with 7 sold and 2 purchases.")
'@ | .\.venv\Scripts\python.exe -B -
```

### Observed results

Verified on a fresh isolated MySQL 8.0.46 database using Python 3.12.4 and
Connector/Python 26.10.0. The counts below are for screening `8`.

| Check | Sold count | Purchase rows | Sum of purchase quantities | Result |
| --- | ---: | ---: | ---: | --- |
| Fresh seed, read by an observer | 5 | 1 | 5 | Starting state confirmed |
| Immediately before the injected failure, read inside the transaction | 7 | 2 | 7 | Both writes had executed |
| After rollback, read by a fresh observer | 5 | 1 | 5 | Both changes were undone |
| After successful commit, read by a fresh observer | 7 | 2 | 7 | One new purchase for two tickets, EUR 36.80 |

Zero quantity, insufficient capacity, a foreign payment method, inactive
method `5` for customer `5`, and the exact screening cutoff also rejected
the purchase with the committed state unchanged. The cutoff check used
January 11, 2027 at 12:00 in `Europe/Rome`.

## Verify the customer menu

Launch the app with the same test config after the automated check.

```powershell
.\.venv\Scripts\python.exe -B src/main.py --config private/config.booking-test.ini
```

Sign in as customer `2` (`macro.walliani@example.test`) with the synthetic
password in [`data.sql`](../data.sql). For option 1, use `Revengers`,
`Action`, `English`, `2027-01-11`, and `12:00` to find screening `8`.
The menu uses the live Rome clock, so this fixture accepts purchases through
the menu before January 11, 2027 at 12:00 in `Europe/Rome`.

| Action | Observed result |
| --- | --- |
| Search after the automated check | Screening `8` shows 33 seats available at EUR 18.40 per ticket. |
| Option 2, screening `8`, quantity `34`, method `1` | Rejected with 33 tickets remaining. |
| Option 2, screening `8`, quantity `1`, method `3` | Rejected because the method belongs to another customer. |
| Option 2, screening `8`, quantity `1`, method `1` | One-ticket receipt for EUR 18.40. |
| Option 3, then repeat the search | The purchase appears in history, and screening `8` shows 32 seats available. |

## Last-ticket demonstration

Run [`tests/check_last_ticket.py`](../tests/check_last_ticket.py) using the
[README setup and commands](../README.md#reset-the-last-ticket-fixture).
The test first checks that screening `15` has 10 seats and exactly two
existing purchases totaling 9 tickets.

The script opens two independent MySQL connections. Each buyer pauses at a
`Barrier` until both connections are ready. Then both buyers call the same
`purchase_tickets()` function used by the customer menu, each for one ticket.
MySQL's screening-row lock allows one buyer at a time to check capacity and
finish the transaction. Either buyer can win.

The script checks that one purchase succeeded and the other was rejected with
zero tickets remaining. It reads the stored rows again and verifies 10 tickets
sold, the original purchases intact, and exactly one new one-ticket purchase.
Load the [last-ticket fixture](demo_data.md#scenario-ids) into an empty test
database before each repeat run.

Verified on two fresh MySQL 8.0.46 databases. Both runs passed, and a second
run on each already-used database exited before attempting another purchase.
