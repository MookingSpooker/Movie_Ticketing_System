# Transactional ticket purchases

Booking locks the selected screening with `SELECT ... FOR UPDATE` and checks capacity against the locked sold count. A competing buyer waits for that lock and then reads the updated count. The transaction verifies an active payment method owned by the customer, inserts the purchase, and updates `screenings.tickets_sold`. Commit saves both writes, and rollback undoes both. [Booking implementation](../src/ticketing/booking.py)

## Test databases

Create a fresh disposable database for each demonstration. Follow the main setup instructions using the database name below, grant the local MySQL user access, and load the listed files in order. Create the Git-ignored `private/` directory if needed. Copy the configuration template to the listed path and set the connection fields to match the test database. Run the demonstration commands from the repository root. [Database setup](../README.md#set-up-the-demo) · [Configuration template](../config.example.ini)

| Demonstration | Database | SQL files | Configuration |
| --- | --- | --- | --- |
| Booking rollback and success | `movie_ticketing_booking` | `sql/schema.sql`, `sql/data.sql` | `private/config.booking.ini` |
| Last-ticket race | `movie_ticketing_race` | `sql/schema.sql`, `sql/data.sql` | `private/config.race.ini` |
| CLI input checks | `movie_ticketing_cli_test` | `sql/schema.sql`, `sql/data.sql` | `private/config.cli-test.ini` |
| Transaction smoke test | `movie_ticketing_test` | `sql/schema.sql` | `private/config.connection-test.ini` |

## Booking rollback and success

The check buys two tickets for screening 8 as customer 2 using payment method 1. It uses a fixed Rome time, so it can run after the demo screening date. The first attempt confirms that both writes are visible to the buyer before forcing an error at commit. After rollback, the buyer and a separate observer both see 5 sold tickets and 1 purchase. The retry commits and the observer sees 7 sold tickets and 2 purchases. [Booking rollback check](../tests/check_booking_rollback.py)

| Platform | Command |
| --- | --- |
| Windows (PowerShell) | `.\.venv\Scripts\python.exe -B tests/check_booking_rollback.py --config private/config.booking.ini` |
| macOS / Linux | `.venv/bin/python -B tests/check_booking_rollback.py --config private/config.booking.ini` |

The successful retry saves a purchase in the test database. Load the schema and seed into a fresh database before repeating the check.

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
