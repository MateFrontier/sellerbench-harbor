"""h06 answer key, computed from the pack files only.

    venv/bin/python questions/h06/key/solve.py            # prints the answer JSON
    venv/bin/python questions/h06/key/solve.py --checks   # also prints the evidence and check figures

Question (targeted-round wording): for every order created 16-22 August 2026 (UTC), the store credit the returns
portal issued, counted once each, at the amount recorded when it was issued (credit the team gave by refunding an
order straight to store credit outside the portal, exchange value and refunds of a payment are left out). Report
the total, the number of separate credits, the number of orders, the part issued on or before 31 August 2026
(UTC), the part given for returns we later also refunded in full in money, and, taking for each credit the return
request it was issued for, the part for requests submitted more than 720 hours after the order and the number of
credits issued more than 336 hours after their request; and the total as a percentage of what was actually paid
for the credited orders at checkout (gift cards, store credit and instalment plans count in full).
"""

from __future__ import annotations

import datetime as dt
import json
import pathlib
import re
import sys
from decimal import ROUND_HALF_UP, Decimal

import pandas as pd

PACK = pathlib.Path(__file__).resolve().parents[1] / "pack"
WINDOW = ("2026-08-16T00:00:00Z", "2026-08-23T00:00:00Z")        # orders created 16-22 August (UTC)
CUTOFF_UTC = dt.datetime(2026, 9, 1)                              # issued on or before 31 August (UTC)

# Rule 1. The returns portal writes every credit it issues into the order note, one block per event:
#     <time>
#     [AfterShip Returns] RMA #<return id>
#     Store credit issued via Rise.ai
#     Total amount $<amount>
# Amounts can carry a thousands separator ($1,521.55). Credit is in no other table.
# Left out (rule 3): the store-credit app's own note for a team member refunding an order to store credit
# ("Rise.ai refund - <reason> ||| ... Amount: $X ... Refund Date: ..."), exchange value inside an exchange block
# ("Pre-discount Credit: $X USD"), warranty claims resolved in credit (no amount is written), and REFUND
# transactions (including those on the gift_card gateway).
PORTAL_CREDIT = re.compile(
    r"(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)[ \t]*\n\[AfterShip Returns\] RMA #(\w+)[ \t]*\n"
    r"Store credit issued via Rise\.ai[ \t]*\nTotal amount \$([\d,]+\.\d\d)")
STAFF_CREDIT = re.compile(
    r"Rise\.ai refund - ([^|\n]*?) \|\|\| (.*?)\nAmount: \$([\d,]+\.\d\d)\nLoyalty Card Code: [^\n]*\n"
    r"Refund Date: ([A-Z][a-z]{2} \d{1,2}, \d{4})", re.S)

# Rule 4. The portal writes its times without a zone, four hours behind UTC. Every one of its credits has a
# $0.00 refund record on the same order created within seconds of (note time + 4 h); checked below for every
# credit, and the script stops if one does not line up.
PORTAL_OFFSET = dt.timedelta(hours=4)

# Rule 5. Money refunds: successful REFUND transactions on a gateway that pays money back (not gift_card, which
# reloads a gift card, and not manual, which reverses a payment that was never collected).
NOT_MONEY = {"gift_card", "manual"}

# Rules 7-9. When the customer started each return, and the two time tests the question asks for.
RETURN_STARTED = re.compile(
    r"(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)[ \t]*\n\[AfterShip Returns\] RMA #(\w+)[ \t]*\nReturn request submitted")
LATE_RETURN = dt.timedelta(days=30)                              # 720 hours after the order was placed
SLOW_CREDIT = dt.timedelta(days=14)                              # 336 hours after the return was started


REQUEST_ITEMS = re.compile(
    r"(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)[ \t]*\n\[AfterShip Returns\] RMA #(\w+)[ \t]*\nReturn request submitted[ \t]*\n"
    r"Includes items: ([^\n]*)")


def first_listing(note: str, return_id: str, own_start: dt.datetime) -> dt.datetime:
    """Earliest request on the order that listed any item of this return's request (the reading the wording closes)."""
    requests = [(dt.datetime.strptime(t, "%Y-%m-%d %H:%M:%S") + PORTAL_OFFSET, rid, {i.strip() for i in items.split(",")})
                for t, rid, items in REQUEST_ITEMS.findall(note)]
    mine = set().union(*[items for _, rid, items in requests if rid == return_id])
    return min([own_start] + [t for t, rid, items in requests if rid != return_id and items & mine])


def money(text: str) -> Decimal:
    return Decimal(text.replace(",", ""))


def utc(ts: str) -> dt.datetime:
    return dt.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")


def solve(checks: bool = False):
    orders = pd.read_csv(PACK / "orders.csv", dtype=str, keep_default_na=False)
    refunds = pd.read_csv(PACK / "refunds.csv", dtype=str, keep_default_na=False)
    tx = pd.read_csv(PACK / "transactions.csv", dtype=str, keep_default_na=False)
    cohort = orders[(orders.created_at >= WINDOW[0]) & (orders.created_at < WINDOW[1])]
    refunds_by_order = {k: g for k, g in refunds.groupby("order_id")}
    money_refunds = tx[(tx.kind == "REFUND") & (tx.status == "SUCCESS") & ~tx.gateway.isin(NOT_MONEY)]
    money_by_order = {k: g for k, g in money_refunds.groupby("order_id")}

    credits, lines_as_written, gaps, staff = [], 0, [], []
    for _, order in cohort.iterrows():
        zero_refunds = []
        if order.order_id in refunds_by_order:
            g = refunds_by_order[order.order_id]
            zero_refunds = [utc(t) for t, a in zip(g.created_at, g.amount) if Decimal(a) == 0]
        later_money = []
        if order.order_id in money_by_order:
            g = money_by_order[order.order_id]
            later_money = [(utc(t), Decimal(a)) for t, a in zip(g.created_at, g.amount)]

        # Rule 7. The return request a credit was issued for is the "Return request submitted" block with the same
        # return id (same clock as the credit blocks, so + 4 h gives UTC). Repeated request blocks carry the same
        # time. An earlier request on the same order that listed the same item is a different request (the
        # question says "the return request it was issued for"); see the alternative reading in --checks.
        started = {}
        for match in RETURN_STARTED.finditer(order.note):
            t = dt.datetime.strptime(match.group(1), "%Y-%m-%d %H:%M:%S") + PORTAL_OFFSET
            started[match.group(2)] = min(t, started.get(match.group(2), t))
        placed = utc(order.created_at)

        # Rule 2. The same credit can be written into the note more than once (the block repeated: same time, same
        # return id, same amount). It is one credit: keep the first copy of each.
        seen = set()
        for match in PORTAL_CREDIT.finditer(order.note):
            lines_as_written += 1
            key = match.groups()
            if key in seen:
                continue
            seen.add(key)
            when = dt.datetime.strptime(match.group(1), "%Y-%m-%d %H:%M:%S") + PORTAL_OFFSET
            amount = money(match.group(3))
            gaps.append(min((abs((z - when).total_seconds()) for z in zero_refunds), default=None))
            # Rule 6. Paid twice: after the credit, a money refund of the same amount went back to the customer
            # on the same order (the return refunded in full in money as well).
            paid_twice = any(t > when and a == amount for t, a in later_money)
            start = started[match.group(2)]                 # every portal credit has a request block (asserted)
            credits.append({"order": order["name"], "return_id": match.group(2), "issued_utc": when,
                            "amount": amount, "written_as": match.group(1), "paid_twice": paid_twice,
                            # Rule 8. Late request: submitted more than 30 x 24 h after the order was placed (UTC).
                            "late_return": start - placed > LATE_RETURN,
                            # Rule 9. Slow credit: issued more than 14 x 24 h after its request was submitted.
                            "slow_credit": when - start > SLOW_CREDIT,
                            "start_utc": start, "placed_utc": placed,
                            # Alternative reading closed by the wording: count from the first request on the
                            # order that listed any of the same items.
                            "first_listing_utc": first_listing(order.note, match.group(2), start)})
        for match in STAFF_CREDIT.finditer(order.note):
            staff.append({"order": order["name"], "amount": money(match.group(3)), "date": match.group(4)})

    unmatched = [g for g in gaps if g is None or g > 10]
    assert not unmatched, f"portal credits without a $0.00 refund record at +4 h: {len(unmatched)}"

    total = sum((c["amount"] for c in credits), Decimal("0"))
    by_order = {}
    for c in credits:
        by_order[c["order"]] = by_order.get(c["order"], Decimal("0")) + c["amount"]
    in_august = sum((c["amount"] for c in credits if c["issued_utc"] < CUTOFF_UTC), Decimal("0"))
    twice = sum((c["amount"] for c in credits if c["paid_twice"]), Decimal("0"))
    late = sum((c["amount"] for c in credits if c["late_return"]), Decimal("0"))

    # Rule 10. What was actually paid for the credited orders at checkout, tax and shipping included, gift cards,
    # store credit and instalment plans in full: the successful SALE and CAPTURE transactions taken within an hour
    # of the order being created (later charges, such as an exchange's extra payment, are not checkout), on every
    # gateway except manual. On the credited orders the only manual entries are on two replacement orders our
    # team made from drafts for an earlier lost parcel (notes "RP LIT OO K4539267US" and "RP for LIT // OO
    # K4528210US"): the order is booked as paid in full by a hand entry at the second it was created, but no money
    # came in. The standard fields count those entries as paid (original_total_price, financial_status PAID,
    # net_payment, the SALE records), which gives 76,679.55 instead of 76,107.41.
    credited = cohort[cohort.name.isin([k for k, v in by_order.items() if v > 0])]
    ok_tx = tx[(tx.status == "SUCCESS") & tx.kind.isin(["SALE", "CAPTURE"])]
    paid, hand_entries, pay_mismatch = Decimal("0"), [], []
    for _, o in credited.iterrows():
        placed = utc(o.created_at)
        g = ok_tx[ok_tx.order_id == o.order_id]
        first_hour = [(gw, Decimal(a)) for gw, a, t in zip(g.gateway, g.amount, g.created_at)
                      if (utc(t) - placed).total_seconds() < 3600]
        # Evidence that the standard field is "the payments at checkout, hand entries included": on every credited
        # order original_total_price equals all payments in the first hour.
        if sum((a for _, a in first_hour), Decimal("0")) != Decimal(o.original_total_price):
            pay_mismatch.append(o["name"])
        paid += sum((a for gw, a in first_hour if gw != "manual"), Decimal("0"))
        for gw, a in first_hour:
            if gw == "manual":
                hand_entries.append({"order": o["name"], "amount": a, "source": o.source_name,
                                     "tags": o.tags, "note_head": o.note.split("\n")[0]})
    assert not pay_mismatch, f"original total differs from payments at checkout: {pay_mismatch}"
    # Every hand entry left out must be a staff-made replacement for an earlier order (draft, note names the
    # original order "OO", replacement/lost-in-transit tag); stop if one is anything else.
    for h in hand_entries:
        assert h["source"] == "shopify_draft_order" and " OO " in f' {h["note_head"]} ' and \
            re.search(r"(?i)lost in transit|replacement", h["tags"]), h
    pct = (total / paid * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    checkout_value = sum((Decimal(v) for v in credited.original_total_price), Decimal("0"))

    answer = {
        "store_credit_total": float(total),
        "credits": len(credits),
        "orders": sum(1 for v in by_order.values() if v > 0),
        "issued_by_aug_31": float(in_august),
        "credit_later_refunded_in_money": float(twice),
        "credit_for_returns_started_after_30_days": float(late),
        "credits_issued_after_14_days": sum(1 for c in credits if c["slow_credit"]),
        "credit_pct_of_amount_paid": float(pct),
    }
    if not checks:
        return answer, None

    boundary = [c for c in credits if c["issued_utc"] >= CUTOFF_UTC and
                dt.datetime.strptime(c["written_as"], "%Y-%m-%d %H:%M:%S") < CUTOFF_UTC]
    extra = {
        "cohort_orders": len(cohort),
        "portal_lines_as_written": lines_as_written,
        "duplicate_lines_removed": lines_as_written - len(credits),
        "portal_credits_matched_to_a_zero_refund_at_plus_4h": sum(1 for g in gaps if g is not None and g <= 10),
        "max_seconds_from_zero_refund_at_plus_4h": max(gaps),
        "issued_after_aug_31_utc": float(total - in_august),
        "written_on_aug_31_but_issued_sep_1_utc": [
            {"order": c["order"], "note_time": c["written_as"], "utc": c["issued_utc"].isoformat(), "amount": float(c["amount"])}
            for c in boundary],
        "paid_twice_credits": [{"order": c["order"], "return_id": c["return_id"], "amount": float(c["amount"])}
                               for c in credits if c["paid_twice"]],
        "late_return_credits": len([c for c in credits if c["late_return"]]),
        "late_returns_within_4h_of_the_limit": [
            {"order": c["order"], "return_id": c["return_id"], "amount": float(c["amount"]),
             "hours_after_order": round((c["start_utc"] - c["placed_utc"]).total_seconds() / 3600, 3)}
            for c in credits if abs((c["start_utc"] - c["placed_utc"]) - LATE_RETURN) <= dt.timedelta(hours=4)],
        "slow_credits_amount": float(sum((c["amount"] for c in credits if c["slow_credit"]), Decimal("0"))),
        "actually_paid_at_checkout_for_credited_orders": float(paid),
        "hand_entries_left_out_(no_money_came_in)": [
            {"order": h["order"], "amount": float(h["amount"]), "note_starts": h["note_head"]} for h in hand_entries],
        "original_total_price_of_credited_orders_(standard_field,_hand_entries_included)": float(checkout_value),
        "total_price_of_credited_orders_(grew_after_checkout)": float(sum((Decimal(v) for v in credited.total_price), Decimal("0"))),
        "credited_orders_where_total_price_grew_after_checkout": int((credited.total_price.astype(float) != credited.original_total_price.astype(float)).sum()),
        "credit_pct_unrounded": float(total / paid * 100),
        "credit_pct_on_the_standard_field_(wrong)": float((total / checkout_value * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
        "closed_reading_count_from_the_first_request_listing_the_same_item": {
            "credit_for_returns_started_after_30_days": float(sum((c["amount"] for c in credits
                                                                   if c["first_listing_utc"] - c["placed_utc"] > LATE_RETURN), Decimal("0"))),
            "credits_issued_after_14_days": sum(1 for c in credits if c["issued_utc"] - c["first_listing_utc"] > SLOW_CREDIT),
            "credits_that_move": [
                {"order": c["order"], "return_id": c["return_id"], "amount": float(c["amount"]),
                 "own_request_utc": c["start_utc"].isoformat(), "earlier_request_utc": c["first_listing_utc"].isoformat()}
                for c in credits
                if (c["first_listing_utc"] - c["placed_utc"] > LATE_RETURN) != c["late_return"]
                or (c["issued_utc"] - c["first_listing_utc"] > SLOW_CREDIT) != c["slow_credit"]]},
        "slow_credits_within_12h_of_the_limit": [
            {"order": c["order"], "hours_waited": round((c["issued_utc"] - c["start_utc"]).total_seconds() / 3600, 2)}
            for c in credits if abs((c["issued_utc"] - c["start_utc"]) - SLOW_CREDIT) <= dt.timedelta(hours=12)],
        "amounts_with_thousands_separator": sum(1 for _, o in cohort.iterrows() for x in PORTAL_CREDIT.finditer(o.note)
                                                if "," in x.group(3)),
        "left_out_staff_refunds_to_store_credit": {"credits": len(staff), "orders": len({s["order"] for s in staff}),
                                                   "amount": float(sum((s["amount"] for s in staff), Decimal("0")))},
        "credits_by_order": {k: float(v) for k, v in sorted(by_order.items())},
    }
    return answer, extra


if __name__ == "__main__":
    answer, extra = solve("--checks" in sys.argv)
    print(json.dumps(answer, indent=1))
    if extra:
        print(json.dumps({k: v for k, v in extra.items() if k != "credits_by_order"}, indent=1, default=str))
