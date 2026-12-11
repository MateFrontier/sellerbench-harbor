"""M1 Lifecycle campaign, month-end (PREREG_TRACKS.md section 5.11): the key, computed from the pack files only.

    python solve.py [pack_dir]        (default: ../pack next to this script)

Prints one JSON object with the seven graded fields. Every rule below is the question's own wording applied to
Customer.io's event files; nothing outside the pack is read.
"""
import json
import pathlib
import sys

import pandas as pd

PARAMS = {"campaign_id": 125, "month": "2026-10"}  # this task's parameters (from the draw)

ZONE = "America/New_York"  # "US Eastern time" (D11: UTC converted to America/New_York)


def load(pack, name):
    return pd.read_csv(pack / f"{name}.csv", dtype=str, keep_default_na=False)


def is_set(series):
    """A Customer.io flag counts as set only when the record says true (false or empty means not flagged)."""
    return series.str.strip().str.lower().eq("true")


def main():
    pack = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / "pack"
    campaign, month = str(PARAMS["campaign_id"]), PARAMS["month"]

    # Step 1. "Every email it sent in [month], US Eastern time, using the time this export gives each email's sent
    # event": an email is one delivery_id. Take the campaign's sent records, place each email at its earliest sent
    # record (an email can carry more than one sent record; "count each email once"), convert that UTC time to US
    # Eastern time and keep the emails whose Eastern month is the asked month.
    sent = load(pack, "sent")
    sent = sent[sent["campaign_id"] == campaign].copy()
    sent["t"] = pd.to_datetime(sent["timestamp"], utc=True)
    first_sent = sent.groupby("delivery_id")["t"].min()
    eastern_month = first_sent.dt.tz_convert(ZONE).dt.strftime("%Y-%m")
    emails = set(first_sent.index[eastern_month == month])

    # The person of an email is its recipient address as its sent record gives it ("a person is one recipient
    # address"); an email has one recipient.
    first_rows = sent.sort_values(["t", "event_id"]).drop_duplicates("delivery_id")
    recipient_of = dict(zip(first_rows["delivery_id"], first_rows["recipient_key"]))

    # Step 2. "As things stand in this export": every later event of those emails counts, whenever it happened up to
    # the export moment (the pack holds events to 12:00 UTC on 1 December 2026). Events join to emails by delivery_id.
    def emails_with(name, keep=None):
        rows = load(pack, name)
        if keep is not None:
            rows = rows[keep(rows)]
        return emails & set(rows["delivery_id"])

    delivered = emails_with("delivered")
    bounced = emails_with("bounced")

    # Step 3. D9, clicked: "a click Customer.io did not flag as machine, on any tracked link, including preference
    # and unsubscribe links".
    clicked = emails_with("link_clicked", lambda r: ~is_set(r["machine"]))

    # Step 4. D9, opened: an open not flagged prefetched (a proxied open counts unless it is also prefetched), or a
    # click not flagged machine. A synthetic open (added by Customer.io because a click came first) counts only
    # through its click, so synthetic opens are left out of the open test and the email counts if it has a click
    # not flagged machine.
    opened_by_open = emails_with("opened", lambda r: ~is_set(r["prefetched"]) & ~is_set(r["synthetic"]))
    opened = opened_by_open | clicked

    # Step 5. People: "how many people unsubscribed after receiving one" and "how many people marked one as spam":
    # the distinct recipient addresses of the emails that carry such an event ("count each person once, however
    # many times it was recorded").
    unsub_emails = emails_with("unsubscribed")
    spam_emails = emails_with("marked_as_spam")
    people_unsubscribed = {recipient_of[e] for e in unsub_emails if recipient_of.get(e)}
    people_spam = {recipient_of[e] for e in spam_emails if recipient_of.get(e)}

    print(json.dumps({
        "emails_sent": len(emails),
        "emails_delivered": len(delivered),
        "emails_opened": len(opened),
        "emails_clicked": len(clicked),
        "people_unsubscribed": len(people_unsubscribed),
        "people_marked_spam": len(people_spam),
        "emails_bounced": len(bounced),
    }))


if __name__ == "__main__":
    main()
