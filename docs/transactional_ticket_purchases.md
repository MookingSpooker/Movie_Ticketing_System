# Transactional ticket purchases

## Run the transaction smoke test on refactoring

Create an empty disposable database named `movie_ticketing_test` using the [database setup instructions](../README.md#set-up-the-demo), then load [sql/schema.sql](../sql/schema.sql). Give the local MySQL user access to that database. Copy [config.example.ini](../config.example.ini) to `private/config.connection-test.ini` and set the connection fields for the test database. Create the Git-ignored `private/` directory if needed.

| Platform | Command from the repository root |
| --- | --- |
| Windows (PowerShell) | `.\.venv\Scripts\python.exe -B tests/check_transactions.py --config private/config.connection-test.ini` |
| macOS / Linux | `.venv/bin/python -B tests/check_transactions.py --config private/config.connection-test.ini` |

The [smoke test](../tests/check_transactions.py) inserts a temporary genre, rolls it back and verifies it disappeared. It commits a second insert, verifies visibility from a separate connection and then removes the test row.

## Booking demonstration on published main

Published `main` contains `src/booking.py` and `tests/check_last_ticket.py`. The booking transaction locks the screening row with `SELECT ... FOR UPDATE` and checks capacity against the locked sold count. A competing buyer waits and then reads the updated count. The transaction verifies an active payment method owned by the customer, inserts the purchase and updates `screenings.tickets_sold`. Commit saves both writes, and rollback undoes both.

Use a separate, freshly seeded database and a configuration pointing to it. Run the booking and race scenarios from the published `main` version with that version’s dependencies.

- **Rollback and successful purchase.** Use screening 8, customer 2, method 1, two tickets and a fixed clock of January 10, 2027 at 12:00 in `Europe/Rome`. The injected failure immediately before commit leaves 5 sold and 1 purchase. The successful attempt leaves 7 sold and 2 purchases and records a total of EUR 36.80. View the reproducible Python example with `git show origin/main:docs/transactional_ticket_purchases.md`.
- **Race for the last ticket.** Use a fresh database such as `movie_ticketing_race`, with settings in `private/config.race.ini`. Screening 15 starts at 9 of 10 sold and two purchase rows. Two independent buyer connections each request one ticket. One succeeds and one receives `Tickets remaining: 0`. The final state is 10 of 10 sold and three purchase rows, including exactly one new one-ticket purchase. Load the schema and seed into a fresh empty database before repeating the test.

| Platform | Race command from the published main checkout |
| --- | --- |
| Windows (PowerShell) | `.\.venv\Scripts\python.exe -B tests/check_last_ticket.py --config private/config.race.ini` |
| macOS / Linux | `.venv/bin/python -B tests/check_last_ticket.py --config private/config.race.ini` |
