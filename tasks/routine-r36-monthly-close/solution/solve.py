"""Task r36 (family R1, October 2026 sales summary): compute every graded field from the pack files only.

Run:  python3 key/solve.py [pack_dir]
Prints {"answer": ..., "also_accept": ...} as JSON: the key's truth for every graded field, and the second accepted value
of each field that has one ("also_accept" in key/answer_key.json). Check figures go to stderr.

Rules (see key/derivation.md for the evidence behind each):
1. October 2026 is taken in US Pacific time (America/Los_Angeles): 2026-10-01 07:00 UTC to 2026-11-01 07:00 UTC.
2. An order is in scope when it was placed in October, is not cancelled (as the export stands), is not a test order,
   and the customer actually paid money on it: a successful SALE or CAPTURE through a payment provider. Staff-typed
   ("manual") payments are not counted as customer money (there are none on October orders). Free orders that the
   platform shows as Paid (TikTok creator samples, giveaways, prizes, replacements, a $0 cash-back-offer order) carry
   no payment and are out. Orders where the customer paid only the shipping are in (18 orders; check figure below).
   The payment status label does not decide scope: #73167 shows Partially paid only because a later flavour swap
   added a line that was never charged (rule 4), but the customer paid its whole checkout total (94.40) in October, so
   it is in (adjudication, Dec 2026, second round; check figure below).
3. Products only: gift cards, package protection and tips are excluded (this store sold none in October), and so is
   the $0 cash-back offer line from the Fondue app (it is not a product and is $0).
4. Each order is counted as it was placed and paid at checkout. Lines added to an order after checkout and never
   charged are not October sales (one order: an exchanged bundle re-added at full price, with the balance never
   collected).
5. Gross sales = sum of line price x quantity before discounts (the line price on the order; a subscription line's
   price is its subscription price). Discounts = discounts allocated to those product lines (shipping discounts are
   not product discounts; they reduce shipping instead).
6. Shipping = shipping charged on in-scope orders after shipping discounts.
7. Returns = product money given back on refunds dated in October (Pacific), on any in-scope-type order (paid, not
   cancelled, not test) whatever month it was placed in; tax and shipping given back are not returns. Refunds on
   cancelled orders are cancellations, not returns. A refund we gave after the customer asked to return a delivered
   product counts as a return, even if the return was never marked as received (#72851: its whole total went back,
   recorded without lines, the day after delivery while the customer's return request was open).
8. Net sales = gross - discounts - returns.

Second accepted reading (adjudication, Dec 2026, upheld in its second round; "also_accept" in key/answer_key.json).
The question leaves out "money back where no product was returned or left unsent" but gives no rule for a refund made
on a return request that was never completed. Read so that a refund on a delivered order is a return only when it took
the product off the order, #72851's refund (it took nothing off the order and gave the shipping back too) is money back
with no product returned, and returns and net sales move by its 49.99 of product. Nothing else moves. returns and
net_sales go as a pair: the key's values for both, or this reading's values for both.
"""

from __future__ import annotations

import csv
import datetime as dt
import itertools
import json
import pathlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from zoneinfo import ZoneInfo

PACK = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1] / "pack"
PT = ZoneInfo("America/Los_Angeles")
UTC = dt.timezone.utc
MONTH_START = dt.datetime(2026, 10, 1, tzinfo=PT)
MONTH_END = dt.datetime(2026, 11, 1, tzinfo=PT)
ZERO = Decimal("0")
CENT = Decimal("0.01")


def read(name):
    with open(PACK / f"{name}.csv", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def money(value):
    return Decimal(value) if value not in ("", None) else ZERO


def ts(value):
    return dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC) if value else None


def in_october(moment):
    return moment is not None and MONTH_START <= moment < MONTH_END


orders = {o["order_id"]: o for o in read("orders")}
lines_by_order = defaultdict(list)
for li in read("line_items"):
    lines_by_order[li["order_id"]].append(li)
alloc_by_line = defaultdict(lambda: ZERO)
for a in read("line_discount_allocations"):
    alloc_by_line[a["line_id"]] += money(a["amount"])
ship_by_order = defaultdict(list)
for s in read("shipping_lines"):
    ship_by_order[s["order_id"]].append(s)
txns_by_order = defaultdict(list)
for t in read("transactions"):
    txns_by_order[t["order_id"]].append(t)
fulfillments_by_order = defaultdict(list)
for f in read("fulfillments"):
    fulfillments_by_order[f["order_id"]].append(f)
refunds = read("refunds")
refunds_by_order = defaultdict(list)
for r in refunds:
    refunds_by_order[r["order_id"]].append(r)


def customer_money(order_id):
    """Money actually collected from the customer: successful sales and captures, not staff-typed manual entries."""
    return sum((money(t["amount"]) for t in txns_by_order[order_id]
                if t["status"] == "SUCCESS" and t["kind"] in ("SALE", "CAPTURE") and t["gateway"] != "manual"), ZERO)


def is_product(li):
    """Products only: no gift cards, package protection or tips (this pack has none of these lines); the $0 Fondue
    cash-back offer line is not a product either (it is $0, so it moves no money)."""
    text = " ".join([li["title"], li["product_type"], li["vendor"]]).lower()
    if "gift card" in text or "protection" in text or li["title"].strip().lower() in ("tip", "tips"):
        return False
    return li["vendor"] != "Fondue"


def is_gift_card(li):
    return "gift card" in " ".join([li["title"], li["product_type"]]).lower()


def line_net(li):
    return money(li["original_total"]) - alloc_by_line[li["line_id"]]


def lines_added_after_checkout(order):
    """Lines that were not on the order at checkout: when the order total grew after checkout, find the lines (with no
    checkout discount on them) whose value equals the growth. Returns a set of line ids (normally empty)."""
    growth = money(order["total_price"]) - money(order["original_total_price"])
    if growth <= 0:
        return set()
    candidates = [li for li in lines_by_order[order["order_id"]] if alloc_by_line[li["line_id"]] == 0]
    found = []
    for size in range(1, len(candidates) + 1):
        for combo in itertools.combinations(candidates, size):
            if sum((line_net(li) for li in combo), ZERO) == growth:
                found.append({li["line_id"] for li in combo})
        if found:
            break
    # several identical candidates would give the same money either way; take the first
    if not found:
        raise SystemExit(f"cannot place the post-checkout growth on order {order['name']}")
    return found[0]


def shipping_charged(order_id):
    return sum((money(s["discounted_price"]) for s in ship_by_order[order_id]), ZERO)


def eligible(order):
    """Not cancelled, not a test order, and the customer paid money on it."""
    return order["cancelled_at"] == "" and order["test"] != "true" and customer_money(order["order_id"]) > 0


# ---------------------------------------------------------------- 1-6: October orders, gross, discounts, shipping
check = Counter()
gross = discounts = shipping = gift_cards = ZERO
population = []
shipping_only = []
partially_paid = []
for order in orders.values():
    if not in_october(ts(order["created_at"])):
        continue
    check["october_orders"] += 1
    if order["cancelled_at"]:
        check["left_out_cancelled"] += 1
        continue
    if order["test"] == "true":
        check["left_out_test"] += 1
        continue
    if customer_money(order["order_id"]) <= 0:
        check["left_out_unpaid_free"] += 1
        continue
    population.append(order)
    added = lines_added_after_checkout(order)
    check["lines_added_after_checkout"] += len(added)
    order_gross = order_discounts = ZERO
    for li in lines_by_order[order["order_id"]]:
        if li["line_id"] in added:
            continue
        if is_gift_card(li):
            gift_cards += line_net(li)
            continue
        if not is_product(li):
            continue
        order_gross += money(li["original_unit_price"]) * int(li["quantity"])
        order_discounts += alloc_by_line[li["line_id"]]
    gross += order_gross
    discounts += order_discounts
    shipping += shipping_charged(order["order_id"])
    if order_gross > 0 and order_discounts == order_gross:
        # every product 100% discounted but the customer paid: they paid only the shipping (in scope; check figure)
        shipping_only.append((order, order_gross))
    if order["financial_status"] == "PARTIALLY_PAID":
        # in scope because the customer paid on it (rule 2), whatever the label says; check figure
        partially_paid.append((order, order_gross, order_discounts, added))
check["paid_orders"] = len(population)

# ---------------------------------------------------------------- 7: returns (by refund date, any order month)
# Two accepted readings, which differ only on a refund that gave a delivered order's whole total back, recorded without
# lines, while the customer's return request was open. `returns` is the key's; `returns_second` is the second reading.
returns = returns_second = ZERO
return_rows = []
for refund in refunds:
    when = ts(refund["created_at"])
    amount = money(refund["amount"])
    if not in_october(when) or amount <= 0:
        continue
    order = orders[refund["order_id"]]
    if not eligible(order):
        check["october_refunds_on_cancelled_or_unpaid_orders"] += 1
        continue
    if len(refunds_by_order[order["order_id"]]) != 1:
        raise SystemExit(f"order {order['name']} has several refunds; split them by hand")
    # Split the money given back into products, tax and shipping from what the refund took off the order.
    d_products = money(order["subtotal_price"]) - money(order["current_subtotal_price"])
    d_tax = money(order["total_tax"]) - money(order["current_total_tax"])
    d_ship = shipping_charged(order["order_id"]) - money(order["current_shipping_price"])
    delivered = [ts(f["delivered_at"]) for f in fulfillments_by_order[order["order_id"]] if f["delivered_at"]]
    if d_products + d_tax + d_ship == amount:
        # The refund took its products, tax and shipping off the order. In October: two "return to sender" refunds, a
        # delivered item refunded with its tax, and an order never shipped refunded in full. An exchange, a price
        # adjustment or a shipping-only refund would take no product off and so add nothing. Same under both readings.
        products = second = d_products
        how = "refund taken off the order's lines"
    elif (amount == money(order["total_price"]) and order["return_status"] == "RETURN_REQUESTED"
          and delivered and max(delivered) < when):
        # The whole order total went back after delivery, recorded without lines (products and shipping are still on
        # the order), while the customer's return request was open; the return was never approved or received.
        # Key: a refund given after the customer asked to return a delivered product is a return, so its whole
        # product part (after discounts) counts. Second reading: on a delivered order a refund is a return only when
        # it took the product off the order, so this is money back with no product returned.
        products, second = money(order["subtotal_price"]), ZERO
        how = "whole order refunded after the customer asked to return it, recorded without lines"
    else:
        raise SystemExit(f"cannot split refund on {order['name']}")
    returns += products
    returns_second += second
    return_rows.append({"order": order["name"], "refund_date_pt": when.astimezone(PT).date().isoformat(),
                        "money_back": str(amount), "products": str(products),
                        "products_second_reading": str(second), "how": how,
                        "note": refund["note"].strip(), "fulfillment": order["fulfillment_status"],
                        "delivered_utc": max(delivered).isoformat() if delivered else "",
                        "return_status": order["return_status"],
                        "refund_is_the_orders_last_change": order["updated_at"] == refund["created_at"]})

net = gross - discounts - returns
net_second = gross - discounts - returns_second


def cents(value):
    return float(value.quantize(CENT))


answer = {
    "gross_sales": cents(gross),
    "discounts": cents(discounts),
    "returns": cents(returns),
    "net_sales": cents(net),
    "shipping": cents(shipping),
    "gift_cards_sold": cents(gift_cards),
}
# The key's also_accept: the second reading's value of each field it moves. returns and net_sales go as a pair (key
# with key, second with second); harness/grade.py checks each field on its own.
second_reading = dict(answer, returns=cents(returns_second), net_sales=cents(net_second))
also_accept = {field: [value] for field, value in second_reading.items() if value != answer[field]}

shipping_only_gross = sum((order_gross for _, order_gross in shipping_only), ZERO)
shipping_only_ship = sum((shipping_charged(o["order_id"]) for o, _ in shipping_only), ZERO)

# In-scope orders the platform shows as Partially paid (rule 2): what each was paid against its checkout total, and the
# figures a payment-status filter that drops them would give (it moves gross, discounts and net by their as-placed
# products; returns would move only by product money refunded on them in October).
partially_paid_rows = []
partially_paid_gross = partially_paid_discounts = partially_paid_returned = partially_paid_returned_second = ZERO
for order, order_gross, order_discounts, added in partially_paid:
    oid = order["order_id"]
    refunded_in_october = sum((money(r["amount"]) for r in refunds_by_order[oid]
                               if in_october(ts(r["created_at"]))), ZERO)
    its_returns = [row for row in return_rows if row["order"] == order["name"]]
    partially_paid_gross += order_gross
    partially_paid_discounts += order_discounts
    partially_paid_returned += sum((money(row["products"]) for row in its_returns), ZERO)
    partially_paid_returned_second += sum((money(row["products_second_reading"]) for row in its_returns), ZERO)
    partially_paid_rows.append({
        "order": order["name"],
        "placed_pt": ts(order["created_at"]).astimezone(PT).date().isoformat(),
        "paid": cents(customer_money(oid)),
        "original_total_price": cents(money(order["original_total_price"])),
        "paid_its_whole_checkout_total": customer_money(oid) == money(order["original_total_price"]),
        "total_price_now": cents(money(order["total_price"])),
        "gross": cents(order_gross),
        "discounts": cents(order_discounts),
        "line_added_after_checkout_left_out": cents(sum((line_net(li) for li in lines_by_order[oid]
                                                         if li["line_id"] in added), ZERO)),
        "money_refunded_in_october": cents(refunded_in_october),
    })
partially_paid_net = partially_paid_gross - partially_paid_discounts - partially_paid_returned
partially_paid_net_second = partially_paid_gross - partially_paid_discounts - partially_paid_returned_second

check_figures = {
    "check": dict(check),
    "paid_only_shipping_orders_included": {
        "orders": sorted(o["name"] for o, _ in shipping_only),
        "count": len(shipping_only),
        "gross_and_discounts": cents(shipping_only_gross),
        "shipping": cents(shipping_only_ship),
        "each_paid_exactly_its_shipping": all(customer_money(o["order_id"]) == shipping_charged(o["order_id"])
                                              for o, _ in shipping_only),
        "if_left_out": {"gross_sales": cents(gross - shipping_only_gross),
                        "discounts": cents(discounts - shipping_only_gross),
                        "shipping": cents(shipping - shipping_only_ship)},
    },
    "paid_orders_by_payment_status": dict(Counter(o["financial_status"] for o in population)),
    "partially_paid_orders_included": {
        "orders": partially_paid_rows,
        "if_left_out": {"gross_sales": cents(gross - partially_paid_gross),
                        "discounts": cents(discounts - partially_paid_discounts),
                        "returns": cents(returns - partially_paid_returned),
                        "net_sales": cents(net - partially_paid_net),
                        "returns_second_reading": cents(returns_second - partially_paid_returned_second),
                        "net_sales_second_reading": cents(net_second - partially_paid_net_second)},
    },
    "returns": return_rows,
    "returns_readings": {"key": {"returns": answer["returns"], "net_sales": answer["net_sales"]},
                         "second": {"returns": second_reading["returns"], "net_sales": second_reading["net_sales"]}},
}
print(json.dumps({"answer": answer, "also_accept": also_accept}, indent=1))
print(json.dumps(check_figures, indent=1), file=sys.stderr)
