# Movie Ticketing System

A Python command-line application backed by MySQL for a single cinema. In this `refactoring` checkout, customers can search screenings, view purchase history and manage saved payment methods. The application opens the administrator or customer menu according to the authenticated account.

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

Pass `--config path/to/config.ini` to use another configuration. For a standalone diagnostic, run `src/check_connection.py` with the same interpreter and configuration. Add `--title "Revengers Mid-Game"` to check a known seed movie.

| Role | Demo email | Synthetic password |
| --- | --- | --- |
| Customer | `macro.walliani@example.test` | `SystemCustomerDemo!` |
| Administrator | `r.wu@example.test` | `SystemAdminDemo!` |

As the customer, choose option 1 and search for `Revengers`, `Action`, `English`, `2027-01-11`, `12:00` to find screening 8. On a fresh seed it shows 35 available seats at EUR 18.40. Options 3 and 4 open purchase history and payment methods.

On `refactoring`, customer option 2 and administrator options 1–4 are placeholders. The published `main` contains booking, administrator scheduling and capacity actions, revenue analytics, the full five-query SQL file and the last-ticket race check. [Module map](src/README.md) · [SQL reports](sql/README.md)

## Design assumptions

- One cinema uses local time in `Europe/Rome`. Each screening uses one available movie language. The original language is included in that set, and each catalog movie has at least one genre.
- The seed provides the catalog and single-role accounts. The scheduling design requires a future start and a screening that fits entirely within 10:00–23:59. Consecutive screenings may meet at the previous screening’s end.
- Tickets are unassigned admissions. Sales close at the scheduled start. A purchase records a positive quantity for one screening, and successful purchases are final.
- Payments use synthetic credit or debit cards. Booking requires an active card owned by the customer. Deactivation preserves past purchases, and the CLI masks card numbers.
- Tickets cost EUR 15 plus EUR 5 for a 3D-equipped theater and EUR 3 for enhanced sound. The 20% discount applies after surcharges when the screening date is later than the second release anniversary. A February 29 release uses February 28 in a non-leap anniversary year. Purchases store the unit price and total in EUR.

## Booking and verification

In published `main`, booking locks the screening row with `SELECT ... FOR UPDATE`, checks remaining capacity and commits the purchase and sold count together. A failure rolls back both writes. The booking exercise covers a successful purchase, an injected failure before commit and two independent buyers competing for the last ticket. The race ends at 10 of 10 sold with one new purchase row.

In `refactoring`, the transaction smoke test verifies commit and rollback through MySQL using a temporary genre record. The guide identifies the commands and fixtures for each branch. [Transaction checks and booking demonstration](docs/transactional_ticket_purchases.md)

## Contributions recorded in Git

- **Marco** designed the baseline ER model and schema and refactored CLI startup (`ced9e4d`, `4ce0db0`, `1280512`). In published `main`, Marco added the five-query set, revenue analytics and the last-ticket check (`bf63f81`, `4b709b3`).
- **Giacomo Mazzarella** implemented login, role menus and ticket pricing with its check (`cca805e`, `12f89e3`, `f69d51b`). The scheduling implementation is in published `main` (`dced883`).
- **MookingSpooker** prepared demo data, connection and transaction checks, customer search, payment methods and purchase history (`b150cd6`, `a309be5`, `7ce72c1`, `e390f40`, `a96fad8`). The booking implementation is in published `main` (`2c954a2`).

Names follow Git author records. A separate team roster and contributions made outside Git could not be verified.

## Project files

- [Assignment](project_requirements.pdf)
- [Final ER diagram](ER_diagram.pdf) and [model notes](docs/er_diagram/README.md)
- [SQL files](sql/README.md)
- [Python entry point and module map](src/README.md)
