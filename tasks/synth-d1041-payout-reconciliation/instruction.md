You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

I'm tying out our card processor's deposits for July 2026 against the bank statement. Take every payout that actually landed in our bank account during July 2026 (Eastern time) and break it down for me. A payout the bank rejected never landed; its money counts in whichever later payout delivered it.

Card sales are the full amounts charged to customers' cards, before fees. Split them by the day the order was placed (Eastern time): in July 2026, or earlier. Refunds are money paid back to customers' cards. Chargebacks are what customers' banks took back on disputed charges plus the processor's dispute fees, less anything returned to us on disputes we won. Report money taken out of the payouts as positive amounts, in USD.

Answer with a JSON object with exactly these fields:
- "deposited": the total of the payouts that landed in our bank account in July 2026, in USD to the cent
- "card_sales_from_month_orders": card sales in those payouts on orders placed in July 2026, in USD to the cent
- "card_sales_from_earlier_orders": card sales in those payouts on orders placed before July 2026, in USD to the cent
- "processing_fees": processing fees the processor kept on those card sales, in USD to the cent
- "refunds": refunds taken out of those payouts, in USD to the cent
- "chargebacks": chargebacks taken out of those payouts, net of money won back, in USD to the cent (negative if more came back than was taken)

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
