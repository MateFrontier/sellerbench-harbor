# Solution note: d1041_disputes_quarter

Family: disputes_quarter (finance). Draw: adversarial.

## Answer

- `disputes_opened`: 38
- `disputes_lost`: 29
- `lost_cost`: 2757.45
- `disputes_still_open`: 0
- `still_open_amount`: 0.0
- `refunded_before_dispute`: 2
- `refunded_before_dispute_cost`: 284.66

## What moves the answer

- **dispute_fee** moves `lost_cost` from 2757.45 (true) to 2322.45 (if believed), `refunded_before_dispute_cost` from 284.66 (true) to 254.66 (if believed)

The answer key is computed by the generator from what really happened in this store (storesim21/families.py and families_ledger.py); the trap-blind answer believes every record.
