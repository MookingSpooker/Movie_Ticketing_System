# Movie Ticketing System

Cinema database project for a group of 3-5 students, using Python and MySQL.
The command-line application checks the local database connection, asks you to
sign in, and opens the customer or administrator menu based on your account's
role in MySQL.

## Project versions

| Component | Version |
| --- | --- |
| Python | 3.12.x (verified on 3.12.4) |
| MySQL Community Server | 8.0.46 |
| mysql-connector-python | 26.10.0 |
| tzdata | 2026.6 |

These versions were verified on Windows. The local MySQL service is `MySQL80`
and listens on port `3306` in that setup.

Install MySQL Server separately. The pinned Python connector and time zone data
for `Europe/Rome` are installed from [requirements.txt](requirements.txt).

## Repository layout

```text
Movie_Ticketing_System/
|-- src/
|   |-- main.py             # Starts the application and opens the role menu
|   |-- check_connection.py # Standalone MySQL connection check
|   |-- database.py         # Reads config.ini and opens a MySQL connection
|   |-- login.py            # Verifies demo account credentials
|   |-- client.py           # Customer menu
|   `-- admin.py            # Administrator menu
|-- sql/
|   `-- schema.sql         # Creates the cinema tables
|-- tests/
|   |-- check_last_ticket.py  # Checks two competing purchases of the last ticket
|   |-- check_transactions.py # Checks commit and rollback in a test database
|   `-- test.sql            # Manual SQL connection checks
|-- docs/
|   |-- demo_data.md       # Demo data design and verification
|   `-- database_connection_checks.md
|-- data.sql               # Synthetic catalog, accounts, and bookings
|-- config.example.ini     # Safe template; contains no real credentials
|-- requirements.txt       # Python dependencies
|-- .gitignore
`-- README.md
```

The [ER diagram](docs/er_diagram/README.md) describes the agreed design.

## 1. Install the prerequisites and clone

Install [Git](https://git-scm.com/downloads) and
[Python 3.12](https://www.python.org/downloads/). Select version `8.0.46` and
your operating system in the [MySQL Community Server archive](https://downloads.mysql.com/archives/community/).
Start your local MySQL server and remember the administrator password you set
during installation. MySQL Workbench is an optional SQL editor.

```sh
git clone https://github.com/MookingSpooker/Movie_Ticketing_System.git
cd Movie_Ticketing_System
```

## 2. Create a virtual environment and install dependencies

Run commands from the repository root. These commands use the virtual
environment's Python directly, so you do not need to activate it.

### Windows (PowerShell)

```powershell
py -3.12 --version
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item config.example.ini config.ini
```

If `py` is unavailable, use `python` after checking that `python --version`
reports Python 3.12.

### macOS / Linux

```sh
python3.12 --version
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp config.example.ini config.ini
```

On Linux, install the venv support package for your Python version if creating
the environment reports that it is missing.

If using VS Code, open this repository and select the Python interpreter inside
`.venv` (`.venv\Scripts\python.exe` on Windows or `.venv/bin/python` on macOS/Linux).

## 3. Create your own local database and user

Open a SQL session as your local MySQL administrator, either in MySQL Workbench
or with the MySQL command-line client:

```sh
mysql -u root -p
```

Run the following SQL once. Replace `replace_with_your_local_password` with a
password of your own before running it. These names can be the same on each
member's computer because every member has a separate MySQL server.

```sql
CREATE DATABASE IF NOT EXISTS movie_ticketing
    CHARACTER SET utf8mb4;

CREATE USER 'movie_user'@'127.0.0.1'
    IDENTIFIED BY 'replace_with_your_local_password';

GRANT ALL PRIVILEGES ON movie_ticketing.*
    TO 'movie_user'@'127.0.0.1';

SELECT VERSION();
```

On the verified setup, `SELECT VERSION()` returns `8.0.46`. The grant above
applies to the `movie_ticketing` database. Use the steps below to create its
tables and populate them before running the demo.

### Load and reset the demo data

1. In MySQL Workbench, make the empty `movie_ticketing` database your default
   schema. Run all of [sql/schema.sql](sql/schema.sql), then run all of the
   root-level [data.sql](data.sql) in the same schema.
2. Verify the fresh load using the [demo data checks](docs/demo_data.md#verify-the-load).
   Expect 8 movies, 4 theaters, 8 customers, 1 administrator, 15 screenings,
   8 payment methods, and 15 purchases.
3. To reset, create another empty local database or recreate the disposable
   demo database, then run both scripts in the same order. If you choose a
   different database name, make sure your MySQL user has access and update
   `database` in your local `config.ini` before running the Python application.

#### Demo accounts

| Role | Example login email | Where to find the demo password |
| --- | --- | --- |
| Administrator | `r.wu@example.test` | User `1` in [data.sql](data.sql) |
| Customer | `macro.walliani@example.test` | User `2` in [data.sql](data.sql) |
| Customer | `s.mozzarella@example.test` | User `3` in [data.sql](data.sql) |

These are application accounts for the demo. Use the MySQL username and
password from section 4 to connect to the server.

#### Reset the last-ticket fixture

Create a separate, empty test database such as `movie_ticketing_race` and load
`sql/schema.sql` followed by `data.sql`. Grant the MySQL user `SELECT`, `INSERT`,
and `UPDATE` on this database. Create the Git-ignored `private/` directory if
needed and copy `config.example.ini` to `private/config.race.ini`. Set
`database` and the connection settings for the test database there.

Run the check from the repository root. On macOS or Linux:

```sh
.venv/bin/python -B tests/check_last_ticket.py --config private/config.race.ini
```

On Windows (PowerShell):

```powershell
.\.venv\Scripts\python.exe -B tests/check_last_ticket.py --config private/config.race.ini
```

The test starts at 9 tickets sold out of 10 for screening `15`. It shows both
connection IDs, one confirmed purchase, one rejection, and the final total of
10 tickets sold with exactly one new purchase row. It uses a fixed clock of
January 10, 2027 at 12:00 in `Europe/Rome`, before the screening starts.

The successful purchase stays in the test database for inspection. Before a
repeat run, load both SQL scripts into an empty test database again and point
the test config at it. See the [transaction walkthrough](docs/transactional_ticket_purchases.md#last-ticket-demonstration).

## 4. Configure your connection

Edit your local `config.ini` to match the database and user you just created:

```ini
[mysql]
host = 127.0.0.1
port = 3306
database = movie_ticketing
user = movie_user
password = replace_with_your_local_password
```

Replace the password placeholder with your actual local password. Enter values
without surrounding quotes. Passwords containing `%` are supported. Update the
port if your MySQL server uses a different one.

`config.ini`, virtual environments, `.env` files and Python caches are ignored
by Git.

## 5. Start the application

From the repository root, start the application after configuring the connection
and loading the demo data. On Windows (PowerShell), run:

```powershell
.\.venv\Scripts\python.exe -B src/main.py
```

On macOS or Linux, run:

```sh
.venv/bin/python -B src/main.py
```

After the connection check passes, sign in with one of the
[demo accounts](#demo-accounts). The application opens the menu for the account's
role. Some menu actions are still under development. To use a different local
configuration file, pass `--config` followed by its path.

## 6. Run the database connection checks

For a standalone check without signing in, run `src/check_connection.py` with
your virtual environment's Python. The
[database connection guide](docs/database_connection_checks.md) shows the exact
commands, including how to verify a controlled connection failure and test
commit and rollback in a dedicated database.

For a separate manual SQL check, run [tests/test.sql](tests/test.sql) in your
SQL editor with the application user's connection. Confirm the version and user
are correct and that the arithmetic result is `2`.

### Common setup problems

| Problem | What to check |
| --- | --- |
| Python is missing or the wrong version runs | Install Python 3.12 and use `py -3.12` or `python3.12` when creating `.venv`. |
| `No module named mysql` | Install requirements with the same `.venv` interpreter used to run the application. |
| Configuration error | Copy the template to `config.ini`, keep the `[mysql]` section and fill in every value. |
| Cannot connect (often error 2003) | Start MySQL Server and check the host and port. |
| Access denied (often error 1045) | Check the username/password and the user's host (`127.0.0.1`). |
| Unknown database (error 1049) | Create `movie_ticketing` and check its name in `config.ini`. |
| `mysql` command is unavailable | Use MySQL Workbench or add MySQL Server's `bin` directory to PATH. |

