You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

I'm closing October 2026 and need our month-end sales summary, in US dollars, with October taken in US Eastern time.

Take the orders placed in October that customers paid for, leaving out cancelled and test orders. Count products only, not gift cards, package protection or tips. Give me how many of those orders there were; gross sales at full price, before any discount, for the products customers paid for on them; the discounts on those products; returns; net sales (gross sales minus discounts minus returns); the shipping charged on those orders after shipping discounts; and gift cards sold on them.

Count returns in the month the money or store credit went back to the customer, whatever month the order was placed in. Exchanges, and money back with no product returned or left unsent, are not returns. Judge what was returned or left unsent from our records as they stand now (noon UTC on 1 December 2026). A parcel our carrier never scanned never left our warehouse.

Answer with a JSON object with exactly these fields:
- "orders": whole number
- "gross_sales": number, USD to the cent
- "discounts": number, USD to the cent, as a positive amount
- "returns": number, USD to the cent, as a positive amount, valuing each product at what the customer paid for it, before tax and shipping
- "net_sales": number, USD to the cent
- "shipping": number, USD to the cent
- "gift_cards_sold": number, USD to the cent

---

### Available files in `/app/data`
- `/app/data/README.md` (8,736 bytes)
- `/app/data/discount_applications.csv` (139,585 bytes)
- `/app/data/fulfillments.csv` (830,335 bytes)
- `/app/data/line_discount_allocations.csv` (120,424 bytes)
- `/app/data/line_items.csv` (1,496,052 bytes)
- `/app/data/line_tax_lines.csv` (860,317 bytes)
- `/app/data/order_tax_lines.csv` (328,724 bytes)
- `/app/data/orders.csv` (2,602,531 bytes)
- `/app/data/refunds.csv` (16,465 bytes)
- `/app/data/shipping_lines.csv` (885,786 bytes)
- `/app/data/transactions.csv` (1,432,064 bytes)

### Output requirement
Write your final JSON answer object (containing the exact requested field names at the top level) to `/app/answer.json`.
