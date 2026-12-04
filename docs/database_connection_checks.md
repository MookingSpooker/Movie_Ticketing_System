# Python database connections and configuration

The connection module gives the Python application one place to open MySQL
connections. The checks below demonstrate a successful read from the agreed
schema, a controlled connection failure, and transaction control from Python.

[`get_connection()`](../src/database.py) validates the local `[mysql]` settings
and opens a connection with a five-second connection timeout. It uses root-level
`config.ini` by default and accepts a different config path for checks.
Autocommit is disabled. The caller decides when to start, commit, or roll back
each transaction and closes the cursor and connection after use. The smoke check
passes a movie title separately from the SQL using a `%s` placeholder.

Run `src/check_connection.py` for the standalone smoke check. For the interactive
login and role menus, follow [Start the application](../README.md#5-start-the-application).

## Prerequisites

- Complete the MySQL, virtual environment, and local `config.ini` setup in the
  [project README](../README.md#1-install-the-prerequisites-and-clone).
- Load the [agreed schema](../sql/schema.sql) into the database named in
  `config.ini`, normally `movie_ticketing`. In your SQL editor, select the
  database first and run the entire schema file once against the empty database.
- Run the terminal commands below from the repository root. Keep real
  credentials in the ignored `config.ini` and `private/` files. The tracked
  [config template](../config.example.ini) contains placeholders.

## Verify a successful connection

Run the Python smoke check on Windows (PowerShell).

```powershell
.\.venv\Scripts\python.exe -B src/check_connection.py --title "Schindler's List"
$LASTEXITCODE
```

On macOS or Linux, use the virtual environment's Unix executable.

```sh
.venv/bin/python -B src/check_connection.py --title "Schindler's List"
echo $?
```

[`check_connection.py`](../src/check_connection.py) prints the server version, database, MySQL account,
movie count, and the number of matching titles. A count of `0` is valid before
sample data is loaded. The apostrophe in the example title exercises parameter
binding. Expect exit code `0`.

## Verify a controlled connection failure

Create `private/unavailable.ini` with these dummy settings. The example uses
port `1`. Choose another unused local port if anything is listening there.

```ini
[mysql]
host = 127.0.0.1
port = 1
database = movie_ticketing
user = unused
password = unused
```

Run the smoke check with that configuration.

```powershell
.\.venv\Scripts\python.exe -B src/check_connection.py --config private/unavailable.ini
$LASTEXITCODE
```

```sh
.venv/bin/python -B src/check_connection.py --config private/unavailable.ini
echo $?
```

Expect an understandable MySQL connection error, typically `2003`, and exit
code `1`. The check can run while your regular MySQL server stays up.

## Verify commit and rollback

Use the dedicated `movie_ticketing_test` database for this check. The script
requires that exact database name because it inserts and deletes a test row.

1. As a local MySQL administrator, create the test database.

   ```sql
   CREATE DATABASE IF NOT EXISTS movie_ticketing_test
       CHARACTER SET utf8mb4;
   ```

2. Select `movie_ticketing_test` in your SQL editor and run the
   [schema file](../sql/schema.sql) once against the empty database. Sample data
   is optional because the check creates its own test row.
3. Grant the configured test account permission to read, insert, and delete
   rows in `genres`. The following uses the `movie_user` account from the main
   README. Run the statement as a MySQL administrator after creating the table.

   ```sql
   GRANT SELECT, INSERT, DELETE
   ON movie_ticketing_test.genres
   TO 'movie_user'@'127.0.0.1';
   ```

4. Copy your local `config.ini` to `private/config.test.ini` and change the
   database line to `database = movie_ticketing_test`. Use the credentials for
   the account you granted access to in step 3.
5. Run the [transaction check](../tests/check_transactions.py).

   ```powershell
   .\.venv\Scripts\python.exe -B -m tests.check_transactions --config private/config.test.ini
   $LASTEXITCODE
   ```

   ```sh
   .venv/bin/python -B -m tests.check_transactions --config private/config.test.ini
   echo $?
   ```

The script inserts a uniquely named genre and verifies that rollback removes
it. It inserts the genre again, commits, and verifies that a second connection
can see it. It then deletes the test row and commits the cleanup. Expect three
`PASS` messages and exit code `0`. The two connections demonstrate whether a
change was saved. The assignment's last-ticket concurrency check belongs to the
booking workflow.

## Troubleshooting

| Error | What to check |
| --- | --- |
| `1044` or `1142` | Verify that the MySQL account in the selected config has the required access to that database or table. The grant on `movie_ticketing` does not cover `movie_ticketing_test`. |
| `1045` | Check the username, password, and host for the MySQL account in the selected config |
| `1049` | Confirm the database exists on the configured server and that its name is spelled correctly |
| `1146` | Confirm `movies` or `genres` exists in the named database. In the SQL editor, check that the schema script ran against the intended database |
| `2003` | For a normal run, check that MySQL is running and that the configured host and port match it. This result is expected for the unavailable-server check |
