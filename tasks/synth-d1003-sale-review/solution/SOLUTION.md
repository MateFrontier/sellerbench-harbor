# Solution note: d1003_sale_review

Family: sale_review (operations). Draw: adversarial.

## Answer

- `units_moisturizers`: 594
- `units_serums`: 571
- `units_cleansers`: 418
- `units_no_product_type`: 260
- `units_sun_care`: 279
- `units_kits`: 69
- `sales_moisturizers`: 31052.57
- `sales_serums`: 27402.73
- `sales_cleansers`: 10611.98
- `sales_no_product_type`: 9302.41
- `sales_sun_care`: 7880.25
- `sales_kits`: 5961.6

## What moves the answer

- **set_pieces** moves `units_kits` from 69 (true) to 207 (if believed)
  Orders in this store that carry it (first 12): #NW8881, #NW8906, #NW8915, #NW8918, #NW8963, #NW8976, #NW8998, #NW9039, #NW9063, #NW9067, #NW9092, #NW9115
- **store_time** moves `units_moisturizers` from 594 (true) to 588 (if believed), `units_no_product_type` from 260 (true) to 258 (if believed), `units_sun_care` from 279 (true) to 274 (if believed), `sales_moisturizers` from 31052.57 (true) to 30775.29 (if believed), `sales_serums` from 27402.73 (true) to 27431.45 (if believed), `sales_cleansers` from 10611.98 (true) to 10641.75 (if believed), `sales_no_product_type` from 9302.41 (true) to 9252.8 (if believed), `sales_sun_care` from 7880.25 (true) to 7726.85 (if believed)
- **no_feed** moves `units_moisturizers` from 594 (true) to 593 (if believed), `units_serums` from 571 (true) to 568 (if believed), `units_sun_care` from 279 (true) to 278 (if believed), `sales_moisturizers` from 31052.57 (true) to 30993.37 (if believed), `sales_serums` from 27402.73 (true) to 27281.14 (if believed), `sales_sun_care` from 7880.25 (true) to 7846.65 (if believed)
  Orders in this store that carry it (first 12): #NW8885, #NW9050, #NW9106, #NW9185, #NW9327, #NW9712, #NW9818, #NW9946, #NW10030, #NW10107, #NW10794, #NW10859
- **paid_status** moves `units_moisturizers` from 594 (true) to 607 (if believed), `units_serums` from 571 (true) to 585 (if believed), `units_cleansers` from 418 (true) to 436 (if believed), `units_no_product_type` from 260 (true) to 267 (if believed), `units_sun_care` from 279 (true) to 288 (if believed)
  Orders in this store that carry it (first 12): #NW8996, #NW9004, #NW9024, #NW9087, #NW9100, #NW9123, #NW9247, #NW9322, #NW9336, #NW9355, #NW9421, #NW9422

The answer key is computed by the generator from what really happened in this store (storesim21/families.py and families_ledger.py); the trap-blind answer believes every record.
