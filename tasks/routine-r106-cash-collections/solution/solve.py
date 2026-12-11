"""r106 (R7, money collected in October 2026): compute every graded field from pack/*.csv only.

Usage: venv/bin/python key/solve.py [--explain]   (prints the answer as JSON; --explain prints the working to stderr)

Rules, in the order applied (each is a business rule stated in question.md):
1. October 2026 in the store's own time zone, US Eastern (America/New_York; EDT, UTC-4, all month). A movement of money
   counts in the month it actually happened: the transaction's processed time, not the order's date.
2. Money collected = successful sales and successful captures. Card approvals (authorizations) are not money until they
   are captured, and only the captured amount counts; declined, failed or errored attempts and voids never count.
3. Gift cards, store credit and Shop Cash spent at checkout are not money collected from the customer (money paid FOR a
   gift card is ordinary money and counts when the gift card is bought), and refunds put back onto them are not money
   paid back.
4. Card processor = Shopify Payments. Other payment providers = every other service that took the customer's money
   (PayPal, Stripe, Afterpay, TikTok Shop, and the former subscription app that charged subscribers itself and records
   its payments with no gateway name). Recorded by hand = payments the store's team entered themselves (gateway
   "manual"); one counts only if the order shows the customer really paid. A refund the team entered by hand counts
   only if money really went back.
5. Test payments are never money; orders placed as tests or later cancelled count for whatever real money moved.
6. Refunds paid back = successful refund transactions in October to a money payment method. Net = collected - refunds.
"""
import json
import pathlib
import re
import sys
from decimal import Decimal

import pandas as pd

PACK = pathlib.Path(__file__).resolve().parents[1] / "pack"
TZ = "America/New_York"
START, END = pd.Timestamp("2026-10-01", tz=TZ), pd.Timestamp("2026-11-01", tz=TZ)
CARD_PROCESSOR = {"shopify_payments"}
NOT_MONEY = {"gift_card", "shopify_store_credit", "shop_cash"}   # rule 3
BY_HAND = {"manual"}                                             # rule 4
EXPLAIN = "--explain" in sys.argv


def say(*args):
    if EXPLAIN:
        print(*args, file=sys.stderr)


def money(series) -> Decimal:
    return sum((Decimal(x) for x in series), Decimal("0"))


def cents(value: Decimal) -> float:
    return float(value.quantize(Decimal("0.01")))


orders = pd.read_csv(PACK / "orders.csv", dtype=str, keep_default_na=False)
tx = pd.read_csv(PACK / "transactions.csv", dtype=str, keep_default_na=False)
tx = tx.merge(orders[["order_id", "name", "test", "note", "tags", "cancelled_at", "source_name", "financial_status",
                      "total_price", "original_total_price", "edited"]], on="order_id", how="left")
tx["when"] = pd.to_datetime(tx["processed_at"], utc=True).dt.tz_convert(TZ)

# Rule 1: October in US Eastern time, by when the money moved.
october = tx[(tx["when"] >= START) & (tx["when"] < END)].copy()
# Rule 5: test-mode payments are not money (none in this store: every order has test=false; kept for completeness).
october = october[october["test"] != "true"]
ok = october["status"] == "SUCCESS"

# Rule 2: collected = successful SALE and CAPTURE; Rule 3: not gift card / store credit / Shop Cash.
collected = october[ok & october["kind"].isin(["SALE", "CAPTURE"]) & ~october["gateway"].isin(NOT_MONEY)]
refunds = october[ok & (october["kind"] == "REFUND") & ~october["gateway"].isin(NOT_MONEY)]

# Rule 4, payments typed in by staff: keep one only where the order shows the customer really paid. Look at every
# hand-entered October payment and the evidence on its order.
PAID_EVIDENCE = re.compile(r"(?i)\b(paid by|paid via|paid with|cash|cheque|check #|zelle|venmo|wire|bank transfer|"
                           r"money order|customer paid)\b")
REPLACEMENT = re.compile(r"(?i)lost mail|reship|replacement|return to sender|influencer|missing item|damage")
real_hand_payment_ids = set()
for _, t in collected[collected["gateway"].isin(BY_HAND)].iterrows():
    same_order = tx[tx["order_id"] == t["order_id"]]
    hand_refunds = same_order[(same_order["gateway"].isin(BY_HAND)) & (same_order["kind"] == "REFUND")
                              & (same_order["status"] == "SUCCESS")]
    card_paid = same_order[same_order["kind"].isin(["SALE", "CAPTURE"]) & (same_order["status"] == "SUCCESS")
                           & ~same_order["gateway"].isin(BY_HAND | NOT_MONEY)]
    if PAID_EVIDENCE.search(t["note"]) or PAID_EVIDENCE.search(t["tags"]):
        why, real = "note or tag says the customer paid", True
    elif t["cancelled_at"] and len(hand_refunds):
        why, real = "marked paid, then cancelled and the hand payment reversed by a hand refund", False
    elif REPLACEMENT.search(t["tags"]):
        why, real = "a free replacement or reship marked as paid", False
    elif len(card_paid) and t["edited"] == "true":
        why, real = "balance left by a staff edit after the customer's card payment, marked as paid", False
    else:
        why, real = "nothing on the order shows the customer paid", False
    say(f"hand payment {t['name']} {t['amount']} {t['when']:%Y-%m-%d}: {why} -> {'counts' if real else 'not money'}")
    if real:
        real_hand_payment_ids.add(t["transaction_id"])

hand_mask = collected["gateway"].isin(BY_HAND)
collected = collected[~hand_mask | collected["transaction_id"].isin(real_hand_payment_ids)]

# A refund typed in by staff counts only if money really went back: here only if its order had a real hand payment.
orders_with_real_hand_payment = set(tx[tx["transaction_id"].isin(real_hand_payment_ids)]["order_id"])
hand_refund_mask = refunds["gateway"].isin(BY_HAND)
for _, t in refunds[hand_refund_mask].iterrows():
    counts = t["order_id"] in orders_with_real_hand_payment
    say(f"hand refund {t['name']} {t['amount']}: {'counts' if counts else 'reverses a hand payment that was not money'}")
refunds = refunds[~hand_refund_mask | refunds["order_id"].isin(orders_with_real_hand_payment)]

# Rule 4: split by who took the money.
card = money(collected[collected["gateway"].isin(CARD_PROCESSOR)]["amount"])
hand = money(collected[collected["gateway"].isin(BY_HAND)]["amount"])
other = money(collected[~collected["gateway"].isin(CARD_PROCESSOR | BY_HAND)]["amount"])
total = card + other + hand
paid_back = money(refunds["amount"])

say("collected by gateway:", collected.groupby("gateway")["amount"].apply(lambda s: cents(money(s))).to_dict())
say("refunds by gateway:", refunds.groupby("gateway")["amount"].apply(lambda s: cents(money(s))).to_dict())

answer = {
    "collected_total": cents(total),
    "collected_card_processor": cents(card),
    "collected_other_providers": cents(other),
    "collected_by_hand": cents(hand),
    "refunds_paid_back": cents(paid_back),
    "net_collected": cents(total - paid_back),
}
print(json.dumps(answer, indent=1))
