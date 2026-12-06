# Administrator screening management

Administrators can add a screening, view the schedule, and view the remaining
capacity of each screening. The assignment describes the scheduling rules in
section 2.3 and the administrator menu in step 5. [Assignment](../project_requirements.pdf) · [Screening implementation](../src/screenings/screening_management.py)

## Using it

Run the CLI and sign in as the demo administrator. [Run and sign in](../README.md#run-and-sign-in)

| Option | What happens |
| --- | --- |
| **1. Add a movie screening** | Lists the movies, then the languages available for the chosen movie, then the theaters. Asks for a date and start time and either saves the screening or prints why it was rejected. |
| **2. View the screening schedule** | Shows each screening's theater, start and end time, movie, and language. Press Enter for all dates or type one date. |
| **3. View remaining capacity** | Shows tickets sold, capacity, and remaining seats for each screening, with the same date filter. |
| **4. View analytics** | Shows ticket sales and revenue by movie. |

Every option checks the administrator role again when it is called, so a
customer account cannot run it even if the function is reached directly.

## Rules checked when adding a screening

All times use the cinema clock in `Europe/Rome`. Each validation failure
rejects the screening before saving it.
`create_screening()` returns `None` when the screening is saved, or the reason
it was rejected.

| Rule | Rejected when |
| --- | --- |
| Future only | The start is not strictly after the current cinema time. |
| References | The movie or theater does not exist. |
| Language | The language is not in the movie's `movie_languages` rows. |
| Opening hours | It starts before 10:00, or `start + duration` is later than 23:59 on the same day. Ending at exactly 23:59 is allowed, and any screening that runs past midnight is rejected. |
| Overlap | Another screening in the same theater satisfies `existing_start < new_end AND new_start < existing_end`. A screening may start exactly when the previous one ends, and different theaters may run at the same time. |

The end time is not stored. Python calculates it as `starts_at` plus
`movies.duration_min` minutes. Every screening fits inside one day, so the
overlap check only reads the same theater's screenings on the same date and
compares each pair in Python. The overlap query and the date-filtered schedule
and capacity views use a range from midnight on the selected date up to, but
excluding, the next midnight.

### The cinema clock

`cinema_now()` works out Rome time from UTC with plain `datetime` arithmetic,
so it gives the same answer on any computer, whatever its own time zone:

- Rome is UTC+1 in winter and UTC+2 in summer.
- Summer time runs from 01:00 UTC on the last Sunday of March to 01:00 UTC on
  the last Sunday of October (the EU rule).

This was checked against Python's time zone database at every half hour
around each change from 2024 to 2030, with no differences.

## Concurrent additions

`create_screening()` does the checks and the insert in one transaction:

1. Roll back any earlier read. Autocommit is off in Python, so the next
   statement starts a new transaction.
2. Lock the theater row with `SELECT ... FOR UPDATE`. This must be the first
   read in the transaction: at REPEATABLE READ the transaction works on a
   snapshot taken at its first plain `SELECT`, so locking first guarantees the
   overlap check sees any screening that another administrator committed
   while this one was waiting.
3. Check the movie, language, opening hours, and overlap.
4. Insert the screening and commit, or roll back on any rejection or error.

Two administrators adding to the same theater therefore run one after the
other, and the second one's overlap check sees the first one's screening.
Additions to different theaters do not wait for each other.

## Checking the rules

`create_screening()` takes an optional `now` argument so the rules can be
checked against a fixed reference time. Use `now = 2027-01-10 12:00` on a fresh
seed for the following checks.

| Movie | Theater | Language | Start | Expected |
| --- | --- | --- | --- | --- |
| 1 | 2 | 1 | 2027-01-13 10:00 | Saved (starts at opening) |
| 1 | 2 | 1 | 2027-01-13 22:19 | Saved (ends at 23:59) |
| 1 | 2 | 1 | 2027-01-13 22:20 | Rejected, ends at 00:00 |
| 1 | 2 | 1 | 2027-01-13 09:59 | Rejected, before opening |
| 2 | 1 | 1 | 2027-01-13 11:40 | Saved (starts when #13 ends) |
| 2 | 1 | 1 | 2027-01-13 11:39 | Rejected, overlaps #13 |
| 3 | 1 | 1 | 2027-01-13 20:44 | Saved (ends when #14 starts) |
| 3 | 1 | 1 | 2027-01-13 20:45 | Rejected, overlaps #14 |
| 2 | 2 | 3 | 2027-01-13 10:00 | Rejected, Mandarin is not available for movie 2 |
| 1 | 2 | 1 | 2027-01-10 12:00 | Rejected, not in the future |

Check each "Saved" row against a fresh seed. Saving one changes the schedule
for the rows that follow. To repeat the demo, load both SQL scripts into a fresh
disposable database and point the app at that database. [Database setup](../README.md#set-up-the-demo)
