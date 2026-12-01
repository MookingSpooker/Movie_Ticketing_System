This plan describes the basic version of the Movie Ticketing System based on `project_requirements.pdf`: a local MySQL database, a Python application with a terminal menu, SQL queries, analytics, and a test of concurrent ticket purchases.

Final outcome: another person receives the project, creates an empty MySQL database, loads our data, runs the application, and reproduces the checks by following the README.

Each stage below lists the actions and completion criteria. The assumptions and specific module structure are our design decisions; the required features and deliverables come from the assignment.

Progress: stage 1 is complete. Assumptions A01–A14 are accepted in `docs/assumptions.md`, and `docs/requirements.md` records the requirements, planned implementation, and verification criteria. Implementation stages remain pending.

1. **Document the requirements and assumptions.**

   Status: complete. The project owner accepted all 14 assumptions, and the requirements table has been prepared.

   Make a short list of the required customer and administrator features and the rules for pricing, scheduling, and purchases. As development progresses, track where each requirement is implemented and how it is verified.

   The accepted baseline includes one cinema with multiple auditoriums, tickets without assigned seats, purchases for a single screening, simulated payments using synthetic data, and customer-owned payment methods. The cinema time zone is `Europe/Rome`, and consecutive screenings may run without an additional break.

   Removing a payment method deactivates it and preserves purchase history. Ticket sales close when a screening starts. Changes to auditorium capacity or movie duration are outside the basic CLI scope. The full baseline is recorded in `docs/assumptions.md`.

   Outcome: accepted `docs/assumptions.md` and `docs/requirements.md`, with requirement identifiers, source references, planned implementation, and verification criteria. This completes the requirements-and-assumptions stage; the preliminary model is still scheduled for stage 3.

2. **Set up a reproducible environment.**

   Specify the Python and MySQL versions, Python dependencies, and how MySQL will be run. For consistency, the proposal is to run MySQL locally through Docker Compose. Tables must use InnoDB because we need transactions and locking.

   Create a minimal project structure, `requirements.txt`, `.env.example`, `.gitignore`, and initial README instructions. Read connection settings from the environment. Do not store actual local settings or passwords in Git.

   Outcome: MySQL starts, Python connects to it, and a simple verification query runs successfully. Another team member can reproduce the documented setup on their computer.

3. **Design a preliminary data model.**

   Describe the entities, their fields, and their relationships. Initial proposal: `users`, `payment_methods`, `movies`, `theaters`, `screenings`, `purchases`, `languages`, `genres`, `movie_languages`, `movie_genres`.

   Store each customer's name, address, unique email, and password. Store the role in the database. Login credentials are required for administrators. A payment method needs an owner, type, test card number, and billing address where applicable.

   A movie needs a title, release date, duration, original language, available languages, one or more genres, and a description. An auditorium needs an identifier, capacity, and flags for 3D and enhanced sound. A screening links a movie, auditorium, language, and time, and also stores the number of tickets sold. A purchase links a customer, screening, and payment method, and stores the ticket quantity and total amount.

   For each relationship, specify the number of allowed related records and whether participation is mandatory. For example, a movie has one or more genres, while a new screening may have no purchases. Reflect accepted assumption A10: a customer may have no payment methods before their first purchase.

   Create a working diagram and save its editable source. Keep the model consistent with the schema throughout development. Prepare the final PDF in stage 12.

   Outcome: the model explains where each required field is stored and how the records are related.

4. **Create `schema.sql`.**

   Translate the model into MySQL tables. Add primary and foreign keys, email uniqueness, required fields, and checks for valid values, such as positive capacity and ticket quantities. Create useful indexes for screening searches, auditorium schedules, and customer purchase history.

   The proposal is to enforce the relationship between a movie and its available languages using a composite foreign key from the screening to `movie_languages`. Store monetary values as `DECIMAL`. For purchase history, save the total amount and, as a design decision, the price per ticket at the time of purchase.

   Divide responsibilities: the database enforces simple constraints, while the Python application performs schedule validation and capacity checks during purchases within transactions. Do not assume that a standard `CHECK` constraint can enforce rules involving multiple tables on its own.

   Outcome: running `schema.sql` once against an empty database creates the complete structure. Also test several invalid inserts: a duplicate email, a reference to a nonexistent record via a foreign key, and a negative quantity.

5. **Prepare synthetic data in `data.sql`.**

   Choose specific quantities within the assignment's recommendations: 8 movies, 3 auditoriums, 8 customers, at least one administrator, several payment methods, 15 screenings, and several purchases. Add enough genres and languages to test relationships and searches with combined filters.

   The data must include different combinations of 3D and sound, movies with and without discounts, screenings with available tickets and sold-out screenings, and customers with different payment methods. Discount testing also requires boundary dates: exactly two years and more than two years before the screening date.

   Prepare an auditorium with a capacity of 10 and a screening with 9 tickets sold for concurrency testing. Existing purchases must account for the tickets-sold counter. Do not set the counter to 9 without corresponding purchases.

   Use fixed dates and values so that setting up an empty database again produces the same result. Apply A08 and A14: document an explicit reference time for tests, since purchases are rejected once a screening starts. List demo login emails in the README and point readers to their synthetic passwords in `data.sql`.

   Outcome: every main scenario can be tested after loading the data. Repeat setup runs use a new, empty database dedicated to the assignment.

6. **Write and verify five queries in `queries.sql`.**

   Proposed set: screening search with combined filters; customer purchase history; screening schedule with available capacity; revenue by movie; movies with occupancy above a specified threshold.

   Together, the queries must cover joins across multiple tables, filtering, sorting, `GROUP BY`, `HAVING` or a subquery, and a meaningful query combining several SQL concepts. At least one query must use parameters supplied by Python. Document each query's purpose, parameters, and an example of the expected result.

   Manually verify totals and row counts against known data. In particular, check that joins with genres and languages do not duplicate purchases or inflate revenue. Explain how the example parameters in the SQL file correspond to the parameters passed from Python.

   Outcome: all five queries work, and every team member understands their results. The revenue query can be used for the required administrator analytics.

7. **Build the Python application foundation and login flow.**

   Organize the code by purpose: `main.py` starts the CLI, `database.py` manages connections, and `client.py` and `admin.py` display menus. Move shared workflows and SQL into small separate modules as needed. Do not duplicate the same business operation across different menus.

   Implement login using email and password. The application looks up the user by email, checks the entered password against the stored password, and opens the menu for the role retrieved from MySQL. Users do not choose their own role. Administrator operations must check permissions when invoked.

   Pass user input to SQL through driver parameters. Provide clear messages for invalid input, incorrect credentials, and connection errors, and ensure resources are closed properly.

   Outcome: customers and administrators can access their respective menus, incorrect credentials prevent login, and customers cannot access administrator operations.

8. **Implement customer search, pricing, purchase history, and payment methods.**

   Search must support combining movie title, genre, language, date, and time. For each result, display the movie, auditorium, date and time, language, ticket price, available capacity, and flags for 3D and enhanced sound.

   Put price calculation in a single shared function: 15 EUR plus 5 EUR for a 3D auditorium and 3 EUR for enhanced sound, followed by a 20% discount if the movie was released more than two calendar years before the screening date. Use `Decimal` in Python. Exactly two years does not qualify for a discount. For example, both surcharges produce a price of 23 EUR, or 18.40 EUR with the discount.

   Allow customers to view only their own purchases and manage their own payment methods: view, add, and deactivate. Document this behavior in the assumptions. Connect the purchase menu option to the transaction implemented in the next stage.

   Outcome: customers can find the desired screening, see the correct price, set up a payment method, and view their history.

9. **Implement the purchase transaction.**

   The purchase operation takes the current customer, screening, a positive integer ticket quantity, and a payment method. Using a single connection, Python starts a transaction, locks the screening row with `SELECT ... FOR UPDATE`, checks the current available capacity, and verifies that the active payment method belongs to the customer.

   If enough places are available, the application calculates the price, creates the purchase, increments the number of tickets sold, and executes `COMMIT`. If capacity is insufficient, the data is invalid, or an error occurs, it executes `ROLLBACK`. The transaction boundary must cover all changes made by the purchase operation.

   Once the operation finishes, return the user to the menu with a clear message. Purchase records and the counter must remain consistent. The application determines the final price according to the rules, rather than using an amount entered by the user.

   Outcome: a successful purchase appears in the history and reduces available capacity together; a failed purchase leaves no changes.

10. **Implement administrator features and analytics.**

    The menu includes adding a screening, viewing the schedule, viewing remaining capacity, analytics, and exit.

    When adding a screening, verify that the movie and auditorium exist, that the language is available for the movie, and that the duration fits within opening hours: the entire screening must take place between 10:00 and 23:59. Check that it does not overlap with existing screenings in the same auditorium.

    To prevent two concurrent additions from creating an overlap, add screenings within a transaction: first lock the auditorium row, then check the schedule and insert the screening. Handle consecutive screenings according to the agreed assumptions.

    Use revenue by movie for the required analytics. Python executes SQL with joins across multiple tables and aggregation, then prints the result. Totals must be based on stored purchases.

    Outcome: valid screenings are added and invalid ones are rejected; the schedule, capacity, and analytics display the expected data.

11. **Run the required checks and make them repeatable.**

    Test incorrect login credentials; an invalid payment method, including one owned by another customer; buying more tickets than remain available; creating an invalid or overlapping screening; rollback after a failure; and concurrent attempts to buy the last ticket.

    Also test zero and negative ticket quantities, role restrictions, searches with combined filters, and pricing and time boundaries. A short manual checklist is sufficient for ordinary scenarios; transactions require checks of the database state.

    Before each concurrency test run, prepare a separate test screening: capacity 10, tickets sold 9. Open two independent connections and arrange competing attempts to buy one ticket each. Verify that one attempt succeeds, the other is rejected, exactly 10 tickets are sold, and exactly one purchase is added. Each repeat run must start again with 9 out of 10 tickets sold.

    To test rollback, deliberately trigger a failure after inserting the purchase but before committing the transaction. Verify that no new purchase remains and that the counter is unchanged. An error message alone does not prove that a rollback occurred.

    Outcome: the required checks pass, their execution is documented, and the initial test states can be recreated.

12. **Prepare the final deliverables and rehearse the submission presentation.**

    Update the model to match the implemented database and generate `ER_diagram.pdf`. Check that the diagram shows entities, fields, identifiers, relationships, cardinalities, and mandatory participation. Where needed, supplement an automatically generated foreign key diagram with the model's semantic constraints. Save the editable diagram source.

    Complete the README: environment requirements; database creation and data loading; CLI startup; test accounts; assumptions; an explanation of the transaction and `SELECT ... FOR UPDATE`; test preparation and execution; and each team member's contribution.

    Check the submission package: `ER_diagram.pdf`, `schema.sql`, `data.sql`, `queries.sql`, Python source files, the README, required dependencies, example configuration files, and test scripts. The exact commands in the README must match the implemented files.

    Run the entire project against a new, empty database by following the README exactly, preferably on another team member's computer. Prepare a demonstration covering the ER model, database creation and data loading, SQL queries, both roles' features, a successful purchase, rollback, the concurrency test, and analytics. Every team member must be able to explain any of these parts.

    Outcome: the instructor can reproduce the project from the submitted files, and the team is ready to explain and modify the implementation during the project defense.

Milestones: after stage 5, the database can be created and populated reproducibly; after stage 8, login and the main read operations work; after stage 10, all required features are implemented; after stage 11, transaction correctness is verified; after stage 12, the submission package is ready.
