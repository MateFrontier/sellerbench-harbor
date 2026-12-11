You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

Our UNWRAP sale ran from Thursday 5 November to Sunday 8 November 2026 (Eastern time). For the sale review I need units and merchandise value for five of our product types, and for the sale as a whole.

Count every order placed in those four days, whatever the channel, as customers checked out: each order's items and prices at checkout. Orders cancelled or refunded since stay in, and nothing done to an order after checkout (items added or removed, prices adjusted) changes the figures. A set sold as one item counts as one unit, however many pieces it has. Count only items charged at more than $0 after discounts, and leave gift cards out. Merchandise value is what the items were charged at checkout after discounts, before tax and shipping.

Leave out only orders for which no payment was ever collected; payment by gift card counts.

Answer with a JSON object with exactly these fields:
- "ornaments_units": whole number, units of the product type Ornaments
- "ornaments_value": number, USD to the cent, merchandise value of Ornaments
- "fire_starters_units": whole number, units of the product type Fire Starters & Fatwood
- "fire_starters_value": number, USD to the cent, merchandise value of Fire Starters & Fatwood
- "garden_statues_units": whole number, units of the product type Garden Statues
- "garden_statues_value": number, USD to the cent, merchandise value of Garden Statues
- "candles_units": whole number, units of the product type Candles
- "candles_value": number, USD to the cent, merchandise value of Candles
- "flowers_bulbs_units": whole number, units of the product type Flowers & Bulbs
- "flowers_bulbs_value": number, USD to the cent, merchandise value of Flowers & Bulbs
- "total_units": whole number, units of everything sold in the sale together
- "total_value": number, USD to the cent, merchandise value of everything sold in the sale together

---

### Available files in `/app/data`
- `/app/data/README.md` (8,587 bytes)
- `/app/data/discount_applications.csv` (754,337 bytes)
- `/app/data/fulfillments.csv` (3,612,235 bytes)
- `/app/data/line_discount_allocations.csv` (470,238 bytes)
- `/app/data/line_items.csv` (10,094,687 bytes)
- `/app/data/line_tax_lines.csv` (5,030,104 bytes)
- `/app/data/order_tax_lines.csv` (2,327,380 bytes)
- `/app/data/orders.csv` (11,154,567 bytes)
- `/app/data/refunds.csv` (62,813 bytes)
- `/app/data/shipping_lines.csv` (2,734,065 bytes)
- `/app/data/transactions.csv` (2,679,174 bytes)

### Output requirement
Write your final JSON answer object (containing the exact requested field names at the top level) to `/app/answer.json`.
