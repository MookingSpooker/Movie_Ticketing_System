# Ticketing

## Price, payment, and history

One ticket starts at EUR 15. Add EUR 5 for 3D and EUR 3 for enhanced sound. Apply the 20% discount to that subtotal when the screening date falls after the movie's second release anniversary. For example, screening 8 in the demo data has both features and qualifies for the discount, so one ticket costs EUR 18.40 and two cost EUR 36.80. Search and booking both use `ticket_price()`. [Pricing rules in code](pricing.py) · [Pricing checks](../../tests/check_pricing.py)

A purchase uses an active synthetic card owned by the signed-in customer. Deactivating a saved card preserves old purchases. The booking stores the unit price and total, and purchase history displays the recorded total for each of the customer's purchases. [Payment methods](payment_methods.py) · [Purchase history](purchase_history.py)

## Booking transaction

1. Lock the selected MySQL screening row with `SELECT ... FOR UPDATE` and check the requested quantity against the remaining capacity.
2. Verify the customer's payment method, calculate the price, and check that sales are still open.
3. Insert the purchase and increment the sold count in the same transaction. Commit after both writes succeed. Roll back on failure.

If another customer tries to buy tickets for the same screening, they wait for the lock. After the first transaction commits, the second buyer checks the updated sold count. If the first transaction took the last ticket, the second buyer is rejected before a purchase is inserted. [Booking implementation](booking.py)

## Verify the transaction

For the last-ticket check, load a fresh race database and run the command below from the repository root with the project's Python environment active. It starts two independent MySQL connections with 9 of 10 seats sold. Expect one success, one rejection, 10 sold seats, and exactly one new purchase row. [Test database setup](../../docs/transactional_ticket_purchases.md#test-databases)

```sh
python -B tests/check_last_ticket.py --config private/config.race.ini
```

The rollback check forces an error just before commit for screening 8. Both connections still see 5 sold seats and 1 purchase afterward. A successful retry leaves 7 sold seats and 2 purchases. [Run the rollback check](../../docs/transactional_ticket_purchases.md#booking-rollback-and-success) · [Test script](../../tests/check_booking_rollback.py)
