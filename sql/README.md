# SQL

Select an empty MySQL database and run [schema.sql](schema.sql) first, then [data.sql](data.sql). Use the same database for both files. [Database and application setup](../README.md#set-up-the-demo)

| File | Purpose |
| --- | --- |
| [schema.sql](schema.sql) | Creates the InnoDB tables, keys, constraints and indexes. |
| [data.sql](data.sql) | Loads the synthetic catalog, users, screenings, payment methods and purchases. The four theaters cover every combination of 3D and enhanced sound. |
| [queries.sql](queries.sql) | Runs the five reports on the selected database. |
| [database_diagnostics.py](../src/database_diagnostics.py) | Optional Python diagnostic that prints the MySQL version, database, effective account and catalog movie count. |

## Queries

1. **Screening search.** Combines title, genre, language, date and time to find the demo showing of Revengers Mid-Game and its 35 available seats.
2. **Customer purchase history.** Lists demo customer 2’s purchases by screening time, newest first. On a fresh seed, the purchase IDs are 5, 2 and 1. The Python version binds the signed-in customer’s ID. [Purchase history](../src/ticketing/purchase_history.py)
3. **Screening schedule and capacity.** Lists screenings with duration, auditorium capacity, sold tickets and available seats.
4. **Revenue by movie.** Totals sold ticket quantities and recorded amounts, including movies with zero sales.
5. **Occupancy above a threshold.** Uses `HAVING` to select movies whose total sold tickets divided by total screening capacity exceeds the configurable percentage (15% by default).

## Demo fixtures

Screenings 1–8 cover the four theater setups at regular and discounted prices. Screenings 9–12 cover the release-anniversary and leap-day boundaries. Screening 15 starts with capacity 10, 9 sold and two purchase rows. [Pricing check](../tests/check_pricing.py) · [Last-ticket demonstration](../docs/transactional_ticket_purchases.md#race-for-the-last-ticket)
