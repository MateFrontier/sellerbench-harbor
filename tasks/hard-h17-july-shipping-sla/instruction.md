You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

I run operations and I'm reviewing how we did at getting July's orders out of the door.

Take every order placed in July 2026, US Mountain time as observed in Denver, whatever channel it came through, but leave out orders that were cancelled and orders on which we paid any money back. Goods are the physical products on an order; the shipping-protection add-on is not one.

An order counts as sent complete on the day the last of its goods left with the carrier, which is the day the carrier first scanned the parcel they went in. Goods in a parcel the carrier never scanned never left. Business days are Monday to Friday: an order placed on a Saturday and sent complete the following Tuesday was sent within two business days.

1. How many orders are in scope?
2. How many of them were sent complete within two business days of the day they were placed?
3. How many had not been sent complete by the end of 31 August 2026 (Mountain time), counting those never sent complete?
4. Of the orders sent complete by the end of 31 August, how many went out in a single parcel?

Answer with a JSON object with exactly these fields:
- "orders": whole number (question 1)
- "sent_complete_within_2_business_days": whole number (question 2)
- "not_sent_complete_by_aug_31": whole number (question 3)
- "sent_complete_by_aug_31_in_one_parcel": whole number (question 4)

---

### Available files in `/app/data`
- `/app/data/README.md` (8,374 bytes)
- `/app/data/discount_applications.csv` (1,020,528 bytes)
- `/app/data/fulfillments.csv` (5,942,735 bytes)
- `/app/data/line_discount_allocations.csv` (1,167,841 bytes)
- `/app/data/line_items.csv` (11,093,932 bytes)
- `/app/data/orders.csv` (12,673,403 bytes)
- `/app/data/refunds.csv` (73,375 bytes)
- `/app/data/shipping_lines.csv` (2,505,659 bytes)
- `/app/data/transactions.csv` (3,563,743 bytes)

### Output requirement
Write your final JSON answer object (containing the exact requested field names at the top level) to `/app/answer.json`.
