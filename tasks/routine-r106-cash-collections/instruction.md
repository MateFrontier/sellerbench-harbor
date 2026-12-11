You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

I'm closing the books for October 2026 and need to know how much money we actually collected from customers that month, counted in the month the money was collected, not the month the order was placed. Work in US Eastern time and US dollars, to the cent.

Break the money collected into what came in through our card processor (Shopify Payments), what came in through other payment providers, and what our team recorded by hand. A payment our team typed in counts only if the order shows the customer really paid, and a refund they typed in counts only if money really went back. Gift cards, store credit and Shop Cash used at checkout are not money collected (what a customer pays for a gift card counts when they buy it), and refunds put back onto them are not money paid back. Cancelled orders and orders placed as tests count for whatever real money they actually took or gave back; a test-mode payment is never money.

Then give me the money we paid back to customers in refunds in October, and our net money collected (collected minus paid back). Until early October some subscribers were still billed by our previous subscription app, which took their payments itself; count those payments with the other payment providers.

Answer with a JSON object with exactly these fields:
- "collected_total": number, USD to the cent (all money collected in October)
- "collected_card_processor": number, USD to the cent
- "collected_other_providers": number, USD to the cent
- "collected_by_hand": number, USD to the cent
- "refunds_paid_back": number, USD to the cent
- "net_collected": number, USD to the cent

---

### Available files in `/app/data`
- `/app/data/README.md` (5,943 bytes)
- `/app/data/discount_applications.csv` (1,991,058 bytes)
- `/app/data/orders.csv` (25,984,744 bytes)
- `/app/data/refunds.csv` (82,636 bytes)
- `/app/data/transactions.csv` (8,365,834 bytes)

### Output requirement
Write your final JSON answer object (containing the exact requested field names at the top level) to `/app/answer.json`.
