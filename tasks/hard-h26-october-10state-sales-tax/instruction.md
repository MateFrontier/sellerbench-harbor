You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

I'm filing our October 2026 sales tax returns in ten states and need the tax we owe in each.

Take every order placed in October 2026, US Central time, from every channel and of every kind, except TikTok Shop orders: TikTok collects and pays the tax on those itself. A state's figure is the tax on orders shipped to that state: everything each customer was charged as tax, on the goods and on shipping, including on anything added to the order after checkout. Colorado's and Minnesota's retail delivery fees count as tax here. Refunds and returns are settled on later returns, so they don't reduce these figures.

Leave out only orders we never sent out; an order we sent out after October still counts.

Answer with a JSON object with exactly these fields, each a number in USD to the cent:
- "ny_tax": New York
- "il_tax": Illinois
- "nj_tax": New Jersey
- "pa_tax": Pennsylvania
- "nc_tax": North Carolina
- "mn_tax": Minnesota
- "ga_tax": Georgia
- "co_tax": Colorado
- "wi_tax": Wisconsin
- "md_tax": Maryland

---

### Available files in `/app/data`
- `/app/data/README.md` (8,557 bytes)
- `/app/data/discount_applications.csv` (781,268 bytes)
- `/app/data/fulfillments.csv` (2,024,124 bytes)
- `/app/data/line_discount_allocations.csv` (425,615 bytes)
- `/app/data/line_items.csv` (5,091,063 bytes)
- `/app/data/line_tax_lines.csv` (2,931,882 bytes)
- `/app/data/order_tax_lines.csv` (1,500,130 bytes)
- `/app/data/orders.csv` (7,548,532 bytes)
- `/app/data/refunds.csv` (23,527 bytes)
- `/app/data/shipping_lines.csv` (1,359,259 bytes)
- `/app/data/transactions.csv` (1,705,815 bytes)

### Output requirement
Write your final JSON answer object (containing the exact requested field names at the top level) to `/app/answer.json`.
