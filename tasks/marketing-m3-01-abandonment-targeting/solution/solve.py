"""M3 solver: Mate's targeting emails for a brand, October 2026 (PREREG_TRACKS.md section 5.12).

    python solve.py [PACK_DIR]        # default: <this file's folder>/../pack

Reads only the pack's CSV files and prints the six graded fields as one JSON object. Each rule below is the question's
wording applied to the records:
  "For October 2026, US Eastern time, counting each thing in the month it happened (by the time this export gives it)
   and as things stand in this export ... Count every email Mate sent for the brand, whichever system sent it, and
   each email once. A click counts unless the sending system flagged it as made by a machine. A shopper is one email
   address."
"""
from __future__ import annotations

import json
import pathlib
import sys

import pandas as pd

# October 2026 in US Eastern time: EDT (UTC-4) for the whole month, so 1 Oct 00:00 EDT = 04:00 UTC and
# 1 Nov 00:00 EDT = 04:00 UTC (the switch to EST happens later that night, at 02:00 local).
OCT_START = pd.Timestamp("2026-10-01T04:00:00Z")
OCT_END = pd.Timestamp("2026-11-01T04:00:00Z")


def read(pack: pathlib.Path, name: str) -> pd.DataFrame:
    """One pack file as text columns (empty cells -> missing), with its times parsed as UTC instants."""
    frame = pd.read_csv(pack / f"{name}.csv", dtype=str, keep_default_na=False, na_values=[""])
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True, format="ISO8601")
    return frame


def in_october(frame: pd.DataFrame) -> pd.DataFrame:
    """Rows whose time, as this export gives it, falls in October 2026 US Eastern time."""
    return frame[(frame["timestamp"] >= OCT_START) & (frame["timestamp"] < OCT_END)]


def solve(pack: pathlib.Path) -> dict:
    sp_sent = read(pack, "sparkpost_sent")
    cio_sent = read(pack, "cio_sent")

    # Step 1. One email per Customer.io delivery: Mate's Customer.io send log has one row per delivery id (keep the
    # first row if a delivery were ever logged twice).
    cio_emails = cio_sent.sort_values("timestamp", kind="stable").drop_duplicates("delivery_id", keep="first")

    # Step 2. One email per row of Mate's 'Network Email Sent' log, except rows that log an email the Customer.io send
    # log already holds: a row whose message id is a Customer.io delivery id is that same email (these rows say
    # sent_via = customer-io), so it is counted once, from the Customer.io log. Rows with a message id are also kept
    # once per message id. Rows without a message id (discount emails) are one email each.
    cio_ids = set(cio_emails["delivery_id"].dropna())
    sp_logged_again = sp_sent["message_id"].isin(cio_ids)
    sp_own = sp_sent[~sp_logged_again]
    sp_with_id = sp_own[sp_own["message_id"].notna()].sort_values("timestamp", kind="stable").drop_duplicates(
        "message_id", keep="first")
    sp_emails = pd.concat([sp_with_id, sp_own[sp_own["message_id"].isna()]])

    # Step 3. The emails sent in October (US Eastern time), each counted once, and the different addresses they
    # went to.
    emails = pd.concat([in_october(sp_emails)[["recipient_key"]], in_october(cio_emails)[["recipient_key"]]])
    emails_sent = len(emails)
    shoppers_emailed = emails["recipient_key"].nunique()

    # Step 4. Events, counted by the month they happened (their own time in this export, whenever the email was sent),
    # each shopper once, across both systems.
    def people(*frames) -> int:
        keys = set()
        for frame in frames:
            keys.update(in_october(frame)["recipient_key"].dropna())
        return len(keys)

    # Clicks: every click counts except those the sending system flagged as made by a machine. Customer.io flags them
    # (machine = true); SparkPost's click events carry no such flag, so every SparkPost click counts. SparkPost's
    # clicks are in two files: Mate's click log (sparkpost_clicked) and, for clicks on the link to Mate's
    # email-preferences page, which that log leaves out, sparkpost_preference_clicks (Mate's raw store of SparkPost's
    # events, type cm_unsubscribe). Those are clicks like any other (Customer.io's clicks on the same page's link are
    # in cio_clicked and count too); they are not unsubscribes, as clicking the link opts no one out.
    cio_clicked = read(pack, "cio_clicked")
    cio_clicked_kept = cio_clicked[cio_clicked["machine"].fillna("").str.lower() != "true"]
    shoppers_clicked = people(read(pack, "sparkpost_clicked"), read(pack, "sparkpost_preference_clicks"),
                              cio_clicked_kept)

    # Unsubscribes, spam complaints and bounces: the recorded events of each kind on each side.
    shoppers_unsubscribed = people(read(pack, "sparkpost_unsubscribed"), read(pack, "cio_unsubscribed"))
    shoppers_marked_spam = people(read(pack, "sparkpost_spam_complaints"), read(pack, "cio_spam"))
    addresses_bounced = people(read(pack, "sparkpost_bounced"), read(pack, "cio_bounced"))

    return {
        "emails_sent": int(emails_sent),
        "shoppers_emailed": int(shoppers_emailed),
        "shoppers_clicked": int(shoppers_clicked),
        "shoppers_unsubscribed": int(shoppers_unsubscribed),
        "shoppers_marked_spam": int(shoppers_marked_spam),
        "addresses_bounced": int(addresses_bounced),
    }


def main() -> None:
    pack = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / "pack"
    print(json.dumps(solve(pack)))


if __name__ == "__main__":
    main()
