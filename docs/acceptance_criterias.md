Status: requirements baseline recorded. All 14 project assumptions in `docs/assumptions.md` are accepted. Stage 1 of `docs/PLAN.md` is complete.

Source: `project_requirements.pdf` in the repository root. Page references below use the PDF page numbers, 1–8. “Step” refers to a step within section 3 of the assignment, not a stage of our implementation plan.

The tables describe what must be delivered, where we plan to implement it, and how we will verify it. Application code, SQL, the ER model, and their checks are still pending. Planned filenames, logical modules, and verification scenarios are not evidence that implementation or tests already exist. As work progresses, add actual file/function references and verification results to the corresponding rows.

Assignment requirements and accepted project assumptions are tracked separately. Approximate dataset sizes from the assignment are guidelines; the concrete seed counts below are our implementation targets. Docker Compose, payment deactivation, prepared accounts, and the sales cutoff are project decisions rather than additional assignment mandates.

The assignment's platform, modeling, and data requirements are recorded below.

| ID | Requirement | Source | Planned implementation | Verification |
| --- | --- | --- | --- | --- |
| SYS01 | Use MySQL for the database. | §1, p. 1 | MySQL with InnoDB tables; connection configuration and dependencies. | Create a fresh MySQL database and connect using the documented configuration. |
| SYS02 | Provide a Python command-line application. | §1 and Step 5, pp. 1, 4–5 | Python entry point and customer/administrator terminal menus. | Launch the application from the terminal and complete both role workflows. |
| MOD01 | Submit an ER diagram with entities, attributes, identifiers, relationships, cardinalities, and optional/mandatory participation. | Step 1, p. 3 | Preliminary model, editable diagram source, and final `ER_diagram.pdf`. | Compare the diagram with the schema and check all required notation and participation rules. |
| MOD02 | Document additional design assumptions. | §2.5 and Step 1, p. 3; §4, p. 7 | Accepted A01–A14 in `docs/assumptions.md`; reference or summarize them in the final README. | Assumptions A01–A14 are recorded and accepted; later verify that the final model and README match them. |
| MOD03 | `schema.sql` must create the relational schema on an empty MySQL database, including tables, primary/foreign keys, constraints, and useful indexes. | Step 2, p. 3 | Root-level `schema.sql`. | Execute the file against an empty database; inspect tables, keys, constraints, and indexes; attempt representative invalid inserts. |
| DAT01 | Store each customer's name, address, email, and password. | §2.1, p. 1 | Customer attributes and a synthetic password in the user model. | Load a customer, verify required fields, and authenticate with the matching test password. |
| DAT02 | Store administrator authentication details and the user role in the database. | §2.1, p. 2 | Administrator accounts with stored credentials and a single role, per A03. | Authenticate both roles and confirm that the role comes from MySQL. |
| DAT03 | Email addresses must be unique. | §2.1, p. 1 | Database uniqueness constraint on email. | Attempt to insert a duplicate email and confirm rejection. |
| DAT04 | Store payment type, card number, and billing address where relevant; support multiple methods per customer. | §2.1, pp. 1–2 | Customer-owned payment records, including A10's supported types and required test fields. | Load multiple methods for one customer, inspect required fields, and verify valid ownership links. |
| DAT05 | Store each auditorium's unique identifier, maximum occupancy, 3D flag, and enhanced-sound flag. | §2.2, p. 2 | Auditorium records loaded in the seed data. | Inspect all fields and load auditoriums with different equipment combinations and capacities. |
| DAT06 | Store movie title, release date, running time, original language, available languages, one or more genres, and description. | §2.5, p. 3 | Movie records and genre/language relationships. | Confirm all fields and demonstrate movies with multiple genres and available languages; reject or prevent a catalog movie without a genre. |
| DAT07 | Store which movie plays in which auditorium, on what date/time, and in which language. | §2.3, p. 2 | Screening records with movie, auditorium, start time, and language references. | Inspect seeded and newly created screenings and their displayed details. |
| DAT08 | A purchase may contain multiple tickets for one screening; store the customer, screening, quantity, total amount, and payment method. | §2.4, p. 2 | Purchase records; additionally store unit price under A12. | Buy multiple tickets and compare stored references, quantity, and amounts with the request. |

The following rules must hold for scheduling, capacity, and pricing.

| ID | Requirement | Source | Planned implementation | Verification |
| --- | --- | --- | --- | --- |
| RULE01 | A screening language must be available for its movie. | §2.3 and Step 5, pp. 2, 5 | Movie-language relationship, planned composite foreign key, and creation validation. | Accept an available language; reject an unavailable language for the same movie. |
| RULE02 | The full screening, including movie duration, must fit within 10:00–23:59 every day. | §2.3 and Step 5, pp. 2, 5 | Screening validation using duration, A06's cinema time zone, and A07's interval rules. | Accept a screening starting at 10:00 or ending at 23:59; reject an earlier start, later end, or overnight screening. |
| RULE03 | Screenings in one auditorium must not overlap. | §2.3 and Step 5, pp. 2, 5 | Overlap check and insertion within a transaction that first locks the auditorium. | Reject overlapping screenings in the same auditorium; allow adjacent screenings under A07 and overlapping times in different auditoriums; check competing additions. |
| RULE04 | Store tickets sold for every screening, and never exceed the auditorium capacity. | §2.4, p. 2 | Stored counter, purchase transaction, and consistency checks. | Compare the counter with recorded purchases; verify nonnegative remaining capacity after successful, failed, and concurrent purchases. |
| RULE05 | Base price is 15 EUR, plus 5 EUR for a 3D auditorium and 3 EUR for enhanced sound. | §2.4, p. 2 | Shared price calculation using `Decimal`; monetary database fields use `DECIMAL`. | Before discount, the four equipment combinations produce 15, 20, 18, and 23 EUR. |
| RULE06 | Apply a 20% discount when release was more than two years before the screening date. | §2.4, p. 2 | Shared calculation following the accepted anniversary and surcharge interpretation in A12. | Verify no discount on the second anniversary, a discount the next day, February 29 behavior, and all equipment combinations; both surcharges with discount give 18.40 EUR. |

The application must expose the required customer and administrator operations.

| ID | Requirement | Source | Planned implementation | Verification |
| --- | --- | --- | --- | --- |
| APP01 | Ask for input, execute SQL, pass user input as parameters, retrieve results, and display them. | Step 5, p. 4 | CLI input, parameterized driver calls, and formatted output. | Execute search and history queries with user-supplied values; verify parameter binding and returned output. |
| APP02 | Log in using email/password, retrieve the role from MySQL, and prevent customers from accessing administrator functions. | §2.1 and Step 5, pp. 2, 4–5 | Authentication and authorization checks; menus chosen from the authenticated role. | Correct credentials open the appropriate menu; incorrect credentials fail; a customer cannot invoke an administrator operation. |
| APP03 | Handle common errors. | Step 5, p. 4 | Input validation, exception handling, user-facing messages, and connection cleanup. | Check malformed input, missing records, rejected operations, and a failed database connection; verify graceful handling. |
| CLI01 | Customer menu: search screenings, buy tickets, view previous purchases, manage payment methods, exit. | Step 5, p. 5 | Customer CLI menu and shared operations. | Exercise every menu option, including a successful purchase and a clean exit. |
| CLI02 | Search using combinations of movie title, genre, language, date, and time. | Step 5, p. 5 | Parameterized screening search with optional combined filters. | Test individual filters, combined filters, and a search with no matches. |
| CLI03 | For each matching screening show movie, auditorium, date/time, language, price, available places, 3D, and enhanced sound. | Step 5, p. 5 | Screening result formatting and shared pricing calculation. | Compare all displayed fields with known data and the current tickets-sold counter. |
| CLI04 | Customers can view previous purchases. | Step 5, p. 5 | Purchase history restricted to the authenticated customer. | Verify empty and populated histories; confirm another customer's purchases are not shown. |
| CLI05 | Customers can manage their payment methods. | Step 5, p. 5 | List, add, and deactivate customer-owned methods under A10–A11. | Add and deactivate a method; reject use of an inactive or foreign method; retain historical purchase references. |
| ADM01 | Administrator menu: add a screening, view schedule, view remaining capacity, view analytics, exit. | Step 5, p. 5 | Administrator CLI menu with authorization checks. | Exercise every menu option and a clean exit. |
| ADM02 | When adding a screening, verify the movie, auditorium, language, opening hours, and absence of overlap. | Step 5, p. 5 | Creation operation combining reference validation and RULE01–RULE03. | Accept a valid screening and reject each invalid case without storing a partial screening. |
| ADM03 | Show the schedule and remaining capacity. | Step 5, p. 5 | Schedule/capacity query and administrator output. | Compare output with seeded data and confirm the remaining capacity changes after a purchase. |
| ADM04 | Provide at least one administrator analytic using a non-trivial query across multiple tables with aggregation; execute and display it from Python. | Step 7, p. 6 | Planned analytic: revenue by movie, based on saved purchase totals. | Compare displayed totals with known purchases and confirm joins do not duplicate revenue. |

Five queries will provide the required SQL coverage. A single query may satisfy several criteria, and the analytics query may be one of the five.

| ID | Requirement | Source | Planned implementation | Verification |
| --- | --- | --- | --- | --- |
| SQL01 | Provide five meaningful SQL queries in `queries.sql`. | Step 4, p. 4 | Five labeled queries with purpose, parameters, and runnable examples. | Run all five against the prepared database and check their results. |
| SQL02 | Collectively include joins across multiple tables, filtering, ordering, and aggregation with `GROUP BY`. | Step 4, p. 4 | Screening search, history, schedule, revenue, and occupancy queries. | Review the SQL for each construct and verify results on known records. |
| SQL03 | Include at least one `HAVING` or subquery. | Step 4, p. 4 | Planned occupancy-threshold query using `HAVING`. | Confirm that changing the threshold changes which grouped results are returned. |
| SQL04 | Include at least one non-trivial query combining several database concepts. | Step 4, p. 4 | Revenue and/or occupancy query with multiple joins and aggregation. | Explain its joins, grouping, filters, and aggregates; independently verify its totals. |
| SQL05 | Use at least one parameterized query in the Python application. | Step 4, p. 4 | Screening-search parameters bound through the MySQL driver. | Run the application with different filter values and confirm correct results without SQL string interpolation. |

Planned query mapping: Q1 = screening search (SQL02, SQL05, CLI02–CLI03); Q2 = customer history (SQL02, CLI04); Q3 = schedule and capacity (SQL02, ADM03); Q4 = revenue by movie (SQL02, SQL04, ADM04); Q5 = occupancy above a threshold (SQL02–SQL04). The final five queries may evolve while preserving this required coverage.

Seed data and transactions need explicit starting states and observable outcomes.

| ID | Requirement | Source | Planned implementation | Verification |
| --- | --- | --- | --- | --- |
| SEED01 | Supply synthetic data, following approximate size guidance: 6–8 movies, 2–3 auditoriums, 6–8 customers, multiple payment methods, 12–15 screenings, several purchases, and enough genres/languages. | Step 3, pp. 3–4 | `data.sql`; project target: 8 movies, 3 auditoriums, 8 customers, at least one administrator, and 15 screenings. Counts are implementation targets within the guidance. | Count loaded records and inspect the variety of genres, languages, payment methods, and purchases. |
| SEED02 | Data must exercise pricing rules, different customer payment methods, availability levels, booking, and concurrency. | Step 3, p. 4 | Seed scenarios and expected results, including discount boundaries and free/full screenings. | Identify specific records for each scenario and verify the expected results. |
| SEED03 | Provide `data.sql` or CSV files with a Python import script. | Step 3 and §4, pp. 4, 7 | Chosen delivery format: root-level `data.sql`. | Create a fresh schema and load the submitted data using README commands. |
| TX01 | Python must control the MySQL purchase transaction. | Step 6, p. 6 | Shared booking operation using one connection for begin, reads, writes, commit, and rollback. | Inspect transaction boundaries and demonstrate that partial changes are not committed. |
| TX02 | Lock the selected screening, then check remaining capacity before creating the purchase. | Step 6, p. 6 | `SELECT ... FOR UPDATE`, followed by validation of quantity and current capacity; also apply accepted payment/sales rules. | Inspect statement order and verify that the second competing transaction rechecks the updated state after waiting. |
| TX03 | When capacity is sufficient, create the purchase and update tickets sold as one operation. | Step 6, p. 6 | Purchase insert and counter increment in the same transaction. | A successful purchase adds one purchase record and increases the counter by exactly its quantity. |
| TX04 | Commit success and roll back failure. | Step 6, p. 6 | Explicit commit/rollback and appropriate exception handling. | Success persists both changes; an injected failure leaves neither the purchase nor a counter change. |
| TX05 | Prepare capacity 10 with 9 tickets sold, then attempt two one-ticket purchases through independent application instances or database connections. | Step 6, p. 6 | Repeatable fixture under A14 and a concurrency test using two independent connections. | Check the starting state, independence of connections, and competing purchase attempts. |
| TX06 | Exactly one competing purchase succeeds; the other fails; sold count becomes 10, never 11; no partial unsuccessful purchase remains. | Step 6, p. 6 | State assertions in the concurrency check. | Verify one success, one rejection, exactly one new purchase, final count 10, and counter/purchase consistency. |
| TX07 | Explain why `SELECT ... FOR UPDATE` is required. | Step 6, p. 6 | README explanation and team preparation. | Explain the race without the lock and show how the two transactions serialize with it. |

Before submission, execute the assignment's six required error and transaction checks. These rows define expected evidence; no check has been run yet.

| ID | Requirement | Source | Planned implementation | Verification |
| --- | --- | --- | --- | --- |
| TEST01 | Test invalid login. | Step 7, p. 6 | Authentication check. | Wrong password and unknown email fail without granting a role or access. |
| TEST02 | Test an invalid payment method. | Step 7, p. 6 | Booking validation check using invalid, inactive, or foreign methods. | Purchase is rejected, with no purchase record or counter change. |
| TEST03 | Test buying more tickets than are available. | Step 7, pp. 6–7 | Insufficient-capacity check. | Whole purchase is rejected, and the database state remains unchanged. |
| TEST04 | Test creation of an invalid or overlapping screening. | Step 7, pp. 6–7 | Screening-creation checks. | Invalid references, language, hours, and overlapping times are rejected without an inserted screening. |
| TEST05 | Test rollback after a failed transaction. | Step 7, p. 7 | Deliberate failure after purchase insertion and before commit. | Database inspection confirms that the new purchase is absent and tickets sold are unchanged. |
| TEST06 | Test concurrent purchase of the last available ticket. | Step 7, p. 7 | TX05–TX06 scenario with repeatable preparation. | The required outcome holds, and the test can be repeated from the same 9-of-10 starting state. |

Submission and presentation requirements complete the assignment baseline.

| ID | Requirement | Source | Planned implementation | Verification |
| --- | --- | --- | --- | --- |
| DOC01 | Submit the ER diagram, schema, data, five queries, Python source, and README. | §4, p. 7 | Final package containing `ER_diagram.pdf`, `schema.sql`, `data.sql`, `queries.sql`, `src/`, and `README.md`, with supporting dependencies/configuration/test files. | Check the package contents; run the submitted files against a fresh database. |
| DOC02 | README must explain database creation/population and Python application startup. | §4, p. 7 | Exact setup, seed, and run commands, dependencies, connection configuration, and prepared-account credentials. | Another team member follows the README from an empty database and reaches both role menus. |
| DOC03 | README must explain database-design assumptions. | §4, p. 7 | Reference or summarize accepted A01–A14 and their effects on the model. | Check consistency among README, `docs/assumptions.md`, schema, and ER model. |
| DOC04 | README must explain how the booking transaction is implemented and tested. | §4, p. 7 | Transaction sequence, lock rationale, rollback scenario, and concurrency preparation/run instructions. | Reproduce TEST05–TEST06 from the documented steps and explain the results. |
| DOC05 | README must state each group member's contribution. | §4, p. 7 | Factual contribution list completed before submission. | Each member reviews the list against completed work. |
| DEMO01 | Demonstrate the ER model, created/populated database, representative queries, both roles, booking transaction, concurrency test, and analytic. | §5, p. 7 | Rehearsed presentation sequence with prepared data and commands. | Complete a rehearsal showing every listed item. |
| DEMO02 | Any group member may need to explain or modify the ER model, SQL, Python code, or transaction logic. | §1 and §5, pp. 1, 8 | Shared review of the implementation and presentation practice. | Each member explains the full flow and practices a small change in the model, SQL, Python, or transaction code. |

Accepted assumptions add the following scope decisions and verification scenarios. They supplement the assignment requirements and retain the identifiers from `docs/assumptions.md`.

| Assumption | Accepted decision | Related requirement IDs | Planned implementation and verification |
| --- | --- | --- | --- |
| A01 | One cinema with multiple auditoriums. | DAT05, DAT07 | No cinema-location selection; all auditorium/screening workflows operate within one cinema. |
| A02 | Tickets have no assigned seats. | DAT08, RULE04 | Store quantities and capacity, without seat rows/numbers; verify that remaining capacity changes by the purchased quantity. |
| A03 | Prepared accounts and exactly one role per account. | DAT01–DAT03, APP02, SEED01 | Seed customers and administrators with synthetic passwords, document the demo credentials, and verify role-specific access without signup or role selection. |
| A04 | Catalog prepared in seed data; no catalog editing through the CLI. | DAT05–DAT06, ADM01–ADM02, SEED01 | Seed movies/auditoriums/genres/languages; administrator selects existing records when adding a screening. |
| A05 | Original language is available; each screening has one language. | DAT06–DAT07, RULE01 | Validate the original language's membership in the available set and reject unavailable screening languages. |
| A06 | All cinema times use `Europe/Rome`. | DAT07, RULE02, RULE06 | Centralize cinema-time interpretation; verify the same local start/cutoff behavior with a different host time zone. |
| A07 | No extra interval between screenings; no screening edits/deletion. | RULE02–RULE03, ADM01–ADM02 | Accept end-to-start adjacency, reject actual overlap, and provide adding/viewing operations without rescheduling. |
| A08 | Sales close exactly when a screening starts. | CLI01, TX02 | Use a shared cinema clock; accept purchase just before start and reject at/after start without data changes. |
| A09 | Immediate all-or-nothing purchase; no capacity holds; repeated purchases allowed. | DAT08, RULE04, TX02–TX04 | Reject zero/non-integer quantities and insufficient capacity; recheck after search; verify that separate valid purchases can share a customer and screening. |
| A10 | Simulated credit/debit cards; zero or more methods before purchase; active customer-owned method required. | DAT04, CLI05, TEST02 | Require test card number and billing address for both supported types; mask ordinary output; test customers with no, one, and multiple methods and reject inactive/foreign methods. |
| A11 | Removal deactivates a payment method; saved card details are not edited. | DAT04, DAT08, CLI05 | Add/list/deactivate methods, retain references and history, and reject future use of a deactivated method. |
| A12 | Defined anniversary/discount interpretation and stored historical amounts in EUR. | DAT08, RULE05–RULE06, ADM04 | Test the anniversary and February 29 boundaries, surcharge-before-discount order, quantity totals, two decimal places, and revenue based on stored amounts. |
| A13 | Successful purchases are final; no cancellation/refund/deletion. | DAT08, RULE04, TX03–TX04 | Expose no cancellation flow; distinguish rollback from cancellation and verify that sold counts equal summed purchase quantities. |
| A14 | Controlled test data/time and a repeatable 9-of-10 concurrency fixture. | SEED02, TX05–TX06, TEST05–TEST06 | Use an explicit reference time in time-sensitive tests and restore the dedicated fixture before each race; normal use follows current cinema time. |

Stage 1 completion is recorded because the project owner has accepted A01–A14, the assignment requirements have source references, and planned implementation/verification has been mapped for each area. Environment setup, data modeling, SQL, Python, and execution of the checks remain work for later stages.
