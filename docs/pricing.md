# Ticket pricing for issue #8

The application works out ticket prices in Python with one shared function,
`ticket_price()` in [src/pricing.py](../src/pricing.py). Screening search and
the booking transaction both call it, so the rule exists in one place. MySQL
only stores the result on each purchase.

## Price rule

Base price - 15 EUR
Theater supports 3D - +5 EUR
Theater has enhanced sound +3 EUR
movie released more than two years before screen date - 20% discount

## How to use it

`ticket_price(supports_3d, enhanced_sound, release_date, screening_start)`

- `supports_3d` (bool, or 0/1 from MySQL): whether the theater supports 3D.
- `enhanced_sound` (bool, or 0/1 from MySQL): whether the theater has enhanced sound.
- `release_date` (date): the movie's release date, from `movies.release_date`.
- `screening_start` (datetime or date): when the screening starts, from `screenings.starts_at`.
- Returns (Decimal): the price of one ticket in EUR, with two decimal places, e.g. `Decimal('18.40')`.

## When the discount applies

The discount compares the movie's release date with the screening's date.

1. The cut-off is the second anniversary of the release date. For a release
   on January 11, 2025, the cut-off is January 11, 2027.
2. A screening on the cut-off date gets no discount, because the movie is not
   yet more than two years old. A screening on any later date gets the
   discount.
3. A movie released on February 29 has its anniversary on February 28, because
   two years after a leap year is never a leap year.
4. Only the screening's calendar date counts. The start time does not change
   the price.

## Decimal arithmetic

Money is calculated with Python's `Decimal` type, never with `float`. A
`float` stores numbers in binary and cannot hold most decimal fractions
exactly: in Python, `0.1 + 0.2` gives `0.30000000000000004`. A `Decimal`
stores the digits as written, so `Decimal("0.1") + Decimal("0.2")` gives
exactly `0.3`.

- The rates in `pricing.py` are created from strings, such as
  `Decimal("15.00")`. Creating them from a float, such as `Decimal(15.1)`,
  would copy the float's error into the `Decimal`.
- The MySQL columns `purchases.unit_price` and `purchases.total_amount` use
  `DECIMAL`, and the MySQL connector returns them to Python as `Decimal`
  values. Prices therefore stay exact from the calculation through storage
  and back.
- Multiplying two `Decimal` values adds their decimal places together. For
  example, `Decimal("15.00") * Decimal("0.80")` gives `12.0000`. The rounding
  step below brings every price back to two decimal places.

## Rounding and money assumptions

- All prices are in EUR.
- The unit price is rounded to two decimal places, with halves rounded up
  (`ROUND_HALF_UP`). With the current rates, every price is already a whole
  number of cents, so rounding never changes a value. The rule only matters
  if the rates change later.
- All tickets in one purchase have the same unit price. The total is the
  quantity multiplied by the rounded unit price, which matches the `CHECK`
  constraint on `purchases` in [schema.sql](../sql/schema.sql).
- Each purchase stores its unit price and total when it is made. Purchase
  history and revenue use these stored amounts and are never recalculated.
