You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

I'm closing out October and need a clear picture of the money we gave back to customers. Please work in Arizona time (we're on Mountain Standard Time all year, with no daylight saving) and in US dollars to the cent, taking everything as it stands in this export.

How much money actually went back to customers in October 2026 on refunds? Count it on the day it went back, whatever month the order was placed in, and split it into what went back to the customer's original payment method and what went back as store credit or onto a gift card. Refunds on cancelled orders count; test orders don't. On how many orders did money go back to customers in October? And how much of that October money was for products that were returned or never sent? Count a refund toward products returned or never sent only if the goods it refunded never left us, have come back, or are on their way back to us; if the customer kept them, or nothing shows they came back, it doesn't count.

Answer with a JSON object with exactly these fields:
- "money_back_total": number, USD to the cent
- "to_original_payment_method": number, USD to the cent
- "as_store_credit_or_gift_card": number, USD to the cent
- "orders_with_money_back": whole number
- "for_products_returned_or_never_sent": number, USD to the cent

---

### Available files in `/app/data`
- `/app/data/README.md` (8,877 bytes)
- `/app/data/discount_applications.csv` (458,649 bytes)
- `/app/data/fulfillments.csv` (3,565,367 bytes)
- `/app/data/line_discount_allocations.csv` (235,312 bytes)
- `/app/data/line_items.csv` (8,155,015 bytes)
- `/app/data/line_tax_lines.csv` (3,266,106 bytes)
- `/app/data/order_tax_lines.csv` (2,065,768 bytes)
- `/app/data/orders.csv` (9,060,813 bytes)
- `/app/data/refunds.csv` (36,163 bytes)
- `/app/data/shipping_lines.csv` (1,548,951 bytes)
- `/app/data/transactions.csv` (2,578,278 bytes)

### Output requirement
Write your final JSON answer object (containing the exact requested field names at the top level) to `/app/answer.json`.
