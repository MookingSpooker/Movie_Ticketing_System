# Python application

[main.py](main.py) opens one MySQL connection through [database.py](database.py) using `config.ini` or `--config`. [check_connection.py](check_connection.py) verifies the selected database and catalog before [login.py](login.py) looks up the email and password. The returned database role selects the [customer menu](client.py) or [administrator menu](admin.py). The same connection serves the session and closes when the CLI exits.

| Task | Module |
| --- | --- |
| Find screenings | [screening_search.py](screening_search.py) combines the provided title, genre, language, date and time filters. Blank filters match all values. Results show price, theater equipment and available seats. |
| Buy tickets | [booking.py](booking.py) locks the screening, verifies capacity and the customer's payment method, and commits the purchase and sold count together. |
| Price a ticket | [pricing.py](pricing.py) applies theater surcharges and the release-age discount using `Decimal`. [check_pricing.py](check_pricing.py) covers prices and anniversary boundaries. |
| Manage saved cards | [payment_methods.py](payment_methods.py) lists masked cards and lets a customer add or deactivate their own methods. |
| View purchase history | [purchase_history.py](purchase_history.py) lists the authenticated customer’s recorded purchases and amounts. |
| Add a screening | [screening_management.py](screening_management.py) validates the theater, movie, language, start, opening hours, and overlaps before saving. |
| View schedule and remaining capacity | [screening_management.py](screening_management.py) lists the screening schedule and seat counts, with an optional date filter. |
| View analytics | [analytics.py](analytics.py) shows ticket sales and revenue by movie, occupancy by weekday and start time, and sold-out screenings by movie. Occupancy and sellouts use completed screenings in the selected date range. |

[Run the CLI](../README.md#run-and-sign-in) · [Booking rollback and last-ticket checks](../docs/transactional_ticket_purchases.md)
