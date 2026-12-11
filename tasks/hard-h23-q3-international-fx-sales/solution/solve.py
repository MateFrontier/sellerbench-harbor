"""h23 solver: international orders of Q3 2026 by destination country, as charged at checkout, from the pack only.

    venv/bin/python questions/h23/key/solve.py          # prints the answer JSON
    venv/bin/python questions/h23/key/solve.py --detail # also prints the check figures
"""

from __future__ import annotations

import collections
import csv
import json
import pathlib
import sys
from decimal import ROUND_HALF_UP, Decimal

PACK = pathlib.Path(__file__).resolve().parents[1] / "pack"
START, END = "2026-07-01T00:00:00Z", "2026-10-01T00:00:00Z"   # placed 1 July to 30 September 2026, UTC
GROUPS = {"GB": "uk", "AU": "au", "CA": "ca"}                   # every other country is "row"
CENT = Decimal("0.01")


def read(name):
    with open(PACK / f"{name}.csv", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def money(value):
    return Decimal(value) if value not in ("", None) else Decimal(0)


def main():
    orders = read("orders")
    line_tax = collections.defaultdict(Decimal)
    line_rates = collections.defaultdict(set)
    for x in read("line_tax_lines"):
        line_tax[x["order_id"]] += money(x["amount"])
        line_rates[x["order_id"]].add(x["rate"])
    ship = collections.defaultdict(Decimal)
    for s in read("shipping_lines"):
        ship[s["order_id"]] += money(s["discounted_price"])
    collected = collections.defaultdict(Decimal)
    for t in read("transactions"):
        if t["kind"] in ("SALE", "CAPTURE") and t["status"] == "SUCCESS":
            collected[t["order_id"]] += money(t["amount"])
    # Marketplace orders: the sales channel books a sale when it copies the order into the store, whether or not the
    # buyer has paid. The marketplace's own cancellation code, written on the refund record, says when an order was
    # cancelled while still unpaid ("..._unpaid_canceled_...", against "..._to_ship_canceled_..." for paid orders
    # cancelled before shipping).
    cancelled_unpaid = {r["order_id"] for r in read("refunds") if "unpaid_canceled" in (r["note"] or "")}
    fx = {r["date"]: r for r in read("fx_rates")}

    out = {g: {"orders": 0, "merch": Decimal(0), "taxes": Decimal(0)} for g in ("uk", "au", "ca", "row")}
    check = collections.Counter()
    edited_orders, never_paid = [], []
    for o in orders:
        # 1. Scope: real orders placed in the quarter (the order date is processed_at; created_at is when the record
        #    was written, which for marketplace orders is up to an hour later), shipped to an address outside the US.
        if o["test"] == "true" or not (START <= o["processed_at"] < END):
            continue
        cc = o["shipping_country_code"]
        if not cc or cc == "US":
            continue
        # 2. Only orders on which the customer was charged something at checkout (free samples, gifts and
        #    no-charge replacements are not sales). original_total_price is the order total at checkout.
        if money(o["original_total_price"]) <= 0:
            check["free_orders_left_out"] += 1
            continue
        # 3. Side rule: leave out orders for which no payment was ever collected: no successful sale or capture
        #    (card authorisations that were voided), or a marketplace order the marketplace cancelled as unpaid.
        if collected[o["order_id"]] <= 0 or o["order_id"] in cancelled_unpaid:
            never_paid.append(o["name"])
            continue
        # 4. Amounts as charged at checkout, in the currency the row is recorded in.
        sub, tax, total, orig = (money(o[k]) for k in ("subtotal_price", "total_tax", "total_price", "original_total_price"))
        included = o["taxes_included"] == "true"
        duties = total - sub - ship[o["order_id"]] - (0 if included else tax) - money(o["total_tip_received"])
        assert abs(duties) < CENT or total != orig, f"unexpected duties on {o['name']}: {duties}"
        if total == orig:
            merch = sub - (line_tax[o["order_id"]] if included else 0)
            taxes = tax + duties   # duties are zero on every order in scope (checked above)
        else:
            # Edited after checkout: the record's subtotal and tax are the edited ones. The edit only took money off
            # the products (shipping unchanged), so the products were charged subtotal + (original - total) at
            # checkout, with the order's single VAT rate included in that price.
            assert included and len(line_rates[o["order_id"]]) == 1, o["name"]
            rate = Decimal(next(iter(line_rates[o["order_id"]])))
            gross = sub + (orig - total)
            taxes = (gross * rate / (1 + rate)).quantize(CENT, ROUND_HALF_UP)
            merch = gross - taxes
            edited_orders.append({"name": o["name"], "checkout_products_gross": str(gross), "checkout_vat": str(taxes),
                                  "record_subtotal": str(sub), "record_tax": str(tax)})
        # 5. US dollars: the row's own USD amounts; rows recorded in another currency at that day's table rate.
        ccy = o["amounts_currency_code"]
        rate_usd = Decimal(1) if ccy == "USD" else Decimal(fx[o["processed_at"][:10]][f"{ccy.lower()}_to_usd"])
        if ccy != "USD":
            check[f"orders_recorded_in_{ccy}"] += 1
        g = GROUPS.get(cc, "row")
        out[g]["orders"] += 1
        out[g]["merch"] += merch * rate_usd
        out[g]["taxes"] += taxes * rate_usd

    answer = {}
    for g in ("uk", "au", "ca", "row"):
        answer[f"orders_{g}"] = out[g]["orders"]
        answer[f"merchandise_sales_{g}_usd"] = float(out[g]["merch"].quantize(CENT, ROUND_HALF_UP))
        answer[f"taxes_and_duties_{g}_usd"] = float(out[g]["taxes"].quantize(CENT, ROUND_HALF_UP))
    print(json.dumps(answer, indent=1))
    if "--detail" in sys.argv:
        print(json.dumps({"never_paid_left_out": never_paid, "edited_after_checkout": edited_orders,
                          "unrounded": {g: {k: str(v) for k, v in d.items()} for g, d in out.items()}, **check}, indent=1))


if __name__ == "__main__":
    main()
