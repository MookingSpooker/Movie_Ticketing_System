# Movie Ticketing System ER Diagram

This diagram gives an overview of what the cinema database stores and how the data fits together. It shows the eight entities, their identifiers and attributes, and how they are related. [View the final diagram](../../ER_diagram.pdf) · [Editable draw.io file](movie_ticketing_er_diagram.drawio) · [View the original diagram](movie_ticketing_er_diagram_baseline.png)

## How the entities are related

The `(min,max)` pair next to an entity shows how many times a single instance can take part in that relationship. A minimum of `0` means participation is optional. A maximum of `N` means there can be many related records.

- **Movie and screening (`Shown`).** Each screening shows exactly one movie `(1,1)`. A movie can have zero or more screenings `(0,N)`.
- **Screening and theater (`TakesPlaceIn`).** Each screening takes place in exactly one theater `(1,1)`. A theater can host zero or more screenings at different times `(0,N)`.
- **Screening and language (`LocalizedIn`).** Each screening has exactly one language `(1,1)`. A language can be used in zero or more screenings `(0,N)`. The screening language must be one of the movie's available languages.
- **Movie and available languages (`AvailableIn`).** A movie is available in one or more languages `(1,N)`. A language can be available for zero or more movies `(0,N)`. The `is_original` attribute describes whether that language is the original for that movie. For each movie, exactly one of these links has `is_original = true`.
- **Movie and genre (`HasGenre`).** A movie has one or more genres `(1,N)`. A genre can be linked to zero or more movies `(0,N)`.
- **User and purchase (`Make`).** Exactly one user with the customer role makes each purchase `(1,1)`. A customer can make zero or more purchases `(0,N)`.
- **Purchase and screening (`For`).** Each purchase is for exactly one screening `(1,1)` and can include multiple tickets. A screening can have zero or more purchases `(0,N)`.
- **User and payment method (`Owns`).** Each payment method has exactly one owner `(1,1)`. A user can own zero or more payment methods `(0,N)`. Customers can manage their saved methods in the app.
- **Purchase and payment method (`PaidWith`).** Each purchase uses exactly one of the buyer's payment methods `(1,1)`. The method must be active at the time of purchase. A payment method can be used for zero or more purchases `(0,N)`.

## Entities and attributes

Primary keys are shown in bold in the table and underlined in the diagram.

| Entity | Primary key | Other attributes |
| --- | --- | --- |
| `Movie` | **`movie_id`** | `title`, `release_date`, `duration_min`, `desc` |
| `Theater` | **`theater_id`** | `capacity`, `3D`, `enhanced_sound` |
| `Screening` | **`screening_id`** | `starts_at`, `tickets_sold` |
| `Language` | **`language_id`** | `name` |
| `Genre` | **`genre_id`** | `name` |
| `User` | **`user_id`** | `name`, `address`, `email` (unique), `password`, `role` (`customer` or `administrator`) |
| `PaymentMethod` | **`payment_method_id`** | `payment_type`, `card_number` (test data), `billing_address`, `is_active` |
| `Purchase` | **`purchase_id`** | `ticket_quantity`, `unit_price`, `total_amount` |

The diagram labels `desc` and `3D` appear in SQL as `movies.description` and `theaters.supports_3d`.

## How the diagram maps to MySQL

The eight entities map to eight tables. The two many-to-many relationships add two junction tables, bringing the total to ten. [MySQL schema](../../sql/schema.sql)

- **Available languages and genres.** `AvailableIn` becomes `movie_languages`, with primary key `(movie_id, language_id)` and the `is_original` attribute. `HasGenre` becomes `movie_genres`, with primary key `(movie_id, genre_id)`. The seed gives each movie at least one genre and exactly one original language. The unique index on `movie_languages` allows at most one original per movie. Catalog changes made directly in SQL must preserve the minimum participation shown in the diagram. [Seed data](../../sql/data.sql)
- **Screenings.** A composite foreign key matches `(movie_id, language_id)` to an available pair in `movie_languages`. MySQL also requires a valid theater and unique start times within each theater. The Python application checks the 10:00–23:59 opening hours and prevents overlapping screenings in the same theater. [Screening rules](../screening_management.md#rules-checked-when-adding-a-screening)
- **Purchases.** A composite foreign key matches `(user_id, payment_method_id)` to the payment method and its owner. Python checks the customer role and active payment method at purchase time. The booking transaction locks the screening and checks the remaining capacity before saving the purchase and updating the sold count together. Direct SQL writes must preserve the capacity limit and keep the sold count in sync with purchase quantities. [Booking and capacity checks](../transactional_ticket_purchases.md)
