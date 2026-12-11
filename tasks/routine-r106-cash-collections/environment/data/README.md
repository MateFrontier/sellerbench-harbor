# About this export

These files are an export of one online store's order records from its ecommerce platform.

- Each file is a table. `order_id` links every table to `orders.csv`.
- Every row shows the record as it stood when the export was taken (1 December 2026).
- All timestamps are in UTC (ISO 8601).
- Amounts are in the currency given by `amounts_currency_code` on the order (the shop's currency unless that column says otherwise).
- Customer details have been removed. Ids are export ids, not the platform's own.
- The export holds every order the store created from 6 June 2026 to 30 November 2026 (UTC); that is every order this export's source holds for the store before December 2026.
- Order notes, tags and discount codes have had personal names, tracking numbers and analytics ids replaced with placeholders such as [customer] or CODE-P01; the brand's name is shown as [brand].

## orders.csv (44,068 rows)

- `order_id`: Id of the order in this export.
- `name`: The order name shown in the store admin and to the customer.
- `number`: The order's sequence number in the store.
- `created_at`: When the order record was created in the store's system (UTC).
- `processed_at`: When the order was processed (UTC).
- `updated_at`: When the order was last changed (UTC).
- `closed_at`: When the order was closed (archived), if it has been (UTC).
- `cancelled_at`: When the order was cancelled, if it was (UTC).
- `cancel_reason`: Reason recorded for the cancellation.
- `test`: true if the order was placed with a test payment.
- `source_name`: The channel or app that created the order.
- `tags`: Tags on the order, separated by ' | '.
- `note`: The note on the order.
- `currency_code`: The shop's currency.
- `presentment_currency_code`: The currency shown to the customer at checkout.
- `amounts_currency_code`: The currency the amount columns on this row are recorded in.
- `financial_status`: The order's payment status.
- `fulfillment_status`: The order's fulfillment status.
- `return_status`: The order's return status.
- `taxes_included`: true if taxes are included in the order's prices and subtotal.
- `tax_exempt`: true if the order is exempt from tax.
- `duties_included`: true if duties are included in the prices.
- `fully_paid`: true if no balance is outstanding on the order.
- `refundable`: true if the order can still be refunded.
- `requires_shipping`: true if any line item needs shipping.
- `edited`: true if the order has been edited.
- `has_po_number`: true if a purchase-order number is recorded on the order.
- `payment_gateways`: Payment gateways used on the order, separated by ' | '.
- `discount_codes`: Discount codes recorded on the order, separated by ' | '.
- `discount_code`: The discount code recorded on the order.
- `customer_id`: Id of the customer in this export. Empty when the order has no customer record.
- `customer_number_of_orders`: The number of orders the customer has placed with the store.
- `billing_province_code`: Billing address state or province.
- `billing_country_code`: Billing address country.
- `shipping_province_code`: Shipping address state or province.
- `shipping_country_code`: Shipping address country.
- `subtotal_price`: Line item prices after discounts, before shipping and before returns. Includes tax only when taxes_included is true.
- `total_price`: Total of the order before returns: subtotal, shipping and tax.
- `total_discounts`: Total discounts on the order, before returns.
- `total_tax`: Total tax on the order, before returns.
- `total_shipping_price`: Total shipping price of the order, before returns.
- `cart_discount_amount`: Discount applied at the level of the whole cart.
- `original_total_price`: Total of the order when it was first created.
- `net_payment`: Payments received on the order less refunds paid out.
- `total_refunded`: Total amount refunded on the order.
- `total_tip_received`: Tips received on the order.
- `current_subtotal_price`: Subtotal of the order as it stands now, after returns, removals and edits.
- `current_total_price`: Total of the order as it stands now, after returns, removals and edits.
- `current_total_discounts`: Discounts on the order as it stands now.
- `current_total_tax`: Tax on the order as it stands now.
- `current_shipping_price`: Shipping price of the order as it stands now.
- `current_cart_discount_amount`: Cart-level discount on the order as it stands now.

## discount_applications.csv (35,693 rows)

- `order_id`: The order.
- `index`: Position of the discount application on the order, starting at 0.
- `allocation_method`: How the discount is spread: ACROSS, EACH or ONE.
- `target_selection`: Which lines the discount targets: ALL, ENTITLED or EXPLICIT.
- `target_type`: LINE_ITEM or SHIPPING_LINE.
- `code`: The discount code, when the discount was applied with a code.
- `title`: The discount's title, when it was applied automatically or by hand.
- `value_amount`: Fixed value of the discount, when it is a fixed amount.
- `value_percentage`: Percentage of the discount, when it is a percentage.

## refunds.csv (1,320 rows)

- `order_id`: The order.
- `refund_id`: Id of the refund record in this export.
- `created_at`: When the refund record was created (UTC).
- `note`: Note on the refund record.
- `amount`: Amount on the refund record.

## transactions.csv (74,564 rows)

- `order_id`: The order.
- `transaction_id`: Id of the transaction in this export.
- `kind`: Kind of transaction: SALE, AUTHORIZATION, CAPTURE, REFUND, VOID and others.
- `status`: Status of the transaction.
- `gateway`: Payment gateway of the transaction.
- `error_code`: Error code, when the transaction did not succeed.
- `created_at`: When the transaction record was created (UTC).
- `processed_at`: When the transaction was processed (UTC).
- `amount`: Amount of the transaction.
- `parent_transaction_id`: The transaction this one follows from (for example the authorization behind a capture).
