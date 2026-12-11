# Solution note: d1041_payout_reconciliation

Family: payout_reconciliation (finance). Draw: adversarial.

## Answer

- `deposited`: 201716.55
- `card_sales_from_month_orders`: 135404.74
- `card_sales_from_earlier_orders`: 77789.83
- `processing_fees`: 7130.65
- `refunds`: 3113.26
- `chargebacks`: 1234.11

## What moves the answer

- **store_time** moves `card_sales_from_month_orders` from 135404.74 (true) to 136235.13 (if believed), `card_sales_from_earlier_orders` from 77789.83 (true) to 76959.44 (if believed)
- **failed_payout** moves `card_sales_from_earlier_orders` from 77789.83 (true) to 31451.94 (if believed), `processing_fees` from 7130.65 (true) to 5584.69 (if believed), `refunds` from 3113.26 (true) to 2659.49 (if believed), `chargebacks` from 1234.11 (true) to 1042.66 (if believed)
- **payout_month** moves `card_sales_from_month_orders` from 135404.74 (true) to 213194.57 (if believed), `card_sales_from_earlier_orders` from 77789.83 (true) to 0.0 (if believed)
- **dispute_fee** moves `chargebacks` from 1234.11 (true) to 1024.11 (if believed)

The answer key is computed by the generator from what really happened in this store (storesim21/families.py and families_ledger.py); the trap-blind answer believes every record.
