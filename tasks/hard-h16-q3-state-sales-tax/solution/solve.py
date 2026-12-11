"""h16 (round 3): third-quarter sales tax by state, from the pack files only. Prints the answer as JSON.

Run from anywhere:  venv/bin/python questions/h16/key/solve.py
"""

from __future__ import annotations

import json
import pathlib
import re
from decimal import Decimal, ROUND_HALF_UP

import pandas as pd

PACK = pathlib.Path(__file__).resolve().parents[1] / "pack"
TZ = "America/New_York"
STATES = ["NY", "NC", "NJ", "IL", "GA", "FL", "MA", "VA", "OH", "NE", "CT", "NV"]

orders = pd.read_csv(PACK / "orders.csv", dtype=str, keep_default_na=False)
tx = pd.read_csv(PACK / "transactions.csv", dtype=str, keep_default_na=False)
tax_lines = pd.read_csv(PACK / "order_tax_lines.csv", dtype=str, keep_default_na=False)
tx["gw"] = tx.gateway.str.strip()

# Rule 1. Orders placed in the quarter, on Eastern time (created_at; processed_at never differs by more than seconds).
placed = pd.to_datetime(orders.created_at, utc=True).dt.tz_convert(TZ)
q3 = orders[(placed >= pd.Timestamp("2026-07-01", tz=TZ)) & (placed < pd.Timestamp("2026-10-01", tz=TZ))].copy()

# Rule 2. "As things stand today, after taking off tax refunded since" = the order's current total tax. Every refund in
# the quarter's orders is itemised, so the current tax drops by the refunded lines' tax (checked: full refunds go to 0).
q3["tax_now"] = q3.current_total_tax.replace("", "0").map(Decimal)

# Rule 3. Leave out orders we were never paid for. "Paid" means money (card, PayPal, bank transfer, the courier's
# cash-on-delivery deposit) or store credit reached us at least in part. The store records two kinds of hand "payment"
# that bring nothing in, and the order then reads PAID (or REFUNDED) all the same:
#   - "Reposicion": free replacement shipments (in the quarter ORD85107 MA, ORD85620 NJ, ORD85657 GA carry tax);
#   - "Orden Devuelta": cash-on-delivery orders the customer did not take; staff close them with a "payment" and an
#     equal "refund" minutes apart, except ORD85729 (CT), never reversed, which still reads PAID with its tax.
# Orders still awaiting payment (PENDING, nothing received) are never-paid too.
MONEY_OR_CREDIT = {"shopify_payments", "paypal", "shop_cash", "Zelle", "UPS Deposit", "GIFT CARD / STORE CREDIT"}
ok = tx[(tx.status == "SUCCESS") & tx.kind.isin(["SALE", "CAPTURE"])]
paid_orders = set(ok[ok.gw.isin(MONEY_OR_CREDIT)].order_id)
assert set(ok.gw) <= MONEY_OR_CREDIT | {"Reposicion", "Orden Devuelta", "Payment Short/Over"}
q3 = q3[q3.order_id.isin(paid_orders)]

# Rule 4. A tax belongs to the state it was charged for: the order's ship-to state. Every state-level tax line names
# that state (checked below); county, city and transit-district taxes sit on the same orders. The billing state differs
# on 8 taxed orders of the quarter and is not the state of the tax.
state_name = {"New York": "NY", "North Carolina": "NC", "New Jersey": "NJ", "Illinois": "IL", "Georgia": "GA",
              "Florida": "FL", "Massachusetts": "MA", "Virginia": "VA", "Ohio": "OH", "Nebraska": "NE",
              "Connecticut": "CT", "Nevada": "NV", "Texas": "TX", "Kentucky": "KY", "Alabama": "AL", "Maryland": "MD",
              "Colorado": "CO"}
state_lines = tax_lines.assign(st=tax_lines.title.map(lambda t: next((v for k, v in state_name.items()
                                                                       if re.match(rf"{k} State", t)), None)))
check = state_lines.dropna(subset=["st"]).merge(orders[["order_id", "shipping_province_code"]], on="order_id")
assert (check.st == check.shipping_province_code).all()

by_state = q3.groupby("shipping_province_code").tax_now.sum()


def cents(x: Decimal) -> float:
    return float(Decimal(x).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


answer = {f"sales_tax_{s.lower()}": cents(by_state.get(s, Decimal(0))) for s in STATES}
answer["sales_tax_other_states"] = cents(by_state[~by_state.index.isin(STATES)].sum())
answer["sales_tax_total"] = cents(by_state.sum())

if __name__ == "__main__":
    print(json.dumps(answer, indent=1))
