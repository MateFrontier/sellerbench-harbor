You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

I need a returns scorecard: the store credit our returns portal issued on one week of orders.

Take every order created from 16 to 22 August 2026 (UTC dates), as the records stand in this export, and count the store credit the portal issued against them, whether the item came back by post or to a store and however the customer had paid. Leave out credit our team gave by refunding an order straight to store credit outside the portal, value swapped straight into an exchange, and refunds of a payment (gift-card refunds included). Count each credit at the amount recorded when issued, even if later taken back or the customer was also refunded; if no amount was recorded, leave it out. The same credit recorded more than once is one credit.

I need the total; the number of separate credits and of orders; the part issued on or before 31 August 2026 (UTC); the part for returns we later also refunded in full in money; taking for each credit the return request it was issued for, the part for requests submitted more than 30 days (720 hours) after the order was placed and how many credits came more than 14 days (336 hours) after their request; and the total as a percentage of what was actually paid for the credited orders at checkout, tax and shipping included (gift cards, store credit and instalment plans count in full).

Answer with a JSON object with exactly these fields:
- "store_credit_total": number, USD to the cent
- "credits": whole number, the number of separate credits the portal issued
- "orders": whole number, the number of orders that received store credit from the portal
- "issued_by_aug_31": number, USD to the cent, the part of store_credit_total issued on or before 31 August 2026 (UTC)
- "credit_later_refunded_in_money": number, USD to the cent, the part of store_credit_total given for returns we later also refunded in full in money
- "credit_for_returns_started_after_30_days": number, USD to the cent, the part of store_credit_total issued for return requests submitted more than 720 hours after the order was placed
- "credits_issued_after_14_days": whole number, the number of credits issued more than 336 hours after the return request they were issued for
- "credit_pct_of_amount_paid": number, store_credit_total as a percentage of what was actually paid for the credited orders at checkout, to two decimals (12.34 means 12.34%)

---

### Available files in `/app/data`
- `/app/data/README.md` (8,931 bytes)
- `/app/data/discount_applications.csv` (665,882 bytes)
- `/app/data/fulfillments.csv` (2,089,707 bytes)
- `/app/data/line_discount_allocations.csv` (590,721 bytes)
- `/app/data/line_items.csv` (5,719,332 bytes)
- `/app/data/line_tax_lines.csv` (4,322,782 bytes)
- `/app/data/order_tax_lines.csv` (1,891,307 bytes)
- `/app/data/orders.csv` (8,938,839 bytes)
- `/app/data/refunds.csv` (141,432 bytes)
- `/app/data/shipping_lines.csv` (640,330 bytes)
- `/app/data/transactions.csv` (3,862,257 bytes)

### Output requirement
Write your final JSON answer object (containing the exact requested field names at the top level) to `/app/answer.json`.
