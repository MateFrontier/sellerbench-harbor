"""Task r26 (family R5, money back): compute every graded field from pack/*.csv only, and print the answer as JSON.

Run from the task folder:  python3 key/solve.py [--detail]

Rules (the business reasons and the evidence are in key/derivation.md):
  1. October 2026 is taken in the store's own time, Arizona (America/Phoenix, UTC-7 all year, no daylight saving).
  2. Money back = refund transactions that succeeded, dated (processed) in October, on any order whatever its month,
     cancelled orders included. A refund transaction with no refund record on the order (a gift-card hold handed back
     at a failed checkout) is not a refund to a customer; there are none in October.
  3. Split by where the money went: back onto a gift card or as store credit, or back to the way the customer paid
     (card, HSA/FSA card via TrueMed, Shop Cash, TikTok, the Best Buy / Lowe's marketplaces).
  4. Orders = orders with any October money back.
  5. A refund is "for products returned or never sent" when the goods it refunded never left the store, came back, or
     are on their way back (see classify()). Credits on goods the customer kept, price adjustments, refunds for lost or
     late parcels, a refunded shipping fee, and refunds where nothing shows the goods came back do not count. An order
     marked returned shows the goods came back only if the refund came after the parcel reached the customer: the store
     marks a return complete when it refunds, so a refund made before the delivery closed the return before any goods
     could come back (adjudication, Dec 2026; key/derivation.md).
"""
import json
import pathlib
import re
import sys
from datetime import datetime, timedelta, timezone

import pandas as pd

PACK = pathlib.Path(__file__).resolve().parents[1] / "pack"
STORE_TZ = timezone(timedelta(hours=-7))  # America/Phoenix: MST all year
START = datetime(2026, 10, 1, tzinfo=STORE_TZ)
END = datetime(2026, 11, 1, tzinfo=STORE_TZ)
STORE_CREDIT_GATEWAYS = {"gift_card", "shopify_store_credit", "store_credit"}


def read(name):
    return pd.read_csv(PACK / f"{name}.csv", dtype=str, keep_default_na=False)


def ts(value):
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc) if value else None


def money(value):
    return round(float(value), 2) if value not in ("", None) else 0.0


orders = read("orders").set_index("order_id")
lines = read("line_items")
refunds = read("refunds")
txns = read("transactions")
fuls = read("fulfillments")

for col in ("created_at", "processed_at"):
    txns[col] = txns[col].map(ts)
refunds["created_at"] = refunds["created_at"].map(ts)
fuls["created_at"] = fuls["created_at"].map(ts)
for col in ("subtotal_price", "current_subtotal_price", "total_price", "total_tax", "current_total_tax",
            "total_shipping_price", "current_shipping_price"):
    orders[col] = orders[col].map(money)
orders["created"] = orders["created_at"].map(ts)

# ------------------------------------------------------------------ step 2: October refund transactions
ref_tx = txns[(txns.kind == "REFUND") & (txns.status == "SUCCESS")].copy()
ref_tx["amount"] = ref_tx["amount"].map(money)
ref_tx = ref_tx[(ref_tx.processed_at >= START) & (ref_tx.processed_at < END) & (ref_tx.amount > 0)]


def has_refund_record(row):
    recs = refunds[refunds.order_id == row.order_id]
    return any(abs((r - row.created_at).total_seconds()) <= 10 for r in recs.created_at)


ref_tx = ref_tx[ref_tx.apply(has_refund_record, axis=1)]   # drops checkout reversals (none in October)

# ------------------------------------------------------------------ step 5 helpers
KEPT_OR_LOST = re.compile(r"keep|keeping|kept|lost|never arrived|never delivered|wouldn't arrive|stuck in transit|"
                          r"one-time exception", re.I)
CAME_BACK = re.compile(r"returned to sender|returned to our warehouse|returned the package|filter returned|customer returned|"
                       r"items returned", re.I)
RETURN_LABEL = re.compile(r"(return|prepaid)\s*lab", re.I)
PACK_SIZE = re.compile(r"(\d+)\s*Pack", re.I)


def notes(order_id):
    return " | ".join(n for n in refunds.loc[refunds.order_id == order_id, "note"] if n.strip())


def shipments(order_id):
    """The order's real fulfillments: not a non-shipping line marked fulfilled, not cancelled."""
    return fuls[(fuls.order_id == order_id) & (fuls.status == "SUCCESS") & (fuls.display_status != "MARKED_AS_FULFILLED")]


def first_shipment(order_id):
    """When goods first left: the first real fulfillment."""
    f = shipments(order_id)
    return f.created_at.min() if len(f) else None


def first_delivery(order_id):
    """When goods first reached the customer: the earliest delivery a carrier recorded on a real fulfillment (None when
    no carrier recorded one)."""
    delivered = [ts(value) for value in shipments(order_id).delivered_at if value]
    return min(delivered) if delivered else None


def goods_taken_off(o):
    """Value taken off the order since it was placed (items refunded or removed), with their tax and shipping."""
    return round((o.subtotal_price - o.current_subtotal_price) + (o.total_tax - o.current_total_tax)
                 + (o.total_shipping_price - o.current_shipping_price), 2)


def whole_units_of_a_pack(order_id, o, amount):
    """True when a refund equals the price of k of the n units on a multi-unit line (packs x quantity), with or
    without the line's tax: a partial return of some of the units (e.g. 'Customer returned 2 sealed unused filters.'
    39.95 = 2 of the 4 filters of a 79.90 four-pack on #345149485)."""
    for _, li in lines[(lines.order_id == order_id) & (lines.requires_shipping == "true")].iterrows():
        m = PACK_SIZE.search(li.variant_title or "")
        n = (int(m.group(1)) if m else 1) * int(li.quantity or 1)
        line_total = money(li.discounted_total)
        if n < 2 or line_total <= 0:
            continue
        line_tax = o.total_tax * line_total / o.subtotal_price if o.subtotal_price else 0.0
        for k in range(1, n):
            for base in (line_total + line_tax, line_total):
                if abs(base * k / n - amount) <= 0.011:
                    return True
    return False


def return_label_used(order_id, o, refund_time):
    """True when the same customer has a return-label order, opened after this order, whose return was completed
    by the time of this refund (the goods came back under a separate label order)."""
    if not o.customer_id:
        return False
    same = orders[(orders.customer_id == o.customer_id) & (orders.index != order_id)]
    for oid, other in same.iterrows():
        titles = lines.loc[lines.order_id == oid, "title"]
        if not any(RETURN_LABEL.search(t) for t in titles):
            continue
        if other.return_status == "RETURNED" and o.created <= other.created <= refund_time:
            return True
    return False


def classify(t):
    """Return (counts, reason) for one October refund transaction."""
    o = orders.loc[t.order_id]
    shipped_at = first_shipment(t.order_id)
    text = notes(t.order_id)
    has_product_lines = (lines.loc[lines.order_id == t.order_id, "product_id"] != "").any()

    # a. order cancelled before anything shipped: the goods never left
    if o.cancelled_at and shipped_at is None:
        return True, "cancelled before shipping"
    # b. the refund notes say the customer kept the goods, or the parcel was lost or late
    if KEPT_OR_LOST.search(text):
        return False, "customer kept the goods / lost or late parcel / exception"
    # c. the refund notes say the goods came back (returned to sender, returned)
    if CAME_BACK.search(text):
        return True, "notes: goods came back"
    # d. refund before anything shipped
    if shipped_at is None or t.processed_at < shipped_at:
        if not has_product_lines:
            return False, "refunded fee, not goods"
        if o.return_status in ("RETURNED", "IN_PROGRESS"):
            return False, "price adjustment before shipping (the goods shipped and came back later under a later refund)"
        if o.subtotal_price - o.current_subtotal_price > 0:
            return True, "items taken off before they shipped"
        return False, "price adjustment / credit before shipping"
    # e. after shipping, on an order with a return that is complete or on its way back
    if o.return_status in ("RETURNED", "IN_PROGRESS"):
        refunded_all = money(txns.loc[(txns.order_id == t.order_id) & (txns.kind == "REFUND") & (txns.status == "SUCCESS"),
                                      "amount"].astype(float).sum())
        if goods_taken_off(o) > 0 and refunded_all <= goods_taken_off(o) + 0.005:
            paid_back = "refund paid back goods taken off the order"
        elif abs(refunded_all - o.total_price) < 0.005:
            paid_back = "whole order refunded"
        elif whole_units_of_a_pack(t.order_id, o, t.amount):
            paid_back = "refund equals whole units of a multi-pack"
        else:
            return False, f"return {o.return_status} on the order, but this refund is a credit, not the goods paid back"
        # A completed return shows the goods came back only if it could have. The store marks a return complete when it
        # refunds, so a refund made before the parcel reached the customer closed the return before any goods could
        # come back; with no note saying they came back (rule c), nothing shows they did (#345179198).
        delivered_at = first_delivery(t.order_id)
        if o.return_status == "RETURNED" and delivered_at is not None and t.processed_at < delivered_at:
            return False, ("return RETURNED on the order, but refunded before the parcel reached the customer; "
                           "nothing shows the goods came back")
        return True, f"return {o.return_status}: {paid_back}"
    # f. after shipping, no return on the order
    if goods_taken_off(o) <= 0:
        return False, "credit or price adjustment after shipping (nothing taken off the order)"
    # the goods were refunded: count only if they came back under the customer's separate return-label order
    if return_label_used(t.order_id, o, t.processed_at):
        return True, "goods came back under the customer's return-label order"
    return False, "goods refunded after shipping, nothing shows they came back"


ref_tx[["counts", "reason"]] = ref_tx.apply(lambda t: pd.Series(classify(t)), axis=1)

# ------------------------------------------------------------------ the answer
total = round(ref_tx.amount.sum(), 2)
credit = round(ref_tx.loc[ref_tx.gateway.isin(STORE_CREDIT_GATEWAYS), "amount"].sum(), 2)
answer = {
    "money_back_total": total,
    "to_original_payment_method": round(total - credit, 2),
    "as_store_credit_or_gift_card": credit,
    "orders_with_money_back": int(ref_tx.order_id.nunique()),
    "for_products_returned_or_never_sent": round(ref_tx.loc[ref_tx.counts, "amount"].sum(), 2),
}
print(json.dumps(answer, indent=1))

if "--detail" in sys.argv:
    ref_tx["name"] = ref_tx.order_id.map(orders["name"])
    pd.set_option("display.width", 220)
    pd.set_option("display.max_rows", 400)
    print(ref_tx.groupby(["counts", "reason"]).amount.agg(["count", "sum"]).round(2))
    print(ref_tx.groupby("gateway").amount.agg(["count", "sum"]).round(2))
    print(ref_tx.loc[~ref_tx.counts, ["name", "amount", "reason"]].sort_values("reason").to_string(index=False))
