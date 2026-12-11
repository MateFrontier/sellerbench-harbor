"""h26 solver: October 2026 sales tax owed in ten states, from the pack files only.

Rules (question.md):
  1. Orders placed in October 2026, US Central time (America/Chicago), every channel except TikTok Shop.
  2. Per order, all tax the customer was charged (goods and shipping, including items added after checkout),
     before refunds: the order's total_tax. State = the state the order shipped to.
  3. Leave out only orders we never sent out:
     a. cancelled orders with no successful fulfillment, and orders not fulfilled at export (nothing ever left);
     b. orders the records show as fulfilled whose carrier label was never used: every successful fulfillment
        has no carrier scan (no in-transit and no delivered time) AND the store's own records say the order was
        never shipped (a refund note on the order, or the note of a later free replacement naming the order or,
        with no number, sent to the same customer).
Prints the answer JSON (and check figures with --check).
"""

import json
import pathlib
import re
import sys

import pandas as pd

PACK = pathlib.Path(__file__).resolve().parents[1] / "pack"
STATES = ["NY", "IL", "NJ", "PA", "NC", "MN", "GA", "CO", "WI", "MD"]
NEVER = re.compile(r"never\s*(?:been\s*)?(?:ship|sent|left|went)|not\s+shipped|didn.t\s+ship|did\s+not\s+ship|never\s+shipment", re.I)

o = pd.read_csv(PACK / "orders.csv", dtype=str, keep_default_na=False)
f = pd.read_csv(PACK / "fulfillments.csv", dtype=str, keep_default_na=False)
r = pd.read_csv(PACK / "refunds.csv", dtype=str, keep_default_na=False)

o["created"] = pd.to_datetime(o["created_at"], utc=True).dt.tz_convert("America/Chicago")
o["num"] = o["name"].str.lstrip("#").astype(int)
o["tax"] = o["total_tax"].astype(float)

# --- fulfillment facts: successful records, and whether the carrier ever scanned any of them
succ = f[f["status"] == "SUCCESS"].copy()
succ["scan"] = (succ["in_transit_at"] != "") | (succ["delivered_at"] != "")
has_succ = set(succ["order_id"])
scanned = set(succ.loc[succ["scan"], "order_id"])

# --- the store's own statements that an order never shipped
evidence = {}
for oid, note in r[["order_id", "note"]].itertuples(index=False):        # refund notes on the order itself
    if NEVER.search(note or ""):
        evidence.setdefault(oid, []).append(f"refund note: {note.strip()[:60]}")
num_to_id = dict(zip(o["num"], o["order_id"]))
for row in o[o["note"].str.contains(NEVER)].itertuples(index=False):     # notes on other orders naming it
    nums = [int(x) for x in re.findall(r"(?<!\d)(\d{5,6})(?!\d)", row.note) if int(x) != row.num and int(x) in num_to_id]
    for n in nums:
        evidence.setdefault(num_to_id[n], []).append(f"{row.name}: {row.note.strip()[:60]}")
    if not nums and row.source_name == "shopify_draft_order" and row.customer_id:
        # a free replacement with no order number: the same customer's latest earlier order
        prior = o[(o["customer_id"] == row.customer_id) & (o["created"] < pd.Timestamp(row.created_at).tz_convert("America/Chicago"))]
        if len(prior):
            last = prior.sort_values("created").iloc[-1]
            evidence.setdefault(last["order_id"], []).append(f"{row.name} (same customer): {row.note.strip()[:60]}")

# --- scope
oct_ = o[(o["created"].dt.strftime("%Y-%m") == "2026-10") & (o["source_name"] != "tiktok")].copy()


def never_sent(row):
    if row.order_id not in has_succ or row.fulfillment_status != "FULFILLED":
        return "nothing ever left"           # cancelled before shipping, or still unfulfilled at export
    if row.order_id not in scanned and row.order_id in evidence:
        return "label never used"            # marked fulfilled, never picked up, store says never shipped
    return ""


oct_["never_sent"] = [never_sent(x) for x in oct_.itertuples(index=False)]
kept = oct_[oct_["never_sent"] == ""]
tax = kept.groupby("shipping_province_code")["tax"].sum()
answer = {f"{s.lower()}_tax": round(float(tax.get(s, 0.0)) + 1e-9, 2) for s in STATES}
print(json.dumps(answer, indent=1))

if "--check" in sys.argv:
    g = oct_[oct_["shipping_province_code"].isin(STATES)]
    phantoms = g[g["never_sent"] == "label never used"]
    print("label-never-used orders in the ten states:")
    for x in phantoms.itertuples(index=False):
        print(" ", x.name, x.shipping_province_code, x.tax, evidence[x.order_id])
    # in the ten states, every fulfilled non-TikTok order with no carrier scan is one the store says never shipped
    noscan = g[(g["fulfillment_status"] == "FULFILLED") & g["order_id"].isin(has_succ) & ~g["order_id"].isin(scanned)]
    print("fulfilled, never scanned, in the ten states:", len(noscan), "of which store-confirmed:", noscan["order_id"].isin(evidence).sum())
    # orders the store said never shipped that the carrier did scan later (they left after all)
    late = g[g["order_id"].isin(evidence) & g["order_id"].isin(scanned)]
    print("store said never shipped but carrier scanned:", list(late["name"]))
    print("never sent, by reason:", g["never_sent"].value_counts().to_dict())
