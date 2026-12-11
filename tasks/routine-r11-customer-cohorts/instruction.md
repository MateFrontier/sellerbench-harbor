You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

I'm putting together our new-versus-returning customer numbers for October 2026. Take the orders placed in October 2026, US Central time, that customers paid for. How many customers placed their first paid order with us in October, and how many had already paid for an earlier order, placed before October? And what were product sales (products only, not gift cards, package protection or tips; after discounts, before tax and shipping) from each group in October?

Leave cancelled and test orders out completely, both in October and when you look at earlier orders. Judge payment as things stand now: an order counts as paid if the customer actually paid for it, even if some or all of it was refunded later. Count product sales at what each order charged for products; later refunds and returns don't reduce them. Amounts are in US dollars, to the cent. Go by each customer's order history as it appears in this export, and leave out sales that have no customer attached.

Answer with a JSON object with exactly these fields:
- "new_customers": whole number, customers whose first paid order was placed in October 2026
- "returning_customers": whole number, customers with a paid order in October 2026 who had paid for an order placed before October
- "new_customer_product_sales": number, USD to the cent, product sales in October 2026 from the first group
- "returning_customer_product_sales": number, USD to the cent, product sales in October 2026 from the second group

---

### Available files in `/app/data`
- `/app/data/README.md` (9,047 bytes)
- `/app/data/discount_applications.csv` (636,901 bytes)
- `/app/data/fulfillments.csv` (1,389,593 bytes)
- `/app/data/line_discount_allocations.csv` (358,082 bytes)
- `/app/data/line_items.csv` (6,261,636 bytes)
- `/app/data/line_tax_lines.csv` (1,733,803 bytes)
- `/app/data/order_tax_lines.csv` (449,042 bytes)
- `/app/data/orders.csv` (3,369,458 bytes)
- `/app/data/refunds.csv` (16,375 bytes)
- `/app/data/shipping_lines.csv` (774,820 bytes)
- `/app/data/transactions.csv` (1,308,086 bytes)

### Output requirement
Write your final JSON answer object (containing the exact requested field names at the top level) to `/app/answer.json`.
