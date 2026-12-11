"""Task r08 (family R1, month-end sales summary, October 2026): compute every graded field from pack/*.csv only.

    venv/bin/python bank_v3_routine/tasks/r08/key/solve.py          # prints the answer JSON
    venv/bin/python bank_v3_routine/tasks/r08/key/solve.py --detail # also prints the per-refund classification

Rules (see derivation.md for the evidence behind each):
 1. October = US Eastern time. October 2026 is entirely daylight time (UTC-4; clocks change on 1 November at 02:00),
    so the window is [2026-10-01 04:00Z, 2026-11-01 04:00Z).
 2. An order is "placed" at processed_at (the order time). created_at is when the record was made; for the wholesale
    marketplace app that is hours or days later (one October order was only created on 2 November).
 3. Cancelled and test orders are left out entirely, including any refund records they carry.
 4. Paid = a successful capture or sale took money for the order, or the order came in through the Faire wholesale
    marketplace and is marked paid (Faire collects from the retailer and pays the store; no card payment is recorded).
 5. Products = every line except the returns app's package-protection lines and gift cards (none in October).
 6. Items removed before the card was charged (a $0 refund record, capture below the order total) were never paid
    for: they are not gross sales and their discount is not a discount; no money went back, so they are not returns.
 7. Gross = full selling price x quantity of the paid products; discounts = the product discounts on them.
 8. Shipping = shipping charged on the paid October orders after shipping discounts (as charged; later shipping
    refunds do not reduce it).
 9. Returns = products sent back or never sent, valued at what the customer paid for them (after discounts, before
    tax, shipping and any return fee), counted when the money went back (refund created in October, US Eastern),
    whatever month the order was placed. A refund counts as a return when, as the records stand now:
      - a return is recorded as completed on the order (return status RETURNED), or the refund note says the carrier
        sent the parcel back to the store; or
      - the refund note says the refunded item was out of stock / unavailable / short-shipped (and is not about a
        parcel that never arrived): the order went out without it; or
      - no parcel of the order was ever scanned by the carrier (in transit or delivered): it never left the warehouse.
    Money back for a parcel the carrier did carry (delivered, or lost after pickup) with no return recorded is not a
    return; neither is a $0 refund record.
10. Net sales = gross - discounts - returns.
"""
from __future__ import annotations

import csv
import itertools
import json
import pathlib
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal

PACK = pathlib.Path(__file__).resolve().parents[1] / "pack"
START = datetime(2026, 10, 1, 4, 0, tzinfo=timezone.utc)   # 1 Oct 2026 00:00 US Eastern (EDT)
END = datetime(2026, 11, 1, 4, 0, tzinfo=timezone.utc)     # 1 Nov 2026 00:00 US Eastern (EDT)
CENT = Decimal("0.01")


def load(name):
    with open(PACK / f"{name}.csv", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def ts(value):
    return datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc) if value else None


def money(value):
    return Decimal(value) if value not in (None, "") else Decimal(0)


def in_october(value):
    t = ts(value)
    return t is not None and START <= t < END


def by_order(rows):
    out = defaultdict(list)
    for row in rows:
        out[row["order_id"]].append(row)
    return out


orders = load("orders")
lines = by_order(load("line_items"))
allocs = defaultdict(Decimal)
for a in load("line_discount_allocations"):
    allocs[a["line_id"]] += money(a["amount"])
line_tax = defaultdict(Decimal)
for x in load("line_tax_lines"):
    line_tax[x["line_id"]] += money(x["amount"])
ships = by_order(load("shipping_lines"))
fuls = by_order(load("fulfillments"))
refunds = by_order(load("refunds"))
txns = by_order(load("transactions"))


def is_product(line):
    kind = (line["product_type"] or "").lower()
    title = (line["title"] or "").lower()
    if "package_protection" in kind or "package protection" in title:
        return False  # the returns app's package protection (with free-return cover)
    if "gift card" in kind or "gift card" in title or "gift_card" in kind:
        return False
    return True


def is_gift_card(line):
    return "gift card" in (line["title"] or "").lower() or "gift_card" in (line["product_type"] or "").lower()


def captured(order_id):
    return sum((money(t["amount"]) for t in txns[order_id]
                if t["kind"] in ("CAPTURE", "SALE") and t["status"] == "SUCCESS"), Decimal(0))


def is_paid(o):
    if captured(o["order_id"]) > 0:
        return True
    return o["source_name"] == "faire" and o["financial_status"] in ("PAID", "PARTIALLY_REFUNDED", "REFUNDED")


def line_net(line):
    return money(line["original_total"]) - allocs[line["line_id"]]


def removed_before_charge(o):
    """(gross, discount) of products taken off a paid order before the card was charged, else (0, 0).

    Sign of a removal: a $0 refund record, no money refunded, and less money captured than the order total."""
    rs = refunds[o["order_id"]]
    if not rs or any(money(r["amount"]) != 0 for r in rs):
        return Decimal(0), Decimal(0)
    if o["source_name"] == "faire" or captured(o["order_id"]) >= money(o["total_price"]):
        return Decimal(0), Decimal(0)
    removed_net = money(o["subtotal_price"]) - money(o["current_subtotal_price"])
    ship_disc = sum((money(s["original_price"]) - money(s["discounted_price"]) for s in ships[o["order_id"]]), Decimal(0))
    removed_disc = (money(o["total_discounts"]) - ship_disc) - money(o["current_total_discounts"])
    # The uncharged amount must be exactly the removed products (plus their tax): check before trusting it.
    removed_tax = money(o["total_tax"]) - money(o["current_total_tax"])
    assert money(o["total_price"]) - captured(o["order_id"]) == removed_net + removed_tax, o["name"]
    return removed_net + removed_disc, removed_disc


def refund_product_value(o, refund):
    """Product value (after discounts, before tax) inside one refund: the unique split of the refund amount into
    product units (price paid + their tax), shipping (+ its tax) and the order's return fee."""
    amount = money(refund["amount"])
    if amount == 0:
        return Decimal(0)
    units = []
    for line in lines[o["order_id"]]:
        q = int(line["quantity"])
        for _ in range(q):
            units.append(((line_net(line) / q).quantize(CENT), (line_tax[line["line_id"]] / q).quantize(CENT)))
    shipping = sum((money(s["discounted_price"]) for s in ships[o["order_id"]]), Decimal(0))
    ship_tax = money(o["total_tax"]) - sum((line_tax[l["line_id"]] for l in lines[o["order_id"]]), Decimal(0))
    fee = max(money(o["total_price"]) - money(o["original_total_price"]), Decimal(0))
    found = set()
    for n in range(len(units) + 1):
        for combo in itertools.combinations(range(len(units)), n):
            net = sum((units[i][0] for i in combo), Decimal(0))
            tax = sum((units[i][1] for i in combo), Decimal(0))
            for s in (Decimal(0), shipping + ship_tax):
                for f in (Decimal(0), fee):
                    if abs(net + tax + s - f - amount) <= Decimal("0.02"):  # per-unit rounding of split discounts
                        found.add(net)
    # When the order has only this money refund, the order's own before/after subtotal is exact: prefer it.
    money_refunds = [r for r in refunds[o["order_id"]] if money(r["amount"]) != 0]
    if len(money_refunds) == 1:
        exact = money(o["subtotal_price"]) - money(o["current_subtotal_price"])
        assert any(abs(v - exact) <= Decimal("0.02") for v in found), (o["name"], found, exact)
        return exact
    assert len({v.quantize(CENT) for v in found}) == 1, (o["name"], refund["refund_id"], found)
    return found.pop()


def carrier_scanned(order_id):
    return any(f["in_transit_at"] or f["delivered_at"] for f in fuls[order_id])


OUT_OF_STOCK = re.compile(r"\boos\b|out of stock|unavailable|not available|short.?ship", re.I)
NOT_RECEIVED = re.compile(r"never arrived|never received|not received|never got|did not arrive|not delivered", re.I)


def classify(o, refund):
    note = refund["note"] or ""
    if o["return_status"] == "RETURNED":
        return "returned (return completed)"
    if "returned to sender" in note.lower():
        return "returned (carrier sent it back)"
    if OUT_OF_STOCK.search(note) and not NOT_RECEIVED.search(note):
        return "never sent (refunded item out of stock, order went without it)"
    if not carrier_scanned(o["order_id"]):
        return "never sent (no carrier scan)"
    return "not a return (carrier carried it, nothing came back)"


def solve(detail=False):
    october = [o for o in orders if in_october(o["processed_at"]) and not o["cancelled_at"] and o["test"] != "true"]
    paid = [o for o in october if is_paid(o)]

    gross = discounts = shipping = gift_cards = Decimal(0)
    removed = []
    for o in paid:
        for line in lines[o["order_id"]]:
            if is_gift_card(line):
                gift_cards += line_net(line)
            elif is_product(line):
                gross += money(line["original_total"])
                discounts += allocs[line["line_id"]]
        g, d = removed_before_charge(o)
        if g:
            removed.append((o["name"], g, d))
            gross -= g
            discounts -= d
        shipping += sum((money(s["discounted_price"]) for s in ships[o["order_id"]]), Decimal(0))

    returns = Decimal(0)
    rows = []
    for o in orders:
        if o["cancelled_at"] or o["test"] == "true":
            continue
        for r in refunds[o["order_id"]]:
            if not in_october(r["created_at"]) or money(r["amount"]) == 0:
                continue
            value = refund_product_value(o, r)
            kind = classify(o, r)
            counts = value > 0 and not kind.startswith("not")
            if counts:
                returns += value
            rows.append((o["name"], r["created_at"][:10], str(money(r["amount"]).quantize(CENT)), str(value), kind,
                         "RETURN" if counts else "-", (r["note"] or "").strip()))

    net = gross - discounts - returns
    answer = {
        "orders": len(paid),
        "gross_sales": float(gross.quantize(CENT)),
        "discounts": float(discounts.quantize(CENT)),
        "returns": float(returns.quantize(CENT)),
        "net_sales": float(net.quantize(CENT)),
        "shipping": float(shipping.quantize(CENT)),
        "gift_cards_sold": float(gift_cards.quantize(CENT)),
    }
    if detail:
        print("removed before the charge:", removed, file=sys.stderr)
        for row in sorted(rows, key=lambda r: (r[4], r[1])):
            print(" | ".join(row), file=sys.stderr)
    return answer


if __name__ == "__main__":
    print(json.dumps(solve(detail="--detail" in sys.argv), indent=1))
