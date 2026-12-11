You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

Quick one for the sale debrief. Our Memorial Day Sale ran from May 20, 2026 through May 26, 2026 (Eastern time). For the orders placed during the sale that customers paid for, how many units of each product type did we sell, and what were the product sales of each type?

Count products as sold (before any returns), and only items customers paid for; leave out cancelled orders, test orders, gift cards and package protection. An order counts as cancelled if it was cancelled, or if everything on it was refunded or taken off before a carrier took any of it (a parcel is taken at its first tracking event, or, if no event ever reached us, when its label was made, unless its items were sent again because it never left). Test orders are orders our own team placed to try the store, whether or not they went through a test payment. A set sold as one product counts as one unit of its own product type. Product sales are after discounts, before tax and shipping.

Answer with a JSON object with exactly these fields:
- "units_moisturizers": units of Moisturizers
- "units_serums": units of Serums
- "units_cleansers": units of Cleansers
- "units_no_product_type": units of products with no product type
- "units_sun_care": units of Sun Care
- "units_kits": units of Kits
- "sales_moisturizers": product sales of Moisturizers, in USD to the cent
- "sales_serums": product sales of Serums, in USD to the cent
- "sales_cleansers": product sales of Cleansers, in USD to the cent
- "sales_no_product_type": product sales of products with no product type, in USD to the cent
- "sales_sun_care": product sales of Sun Care, in USD to the cent
- "sales_kits": product sales of Kits, in USD to the cent

---

### Available files in `/app/data`
- `/app/data/README.md` (8,593 bytes)
- `/app/data/discount_applications.csv` (884,964 bytes)
- `/app/data/fulfillments.csv` (3,425,680 bytes)
- `/app/data/line_discount_allocations.csv` (825,780 bytes)
- `/app/data/line_items.csv` (8,016,780 bytes)
- `/app/data/line_tax_lines.csv` (3,862,544 bytes)
- `/app/data/order_tax_lines.csv` (1,533,354 bytes)
- `/app/data/orders.csv` (9,265,384 bytes)
- `/app/data/refunds.csv` (370,461 bytes)
- `/app/data/shipping_lines.csv` (1,304,467 bytes)
- `/app/data/transactions.csv` (2,960,691 bytes)

### Output requirement
Write your final JSON answer object (containing the exact requested field names at the top level) to `/app/answer.json`.
