You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

We're putting together our international sales for the third quarter of 2026. For orders placed from 1 July to 30 September 2026 (UTC) with a delivery address outside the United States, I need the number of orders, the merchandise sales, and the VAT, GST, duties and import taxes we charged: for the United Kingdom, Australia and Canada separately, and for all other countries together.

Take every order as it was charged at checkout. Nothing that happened to an order afterwards changes it, whether an edit, a refund, a return or a cancellation. An order counts only if the customer was charged something for it: free samples, gifts and no-charge replacements are not sales. Merchandise sales means what customers were charged for the products after discounts, without shipping and without any of those taxes or duties. Leave out only orders for which no payment was ever collected.

Report in US dollars at the exchange rates our records hold: use the US-dollar amounts recorded for each order, and where an order's amounts are recorded in another currency, convert them at the rate in the attached daily exchange-rate table for the day the order was placed (UTC). Round only the final figures.

Answer with a JSON object with exactly these fields:
- "orders_uk", "orders_au", "orders_ca", "orders_row": whole numbers of orders (United Kingdom, Australia, Canada, all other countries together)
- "merchandise_sales_uk_usd", "merchandise_sales_au_usd", "merchandise_sales_ca_usd", "merchandise_sales_row_usd": numbers, USD to the cent
- "taxes_and_duties_uk_usd", "taxes_and_duties_au_usd", "taxes_and_duties_ca_usd", "taxes_and_duties_row_usd": numbers, USD to the cent (VAT, GST, duties and import taxes charged)

---

### Available files in `/app/data`
- `/app/data/README.md` (9,237 bytes)
- `/app/data/discount_applications.csv` (371,466 bytes)
- `/app/data/fulfillments.csv` (2,019,670 bytes)
- `/app/data/fx_rates.csv` (16,310 bytes)
- `/app/data/line_discount_allocations.csv` (330,341 bytes)
- `/app/data/line_items.csv` (5,906,100 bytes)
- `/app/data/line_tax_lines.csv` (2,849,992 bytes)
- `/app/data/order_tax_lines.csv` (862,509 bytes)
- `/app/data/orders.csv` (6,639,631 bytes)
- `/app/data/refunds.csv` (27,419 bytes)
- `/app/data/shipping_lines.csv` (1,506,334 bytes)
- `/app/data/transactions.csv` (3,151,595 bytes)

### Output requirement
Write your final JSON answer object (containing the exact requested field names at the top level) to `/app/answer.json`.
