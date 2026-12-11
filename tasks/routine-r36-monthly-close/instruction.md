You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

I'm closing the books on October 2026 and need the month's sales summary for the store. Work in US Pacific time and in US dollars.

Cover the orders placed in October that customers paid for. Leave out test orders and any order that has been cancelled. Count products only, not gift cards, package protection or tips.

Please give me:

- gross sales at full price;
- the discounts on those products;
- returns: the money or store credit that went back to customers for products, counted in the month it went back to the customer, whatever month the order was placed in. An exchange is not a return, and neither is money back where no product was returned or left unsent;
- net sales, meaning gross sales less discounts and returns;
- the shipping we charged on those orders, after shipping discounts;
- the value of gift cards sold.

By full price I mean the price each item sold at before any discounts, so a subscription item counts at its subscription price.

Answer with a JSON object with exactly these fields:
- "gross_sales": number, USD to the cent
- "discounts": number, USD to the cent, as a positive amount
- "returns": number, USD to the cent, as a positive amount
- "net_sales": number, USD to the cent
- "shipping": number, USD to the cent
- "gift_cards_sold": number, USD to the cent

---

### Available files in `/app/data`
- `/app/data/README.md` (8,835 bytes)
- `/app/data/discount_applications.csv` (243,618 bytes)
- `/app/data/fulfillments.csv` (400,146 bytes)
- `/app/data/line_discount_allocations.csv` (119,257 bytes)
- `/app/data/line_items.csv` (913,220 bytes)
- `/app/data/line_tax_lines.csv` (221,958 bytes)
- `/app/data/order_tax_lines.csv` (81,521 bytes)
- `/app/data/orders.csv` (1,496,852 bytes)
- `/app/data/refunds.csv` (2,496 bytes)
- `/app/data/shipping_lines.csv` (515,323 bytes)
- `/app/data/transactions.csv` (319,653 bytes)

### Output requirement
Write your final JSON answer object (containing the exact requested field names at the top level) to `/app/answer.json`.
