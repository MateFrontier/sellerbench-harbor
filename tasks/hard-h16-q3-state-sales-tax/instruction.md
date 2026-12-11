You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

I'm filing our sales tax returns for the third quarter of 2026. For the orders placed from July 1 through September 30 (Eastern time), how much sales tax did we charge customers in each state, as things stand today, so after taking off any tax we have refunded since?

Count every sales tax on an order (state, county, city and transit district taxes, and any tax on shipping) under the state it was charged for. Leave out orders we were never paid for.

Answer with a JSON object with exactly these fields, each a number in USD to the cent:
- "sales_tax_ny": New York
- "sales_tax_nc": North Carolina
- "sales_tax_nj": New Jersey
- "sales_tax_il": Illinois
- "sales_tax_ga": Georgia
- "sales_tax_fl": Florida
- "sales_tax_ma": Massachusetts
- "sales_tax_va": Virginia
- "sales_tax_oh": Ohio
- "sales_tax_ne": Nebraska
- "sales_tax_ct": Connecticut
- "sales_tax_nv": Nevada
- "sales_tax_other_states": every other state together
- "sales_tax_total": all states together

---

### Available files in `/app/data`
- `/app/data/README.md` (8,581 bytes)
- `/app/data/discount_applications.csv` (333,037 bytes)
- `/app/data/fulfillments.csv` (560,961 bytes)
- `/app/data/line_discount_allocations.csv` (559,136 bytes)
- `/app/data/line_items.csv` (3,695,382 bytes)
- `/app/data/line_tax_lines.csv` (1,123,868 bytes)
- `/app/data/order_tax_lines.csv` (146,077 bytes)
- `/app/data/orders.csv` (2,107,339 bytes)
- `/app/data/refunds.csv` (7,899 bytes)
- `/app/data/shipping_lines.csv` (158,362 bytes)
- `/app/data/transactions.csv` (348,687 bytes)

### Output requirement
Write your final JSON answer object (containing the exact requested field names at the top level) to `/app/answer.json`.
