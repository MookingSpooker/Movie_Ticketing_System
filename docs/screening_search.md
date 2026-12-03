# Client screening search for issue #9

Clients can combine movie title, genre, language, date, and time filters.
Each result shows the movie, theater, local start time, screening language,
unit price, available seats, and the theater's 3D and enhanced-sound flags.
This covers the client search in Step 5 of the assignment. The runnable SQL
example is Q1 in the team's Step 4 query mapping.
[Assignment](../project_requirements.pdf) · [Acceptance criteria](acceptance_criterias.md)

## What the two files do

- **Q1 in queries.sql** uses fixed values for all five filters. A teammate can run it in MySQL
  and compare the result with a known screening from the demo data. The query
  returns the data needed to calculate the ticket price.
  [queries.sql](../sql/queries.sql)
- **The Python search** prompts for the five optional filters, validates them,
  binds their values to SQL, and formats the results with the shared ticket
  price. To search from the app, run `src/main.py`, sign in as a customer,
  and choose **1. Search movie screenings**. The results appear above the next
  client menu. You can also run the search as a standalone command using the
  [instructions below](#run-and-verify).
  [screening_search.py](../src/screening_search.py)

## How the query works

The query starts with `screenings` and joins each screening to its movie,
theater, and language by ID. The language comes from the screening itself.
For example, the same movie can have an English screening and a Mandarin
screening. A language filter should keep only the screening in that language.
[Schema](../sql/schema.sql) · [ER relationships](er_diagram/README.md)

A movie can have several rows in `movie_genres`. Joining all those rows into
the result could repeat a screening. The genre filter uses `EXISTS` to ask
whether the screening's movie has a link to the requested genre. That gives
each screening a yes-or-no answer and preserves one result row per screening.
Results sort by `starts_at`, then by `screening_id` so ties have a consistent
order.

| Filter | Matching rule |
| --- | --- |
| Movie title | Contains the entered text. User-entered `%` and `_` are treated as literal characters. |
| Genre | The movie has a genre with the supplied name. |
| Language | The screening has the supplied language name. |
| Date (`YYYY-MM-DD`) | The screening starts on that calendar date. |
| Time (`HH:MM`) | The screening starts in that minute. A time on its own can match across dates. |

Dates and times use the cinema's local clock in `Europe/Rome` under A06.
Python skips blank filters and joins the supplied conditions with `AND`.
`find_screening()` builds SQL from fixed clauses, collects the values in
placeholder order, and calls `cursor.execute(sql, tuple(values))`. The
connector binds those values to the `%s` placeholders, so a title with an
apostrophe is handled as data. [Team assumptions](assumptions.md)

## How Python prepares the result

- **Seats.** The query calculates `theaters.capacity - screenings.tickets_sold`
  using the counter for that screening. A sold-out screening can appear with
  zero seats. Past screenings can also appear if they match. When a customer
  buys a ticket, booking rechecks the sales cutoff and remaining availability.
  [Assumptions A02, A08, and A09](assumptions.md)
- **Price.** Python passes the release date, screening start, and two equipment
  flags to `ticket_price()`. Reusing that function keeps the A12 rule in one
  place. The display shows the unit price in EUR to two decimal places and
  uses Yes or No for the equipment flags. [Pricing rules](pricing.md)
- **Errors and cleanup.** Invalid dates and times get a message before the
  database connection opens. A valid search with zero rows gets a no-matches
  message. Database failures have their own message. The search uses the
  shared connection helper, ends the read transaction with `rollback()`,
  and closes the cursor and connection through their context managers.
  [Connection helper](../src/database.py)

## Run and verify

Load the schema and demo data into the same empty database, in that order.
The SQL session and the Python app should use the same schema. The demo has
8 movies and 15 screenings after the seed is loaded. If Q1 returns an empty
set on a new setup, check the selected schema with `SELECT DATABASE();` and
confirm that the demo rows have been loaded.
[Setup and reset](../README.md#load-and-reset-the-demo-data) · [Seed verification](demo_data.md#verify-the-load)

Start the MySQL client from the repository root and select the seeded
database. Run Q1 at the `mysql>` prompt. In Workbench, open the same SQL file
and run it with the seeded schema selected.

```text
source sql/queries.sql
```

To run the Python search from the repository root in PowerShell, point your
local `config.ini` at that same database and run the command below. On macOS
or Linux, use `.venv/bin/python -B src/screening_search.py`.
[Configuration template](../config.example.ini)

```powershell
.\.venv\Scripts\python.exe -B src\screening_search.py
```

The SQL and Python searches were both run against local MySQL after loading
the demo seed. For the same lookup in Python, enter `Revengers`, `Action`,
`English`, `2027-01-11`, and `12:00` in prompt order. Both searches return
screening `8`, *Revengers Mid-Game*, in theater `4` with 35 seats available
(`40 - 5`). Python displays **EUR 18.40 per ticket** because both equipment
supplements apply and the movie qualifies for the 20% discount.
[Demo screenings](demo_data.md#scenario-ids)

| Additional check | Expected on the fresh seed |
| --- | --- |
| All filters blank | 15 rows in chronological order. Screening `1` has zero seats. |
| Each filter on its own | `Query` gives 5 rows, `Science Fiction` gives 5, `Mandarin` gives 4, `2027-01-11` gives 9, and `15:00` gives 4. |
| Title `Intergalactic` | Screening `6` appears once, even though its movie has two genres. |
| Title `Query`, language `Mandarin`, date `2027-01-11` | No matches. The Mandarin screening of that movie is on January 13. |
| Date `2027-02-29` or time `24:00` | A field-specific validation message before any database connection opens. |
