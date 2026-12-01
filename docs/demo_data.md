# Demo data for issue #5

[data.sql](../data.sql) prepares a small cinema database for demonstrations
and tests. It uses fictional movies, synthetic accounts, and test payment
cards. A successful load contains 8 movies, 4 theaters, 8 customers plus 1
administrator, 15 screenings, 8 payment methods, and 15 purchases. For setup and reset,
follow the [main README](../README.md#load-and-reset-the-demo-data).

## How the inserts follow the ER model

The seed uses multi-row `INSERT ... VALUES` statements with explicit column
names and IDs. Stable IDs make it possible to refer to the same screening or
purchase after every reset. The inserts follow the foreign keys in the
[schema](../sql/schema.sql) and the relationships in the [ER diagram](er_diagram/README.md).

1. **Catalog and accounts.** Insert languages, genres, movies, theaters, and
   users first. These rows supply the IDs that the remaining tables reference.
   The seed includes both application roles so each menu has a demo account.
2. **Movie relationships.** `movie_genres` and `movie_languages` store the
   ER model's many-to-many relationships. Every movie has at least one genre
   and exactly one original language. For example, movie `1` is available in
   English, Russian, and Mandarin. Its English row has `is_original = TRUE`
   because that attribute describes the relationship between that movie and
   that language.
3. **Screenings and payment methods.** Each screening references a theater
   and a movie-language pair already in `movie_languages`. Each payment method
   references its customer. Customer `2` has two active cards, customer `3`
   has one, and customer `9` has none. Payment method `5` is inactive and still
   linked to historical purchase `12`, illustrating how removal preserves
   purchase history under A11.
4. **Purchases.** Each purchase references a screening and a payment method
   owned by its buyer. `unit_price` stores the price for one ticket, and
   `total_amount` stores the quantity multiplied by that price. The sum of
   purchase quantities for each screening equals its `tickets_sold` counter.

## Scenario IDs

The assignment gives an approximate guideline of two to three theaters. The
seed uses four because the 3D and enhanced-sound flags are stored on the theater.
One theater per combination lets the same database demonstrate all eight
prices. The 20% discount applies after the supplements and only when the
screening date is later than the movie's second release anniversary, as
defined in A12.

| Screening IDs | What to demonstrate | Expected result |
| --- | --- | --- |
| `1`, `2` | Standard theater | EUR 15.00 regular and EUR 12.00 discounted. Screening `1` is sold out and `2` is partly booked. |
| `3`, `4` | 3D only | EUR 20.00 regular and EUR 16.00 discounted. |
| `5`, `6` | Enhanced sound only | EUR 18.00 regular and EUR 14.40 discounted. |
| `7`, `8` | Both supplements | EUR 23.00 regular and EUR 18.40 discounted. |
| `9`, `10` | Second anniversary and the following day | EUR 15.00 on January 11, 2027 and EUR 12.00 on January 12. The movie was released on January 11, 2025. |
| `11`, `12` | February 29 release | EUR 15.00 on February 28, 2026 and EUR 12.00 on March 1. |
| `13`, `14` | Empty screenings and language search | Both show movie `1` with zero tickets sold. Screening `13` is in English and `14` is in Mandarin. |
| `15` | Last-ticket booking fixture | Theater `1` holds 10 people. Purchases `14` and `15` account for 4 and 5 tickets, leaving one seat. |

The fixed screening times are in `Europe/Rome`. Screening `1` starts at
10:00 and ends at 11:40, when screening `2` begins in the same theater.
Screening `14` ends at 23:59. These rows demonstrate valid opening-hour
boundaries and consecutive screenings under A06 and A07.

For the later booking test, use screening `15`, customer `2` with payment
method `1`, and customer `3` with payment method `3`. The fixed reference time,
January 10, 2027 at 12:00 in `Europe/Rome`, is before the screening starts.
Rebuild the separate race database for every run so normal demo purchases do
not affect the starting state. The booking test should eventually show one
successful purchase, one rejection, and a final count of 10 tickets sold.

## Verify the load

After loading the schema and seed in MySQL, run this query to compare the
stored counter with the purchase quantities. The `LEFT JOIN` keeps the empty
screenings in the results, and `CASE` gives them a purchased quantity of zero.

```sql
SELECT s.screening_id, t.capacity, s.tickets_sold,
       COUNT(p.purchase_id) AS purchase_rows,
       CASE
           WHEN COUNT(p.purchase_id) = 0 THEN 0
           ELSE SUM(p.ticket_quantity)
       END AS purchased_tickets,
       t.capacity - s.tickets_sold AS seats_left
FROM screenings AS s
JOIN theaters AS t ON t.theater_id = s.theater_id
LEFT JOIN purchases AS p ON p.screening_id = s.screening_id
GROUP BY s.screening_id
ORDER BY s.screening_id;
```

Expect 15 rows. For each row, `tickets_sold` should equal `purchased_tickets`
and `seats_left` should be zero or greater. For screening `15`, expect capacity
10, two purchase rows, nine purchased tickets, and one seat left. You can also
compare the saved purchase prices with the [scenario table](#scenario-ids).

The [team assumptions](assumptions.md) and [acceptance criteria](acceptance_criterias.md)
describe the decisions and checks behind these scenarios.
