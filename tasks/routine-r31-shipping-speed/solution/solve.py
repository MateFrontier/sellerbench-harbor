"""r31 (R3, shipping speed): compute every graded field from the pack files only.

Usage: python key/solve.py [pack_dir]      (default: the pack folder next to key/)
Prints the answer as JSON (and, with --detail, a breakdown used in the derivation).
"""

import json
import pathlib
import re
import sys

import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
PACK = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else HERE.parent / "pack"

TZ = "America/Los_Angeles"                          # the store's time zone (US Pacific), stated in the question
OCT_START = pd.Timestamp("2026-10-01", tz=TZ)
NOV_START = pd.Timestamp("2026-11-01", tz=TZ)       # end of October, Pacific
CUTOFF = pd.Timestamp("2026-12-01 12:00", tz="UTC")  # "now" in the question: 12:00 UTC on 1 December 2026


def read(name):
    return pd.read_csv(PACK / f"{name}.csv", dtype=str, keep_default_na=False)


def ts(series):
    return pd.to_datetime(series.replace("", None), utc=True)


orders = read("orders")
ful = read("fulfillments")
refunds = read("refunds")
lines = read("line_items")

for c in ("created_at", "processed_at", "cancelled_at"):
    orders[c] = ts(orders[c])
for c in ("created_at", "in_transit_at", "delivered_at"):
    ful[c] = ts(ful[c])
refunds["created_at"] = ts(refunds.created_at)
refunds["amount"] = refunds.amount.astype(float)
orders["total_price"] = orders.total_price.astype(float)
lines["discounted_total"] = lines.discounted_total.astype(float)

# ---------------------------------------------------------------------------------------------------------------
# Step 1. The October orders. "Placed" is the order date (processed_at). For a few marketplace orders the record
# was created days later than the order was placed (late sync); the record date is not the order date.
orders["placed"] = orders.processed_at.dt.tz_convert(TZ)
october = orders[(orders.placed >= OCT_START) & (orders.placed < NOV_START)].copy()

# Step 2. Paid orders that needed shipping: a customer paid something for the order (total above zero; this keeps
# marketplace, wholesale and partner-store orders paid through those platforms, and drops $0 orders such as creator
# samples, bundle and kit companion records and $0 staff test orders), not cancelled, not a test, and with at least
# one item that needs shipping.
base = october[
    october.cancelled_at.isna()
    & (october.test != "true")
    & (october.total_price > 0)
    & (october.requires_shipping == "true")
].copy()

# Step 3. Parcels. A parcel is a fulfillment record that was not cancelled. Bundle apps record some bundles on a
# separate $0 "associated" order whose note names the original order ("Original order: QS12345"); parcels recorded
# there carried the original order's goods, so they count for the original order.
parcels = ful[ful.status == "SUCCESS"].copy()
name_to_id = dict(zip(orders.name, orders.order_id))
assoc = orders[orders.tags.str.contains("Simple Bundles - Associated Order", regex=False)]
owner = {}
for _, row in assoc.iterrows():
    m = re.search(r"Original order:\s*(\S+)", row.note)
    if m and m.group(1) in name_to_id:
        owner[row.order_id] = name_to_id[m.group(1)]
parcels["owner"] = parcels.order_id.map(lambda o: owner.get(o, o))
# When the carrier recorded the parcel (in transit or delivered): "taken".
parcels["taken"] = parcels[["in_transit_at", "delivered_at"]].min(axis=1)
# When the parcel was sent: the store's record of the shipment, or the carrier's first scan if that came earlier
# (some records are written by an hourly sync after the carrier already had the parcel).
parcels["sent"] = parcels[["created_at", "in_transit_at", "delivered_at"]].min(axis=1)
# When the parcel went out, for the refund test below: the same moment, except that a label the carrier was told
# about but never received (shipment status CONFIRMED, never scanned) is no evidence that anything left. The store's
# notes show that a shipment stopped after its label was printed keeps exactly this status.
parcels["went_out"] = parcels.sent.where(parcels.taken.notna() | (parcels.display_status != "CONFIRMED"))
mine = parcels[parcels.owner.isin(base.order_id)]
first_went_out = mine.groupby("owner").went_out.min()
first_taken = mine.groupby("owner").taken.min()
last_sent = mine.groupby("owner").sent.max()

# Step 4. An order refunded in full before any of it went out counts as cancelled (question's closing sentence).
r = refunds[refunds.order_id.isin(base.order_id) & (refunds.created_at <= CUTOFF)].sort_values("created_at").copy()
r["cum"] = r.groupby("order_id").amount.cumsum()
r["full"] = r.cum >= r.order_id.map(base.set_index("order_id").total_price) - 0.005
full_refund_at = r[r.full].groupby("order_id").created_at.min()
base["full_refund_at"] = pd.to_datetime(base.order_id.map(full_refund_at.to_dict()), utc=True)
base["first_went_out"] = pd.to_datetime(base.order_id.map(first_went_out.to_dict()), utc=True)
cancelled_by_refund = base.full_refund_at.notna() & (
    base.first_went_out.isna() | (base.full_refund_at < base.first_went_out))
refunded_before_sending = base[cancelled_by_refund]
base = base[~cancelled_by_refund].copy()


# Step 5. Taken within 2 business days: the first carrier record must fall before the end of the second business
# day (Monday-Friday) after the day the order was placed, in Pacific time.
def deadline(placed):
    day = placed.tz_localize(None).normalize()
    counted = 0
    while counted < 2:
        day += pd.Timedelta(days=1)
        if day.day_of_week < 5:
            counted += 1
    return (day + pd.Timedelta(days=1)).tz_localize(TZ)   # midnight that ends the second business day


base["deadline"] = base.placed.map(deadline)
base["first_taken"] = pd.to_datetime(base.order_id.map(first_taken.to_dict()), utc=True)
base["taken_on_time"] = base.first_taken.notna() & (base.first_taken < base.deadline)

# Step 6. When was each order fully sent?
# - shown as fully sent: when its last parcel left (the last parcel matters: kit apps mark the kit line fulfilled
#   with no tracking the minute the order is placed, and the real parcel follows later);
# - shown as partly sent: fully sent only if what was left unsent was refunded instead (a refund of exactly that
#   line's value whose note says it could not be sent), from the later of the last parcel and that refund;
# - nothing sent: not sent.
base["last_sent"] = pd.to_datetime(base.order_id.map(last_sent.to_dict()), utc=True)
base["fully_sent_at"] = base.last_sent.where(base.fulfillment_status == "FULFILLED")
NOT_SENT_NOTE = re.compile(r"out of stock|\bo/s\b|cannot ship|can't ship|unable to ship", re.I)
for i, row in base[base.fulfillment_status == "PARTIALLY_FULFILLED"].iterrows():
    values = set(round(v, 2) for v in lines[lines.order_id == row.order_id].discounted_total)
    for _, rf in refunds[(refunds.order_id == row.order_id) & (refunds.created_at <= CUTOFF)].iterrows():
        if round(rf.amount, 2) in values and NOT_SENT_NOTE.search(rf.note):
            base.loc[i, "fully_sent_at"] = max(row.last_sent, rf.created_at)

answer = {
    "taken_within_2_business_days": int(base.taken_on_time.sum()),
    "fully_sent_by_october_31": int((base.fully_sent_at < NOV_START).sum()),
    "not_fully_sent_at_dec_1_noon_utc": int((base.fully_sent_at.isna() | (base.fully_sent_at > CUTOFF)).sum()),
}
print(json.dumps(answer, indent=1))

if "--detail" in sys.argv:
    detail = {
        "october_orders": len(october),
        "paid_orders_needing_shipping": len(base),
        "refunded_in_full_before_anything_went_out": sorted(refunded_before_sending.name),
        "with_a_carrier_record": int(base.first_taken.notna().sum()),
        "carrier_record_after_deadline": int((base.first_taken.notna() & ~base.taken_on_time).sum()),
        "never_fully_sent_or_after_cutoff": sorted(base[base.fully_sent_at.isna() | (base.fully_sent_at > CUTOFF)].name),
        "fully_sent_in_november_before_cutoff": int(((base.fully_sent_at >= NOV_START) & (base.fully_sent_at <= CUTOFF)).sum()),
        "linked_bundle_orders": {orders.set_index("order_id").name[k]: orders.set_index("order_id").name[v] for k, v in owner.items()},
    }
    print(json.dumps(detail, indent=1, default=str))
