# Python application

[main.py](main.py) opens one MySQL connection through [database.py](database.py) using `config.ini` or `--config`. [check_connection.py](check_connection.py) verifies the selected database and catalog before [login.py](login.py) looks up the email and password. The returned database role selects the [customer menu](client.py) or [administrator menu](admin.py). The same connection serves the session and closes when the CLI exits.

| Task | Module in refactoring |
| --- | --- |
| Find screenings | [screening_search.py](screening_search.py) combines the provided title, genre, language, date and time filters. Blank filters match all values. Results show price, theater equipment and available seats. |
| Price a ticket | [pricing.py](pricing.py) applies theater surcharges and the release-age discount using `Decimal`. [check_pricing.py](check_pricing.py) covers prices and anniversary boundaries. |
| Manage saved cards | [payment_methods.py](payment_methods.py) lists masked cards and lets a customer add or deactivate their own methods. |
| View purchase history | [purchase_history.py](purchase_history.py) lists the authenticated customer’s recorded purchases and amounts. |

The purchase action and all four administrator actions are placeholders in `refactoring`. Published `main` implements buying tickets in `src/booking.py`, scheduling and capacity in `src/screening_management.py`, and movie revenue in `src/analytics.py`. [Booking demonstration](../docs/transactional_ticket_purchases.md#booking-demonstration-on-published-main)

[Run the CLI](../README.md#run-and-sign-in)
