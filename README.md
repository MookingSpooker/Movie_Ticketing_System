# Movie Ticketing System

Cinema database project for a group of 3-5 students, using Python and MySQL.
The application will provide a command-line interface. The current starting
point checks that Python can connect to each member's own local database.

## Project versions

| Component | Version |
| --- | --- |
| Python | 3.12.x |
| MySQL Community Server | 8.4.x LTS |
| mysql-connector-python | 26.10.0 (pinned in requirements.txt) |

Use the latest patch release within the listed Python and MySQL series.
Confirm that every group member can use this baseline before closing the setup
issue. Agree as a group before changing these versions.

MySQL 8.4 is a [long-term support release](https://dev.mysql.com/doc/refman/8.4/en/mysql-releases.html).
The [connector compatibility guide](https://dev.mysql.com/doc/connector-python/en/connector-python-versions.html)
covers Python 3.12 and MySQL 8.4. The connector is required by our Python code
regardless of editor; it does not install MySQL Server. VS Code is optional.

## Repository layout

```text
Movie_Ticketing_System/
|-- src/
|   |-- main.py             # Entry point; currently a connection check
|   `-- database.py         # Reads config.ini and opens a MySQL connection
|-- sql/
|   `-- schema.sql         # Creates the cinema tables
|-- tests/
|   |-- check_transactions.py # Checks commit and rollback in a test database
|   `-- test.sql            # Manual SQL connection checks
|-- docs/
|   `-- database_connection_checks.md
|-- config.example.ini     # Safe template; contains no real credentials
|-- requirements.txt       # Python dependencies
|-- .gitignore
`-- README.md
```

The [ER diagram](docs/er_diagram/README.md) describes the agreed design.

## 1. Install the prerequisites and clone

Install [Git](https://git-scm.com/downloads),
[Python 3.12](https://www.python.org/downloads/) and
[MySQL Community Server 8.4 LTS](https://dev.mysql.com/downloads/mysql/).
Choose the specified versions on the download pages. Start your local MySQL
server and remember the administrator password you set during installation.
MySQL Workbench is an optional SQL editor; you still need MySQL Server running.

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

The version query should report MySQL 8.4.x. The grant above applies to the
`movie_ticketing` database. Select that database in your SQL editor and run
[schema.sql](sql/schema.sql) once against the empty database. The Python smoke
check needs the `movies` table and works before you load sample data.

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

## 5. Run the database connection checks

Follow the [database connection guide](docs/database_connection_checks.md) to run
the Python smoke check, verify a controlled connection failure, and test commit
and rollback in a dedicated database.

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

