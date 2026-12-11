You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

I'm reviewing how quickly we got October's orders out the door. Use US Pacific time for every date and day, since that's the time our store runs on.

Look at the paid orders placed in October 2026 that needed shipping: every order a customer paid something for, whichever channel it came in through. Leave out cancelled orders, test orders and $0 orders.

Of those orders, I'd like three counts:

1. How many had a parcel first taken by a carrier within 2 business days? Business days are Monday to Friday, and an order has until the end of the second business day after the day it was placed: a Monday order has until the end of Wednesday, and a Friday, Saturday or Sunday order until the end of Tuesday. A parcel counts as taken when the carrier recorded it in transit or delivered.
2. How many were fully sent by the end of October?
3. How many were still not fully sent at 12:00 UTC on 1 December 2026?

Anything refunded before it went out no longer needed sending, so an order refunded in full before any of it went out counts as cancelled.

Answer with a JSON object with exactly these fields:
- "taken_within_2_business_days": whole number of orders
- "fully_sent_by_october_31": whole number of orders
- "not_fully_sent_at_dec_1_noon_utc": whole number of orders

---

### Available files in `/app/data`
- `/app/data/README.md` (8,728 bytes)
- `/app/data/discount_applications.csv` (400,869 bytes)
- `/app/data/fulfillments.csv` (1,965,707 bytes)
- `/app/data/line_discount_allocations.csv` (306,368 bytes)
- `/app/data/line_items.csv` (5,151,054 bytes)
- `/app/data/line_tax_lines.csv` (2,768,479 bytes)
- `/app/data/order_tax_lines.csv` (1,614,421 bytes)
- `/app/data/orders.csv` (7,396,629 bytes)
- `/app/data/refunds.csv` (61,619 bytes)
- `/app/data/shipping_lines.csv` (1,223,030 bytes)
- `/app/data/transactions.csv` (2,368,210 bytes)

### Output requirement
Write your final JSON answer object (containing the exact requested field names at the top level) to `/app/answer.json`.
