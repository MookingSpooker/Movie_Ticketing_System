# CineRoma local web app

This optional extension to submission `f697b5a` puts the cinema menus in a browser. The [submitted CLI](../README.md#run-and-sign-in) still runs independently. Both clients use the same local database by default, so a sale or a screening saved in one is visible in the other on the next search.

## Windows PowerShell setup

Start MySQL and check the existing ignored `config.ini` at the repository root. If this is a fresh checkout, follow the [CLI database setup](../README.md#set-up-the-demo) first. Leave an existing database intact. Use only the synthetic accounts and cards in this project.

Run these commands from the **repository root**. The first command uses your existing Python 3.12 CLI environment to create a separate environment for the web app. On a machine without that environment, use `py -3.12 -m venv .venv-web` instead. This setup was tested with Node.js 24 and npm 11.

```powershell
.\.venv\Scripts\python.exe -m venv .venv-web
.\.venv-web\Scripts\python.exe -m pip install -r server\requirements.txt
npm.cmd --prefix dashboard ci
```

### Terminal 1 runs FastAPI

```powershell
.\.venv-web\Scripts\python.exe -B -m uvicorn server.main:app --app-dir src --host 127.0.0.1 --port 8000
```

The `--app-dir src` flag makes the existing CLI imports available to Python. To use a different local database, set `$env:CINEMA_CONFIG = 'private\config.web.ini'` in this terminal before starting FastAPI. Use a fresh terminal to return to the default configuration.

### Terminal 2 runs Vite

```powershell
npm.cmd --prefix dashboard run dev
```

Open [CineRoma](http://127.0.0.1:5173) and sign in using a [demo account](../README.md#run-and-sign-in). Keep both terminals open. Stop each process with Ctrl+C. Vite stops with an error if 5173 is occupied so the app always uses the same port.

To check the database and proxy together, open [the health endpoint](http://127.0.0.1:5173/api/health) or run this in another PowerShell window.

```powershell
Invoke-RestMethod http://127.0.0.1:5173/api/health
```

Expect `status` to be `ok`. If it fails, check [FastAPI directly](http://127.0.0.1:8000/health). A connection failure means the server is unreachable. A 503 indicates a problem with the configured database, credentials or schema. Keep credentials in the ignored INI file and out of the dashboard.

## Walkthrough

1. **Customer** — Search for Revengers, Action, English, 11 January 2027 at 12:00. The fresh seed has 35 seats at €18.40. Before the start time, buy two tickets with a saved card. The receipt and My tickets should both show €36.80. A new search should show 33 seats. After that date, create a future screening with the administrator account first. All screenings use Rome time.
2. **Payment methods** — Add a synthetic credit or debit card with four fictional digits and a fictional billing address. Python pads the digits with zeros to match the seed format. Only masked labels are returned. Deactivation keeps previous purchases intact. The original CLI still accepts a fictional number through its prompt.
3. **Administrator** — Sign out and use the administrator account. Check the schedule and remaining seats for one date, then add a future screening. Try another screening in the same theater before the first ends. The overlap should be rejected. Analytics shows recorded revenue and occupancy across all dates. The date filter changes the schedule and available seats only.

## How a request works

The structure follows Safe-Exam at `7f8fdab`. React Router selects a page in [src/App.tsx](src/App.tsx). Pages call the typed [Axios client](src/api/client.ts) with paths such as `/screenings`. Axios adds `/api`, then [Vite](vite.config.ts) forwards the request from port 5173 to port 8000 and removes that prefix. FastAPI uses [the existing connector](../src/database.py) to open one MySQL connection per request. It closes the connection after returning the result. The browser never connects to MySQL.

| Browser request under `/api` | Python implementation |
| --- | --- |
| `GET /health`, `POST /login`, `GET /session`, `POST /logout` | [Session handling](../server/session.py) calls `find_user()`. MySQL supplies the role. |
| `GET /screenings` | [Customer routes](../server/customer.py) pass optional `title`, `genre`, `language`, `date` and `time` to `find_screening()` and calculate prices with `ticket_price()`. The movie ID selects local artwork. |
| `GET /purchases`, `POST /purchases` | The session supplies the buyer. The booking body contains only `screening_id`, `quantity` and `payment_method_id`. The receipt uses the committed total from `purchase_tickets()`. |
| `GET /payment-methods`, `POST /payment-methods`, `POST /payment-methods/{id}/deactivate` | Shared [payment helpers](../src/ticketing/payment_methods.py) list, save and deactivate a customer's own fictional cards. |
| `GET /admin/schedule`, `GET /admin/options`, `POST /admin/screenings` | [Administrator routes](../server/admin.py) use the existing movie, language and theater lookups, `fetch_schedule()` with an optional date, and `create_screening()`. |
| `GET /admin/revenue`, `GET /admin/occupancy?threshold=15` | Queries 4 and 5 from [the SQL reports](../sql/queries.sql). Occupancy compares the unrounded ratio strictly above the bound threshold. |

The browser sends the entered password once at sign-in. It receives a random HttpOnly cookie. The local FastAPI process keeps the user ID for four hours and checks the current role in MySQL on protected requests. Restarting that process signs everyone out. Run one API process on loopback. The submitted schema stores demo passwords in plain text, so this setup is for local synthetic data only.

For a last-seat purchase, the first connection locks the screening row. A second buyer waits. When the first commits the purchase and sold count together, the second sees zero seats and its transaction rolls back. If the first transaction fails, its two writes are undone. Scheduling locks the theater before checking for overlap. Both protections live in the [original booking](../src/ticketing/booking.py) and [scheduling](../src/screenings/screening_management.py) functions. The API ends the role lookup before calling either function.

## Verification

Run the dashboard checks from the repository root.

```powershell
npm.cmd --prefix dashboard run lint
npm.cmd --prefix dashboard run build
```

The [web integration check](../tests/check_web.py) runs FastAPI in-process with real MySQL connections. It commits test purchases, cards and screenings. **Use a fresh disposable database named `movie_ticketing_web_test`** for each run. As a local MySQL administrator, create it using the following SQL. Adapt the grant to the local demo user if yours differs.

```sql
CREATE DATABASE movie_ticketing_web_test CHARACTER SET utf8mb4;
GRANT ALL PRIVILEGES ON movie_ticketing_web_test.* TO 'movie_user'@'127.0.0.1';
USE movie_ticketing_web_test;
```

From a MySQL client started in the repository root, run `SOURCE sql/schema.sql;` then `SOURCE sql/data.sql;` in that same session. In Workbench, run the two files in order with the disposable schema selected. In PowerShell, create a separate ignored configuration from the existing one.

```powershell
New-Item -ItemType Directory -Force private | Out-Null
if (!(Test-Path private\config.web-test.ini)) {
    Copy-Item config.ini private\config.web-test.ini
}
notepad.exe private\config.web-test.ini
```

Set `database = movie_ticketing_web_test` in the copy, save it and close the editor. Check the host, port and user match the disposable server. The test refuses any other database name.

```powershell
.\.venv-web\Scripts\python.exe -m pip install -r server\requirements-test.txt
.\.venv-web\Scripts\python.exe -B tests\check_web.py --config private\config.web-test.ini
```

The check covers login, permissions, search, payment ownership, quantities, receipts, capacity, concurrent scheduling and both reports. It creates a future screening so booking works after the seeded showtimes pass. For the original CLI checks, use the [separate disposable database instructions](../docs/transactional_ticket_purchases.md#test-databases) and run `.\.venv\Scripts\python.exe -B tests\check_pricing.py` for the pricing cases.
