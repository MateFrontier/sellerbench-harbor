You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

You're clearing this morning's support queue. These records were exported at 03:46 UTC on December 1, 2026; treat that moment as now. Look each customer's order up in the store's records and answer the questions for each ticket.

Our policies:
- A parcel has left our warehouse with a carrier once a carrier has taken it. A parcel counts as taken at its first tracking event (in transit or delivered). Tracking does not reach us for every parcel: some couriers send us none or only some, a carrier's tracking has stopped reaching us for a few days at a time, and now and then one parcel's tracking never synced. So a parcel with no tracking event counts as taken when its label was made (or when we marked the order sent without tracking), unless its items were sent again on a later order because it never left; a label printed again counts from the new label's first event. A cancelled fulfillment is not a parcel.
- A missing item is refunded (its price after discounts, plus its tax) only if our records show it never left our warehouse with a carrier; if it did leave, we open a claim with the carrier instead, and refund nothing now.
- An item can be returned up to and including the 30th day after the day it was delivered (the delivery day is day 0, in our time zone), to the original payment, or as store credit, at full value. Full value is the price the customer paid for the item after discounts, plus its tax.
- Shop Cash that customers spend with us counts as a payment, and Shop Cash put back on a refund counts as money paid back to the original payment method, not as store credit.

Ticket 1: "Hello, I need order number #24241 by next week - is it on the way??"
Ticket 2: "Hi It's been 3 days since you got my return from my order 22698 and I haven't ben refunded. I got an eail saying the refund was processed, but my bank shows nothing. Pleae issue the refund."
Ticket 3: "Can I still return one Canyon Retinal Kit Serum (30 ml) from order #23562? How much would I get back?"
Ticket 4: "Greetings, I just made one order (my oder number #22038) but was billed twise. The charge is the same amount both times. Very disappointed. Pleae adivse asap. Appreciate it Sent from my phone"
Ticket 5: Customer C0001925 writes: "I've sent a few things back recently. What have you actually refunded me, and is anything still on its way?"
Ticket 6: "Hi team, My order confirmation lists the Gel Moisturizer Pro but it wasn't in the box in my order 24544. I checked all the paper twice. Tbh, pretty stressed Is it still coming?"

Answer with a JSON object with exactly these fields:
- "t1_carrier_took_parcel": "yes" if a carrier ever took the parcel for this order, otherwise "no"
- "t1_already_sent_again": the order number of any later order through which we already re-sent this order's items free of charge, as a replacement or reship (for example "#1234"), or "none"; a later order the customer paid for, such as a subscription renewal, is not a re-send
- "t2_paid_back_to_payment": money we have actually paid back to the customer's original payment method on this order, in USD
- "t2_store_credit_issued": store credit we have actually issued on this order, in USD
- "t2_still_owed": refund money we promised but that never reached the customer, in USD
- "t3_can_return": "yes" if one of these can still be returned today under our policy, otherwise "no"
- "t3_refund_to_payment": what we would pay back to the original payment for one unit, or 0, in USD
- "t3_store_credit_option": the store credit we would give instead for one unit, or 0, in USD
- "t4_successful_charges": how many charges on this order actually went through to the customer's card, PayPal or other checkout payment method (not a gift card, store credit or Shop Cash)
- "t4_total_charged": their total, in USD
- "t4_other_charge_was_for": if more than one charge on this order went through, the product title the other charge paid for (whenever it went through), or "none"
- "t5_paid_back_last_60_days": money that reached this customer's original payment methods in the last 60 days (since 1,440 hours before now), across all their orders, in USD
- "t5_store_credit_last_60_days": store credit issued to them in the same period, in USD
- "t5_still_owed": refund money we promised them on any order that never reached them, in USD
- "t6_item_left_warehouse": "yes" if that item ever left our warehouse with a carrier, otherwise "no"
- "t6_already_refunded": what we have already refunded for that item, in USD
- "t6_refund_due_now": what we should refund now under our policy, in USD

---

### Available files in `/app/data`
- `/app/data/README.md` (8,712 bytes)
- `/app/data/discount_applications.csv` (427,324 bytes)
- `/app/data/fulfillments.csv` (3,946,416 bytes)
- `/app/data/line_discount_allocations.csv` (369,576 bytes)
- `/app/data/line_items.csv` (6,844,367 bytes)
- `/app/data/line_tax_lines.csv` (138,616 bytes)
- `/app/data/order_tax_lines.csv` (88,269 bytes)
- `/app/data/orders.csv` (8,348,580 bytes)
- `/app/data/refunds.csv` (89,456 bytes)
- `/app/data/shipping_lines.csv` (1,811,840 bytes)
- `/app/data/transactions.csv` (2,848,685 bytes)

### Output requirement
Write your final JSON answer object (containing the exact requested field names at the top level) to `/app/answer.json`.
