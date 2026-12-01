Status: accepted. The project owner accepted all 14 assumptions, A01–A14, in the project discussion.

This document records the agreed baseline for stage 1 of `PLAN.md` and covers the basic version described in `project_requirements.pdf`. Stable identifiers make it possible to trace individual decisions in `requirements.md` and record future agreed changes.

The assignment already specifies MySQL and Python, database-stored user roles, unique emails, screening languages available for the movie, opening hours of 10:00–23:59, non-overlapping screenings, pricing rules, purchases for one screening, capacity limits, and a transactional booking process. Those requirements are the baseline, rather than choices introduced by this document.

1. **A01 — One cinema with multiple auditoriums.**

   All auditoriums belong to one cinema. A separate cinema entity, multiple locations, and multiple local time zones are outside the basic scope.

   Consequence: screenings need an auditorium reference, without a separate location selection.

2. **A02 — Tickets have no assigned seats.**

   A purchase records a quantity of admissions to one screening. Rows, seat numbers, and seat categories are not represented. Remaining capacity is the auditorium capacity minus tickets sold for the screening.

   Consequence: no separate seat map or seat inventory is needed.

3. **A03 — Accounts are prepared in the seed data, with one role per account.**

   Customer and administrator accounts are created when the test data is loaded. Self-registration, password recovery, and role changes through the CLI are outside the basic scope. An account has exactly one role: customer or administrator. A person who needs both roles uses separate test accounts with different emails.

   Consequence: the CLI implements login and the required role-specific operations. The seed data stores synthetic passwords in `users.password`, and the README shows where to find the test credentials.

4. **A04 — The catalog is prepared before using the application.**

   Movies, auditoriums, genres, and languages are loaded through `data.sql`. The administrator can add screenings for existing movies and auditoriums. Editing the catalog or changing auditorium capacity, auditorium equipment, or movie duration through the CLI is outside the basic scope.

   Consequence: existing schedules and historical purchases are not affected by catalog edits during normal application use.

5. **A05 — A movie's original language is also an available screening language.**

   The original language must be included in the movie's available-language set. A screening specifies exactly one language; separate audio and subtitle languages are outside the basic scope.

   Consequence: language choices have a single clear meaning when creating or searching for screenings.

6. **A06 — One local time zone is used throughout the application.**

   The cinema time zone is `Europe/Rome`. User-entered dates and times, opening hours, and the determination of whether a screening has started all use this cinema time zone. A screening's date is its local calendar date.

   Consequence: dates and times do not depend on the computer's default time zone.

7. **A07 — Consecutive screenings need no additional break; created screenings are not edited.**

   One screening may start exactly when the previous screening in the same auditorium ends. No cleaning, advertising, or trailer interval is added to the movie duration. All screenings must still fit completely within the assignment's opening hours.

   The basic CLI supports adding and viewing screenings. Rescheduling and deleting existing screenings are outside the basic scope.

   Consequence: overlap checks use the movie's running time, and purchases continue to reference an unchanged screening.

8. **A08 — Ticket sales close when a screening starts.**

   A purchase is allowed only while the current cinema time is strictly earlier than the screening start. At or after the start, purchases are rejected. Past purchases remain available in the customer's history and administrator analytics.

   Consequence: a screening may have spare capacity while no longer accepting purchases.

9. **A09 — Purchases are immediate and all-or-nothing.**

   Search results do not hold capacity for a customer. Availability is checked again inside the purchase transaction. A positive integer number of tickets is either purchased in full or rejected in full. Customers may make multiple separate purchases for the same screening.

   There is no shopping cart, pending reservation, or reservation timeout in the basic version. A successful transaction immediately records the purchase and updates tickets sold.

   Consequence: the final availability decision is made at purchase time, not search time.

10. **A10 — Payments are simulated using customer-owned test cards.**

    The supported payment types are credit card and debit card. Both use a synthetic card number and a billing address. No external payment provider is contacted.

    A customer may have zero payment methods before purchasing. A purchase requires one active method belonging to that customer. Multiple active methods are allowed. Card details are masked in ordinary CLI output.

    Consequence: purchase validation checks ownership, activity, and required fields; it does not perform a real bank charge.

11. **A11 — Removing a payment method deactivates it.**

    Payment method management supports listing, adding, and deactivating methods. Deactivation prevents future purchases with the method while preserving its record and existing purchase references. Editing saved card details is outside the basic scope; a replacement can be added as a new method.

    Consequence: removing a method does not destroy purchase history.

12. **A12 — Price interpretation and historical amounts are fixed.**

    Apply the assignment's 20% discount to the ticket price after adding the auditorium surcharges. A 3D surcharge follows the auditorium's 3D flag; there is no separate 2D/3D screening mode. The discount depends on the screening date, not the purchase date.

    Interpret “more than two years” using the second calendar anniversary of the movie's release: a screening on that anniversary has no discount; a later date does. For a February 29 release, the anniversary in a non-leap year is February 28.

    Use EUR throughout. Store the unit price and total amount on the purchase. All tickets in one purchase have the same unit price, and the total is unit price multiplied by quantity. Store and display monetary values with two decimal places. Historical amounts are not recalculated when viewing purchases or revenue.

    Consequence: pricing boundary cases have a defined interpretation, and revenue is based on the amounts actually recorded.

13. **A13 — Successful purchases are final in the basic version.**

    Customer cancellation, refunds, and administrator deletion of purchases are outside the basic scope. A failed transaction is rolled back and does not become a stored purchase.

    Consequence: successful purchases do not later release capacity. The tickets-sold counter must equal the sum of ticket quantities in recorded purchases for the screening.

14. **A14 — Test scenarios have controlled starting data and time.**

    Store known synthetic records and expected results. Tests involving screening start times use an explicit reference time rather than an uncontrolled dependency on today's date. Normal application use follows the current cinema time.

    Before each concurrency test, restore a dedicated test screening to capacity 10 and tickets sold 9, backed by corresponding purchases. Test setup must be repeatable and separate from normal demonstration purchases.

    Consequence: repeated tests verify the same conditions, including the last-ticket race and the prohibition on buying after a screening starts.

All 14 assumptions form the accepted baseline for the basic version. Record future agreed changes under the same identifiers and update the requirements table, data model, and affected verification scenarios to match.
