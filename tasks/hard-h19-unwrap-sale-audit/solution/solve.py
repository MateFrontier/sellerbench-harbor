"""h19 key: the UNWRAP sale (Thu 5 - Sun 8 November 2026, Eastern), units and merchandise value by product line,
as customers checked out. Reads only pack/*.csv. Prints the graded fields as JSON (diagnostics go to stderr).

Rules (question.md):
  1. Orders placed 5-8 November 2026, Eastern time (EST = UTC-5): created_at in [2026-11-05T05:00Z, 2026-11-09T05:00Z).
     Every channel (website, phone orders keyed in by staff, apps).
  2. Each order's basket as it stood at checkout: cancelled / refunded / removed items stay in; items added to the order
     after checkout and discounts given after checkout do not count.
  3. A set sold as one item counts as one unit.
  4. Only items charged at more than $0 after discounts; gift cards do not count.
  5. Merchandise value = what the items were charged at checkout after discounts, before tax and shipping.
  6. Leave out only orders for which no payment was ever collected (payment by gift card counts).
"""

from __future__ import annotations

import json
import pathlib
import sys
from decimal import Decimal as D

import pandas as pd

PACK = pathlib.Path(__file__).resolve().parents[1] / "pack"
LINES_GRADED = {
    "ornaments": "Ornaments",
    "fire_starters": "Fire Starters & Fatwood",
    "garden_statues": "Garden Statues",
    "candles": "Candles",
    "flowers_bulbs": "Flowers & Bulbs",
}
CENT = D("0.01")


def log(*a):
    print(*a, file=sys.stderr)


def read(name):
    return pd.read_csv(PACK / f"{name}.csv", dtype=str, keep_default_na=False)


orders = read("orders")
lines = read("line_items")
allocs = read("line_discount_allocations")
ltax = read("line_tax_lines")
txns = read("transactions")
ship = read("shipping_lines")

# ---- 1. the sale's orders (Eastern time; EST after 1 November)
orders["ts"] = pd.to_datetime(orders.created_at, utc=True)
W0, W1 = pd.Timestamp("2026-11-05T05:00:00Z"), pd.Timestamp("2026-11-09T05:00:00Z")
sale = orders[(orders.ts >= W0) & (orders.ts < W1)].copy()
assert (sale.test != "true").all()
log("orders placed in the sale:", len(sale))

# ---- 6. orders for which no payment was ever collected
# Money collected = a successful SALE or CAPTURE through a payment method. 'manual' entries are bookkeeping marks typed
# by staff, not money (see derivation: the one such order in the sale is a free replacement, booked as 'paid').
ok = txns[(txns.status == "SUCCESS") & txns.kind.isin(["SALE", "CAPTURE"])].copy()
ok["amt"] = ok.amount.map(D)
real = ok[ok.gateway != "manual"].groupby("order_id").amt.sum()
sale["collected"] = sale.order_id.map(lambda o: real.get(o, D(0)))
never_paid = sale[(sale.collected <= 0)]
log("orders with no payment ever collected:", len(never_paid),
    "of which total > 0:", never_paid[never_paid.total_price.map(D) > 0].name.tolist())
scope = sale[sale.collected > 0].copy()

# ---- line values: original total less the discounts allocated to the line
allocs["amt"] = allocs.amount.map(D)
alloc_by_line = allocs.groupby("line_id").amt.sum()
ltax["amt"] = ltax.amount.map(D)
tax_by_line = ltax.groupby("line_id").amt.sum()
L = lines[lines.order_id.isin(scope.order_id)].copy()
L["q"] = L.quantity.astype(int)
L["ot"] = L.original_total.map(D)
L["al"] = L.line_id.map(lambda i: alloc_by_line.get(i, D(0)))
L["tax"] = L.line_id.map(lambda i: tax_by_line.get(i, D(0)))
L["seq"] = L.line_id.str[1:].astype(int)

# ---- 2. back to the basket at checkout (edited orders whose total moved since creation)
ship["dp"] = ship.discounted_price.map(D)
ship_net = ship.groupby("order_id").dp.sum()
added_lines, late_discount_lines = [], []
for _, o in scope[scope.edited == "true"].iterrows():
    diff = D(o.total_price) - D(o.original_total_price)
    ol = L[L.order_id == o.order_id].sort_values("seq")
    if diff > D("0.50"):
        # lines added after checkout sit at the end of the order; find the trailing run whose value + tax = the growth
        run = D(0)
        for k in range(len(ol) - 1, 0, -1):
            r = ol.iloc[k]
            run += r.ot - r.al + r.tax
            if abs(run - diff) <= D("0.02"):
                added_lines += ol.iloc[k:].line_id.tolist()
                break
    elif diff < D("-0.50") and ol.al.sum() > 0:
        # discount given after checkout: the checkout total only fits the undiscounted prices
        base_now = (ol.ot - ol.al).sum() + ship_net.get(o.order_id, D(0))
        base_undisc = ol.ot.sum() + ship_net.get(o.order_id, D(0))
        rate_now = (D(o.original_total_price) - base_now) / base_now
        rate_undisc = (D(o.original_total_price) - base_undisc) / base_undisc
        if rate_now > D("0.15") and D(0) <= rate_undisc <= D("0.12"):
            late_discount_lines += ol[ol.al > 0].line_id.tolist()
log("lines added after checkout:", L[L.line_id.isin(added_lines)].merge(scope[["order_id", "name"]].rename(columns={"name": "order"}), on="order_id")[["order", "title", "product_type", "ot"]].values.tolist())
log("discounts given after checkout on:", L[L.line_id.isin(late_discount_lines)].merge(scope[["order_id", "name"]].rename(columns={"name": "order"}), on="order_id")[["order", "product_type", "ot", "al"]].values.tolist())
L = L[~L.line_id.isin(added_lines)].copy()
L.loc[L.line_id.isin(late_discount_lines), "al"] = D(0)
L["net"] = L.ot - L.al

# ---- 4. only items charged at more than $0 after discounts; no gift cards
gift = (L.title.str.contains("Gift Card", case=False)) & (L.requires_shipping == "false")
log("gift card lines left out:", int(gift.sum()), "free lines left out:", int((L.net <= 0).sum()))
L = L[(L.net > 0) & ~gift].copy()

# ---- 3. a set sold as one item = one unit: the set's components are separate 'Bundle Product' lines (SKU family
# after the slash in the variant title, components A, B, C...). Units = sets; value = all components.
is_comp = L.title == "Bundle Product"
comp = L[is_comp].copy()
comp["family"] = comp.variant_title.str.split("/").str[-1].str.strip()
per = comp.groupby(["order_id", "family"]).agg(qs=("q", lambda s: sorted(set(s))), n=("q", "size"))
assert all(len(x) == 1 for x in per.qs), "components of one set with different quantities"
sets = int(sum(x[0] for x in per.qs))
log("sets sold:", sets, "component lines:", int(is_comp.sum()))
L.loc[is_comp, "q"] = 0
units_total = int(L.q.sum()) + sets
value_total = sum(L.net, D(0))

out = {}
for key, ptype in LINES_GRADED.items():
    sub = L[L.product_type == ptype]
    out[f"{key}_units"] = int(sub.q.sum())
    out[f"{key}_value"] = float(sum(sub.net, D(0)).quantize(CENT))
out["total_units"] = units_total
out["total_value"] = float(value_total.quantize(CENT))
print(json.dumps(out, indent=1))
