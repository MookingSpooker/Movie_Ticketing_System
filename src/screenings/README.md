# Screenings

## Search and capacity

Customers can combine title, genre, language, date, and time filters. Blank filters apply no restriction. Each result shows the movie, theater, local start time, language, equipment, price, and available seats. The search uses the same price calculation as booking. Administrators can view the schedule and remaining capacity for all screenings or filter both views by date. [Customer search](screening_search.py) · [Schedule and capacity](screening_management.py)

To run the search on its own, configure the demo database and activate the project's Python environment. From the repository root, run these commands.

```sh
cd src
python -B -m screenings.screening_search
```

The search uses `config.ini` in the repository root by default. Pass `--config` to select a different configuration file.

## Adding a screening

The administrator menu passes the movie, theater, language, and start time to `create_screening()`. It checks that the movie and theater exist, the selected language is available for that movie, and the start is in the future. The end time comes from the movie's running time. The entire screening must fit between 10:00 and 23:59 on the same day in `Europe/Rome`. A screening can start at the moment the previous one ends. [Screening management code](screening_management.py) · [MySQL schema](../../sql/schema.sql)

The transaction locks the theater row with `SELECT ... FOR UPDATE` before reading the day's schedule. A second administrator scheduling in that theater waits for the lock, then checks the updated schedule before inserting. This keeps simultaneous additions from creating an overlap. [Transaction details](../../docs/screening_management.md#concurrent-additions)

## Check the overlap rule

On a fresh seed, screening 13 in theater 1 ends at 11:40 on 13 January 2027. With the reference time set to 10 January 2027 at 12:00, try adding movie 2 in English in the same theater. A start at 11:39 is rejected. A start at 11:40 is accepted. [Fixed-time checks and other boundary cases](../../docs/screening_management.md#checking-the-rules)
