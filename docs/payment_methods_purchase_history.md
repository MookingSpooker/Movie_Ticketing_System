# Payment methods and purchase history for issue #10

Signed-in customers can view their purchases and list, add, and deactivate
their payment methods. This covers the two customer menu actions in Step 5 of
the assignment and the team’s CLI04 and CLI05 acceptance criteria. The payment
and purchase fields come from §2.1 and §2.4. Q2 is the team's purchase-history
example for Step 4.
[Assignment](../project_requirements.pdf) · [Acceptance criteria](acceptance_criterias.md)

## Customer menu and ownership

The demo data from #5 supplies the customer accounts and test records. The
connection helper from #6 supplies the MySQL connection, and login from #7
returns the customer’s `user_id` and role. `main.py` opens the customer menu
for a customer role, and `client.py` passes the existing connection and
authenticated user ID to options 3 and 4.
[Demo data](demo_data.md) · [Connection helper](../src/database.py) · [Login](../src/login.py) · [Customer menu](../src/client.py)

The history and payment lists filter by that authenticated ID. Adding a
payment method uses it as the new row’s `user_id`. Deactivation checks it
alongside the payment method ID typed into the submenu. MySQL Connector/Python
binds both values to `%s` placeholders. For a query with one parameter,
`(customer_id,)` supplies a one-element tuple.

## View previous purchases

`purchase_history.py` starts with `purchases` and joins each purchase to its
screening, movie, and actual screening language. The output shows the purchase
ID, movie, theater, cinema-local screening start, language, ticket quantity,
and the stored total in EUR with two decimal places. Using `total_amount`
preserves the amount paid under A12. Two purchases for the same screening
appear as separate rows. Results are ordered by screening start, latest first,
with higher purchase IDs first when the times tie.
[History code](../src/purchase_history.py) · [Team assumptions](assumptions.md)

Q2 in `queries.sql` uses the same joins and ordering with demo customer `2`
as a fixed value. The CLI supplies the signed-in customer’s ID at runtime.
[Q2](../sql/queries.sql)

## Manage payment methods

`payment_methods.py` implements the submenu. Under A10, both credit and debit
methods require a fictional card number and a billing address. The number is
kept as text to preserve leading zeros. `getpass()` hides it during entry, and
the list shows at most its last four digits alongside the method ID, type, and
status. A newly added payment method starts active through the schema default.
[Payment code](../src/payment_methods.py) · [Schema](../sql/schema.sql)

Under A11, removal sets `is_active` to `FALSE`. The update requires a matching
payment method ID, owner ID, and active status. `cursor.rowcount` determines
whether the update changed a row. A missing, foreign, or already inactive method
gets the same message. The method row remains available to purchases that
reference it, so their history and stored totals remain visible. To replace a
card, add a new method and deactivate the old one.

The app reuses one connection with autocommit disabled. Reads end their
transactions after fetching results. Successful writes commit, and a failed
payment action rolls back before the database error is passed to the app's
error handler.

## Run the application and Q2

Load `sql/schema.sql` and then `data.sql` into the same empty MySQL database.
Point your local `config.ini` at that database. Use a disposable seeded copy
when testing adds and deactivations.
[Setup and reset](../README.md#load-and-reset-the-demo-data) · [Configuration template](../config.example.ini)

From the repository root in PowerShell, start the app.

```powershell
.\.venv\Scripts\python.exe -B src/main.py
```

On macOS or Linux, use `.venv/bin/python -B src/main.py`. Sign in with an
account from the seed. In the **Client menu**, choose **3** for purchase
history or **4** for payment methods. Results appear above the next menu prompt.
In the payment submenu, choose **4** to go back to the client menu. Choose **5**
there to exit the app.
[Demo accounts](../README.md#demo-accounts) · [Seed rows](../data.sql)

To run Q2 in a SQL editor, select the same seeded database and run the Q2 block
in `sql/queries.sql`. At the `mysql>` prompt, use the commands below if you
launched the MySQL client from the repository root. Replace the schema name
if your seeded database has a different name. The file runs Q1 followed by Q2.

```sql
USE movie_ticketing_issue10;
SOURCE sql/queries.sql
```

Q2 returns purchase IDs `5`, `2`, and `1`, in that order, with quantities
`2`, `4`, and `6` and stored totals of EUR `32.00`, `60.00`, and `90.00`.

## Demo checks

| Check | Expected result on the demo seed |
| --- | --- |
| Sign in as customer `2` (`macro.walliani@example.test`). View history, then list methods. | Purchases `5`, `2`, and `1` appear. Methods `1` and `2` display as `**** 0001` and `**** 0002`. |
| As customer `2`, add a card using `0000000000009999` and a fictional billing address. Exit and sign in again. | The new active method persists and displays as `**** 9999`. |
| As customer `2`, deactivate method `1` on a fresh seed. | Method `1` is marked inactive. Purchase `1` is still visible at EUR `90.00`. |
| As customer `2`, try an invalid ID like `abc`, then try to deactivate method `3`. | The first attempt reports an invalid ID. The second reports no matching active method. Method `3` is still active when customer `3` (`s.mozzarella@example.test`) signs in. |
| Sign in as customer `5` (`bob.smith@example.test`) and view their methods and history. | Seeded method `5` is already inactive, and purchase `12` is visible at EUR `15.00`. |
| Sign in as customer `9` (`john.pork@example.test`). View history and list methods. | Both actions display their empty-state messages. |
