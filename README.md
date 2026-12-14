# Movie Ticketing System

A Python command-line application backed by MySQL for a single cinema. The application reads the authenticated user's role from MySQL and opens the customer or administrator menu.

The [optional local web app](dashboard/README.md) runs alongside the submitted CLI. Its separate setup uses the same local MySQL database and demo accounts.

## Set up the demo

Use Python 3.12 and MySQL Community Server 8.0.46. Start MySQL and run the commands below from the repository root. The Python connector is pinned in [requirements.txt](requirements.txt).

**Windows (PowerShell)**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item config.example.ini config.ini
```

If the Python launcher is unavailable, use `python` after confirming it runs Python 3.12.

**macOS and Linux**

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp config.example.ini config.ini
```

**MySQL**

Open MySQL Workbench or start an administrator session with `mysql -u root -p`. Create a fresh local demo database and user. Replace the example password before running these statements.

```sql
CREATE DATABASE movie_ticketing CHARACTER SET utf8mb4;
CREATE USER 'movie_user'@'127.0.0.1' IDENTIFIED BY 'replace_with_your_local_password';
GRANT ALL PRIVILEGES ON movie_ticketing.* TO 'movie_user'@'127.0.0.1';
```

In Workbench, select `movie_ticketing` as the default schema and run [sql/schema.sql](sql/schema.sql) followed by [sql/data.sql](sql/data.sql). In the interactive MySQL client, run these commands from a session launched at the repository root.

```sql
USE movie_ticketing;
SOURCE sql/schema.sql;
SOURCE sql/data.sql;
```

A fresh seed contains 8 movies, 4 theaters, 8 customers, 1 administrator, 15 screenings, 8 payment methods and 15 purchases. For a repeatable reset, load both scripts into a fresh disposable database and grant your MySQL user access to it.

Set the `[mysql]` fields in `config.ini` to match your local server, database and user. The template uses host `127.0.0.1`, port `3306`, database `movie_ticketing` and user `movie_user`. Enter the MySQL password without quotes. Git ignores the completed configuration. [Configuration template](config.example.ini)

## Run and sign in

**Windows (PowerShell)**

```powershell
.\.venv\Scripts\python.exe -B src/main.py
```

**macOS and Linux**

```sh
.venv/bin/python -B src/main.py
```

Pass `--config path/to/config.ini` to use another configuration. To run the database diagnostics separately, activate the project's Python environment and run this command from the repository root.

```sh
python -B src/database_diagnostics.py --title "Revengers Mid-Game"
```

| Role | Demo email | Synthetic password |
| --- | --- | --- |
| Customer | `macro.walliani@example.test` | `SystemCustomerDemo!` |
| Administrator | `r.wu@example.test` | `SystemAdminDemo!` |

### Customer demo

1. Choose **1. Search movie screenings** and enter `Revengers`, `Action`, `English`, `2027-01-11`, and `12:00`. On a fresh seed, screening 8 shows 35 available seats at EUR 18.40 each.
2. Before 12:00 on 11 January 2027 (Europe/Rome), choose **2. Buy tickets**, enter screening ID `8` and quantity `2`, then choose payment method `1`. The app confirms the purchase at EUR 36.80. After that screening's start time, use the fixed-time booking demonstration or create a future screening for the live demo. [Booking rollback and success](docs/transactional_ticket_purchases.md#booking-rollback-and-success)
3. Choose **3. View previous purchases** to see the receipt. Choose **4. Manage payment methods** to list, add, or deactivate a synthetic card.
4. Choose **5. Exit** when finished.

### Administrator demo

1. Choose **1. Add a movie screening**. Select a movie, an available language, a theater, and a future date and time within opening hours.
2. Choose **2. View the screening schedule** to see screenings, then **3. View remaining capacity** to see sold tickets and available seats. Both views accept an optional date.
3. Choose **4. View analytics** to see ticket sales and revenue by movie, then **5. Exit** when finished.

Run `SOURCE sql/queries.sql;` in the MySQL client with the demo database selected, or open and run the file in Workbench. It contains screening search, customer purchase history, schedule and capacity, revenue by movie, and movie occupancy above a threshold. [SQL reports](sql/README.md)

## Design assumptions

- One cinema uses local time in `Europe/Rome`. Each screening uses one available movie language. The original language is included in that set, and each catalog movie has at least one genre.
- The seed provides the catalog and single-role accounts. The scheduling design requires a future start and a screening that fits entirely within 10:00–23:59. Consecutive screenings may meet at the previous screening’s end.
- Tickets are unassigned admissions. Sales close at the scheduled start. A purchase records a positive quantity for one screening, and successful purchases are final.
- Payments use synthetic credit or debit cards. Booking requires an active card owned by the customer. Deactivation preserves past purchases, and the CLI masks card numbers.
- Tickets cost EUR 15 plus EUR 5 for a 3D-equipped theater and EUR 3 for enhanced sound. The 20% discount applies after surcharges when the screening date is later than the second release anniversary. A February 29 release uses February 28 in a non-leap anniversary year. Purchases store the unit price and total in EUR.

## Booking and verification

Booking locks the screening row with `SELECT ... FOR UPDATE`, checks remaining capacity and commits the purchase and sold count together. A failure rolls back both writes.

To check rollback, prepare a fresh booking test database and activate the project's Python environment. Run this command from the repository root. [Test database setup](docs/transactional_ticket_purchases.md#test-databases)

```sh
python -B tests/check_booking_rollback.py --config private/config.booking.ini
```

The test checks that a failed booking leaves 5 sold tickets and 1 purchase, then verifies that a successful retry leaves 7 sold tickets and 2 purchases. Use the transaction guide for the separate last-ticket race and invalid-input checks. [Booking and verification guide](docs/transactional_ticket_purchases.md)

## Project files

- [Assignment](project_requirements.pdf)
- [Final ER diagram (PDF)](ER_diagram.pdf) and [model notes](docs/er_diagram/README.md)
- [SQL files](sql/README.md)
- [Python entry point and module map](src/README.md)
- [Screening search, scheduling, and capacity](src/screenings/README.md)
- [Ticket prices, payments, and the booking transaction](src/ticketing/README.md)

## Team contributions

| Member | Contributions |
| --- | --- |
| Elvin | Synthetic demo data, repository structure and development environment, README and documentation, ER diagram, and the CLI (`main.py` and the client and admin menus, built on other contributor's functions). |
| Giacomo | Login with role-based access, admin screening management, and ticket pricing with its checks. |
| Ryder | Client screening search, payment methods and purchase history, ticket booking, the transaction check, and queries 1–2. |
| Marco | `schema.sql`, `database.py` and the connection check, admin analytics, the last-ticket concurrency check, and queries 3–5, testing and debugging (tests/). |
