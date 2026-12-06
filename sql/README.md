# SQL

Select an empty MySQL database and run [schema.sql](schema.sql) first, then [data.sql](data.sql). Use the same database for both files. [Database and application setup](../README.md#set-up-the-demo)

| File | Purpose |
| --- | --- |
| [schema.sql](schema.sql) | Creates the InnoDB tables, keys, constraints and indexes. |
| [data.sql](data.sql) | Loads the synthetic catalog, users, screenings, payment methods and purchases. The four theaters cover every combination of 3D and enhanced sound. |
| [queries.sql](queries.sql) | Runs the two reports available in this checkout. |
| [test.sql](test.sql) | Optional connection check with the application user's MySQL session. It prints the server version, effective account and an arithmetic result of 2. |

## Queries in refactoring

1. **Screening search.** Combines title, genre, language, date and time to find the demo showing of Revengers Mid-Game and its 35 available seats.
2. **Customer purchase history.** Lists demo customer 2’s purchases by screening time, newest first. On a fresh seed, the purchase IDs are 5, 2 and 1.

The corresponding Python modules bind filter values and the customer ID. [Python module map](../src/README.md)

## Additional queries in published main

3. **Screening schedule and capacity.** Lists screenings with duration, auditorium capacity, sold tickets and available seats.
4. **Revenue by movie.** Totals sold ticket quantities and recorded amounts, including movies with zero sales.
5. **Occupancy above a threshold.** Uses `HAVING` to select movies whose total sold tickets divided by total screening capacity exceeds the configurable percentage (15% by default).

View the five-query version with `git show origin/main:sql/queries.sql`.

## Demo fixtures

Screenings 1–8 cover the four theater setups at regular and discounted prices. Screenings 9–12 cover the release-anniversary and leap-day boundaries. Screening 15 starts with capacity 10, 9 sold and two purchase rows. [Pricing check](../src/check_pricing.py) · [Last-ticket demonstration](../docs/transactional_ticket_purchases.md#booking-demonstration-on-published-main)
