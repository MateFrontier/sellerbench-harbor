You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

Mate emails shoppers who browsed or left checkout at Brand A with an offer on the brand's behalf. For October 2026, US Eastern time, counting each thing in the month it happened (by the time this export gives it) and as things stand in this export: how many of these emails Mate sent for the brand, how many different shoppers they went to, how many different shoppers clicked through from one of them, how many different shoppers unsubscribed from them, how many different shoppers marked one as spam, and how many different addresses bounced. Count every email Mate sent for the brand, whichever system sent it, and each email once. A click counts unless the sending system flagged it as made by a machine. A shopper is one email address.

Answer with a JSON object with exactly these fields:
- "emails_sent": whole number
- "shoppers_emailed": whole number
- "shoppers_clicked": whole number
- "shoppers_unsubscribed": whole number
- "shoppers_marked_spam": whole number
- "addresses_bounced": whole number

---

### Available files in `/app/data`
- `/app/data/README.md` (45,387 bytes)
- `/app/data/cio_bounced.csv` (156 bytes)
- `/app/data/cio_clicked.csv` (2,177 bytes)
- `/app/data/cio_delivered.csv` (32,000 bytes)
- `/app/data/cio_opened.csv` (16,933 bytes)
- `/app/data/cio_sent.csv` (62,176 bytes)
- `/app/data/cio_spam.csv` (140 bytes)
- `/app/data/cio_unsubscribed.csv` (140 bytes)
- `/app/data/sparkpost_bounced.csv` (4,698 bytes)
- `/app/data/sparkpost_clicked.csv` (30,453 bytes)
- `/app/data/sparkpost_opened.csv` (2,156,244 bytes)
- `/app/data/sparkpost_preference_clicks.csv` (7,093 bytes)
- `/app/data/sparkpost_sent.csv` (2,037,249 bytes)
- `/app/data/sparkpost_spam_complaints.csv` (755 bytes)
- `/app/data/sparkpost_unsubscribed.csv` (37,315 bytes)

### Output requirement
Write your final JSON answer object (containing the exact requested field names at the top level) to `/app/answer.json`.
