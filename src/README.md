# Python application

[main.py](main.py) opens a MySQL connection through [database.py](database.py) using `config.ini` or `--config`. It runs the [database diagnostics](database_diagnostics.py), then [login.py](login.py) verifies the credentials and retrieves the role from MySQL. The [customer menu](client.py) or [administrator menu](admin.py) uses the same connection until the CLI exits.

| Area | Where to start |
| --- | --- |
| Screenings | Customer search, administrator scheduling, and remaining capacity. [Screenings package](screenings/README.md) |
| Ticketing | Pricing, saved payment methods, the booking transaction, and purchase history. [Ticketing package](ticketing/README.md) |
| Analytics | The administrator's movie revenue and ticket sales report. [analytics.py](analytics.py) |

[Run the CLI](../README.md#run-and-sign-in)
