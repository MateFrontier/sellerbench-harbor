You are an expert ecommerce operations analyst working for the store's leadership team.

The store's exported records are in `/app/data`. Work only from those files using Python (`pandas`, `numpy`, and `duckdb` are pre-installed).

---

For our Customer.io campaign 125, take every email it sent in October 2026, US Eastern time, using the time this export gives each email's sent event. As things stand in this export, how many of those emails were sent, how many were delivered, how many were opened, how many had a link clicked, how many people unsubscribed after receiving one, how many people marked one as spam, and how many of the emails bounced? An email counts as opened if Customer.io recorded an open for it that it did not flag as prefetched (an open it attributes to a machine, such as a mail provider's image prefetching, a privacy proxy or a security scanner), or a click it did not flag as machine. An open flagged as proxied counts unless it is also flagged as prefetched, and an open flagged as synthetic (one Customer.io adds because a click arrived first) counts only through its click. An email counts as clicked if it has a click Customer.io did not flag as machine, on any tracked link, including preference and unsubscribe links. Count each email and each person once, however many times it was recorded; a person is one recipient address. Months are US Eastern time, cut on the time this export gives each event (UTC converted to America/New_York, which moves from EDT to EST on 1 November 2026).

Answer with a JSON object with exactly these fields:
- "emails_sent": whole number
- "emails_delivered": whole number
- "emails_opened": whole number
- "emails_clicked": whole number
- "people_unsubscribed": whole number
- "people_marked_spam": whole number
- "emails_bounced": whole number

---

### Available files in `/app/data`
- `/app/data/README.md` (28,517 bytes)
- `/app/data/actions.csv` (637 bytes)
- `/app/data/attempted.csv` (146 bytes)
- `/app/data/bounced.csv` (201,663 bytes)
- `/app/data/converted.csv` (47,337 bytes)
- `/app/data/delivered.csv` (5,383,599 bytes)
- `/app/data/drafted.csv` (146 bytes)
- `/app/data/failed.csv` (146 bytes)
- `/app/data/link_clicked.csv` (190,090 bytes)
- `/app/data/marked_as_spam.csv` (763 bytes)
- `/app/data/opened.csv` (3,255,219 bytes)
- `/app/data/sent.csv` (5,398,204 bytes)
- `/app/data/suppressed.csv` (27,969 bytes)
- `/app/data/unsubscribed.csv` (31,767 bytes)

### Output requirement
Write your final JSON answer object (containing the exact requested field names at the top level) to `/app/answer.json`.
