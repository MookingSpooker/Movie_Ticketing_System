# Movie Ticketing System ER Diagram

This is the initial ER diagram. It may change as the project develops. For now, it gives an overview of what the database will store and how the data fits together. [View the diagram](movie_ticketing_er_diagram_baseline.png)

## How the entities are related

The `(min,max)` pair next to an entity shows how many times a single instance can take part in that relationship. A minimum of `0` means participation is optional. A maximum of `N` means there can be many related records.

- **Movie and screening (`Shown`).** Each screening shows exactly one movie `(1,1)`. A movie can have zero or more screenings `(0,N)`.
- **Screening and theater (`TakesPlaceIn`).** Each screening takes place in exactly one theater `(1,1)`. A theater can host zero or more screenings at different times `(0,N)`.
- **Screening and language (`LocalizedIn`).** Each screening has exactly one language `(1,1)`. A language can be used in zero or more screenings `(0,N)`. The screening language must be one of the movie's available languages.
- **Movie and available languages (`AvailableIn`).** A movie is available in one or more languages `(1,N)`. A language can be available for zero or more movies `(0,N)`. For each movie, exactly one of these links has `is_original = true`.
- **Movie and genre (`HasGenre`).** A movie has one or more genres `(1,N)`. A genre can be linked to zero or more movies `(0,N)`.
- **User and purchase (`Make`).** Exactly one user with the customer role makes each purchase `(1,1)`. A customer can make zero or more purchases `(0,N)`.
- **Purchase and screening (`For`).** Each purchase is for exactly one screening `(1,1)` and can include multiple tickets. A screening can have zero or more purchases `(0,N)`.
- **User and payment method (`Owns`).** Each payment method has exactly one owner `(1,1)`. A customer can save zero or more payment methods `(0,N)`.
- **Purchase and payment method (`PaidWith`).** Each purchase uses exactly one of the buyer's active payment methods `(1,1)`. A payment method can be used for zero or more purchases `(0,N)`.

## Entities and attributes

Primary keys are shown in bold. The table also lists the planned attributes for `Screening`, `User`, `PaymentMethod`, and `Purchase`.

| Entity | Primary key | Other attributes |
| --- | --- | --- |
| `Movie` | **`movie_id`** | `title`, `release_date`, `duration_min`, `desc` |
| `Theater` | **`theater_id`** | `capacity`, `3D`, `enhanced_sound` |
| `Screening` | **`screening_id`** | `starts_at`, `tickets_sold` |
| `Language` | **`language_id`** | `name` |
| `Genre` | **`genre_id`** | `name` |
| `User` | **`user_id`** | `name`, `address`, `email` (unique), `password_hash`, `role` |
| `PaymentMethod` | **`payment_method_id`** | `payment_type`, `card_number` (test data), `billing_address`, `is_active` |
| `Purchase` | **`purchase_id`** | `ticket_quantity`, `unit_price`, `total_amount` |
