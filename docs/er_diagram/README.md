# Entity–relationship model

The final diagram shows the ten MySQL tables, their keys and the enforced foreign keys. On each relationship, `1` identifies the mandatory parent of each child row, and `0..*` means a parent may have zero or more child rows. [Final ER diagram (PDF)](../../ER_diagram.pdf) · [Editable draw.io source](movie_ticketing_er_diagram.drawio) · [MySQL schema](../../sql/schema.sql)

| Relationship | Cardinality and participation |
| --- | --- |
| Movies and genres | A movie has one or more genres in the catalog. A genre can classify zero or more movies. Each `movie_genres` row requires one movie and one genre. The seed supplies the required movie genres. |
| Movies and languages | A movie has one or more available languages, and a language can be available for zero or more movies. Each `movie_languages` row requires one movie and one language. The seed provides one original language per movie, and a unique index limits each movie to at most one original. |
| Screenings | Each screening requires one theater and one supported movie–language pair. Each theater and each pair can have zero or more screenings. The composite foreign key ensures that the selected language belongs to the movie. |
| Users and payment methods | Each payment method requires one user. A user can own zero or more methods. The CLI exposes card management to customers. |
| Purchases | Each purchase requires one customer, one screening and one payment method owned by that customer. Each can have zero or more purchases. The composite payment foreign key enforces ownership, and the booking code in published `main` checks the customer role and that the method is active at purchase time. |

A purchase stores one or more tickets for a single screening, along with the unit price and total. Theater capacity and the screening's sold count determine remaining seats. [Booking and capacity checks](../transactional_ticket_purchases.md#booking-demonstration-on-published-main)
