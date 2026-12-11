You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

Chargebacks are on the board agenda. These records were exported at 15:06 UTC on December 2, 2026; treat that moment as now.

Take every dispute a customer's bank opened against one of our card charges from July 1, 2026 through September 30, 2026 (Eastern time). When a dispute opens, the processor takes the disputed amount out of our balance and charges us a dispute fee; if we win, the disputed amount comes back but the fee does not. A dispute that hasn't been decided yet is still open.

1. How many disputes were opened, and how many of those have we lost?
2. What have the lost ones cost us, disputed amounts and fees together?
3. How many are still open, and how much money is riding on them (their disputed amounts)?
4. How many were on orders where we had already refunded money to the customer's card before the dispute opened, and what have those cost us in total: the card refunds paid on those orders before the dispute, plus the disputed amounts and fees, less anything won back?

Amounts in USD.

Answer with a JSON object with exactly these fields:
- "disputes_opened": disputes opened in the period
- "disputes_lost": how many of them we have lost
- "lost_cost": what the lost ones cost us, disputed amounts and dispute fees together, in USD to the cent
- "disputes_still_open": how many of them are still open
- "still_open_amount": the disputed amounts on the open ones, in USD to the cent
- "refunded_before_dispute": how many were on orders where we had refunded money to the customer's card before the dispute opened
- "refunded_before_dispute_cost": what those cost us in total, as described above, in USD to the cent

---

### Available files in `/app/data`
- `/app/data/README.md` (11,561 bytes)
- `/app/data/balance_transactions.csv` (2,359,410 bytes)
- `/app/data/discount_applications.csv` (1,133,615 bytes)
- `/app/data/disputes.csv` (11,165 bytes)
- `/app/data/fulfillments.csv` (4,052,039 bytes)
- `/app/data/line_discount_allocations.csv` (603,581 bytes)
- `/app/data/line_items.csv` (6,147,986 bytes)
- `/app/data/line_tax_lines.csv` (696,455 bytes)
- `/app/data/order_tax_lines.csv` (547,955 bytes)
- `/app/data/orders.csv` (10,384,202 bytes)
- `/app/data/payouts.csv` (3,436 bytes)
- `/app/data/refunds.csv` (41,183 bytes)
- `/app/data/shipping_lines.csv` (1,877,966 bytes)
- `/app/data/transactions.csv` (5,834,616 bytes)

### Output requirement
Write your final JSON answer object (containing the exact requested field names at the top level) to `/app/answer.json`.
