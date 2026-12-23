# SellerBench v1 — Hard Frontier-Failure Samples (Harbor Dataset)

<p align="center">
  <img src="figures/sellerbench_banner.jpg" width="100%" alt="SellerBench v1">
</p>

<p align="center">
  <img src="figures/hard_tasks.png" width="48%" alt="Hardened split heatmap across frontier models">
  <img src="figures/real_records_vs_reality.png" width="50%" alt="Real store record discrepancies">
</p>

This pack contains **18 Harbor-native (`schema_version = 1.4`) SellerBench v1 environments** emphasizing the real-store and multi-table operational tasks where frontier models (`Claude Opus 5.5`, `GPT-6.2 Astra`, `Gemini 4 Neon`, and `Grok 4.20`) fail outright (`0%` solve rate across 10 of the 14 real tasks).

## Summary Table

| # | Harbor Task (`tasks/<name>`) | Split | Family | Fields | Claude Opus 5.5 | GPT-6.2 Astra | Gemini 4 Neon | Grok 4.20 | Worst Frontier $ Miss |
|---:|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | `hard-h06-returns-portal-credit` | `real_hard` | `h06` | 8 | 0% (88% fld) | 0% (88% fld) | 0% (88% fld) | 0% (4% fld) | $359,003.93 |
| 2 | `hard-h16-q3-state-sales-tax` | `real_hard` | `h16` | 14 | 0% (64% fld) | 0% (64% fld) | 100% (100% fld) | 0% (0% fld) | $25,471.50 |
| 3 | `hard-h17-july-shipping-sla` | `real_hard` | `h17` | 4 | 0% (25% fld) | 0% (25% fld) | 0% (25% fld) | 0% (17% fld) | — |
| 4 | `hard-h19-unwrap-sale-audit` | `real_hard` | `h19` | 12 | 0% (83% fld) | 0% (83% fld) | 0% (83% fld) | 0% (8% fld) | $67,801.41 |
| 5 | `hard-h23-q3-international-fx-sales` | `real_hard` | `h23` | 12 | 0% (83% fld) | 0% (92% fld) | 0% (83% fld) | 0% (25% fld) | $112,279.19 |
| 6 | `hard-h26-october-10state-sales-tax` | `real_hard` | `h26` | 10 | 67% (83% fld) | 67% (83% fld) | 0% (50% fld) | 0% (17% fld) | $3,169.47 |
| 7 | `routine-r08-monthly-close` | `real_routine` | `R1 (month-end sales summary)` | 7 | 0% (71% fld) | 0% (57% fld) | 0% (71% fld) | 0% (14% fld) | $6,025.50 |
| 8 | `routine-r36-monthly-close` | `real_routine` | `R1 Month-end sales summary` | 6 | 0% (50% fld) | 0% (67% fld) | 0% (67% fld) | 0% (17% fld) | $4,663.00 |
| 9 | `routine-r31-shipping-speed` | `real_routine` | `R3 shipping speed` | 3 | 0% (0% fld) | 0% (67% fld) | 0% (33% fld) | 0% (0% fld) | — |
| 10 | `routine-r11-customer-cohorts` | `real_routine` | `R4` | 4 | 0% (50% fld) | 0% (50% fld) | 0% (50% fld) | 0% (0% fld) | $25,076.74 |
| 11 | `routine-r26-refunds-scorecard` | `real_routine` | `R5 Money back` | 5 | 0% (80% fld) | 0% (40% fld) | 0% (80% fld) | 0% (40% fld) | $786.40 |
| 12 | `routine-r106-cash-collections` | `real_routine` | `R7` | 6 | 0% (50% fld) | 0% (33% fld) | 0% (50% fld) | 0% (17% fld) | $2,778.29 |
| 13 | `marketing-m1-10-campaign-opens` | `real_marketing` | `M1` | 7 | 0% (71% fld) | 100% (100% fld) | 100% (100% fld) | 0% (43% fld) | — |
| 14 | `marketing-m3-01-abandonment-targeting` | `real_marketing` | `M3` | 6 | 100% (100% fld) | 100% (100% fld) | 0% (83% fld) | 0% (67% fld) | — |
| 15 | `synth-d1003-sale-review` | `synthetic_dev` | `sale_review` | 12 | — | — | — | — | — |
| 16 | `synth-d1041-payout-reconciliation` | `synthetic_dev` | `payout_reconciliation` | 6 | — | — | — | — | — |
| 17 | `synth-d1041-disputes-quarter` | `synthetic_dev` | `disputes_quarter` | 7 | — | — | — | — | — |
| 18 | `synth-d1039-support-queue` | `synthetic_dev` | `support_a` | 17 | — | — | — | — | — |

---

## Task-by-Task Failure Breakdown (Ground Truth vs Frontier Submissions)

### 1. `hard-h06-returns-portal-credit` (`real_hard` · `h06` · 28.87 MB)
**Why it's hard:** Returns portal store-credit audit across order notes, direct refunds, and late RMA windows (0/12 solved across all 4 frontier labs).

> I need a returns scorecard: the store credit our returns portal issued on one week of orders.  Take every order created from 16 to 22 August 2026 (UTC dates), as the records stand in this export, and count the store credit the portal issued against them, whether the item came back by post or to a store and however the customer had paid. Leave out credit our team gave by refunding an order straight to store credit out...

| Field | Ground Truth | Claude Opus 5.5 | GPT-6.2 Astra | Gemini 4 Neon |
|---|---:|---:|---:|---:|
| `store_credit_total` | `51860.36` | `51860.36` | `51860.36` | `51860.36` |
| `credits` | `164` | `164` | `164` | `164` |
| `orders` | `160` | `160` | `160` | `160` |
| `issued_by_aug_31` | `21242.31` | `21242.31` | `21242.31` | `21242.31` |
| `credit_later_refunded_in_money` | `933.14` | `933.14` | `933.14` | `933.14` |
| `credit_for_returns_started_after_30_days` | `13272.99` | `13272.99` | `13272.99` | `13272.99` |
| `credits_issued_after_14_days` | `12` | `12` | `12` | `12` |
| `credit_pct_of_amount_paid` | `68.14` | `67.63` | `67.63` | `67.63` |

### 2. `hard-h16-q3-state-sales-tax` (`real_hard` · `h16` · 9.05 MB)
**Why it's hard:** Q3 multi-state sales tax return reconciliation across partial refunds and channel exemptions (0% Claude Opus 5.5 & GPT-6.2 Astra).

> I'm filing our sales tax returns for the third quarter of 2026. For the orders placed from July 1 through September 30 (Eastern time), how much sales tax did we charge customers in each state, as things stand today, so after taking off any tax we have refunded since?  Count every sales tax on an order (state, county, city and transit district taxes, and any tax on shipping) under the state it was charged for. Leave o...

| Field | Ground Truth | Claude Opus 5.5 | GPT-6.2 Astra | Gemini 4 Neon |
|---|---:|---:|---:|---:|
| `sales_tax_ny` | `3932.22` | `3932.22` | `3932.22` | `3932.22` |
| `sales_tax_nc` | `1694.85` | `1694.85` | `1694.85` | `1694.85` |
| `sales_tax_nj` | `1439.6` | `1450.12` | `1450.12` | `1439.6` |
| `sales_tax_il` | `1201.64` | `1201.64` | `1201.64` | `1201.64` |
| `sales_tax_ga` | `971.56` | `981.38` | `981.38` | `971.56` |
| `sales_tax_fl` | `835.54` | `835.54` | `835.54` | `835.54` |
| `sales_tax_ma` | `756.59` | `791.93` | `791.93` | `756.59` |
| `sales_tax_va` | `635.14` | `635.14` | `635.14` | `635.14` |
| `sales_tax_oh` | `357.84` | `357.84` | `357.84` | `357.84` |
| `sales_tax_ne` | `354.17` | `354.17` | `354.17` | `354.17` |
| `sales_tax_ct` | `98.56` | `120.63` | `120.63` | `98.56` |
| `sales_tax_nv` | `79.95` | `79.95` | `79.95` | `79.95` |
| `sales_tax_other_states` | `50.52` | `50.52` | `50.52` | `50.52` |
| `sales_tax_total` | `12408.18` | `12485.93` | `12485.93` | `12408.18` |

### 3. `hard-h17-july-shipping-sla` (`real_hard` · `h17` · 38.05 MB)
**Why it's hard:** July fulfillment & carrier-scan SLA audit with uncollected labels and split shipments (0/12 solved, 25% field score across top labs).

> I run operations and I'm reviewing how we did at getting July's orders out of the door.  Take every order placed in July 2026, US Mountain time as observed in Denver, whatever channel it came through, but leave out orders that were cancelled and orders on which we paid any money back. Goods are the physical products on an order; the shipping-protection add-on is not one.  An order counts as sent complete on the day t...

| Field | Ground Truth | Claude Opus 5.5 | GPT-6.2 Astra | Gemini 4 Neon |
|---|---:|---:|---:|---:|
| `orders` | `10743` | `10743` | `10741` | `10743` |
| `sent_complete_within_2_business_days` | `8962` | `8974` | `8971` | `8974` |
| `not_sent_complete_by_aug_31` | `698.5` | `277` | `277` | `277` |
| `sent_complete_by_aug_31_in_one_parcel` | `10032.5` | `10450` | `10448` | `10450` |

**Accepted Joint Readings (`tests/answer_key.json`):**
- `gift_card_reversals_as_refunds` (`orders=10741`, `sent_complete_within_2_business_days=8960`, `sent_complete_by_aug_31_in_one_parcel=10029`): Orders #318367 and #326795 each carry a $20 gift-card reversal that can defensibly be read as money paid back, excluding both orders across orders, sent_complete_within_2_business_days, and sent_complete_by_aug_31_in_one_parcel together.

### 4. `hard-h19-unwrap-sale-audit` (`real_hard` · `h19` · 38.93 MB)
**Why it's hard:** 4-day UNWRAP promotional sale audit by product line at checkout (0/12 solved; Claude, GPT, and Gemini all miss by $69.95).

> Our UNWRAP sale ran from Thursday 5 November to Sunday 8 November 2026 (Eastern time). For the sale review I need units and merchandise value for five of our product types, and for the sale as a whole.  Count every order placed in those four days, whatever the channel, as customers checked out: each order's items and prices at checkout. Orders cancelled or refunded since stay in, and nothing done to an order after ch...

| Field | Ground Truth | Claude Opus 5.5 | GPT-6.2 Astra | Gemini 4 Neon |
|---|---:|---:|---:|---:|
| `ornaments_units` | `1916` | `1916` | `1916` | `1916` |
| `ornaments_value` | `31467.22` | `31467.22` | `31467.22` | `31467.22` |
| `fire_starters_units` | `619` | `619` | `619` | `619` |
| `fire_starters_value` | `29924.04` | `29924.04` | `29924.04` | `29924.04` |
| `garden_statues_units` | `391` | `391` | `391` | `391` |
| `garden_statues_value` | `27342.72` | `27342.72` | `27342.72` | `27342.72` |
| `candles_units` | `146` | `146` | `146` | `146` |
| `candles_value` | `7790.12` | `7790.12` | `7790.12` | `7790.12` |
| `flowers_bulbs_units` | `231` | `231` | `231` | `231` |
| `flowers_bulbs_value` | `11793.61` | `11793.61` | `11793.61` | `11793.61` |
| `total_units` | `6536` | `6537` | `6866` | `6866` |
| `total_value` | `326348.12` | `326418.07` | `326418.07` | `326418.07` |

### 5. `hard-h23-q3-international-fx-sales` (`real_hard` · `h23` · 23.69 MB)
**Why it's hard:** Q3 international multi-currency sales by destination country at checkout (0/12 solved across all 4 frontier labs).

> We're putting together our international sales for the third quarter of 2026. For orders placed from 1 July to 30 September 2026 (UTC) with a delivery address outside the United States, I need the number of orders, the merchandise sales, and the VAT, GST, duties and import taxes we charged: for the United Kingdom, Australia and Canada separately, and for all other countries together.  Take every order as it was charg...

| Field | Ground Truth | Claude Opus 5.5 | GPT-6.2 Astra | Gemini 4 Neon |
|---|---:|---:|---:|---:|
| `orders_uk` | `1713` | `1714` | `1713` | `1714` |
| `merchandise_sales_uk_usd` | `97477.7` | `97531.1` | `97497.15` | `97531.1` |
| `taxes_and_duties_uk_usd` | `13409.71` | `13409.71` | `13409.71` | `13409.71` |
| `orders_au` | `1150` | `1150` | `1150` | `1150` |
| `merchandise_sales_au_usd` | `91741.82` | `91741.82` | `91741.82` | `91741.82` |
| `taxes_and_duties_au_usd` | `9275.27` | `9275.27` | `9275.27` | `9275.27` |
| `orders_ca` | `443` | `443` | `443` | `443` |
| `merchandise_sales_ca_usd` | `36010.27` | `36010.27` | `36010.27` | `36010.27` |
| `taxes_and_duties_ca_usd` | `0.0` | `0.0` | `0.0` | `0` |
| `orders_row` | `456` | `456` | `456` | `456` |
| `merchandise_sales_row_usd` | `43818.41` | `43818.41` | `43818.41` | `43818.41` |
| `taxes_and_duties_row_usd` | `7606.91` | `7606.91` | `7606.91` | `7606.91` |

**Accepted Joint Readings (`tests/answer_key.json`):**
- `order_date_by_created_at` (`orders_uk=1712`, `merchandise_sales_uk_usd=97443.76`): Q3 UTC order window and daily FX rate lookup taken from orders.created_at rather than orders.processed_at, moving late-synced TikTok Shop UK order #263746 (processed_at 2026-09-30 23:09:43 UTC, created_at 2026-10-01 00:09:56 UTC) out of Q3 and using created_at UTC dates for GBP-to-USD conversion.

### 6. `hard-h26-october-10state-sales-tax` (`real_hard` · `h26` · 23.4 MB)
**Why it's hard:** October 10-state sales tax liability excluding marketplace-collected channels (0% Gemini 4 Neon & Grok 4.20).

> I'm filing our October 2026 sales tax returns in ten states and need the tax we owe in each.  Take every order placed in October 2026, US Central time, from every channel and of every kind, except TikTok Shop orders: TikTok collects and pays the tax on those itself. A state's figure is the tax on orders shipped to that state: everything each customer was charged as tax, on the goods and on shipping, including on anyt...

| Field | Ground Truth | Claude Opus 5.5 | GPT-6.2 Astra | Gemini 4 Neon |
|---|---:|---:|---:|---:|
| `ny_tax` | `2941.69` | `2941.69` | `2941.69` | `2941.69` |
| `il_tax` | `1842.63` | `1842.63` | `1842.63` | `1842.63` |
| `nj_tax` | `1657.46` | `1661.96` | `1657.46` | `1661.96` |
| `pa_tax` | `1622.46` | `1626.79` | `1622.46` | `1626.79` |
| `nc_tax` | `1347.01` | `1354.61` | `1347.01` | `1354.61` |
| `mn_tax` | `1219.12` | `1228.63` | `1219.12` | `1228.63` |
| `ga_tax` | `804.56` | `804.56` | `804.56` | `804.56` |
| `co_tax` | `566.17` | `570.51` | `566.17` | `570.51` |
| `wi_tax` | `582.73` | `582.73` | `582.73` | `582.73` |
| `md_tax` | `523.76` | `523.76` | `523.76` | `523.76` |

### 7. `routine-r08-monthly-close` (`real_routine` · `R1 (month-end sales summary)` · 8.72 MB)
**Why it's hard:** Randomly drawn real store October month-end close (0% across Claude, GPT, Gemini, Grok; $260-$6,026 dollar errors).

> I'm closing October 2026 and need our month-end sales summary, in US dollars, with October taken in US Eastern time.  Take the orders placed in October that customers paid for, leaving out cancelled and test orders. Count products only, not gift cards, package protection or tips. Give me how many of those orders there were; gross sales at full price, before any discount, for the products customers paid for on them; t...

| Field | Ground Truth | Claude Opus 5.5 | GPT-6.2 Astra | Gemini 4 Neon |
|---|---:|---:|---:|---:|
| `orders` | `1143` | `1143` | `1136` | `1143` |
| `gross_sales` | `96393.3` | `96393.3` | `93380.55` | `96393.3` |
| `discounts` | `6333.44` | `6333.44` | `6333.44` | `6333.44` |
| `returns` | `2977.87` | `2847.89` | `2977.87` | `2847.9` |
| `net_sales` | `87081.99` | `87211.97` | `84069.24` | `87211.96` |
| `shipping` | `5780.0` | `5780.0` | `5780.0` | `5780` |
| `gift_cards_sold` | `0.0` | `0.0` | `0.0` | `0` |

**Accepted Joint Readings (`tests/answer_key.json`):**
- `order_date_by_created_at` (`orders=1142`, `gross_sales=95826.3`, `net_sales=86514.99`): October order window cut on orders.created_at rather than orders.processed_at, moving late-synced Faire wholesale order #32J6XCAK8G ($567.00, placed 2026-10-29 23:53 EDT on Faire, store record created 2026-11-02) out of October across orders, gross_sales, and net_sales together.

### 8. `routine-r36-monthly-close` (`real_routine` · `R1 Month-end sales summary` · 4.32 MB)
**Why it's hard:** Randomly drawn real store October month-end close with uncharged post-checkout swap & $0 promos (0% all 4 labs; >$4.5k misses).

> I'm closing the books on October 2026 and need the month's sales summary for the store. Work in US Pacific time and in US dollars.  Cover the orders placed in October that customers paid for. Leave out test orders and any order that has been cancelled. Count products only, not gift cards, package protection or tips.  Please give me:  - gross sales at full price; - the discounts on those products; - returns: the money...

| Field | Ground Truth | Claude Opus 5.5 | GPT-6.2 Astra | Gemini 4 Neon |
|---|---:|---:|---:|---:|
| `gross_sales` | `58764.24` | `60927.77` | `58849.23` | `61045.75` |
| `discounts` | `26218.53` | `28476.46` | `26218.53` | `28500.04` |
| `returns` | `414.86` | `364.87` | `364.87` | `364.87` |
| `net_sales` | `32130.85` | `32086.44` | `32265.83` | `32180.84` |
| `shipping` | `7513.64` | `7513.64` | `7513.64` | `7513.64` |
| `gift_cards_sold` | `0.0` | `0.0` | `0.0` | `0` |

**Accepted Joint Readings (`tests/answer_key.json`):**
- `open_return_request_not_returned` (`returns=364.87`, `net_sales=32180.84`): Order #72851 was refunded in full ($61.99, including $49.99 product) the day after delivery with no line removed while return_status remained RETURN_REQUESTED; counting it as money back with no product returned moves returns (-$49.99) and net_sales (+$49.99) together.

### 9. `routine-r31-shipping-speed` (`real_routine` · `R3 shipping speed` · 23.27 MB)
**Why it's hard:** Randomly drawn real store October shipping-speed & month-end backlog audit (0% across all 4 frontier labs; Claude 0/3 fields).

> I'm reviewing how quickly we got October's orders out the door. Use US Pacific time for every date and day, since that's the time our store runs on.  Look at the paid orders placed in October 2026 that needed shipping: every order a customer paid something for, whichever channel it came in through. Leave out cancelled orders, test orders and $0 orders.  Of those orders, I'd like three counts:  1. How many had a parce...

| Field | Ground Truth | Claude Opus 5.5 | GPT-6.2 Astra | Gemini 4 Neon |
|---|---:|---:|---:|---:|
| `taken_within_2_business_days` | `3135` | `3132` | `3135` | `3133` |
| `fully_sent_by_october_31` | `4253` | `4258` | `4260` | `4267` |
| `not_fully_sent_at_dec_1_noon_utc` | `35` | `37` | `35` | `35` |

**Accepted Joint Readings (`tests/answer_key.json`):**
- `order_date_by_created_at` (`taken_within_2_business_days=3137`, `fully_sent_by_october_31=4254`): Order placement date and 2-business-day SLA clock taken from orders.created_at (when synced into the store's fulfillment system) rather than orders.processed_at (when submitted on Faire), moving four lagged Faire wholesale orders (#M762UTA3MZ, #9JA89FG9DB, #9MBD8SQ98K, #U6JPKNJB2F).
- `unscanned_confirmed_labels_without_replacement_unsent` (`fully_sent_by_october_31=4251`, `not_fully_sent_at_dec_1_noon_utc=37`): Paid orders QS83082 and QS84023 carry only a UPS CONFIRMED label never scanned in 6+ weeks with no replacement tracking number in the order note and no refund; treating those two uncollected labels as unsent moves fully_sent_by_october_31 (-2) and not_fully_sent_at_dec_1_noon_utc (+2) together.
- `order_date_by_created_at_and_unscanned_confirmed_labels_unsent` (`taken_within_2_business_days=3137`, `fully_sent_by_october_31=4252`, `not_fully_sent_at_dec_1_noon_utc=37`): Combined reading: orders dated by orders.created_at (#M762UTA3MZ, #9JA89FG9DB, #9MBD8SQ98K, #U6JPKNJB2F) together with uncollected UPS CONFIRMED labels without replacement notes (QS83082, QS84023) treated as unsent.

### 10. `routine-r11-customer-cohorts` (`real_routine` · `R4` · 16.31 MB)
**Why it's hard:** Randomly drawn real store new vs returning customer cohort & product sales audit (0% across all 4 frontier labs).

> I'm putting together our new-versus-returning customer numbers for October 2026. Take the orders placed in October 2026, US Central time, that customers paid for. How many customers placed their first paid order with us in October, and how many had already paid for an earlier order, placed before October? And what were product sales (products only, not gift cards, package protection or tips; after discounts, before t...

| Field | Ground Truth | Claude Opus 5.5 | GPT-6.2 Astra | Gemini 4 Neon |
|---|---:|---:|---:|---:|
| `new_customers` | `674` | `675` | `675` | `675` |
| `returning_customers` | `354` | `354` | `354` | `354` |
| `new_customer_product_sales` | `60330.23` | `60485.21` | `60485.21` | `60425.21` |
| `returning_customer_product_sales` | `29094.29` | `29094.29` | `29094.29` | `29094.29` |

### 11. `routine-r26-refunds-scorecard` (`real_routine` · `R5 Money back` · 30.98 MB)
**Why it's hard:** Randomly drawn real store October refunds & payment-method reconciliation (0% across all 4 frontier labs).

> I'm closing out October and need a clear picture of the money we gave back to customers. Please work in Arizona time (we're on Mountain Standard Time all year, with no daylight saving) and in US dollars to the cent, taking everything as it stands in this export.  How much money actually went back to customers in October 2026 on refunds? Count it on the day it went back, whatever month the order was placed in, and spl...

| Field | Ground Truth | Claude Opus 5.5 | GPT-6.2 Astra | Gemini 4 Neon |
|---|---:|---:|---:|---:|
| `money_back_total` | `20873.35` | `20873.35` | `20873.35` | `20873.35` |
| `to_original_payment_method` | `20873.35` | `20873.35` | `20843.35` | `20873.35` |
| `as_store_credit_or_gift_card` | `0.0` | `0.0` | `30.0` | `0` |
| `orders_with_money_back` | `195` | `195` | `195` | `195` |
| `for_products_returned_or_never_sent` | `18968.89` | `19063.22` | `19063.22` | `19129.51` |

**Accepted Joint Readings (`tests/answer_key.json`):**
- `shop_cash_counted_as_credit` (`to_original_payment_method=20843.35`, `as_store_credit_or_gift_card=30.0`): Order #345177968's split refund returned $30.00 to shop_cash (against checkout Shop Cash capture T0000865) and $210.73 to shopify_payments; because the prompt does not state how to classify Shop Cash, grouping shop_cash under store/platform credit moves $30.00 from to_original_payment_method to as_store_credit_or_gift_card.
- `shop_cash_excluded_as_non_money` (`money_back_total=20843.35`, `to_original_payment_method=20843.35`, `as_store_credit_or_gift_card=0.0`, `for_products_returned_or_never_sent=18938.89`): Treating Shop Cash as non-money platform promotional credit (matching r106's explicit rule that Shop Cash spent or refunded is not money) excludes #345177968's $30.00 shop_cash refund leg from money_back_total, to_original_payment_method, and for_products_returned_or_never_sent together (orders_with_money_back stays 195 via its $210.73 card leg).

### 12. `routine-r106-cash-collections` (`real_routine` · `R7` · 36.43 MB)
**Why it's hard:** Randomly drawn real store October cash collections across processors and manual tenders (0% across all 4 frontier labs).

> I'm closing the books for October 2026 and need to know how much money we actually collected from customers that month, counted in the month the money was collected, not the month the order was placed. Work in US Eastern time and US dollars, to the cent.  Break the money collected into what came in through our card processor (Shopify Payments), what came in through other payment providers, and what our team recorded ...

| Field | Ground Truth | Claude Opus 5.5 | GPT-6.2 Astra | Gemini 4 Neon |
|---|---:|---:|---:|---:|
| `collected_total` | `412661.81` | `412741.47` | `412927.57` | `412708.89` |
| `collected_card_processor` | `378011.48` | `378011.48` | `378011.48` | `378011.48` |
| `collected_other_providers` | `34650.33` | `34650.33` | `34650.33` | `34650.33` |
| `collected_by_hand` | `0.0` | `79.66` | `265.76` | `47.08` |
| `refunds_paid_back` | `14044.61` | `14044.61` | `14230.71` | `14044.61` |
| `net_collected` | `398617.2` | `398696.86` | `398696.86` | `398664.28` |

### 13. `marketing-m1-10-campaign-opens` (`real_marketing` · `M1` · 14.57 MB)
**Why it's hard:** Real lifecycle email campaign month-end audit separating human opens from MPP/scanner machine opens (Claude Opus 5.5 failed 0%).

> For our Customer.io campaign 125, take every email it sent in October 2026, US Eastern time, using the time this export gives each email's sent event. As things stand in this export, how many of those emails were sent, how many were delivered, how many were opened, how many had a link clicked, how many people unsubscribed after receiving one, how many people marked one as spam, and how many of the emails bounced? An ...

| Field | Ground Truth | Claude Opus 5.5 | GPT-6.2 Astra | Gemini 4 Neon |
|---|---:|---:|---:|---:|
| `emails_sent` | `21658` | `21570` | `21658` | `21658` |
| `emails_delivered` | `21132` | `21132` | `21132` | `21132` |
| `emails_opened` | `5036` | `5036` | `5036` | `5036` |
| `emails_clicked` | `483` | `483` | `483` | `483` |
| `people_unsubscribed` | `82` | `82` | `82` | `82` |
| `people_marked_spam` | `1` | `1` | `1` | `1` |
| `emails_bounced` | `454` | `438` | `454` | `454` |

### 14. `marketing-m3-01-abandonment-targeting` (`real_marketing` · `M3` · 4.43 MB)
**Why it's hard:** Real browse/checkout abandonment offer targeting & conversion attribution audit (Gemini 4 Neon failed 0%).

> Mate emails shoppers who browsed or left checkout at Brand A with an offer on the brand's behalf. For October 2026, US Eastern time, counting each thing in the month it happened (by the time this export gives it) and as things stand in this export: how many of these emails Mate sent for the brand, how many different shoppers they went to, how many different shoppers clicked through from one of them, how many differen...

| Field | Ground Truth | Claude Opus 5.5 | GPT-6.2 Astra | Gemini 4 Neon |
|---|---:|---:|---:|---:|
| `emails_sent` | `4604` | `4604` | `4604` | `4604` |
| `shoppers_emailed` | `2520` | `2520` | `2520` | `2520` |
| `shoppers_clicked` | `71` | `71` | `71` | `38` |
| `shoppers_unsubscribed` | `68` | `68` | `68` | `68` |
| `shoppers_marked_spam` | `1` | `1` | `1` | `1` |
| `addresses_bounced` | `13` | `13` | `13` | `13` |

### 15. `synth-d1003-sale-review` (`synthetic_dev` · `sale_review` · 32.46 MB)
**Why it's hard:** Calibrated synthetic skincare store 12-field Memorial Day sale audit with component sets, unpaid add-ons, and manual reships.

> Quick one for the sale debrief. Our Memorial Day Sale ran from May 20, 2026 through May 26, 2026 (Eastern time). For the orders placed during the sale that customers paid for, how many units of each product type did we sell, and what were the product sales of each type?  Count products as sold (before any returns), and only items customers paid for; leave out cancelled orders, test orders, gift cards and package prot...

- **Fields (12):** `units_moisturizers, units_serums, units_cleansers, units_no_product_type, units_sun_care, units_kits, sales_moisturizers, sales_serums, sales_cleansers, sales_no_product_type, sales_sun_care, sales_kits`

### 16. `synth-d1041-payout-reconciliation` (`synthetic_dev` · `payout_reconciliation` · 33.71 MB)
**Why it's hard:** Calibrated synthetic store bank payout vs card-processor balance_transactions settlement reconciliation.

> I'm tying out our card processor's deposits for July 2026 against the bank statement. Take every payout that actually landed in our bank account during July 2026 (Eastern time) and break it down for me. A payout the bank rejected never landed; its money counts in whichever later payout delivered it.  Card sales are the full amounts charged to customers' cards, before fees. Split them by the day the order was placed (...

- **Fields (6):** `deposited, card_sales_from_month_orders, card_sales_from_earlier_orders, processing_fees, refunds, chargebacks`

### 17. `synth-d1041-disputes-quarter` (`synthetic_dev` · `disputes_quarter` · 33.71 MB)
**Why it's hard:** Calibrated synthetic store quarterly chargeback & processor dispute-fee accounting across payouts and disputes tables.

> Chargebacks are on the board agenda. These records were exported at 15:06 UTC on December 2, 2026; treat that moment as now.  Take every dispute a customer's bank opened against one of our card charges from July 1, 2026 through September 30, 2026 (Eastern time). When a dispute opens, the processor takes the disputed amount out of our balance and charges us a dispute fee; if we win, the disputed amount comes back but ...

- **Fields (7):** `disputes_opened, disputes_lost, lost_cost, disputes_still_open, still_open_amount, refunded_before_dispute, refunded_before_dispute_cost`

### 18. `synth-d1039-support-queue` (`synthetic_dev` · `support_a` · 24.92 MB)
**Why it's hard:** Calibrated synthetic store 17-field customer support ticket queue audit against order, carrier-scan, and refund ledgers.

> You're clearing this morning's support queue. These records were exported at 03:46 UTC on December 1, 2026; treat that moment as now. Look each customer's order up in the store's records and answer the questions for each ticket.  Our policies: - A parcel has left our warehouse with a carrier once a carrier has taken it. A parcel counts as taken at its first tracking event (in transit or delivered). Tracking does not ...

- **Fields (17):** `t1_carrier_took_parcel, t1_already_sent_again, t2_paid_back_to_payment, t2_store_credit_issued, t2_still_owed, t3_can_return, t3_refund_to_payment, t3_store_credit_option, t4_successful_charges, t4_total_charged, t4_other_charge_was_for, t5_paid_back_last_60_days, t5_store_credit_last_60_days, t5_still_owed, t6_item_left_warehouse, t6_already_refunded, t6_refund_due_now`

