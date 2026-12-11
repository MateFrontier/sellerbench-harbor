"""h17 solver: computes every graded field from pack/*.csv only and prints the answer as JSON.

Run from the question folder:  ../../venv/bin/python key/solve.py
"""

from __future__ import annotations

import datetime as dt
import json
import pathlib

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parents[1]
P = HERE / "pack"
TZ = "America/Denver"  # the question's time zone: US Mountain time

orders = pd.read_csv(P / "orders.csv", dtype=str)
lines = pd.read_csv(P / "line_items.csv", dtype=str)
fuls = pd.read_csv(P / "fulfillments.csv", dtype=str)
refunds = pd.read_csv(P / "refunds.csv", dtype=str)

for col in ("created_at",):
    orders[col + "_mt"] = pd.to_datetime(orders[col], utc=True).dt.tz_convert(TZ)
for col in ("created_at", "in_transit_at", "delivered_at"):
    fuls[col] = pd.to_datetime(fuls[col], utc=True)
fuls["tracking_ids"] = fuls["tracking_ids"].fillna("")

# ---- Step 1: the orders in scope -------------------------------------------------------------------------------
# Placed in July 2026, Mountain time; not cancelled; no money paid back (a refund record of 0.00 moved no money);
# not a test; holding at least one physical product (a line that needs shipping).
july = orders[orders["created_at_mt"].dt.strftime("%Y-%m") == "2026-07"]
money_back = set(refunds.loc[refunds["amount"].astype(float) > 0, "order_id"])
has_goods = set(lines.loc[lines["requires_shipping"] == "true", "order_id"])
scope = july[july["cancelled_at"].isna() & ~july["order_id"].isin(money_back) & (july["test"] != "true")
             & july["order_id"].isin(has_goods)].copy()

# ---- Step 2: parcels and when each left with the carrier ----------------------------------------------------------
# A parcel is a tracking number. The same tracking number can sit on several fulfillment records (later records that
# re-attach an existing parcel to lines of the order, or one parcel shared by two orders). A parcel left on the first
# carrier scan seen on ANY record carrying its tracking number (in transit, or delivered when no transit scan exists).
# Untracked fulfillments are the auto-fulfilled shipping-protection line, not goods.
rec = fuls[fuls["tracking_ids"] != ""].copy()
rec["first_scan"] = rec[["in_transit_at", "delivered_at"]].min(axis=1)
rec = rec.assign(tid=rec["tracking_ids"].str.split(" | ", regex=False)).explode("tid")
parcel_scan = rec.groupby("tid")["first_scan"].min()  # NaT when the carrier never scanned the parcel

ok_rec = rec[rec["status"] == "SUCCESS"]
order_parcels = ok_rec.groupby("order_id")["tid"].apply(lambda s: sorted(set(s)))

# ---- Step 3: the day each order was sent complete --------------------------------------------------------------------
# Not sent complete if goods are still open on the order (status not FULFILLED), if any of its parcels was never
# scanned, or if the store's own records say goods were marked fulfilled without being shipped: the 26 July
# 'tracking repair' marked backordered Relief lines fulfilled against a parcel that had already left without them,
# and the store tagged those orders 'relief-restock-pick-falsefulfilled' (replacements went out in September).
FALSE = "relief-restock-pick-falsefulfilled"
def sent_complete(row):
    if row["fulfillment_status"] != "FULFILLED":
        return pd.NaT, "goods still open"
    if FALSE in str(row["tags"]).split(" | "):
        return pd.NaT, "marked fulfilled, never shipped"
    tids = order_parcels.get(row["order_id"], [])
    if not tids:
        return pd.NaT, "no parcel"
    scans = [parcel_scan[t] for t in tids]
    if any(pd.isna(s) for s in scans):
        return pd.NaT, "parcel never scanned"
    return max(scans), "sent"

res = scope.apply(sent_complete, axis=1, result_type="expand")
scope["sent_at"], scope["why"] = res[0], res[1]
scope["sent_at_mt"] = pd.to_datetime(scope["sent_at"], utc=True).dt.tz_convert(TZ)

# ---- Step 4: business days from the order day to the send day -----------------------------------------------------
def business_days_after(d0: dt.date, d1: dt.date) -> int:
    """Weekdays after d0 up to and including d1 (a Saturday order sent the next Tuesday = 2)."""
    n, d = 0, d0
    while d < d1:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n += 1
    return n

sent = scope[scope["why"] == "sent"]
within2 = sum(business_days_after(a.date(), b.date()) <= 2 for a, b in zip(sent["created_at_mt"], sent["sent_at_mt"]))

cutoff = pd.Timestamp("2026-09-01 00:00", tz=TZ)
not_by_cutoff = int((scope["sent_at_mt"].isna() | (scope["sent_at_mt"] >= cutoff)).sum())

# ---- Step 5: orders sent complete by the cutoff that went out in a single parcel --------------------------------------
# Count distinct tracking numbers on the order's successful fulfillment records, not the records themselves.
done = scope[scope["sent_at_mt"].notna() & (scope["sent_at_mt"] < cutoff)]
parcels_per_order = ok_rec.groupby("order_id")["tid"].nunique()
one_parcel = int((done["order_id"].map(parcels_per_order) == 1).sum())

answer = {
    "orders": int(len(scope)),
    "sent_complete_within_2_business_days": int(within2),
    "not_sent_complete_by_aug_31": not_by_cutoff,
    "sent_complete_by_aug_31_in_one_parcel": one_parcel,
}
if __name__ == "__main__":
    print(json.dumps(answer, indent=1))
    print("check:", scope["why"].value_counts().to_dict(), file=__import__("sys").stderr)
