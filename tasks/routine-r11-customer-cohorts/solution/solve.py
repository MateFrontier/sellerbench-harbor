"""r11 (R4, new and returning customers, October 2026): compute every graded field from pack/*.csv only.

    python3 key/solve.py [pack_dir]

Business rules (from question.md), in order:
  1. An order's date is when it was placed (processed_at), read in US Central time (America/Chicago).
  2. Cancelled and test orders are left out everywhere (October and earlier).
  3. A paid order is one the customer actually paid for, as things stand now: money really collected on it
     (successful sale or capture). A later refund does not make it unpaid. A payment typed in by hand counts only
     when it is real money: on a gift (influencer gifting, the store's 26free_* free-order tags, free samples, or an
     order that was created at $0) a hand-entered payment is not money.
  4. Customers are customer records; an October sale with no customer record belongs to neither group.
     New = the customer's first paid order is in October; returning = the customer has a paid order placed before
     1 October 2026 (Central) in this export.
  5. Product sales = what the paid October orders charged for products, after discounts, before tax and shipping,
     as charged when the order was placed and paid: later refunds and returns do not come off; package protection is
     not a product; an item added after checkout and never charged is not a sale.
"""
import json
import re
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

PACK = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "pack"
CT = ZoneInfo("America/Chicago")
OCT_START = pd.Timestamp("2026-10-01", tz=CT)
NOV_START = pd.Timestamp("2026-11-01", tz=CT)
CENT = Decimal("0.01")


def D(x) -> Decimal:
    return Decimal(str(x)) if str(x) not in ("", "nan") else Decimal(0)


def read(name):
    return pd.read_csv(PACK / f"{name}.csv", dtype=str, keep_default_na=False)


orders = read("orders")
txns = read("transactions")
lines = read("line_items")
allocs = read("line_discount_allocations")

# --- 1. order date in Central time ------------------------------------------------------------------------------
orders["placed"] = pd.to_datetime(orders.processed_at, utc=True).dt.tz_convert(CT)
orders["in_oct"] = (orders.placed >= OCT_START) & (orders.placed < NOV_START)
orders["before_oct"] = orders.placed < OCT_START

# --- 2./3. paid orders ------------------------------------------------------------------------------------------
def is_gift(o) -> bool:
    tags = [t.strip() for t in o.tags.split("|")] if o.tags else []
    return (any(t == "influencer-gifting" or t.startswith("26free_") or t == "Free sample" for t in tags)
            or D(o.original_total_price) == 0)


gift = {o.order_id: is_gift(o) for o in orders.itertuples()}
collected = defaultdict(Decimal)        # real money collected per order
for t in txns.itertuples():
    if t.status == "SUCCESS" and t.kind in ("SALE", "CAPTURE"):
        if t.gateway == "manual" and gift[t.order_id]:
            continue                    # a hand-entered "payment" on a gift is not money
        collected[t.order_id] += D(t.amount)

orders["collected"] = orders.order_id.map(lambda i: collected[i])
orders["paid"] = (orders.cancelled_at == "") & (orders.test != "true") & (orders.collected > 0)

# --- 5. product sales per order ---------------------------------------------------------------------------------
alloc_sum = defaultdict(Decimal)
for a in allocs.itertuples():
    alloc_sum[a.line_id] += D(a.amount)


NOT_PRODUCT = re.compile(r"package_protection|package protection|free returns|shipping protection|shipping insurance"
                         r"|gift card|\btips?\b")


def is_product(l) -> bool:
    """Package protection / free-returns cover, shipping insurance, gift cards and tips are not products."""
    return not NOT_PRODUCT.search(f"{l.title} {l.product_type}".lower())


product_net = defaultdict(Decimal)
for l in lines.itertuples():
    if is_product(l):
        product_net[l.order_id] += D(l.original_total) - alloc_sum[l.line_id]


def product_sales(o) -> Decimal:
    ps = product_net[o.order_id]
    total, original, current = D(o.total_price), D(o.original_total_price), D(o.current_total_price)
    # Items added after checkout that were never charged: the order total grew by an edit, but the money collected
    # equals the order as placed and the added items were taken off again (current total back to the placed total).
    if total > original and o.collected == original and current == original and D(o.total_refunded) == 0:
        ps -= total - original      # the added value (product only: no tax or shipping was added on these edits)
    return ps


orders["product_sales"] = [product_sales(o) for o in orders.itertuples()]

# --- 4. groups --------------------------------------------------------------------------------------------------
oct_paid = orders[orders.in_oct & orders.paid]
with_customer = oct_paid[oct_paid.customer_id != ""]
no_customer = oct_paid[oct_paid.customer_id == ""]
earlier_payers = set(orders[orders.before_oct & orders.paid & (orders.customer_id != "")].customer_id)

new_c, ret_c = set(), set()
new_sales, ret_sales = Decimal(0), Decimal(0)
for o in with_customer.itertuples():
    if o.customer_id in earlier_payers:
        ret_c.add(o.customer_id)
        ret_sales += o.product_sales
    else:
        new_c.add(o.customer_id)
        new_sales += o.product_sales

answer = {
    "new_customers": len(new_c),
    "returning_customers": len(ret_c),
    "new_customer_product_sales": float(new_sales.quantize(CENT)),
    "returning_customer_product_sales": float(ret_sales.quantize(CENT)),
}
checks = {
    "october_orders_all": int(orders.in_oct.sum()),
    "october_paid_orders": int(len(oct_paid)),
    "october_paid_orders_with_customer": int(len(with_customer)),
    "october_paid_orders_no_customer": int(len(no_customer)),
    "october_no_customer_product_sales": float(sum(no_customer.product_sales, Decimal(0)).quantize(CENT)),
    "new_customer_orders": int(with_customer.customer_id.isin(new_c).sum()),
    "returning_customer_orders": int(with_customer.customer_id.isin(ret_c).sum()),
    "all_october_paid_product_sales": float(sum(oct_paid.product_sales, Decimal(0)).quantize(CENT)),
}
if __name__ == "__main__":
    print(json.dumps({"answer": answer, "check_figures": checks}, indent=1))
