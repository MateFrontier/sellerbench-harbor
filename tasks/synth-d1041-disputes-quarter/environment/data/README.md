# About this export

These files are an export of one online store's order records from its ecommerce platform.

- Each file is a table. `order_id` links every table to `orders.csv`.
- Every row shows the record as it stood when the export was taken (2 December 2026).
- All timestamps are in UTC (ISO 8601).
- Amounts are in the currency given by `amounts_currency_code` on the order (the shop's currency unless that column says otherwise).
- Customer details have been removed. Ids are export ids, not the platform's own.

## orders.csv (28,583 rows)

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

## line_items.csv (30,189 rows)

- `order_id`: The order the line belongs to.
- `line_id`: Id of the line item in this export.
- `title`: Product title of the line.
- `name`: Product title with the variant title.
- `variant_title`: Variant title (for example size and colour).
- `sku`: Stock keeping unit of the line.
- `quantity`: Units ordered on the line.
- `vendor`: Vendor of the product.
- `product_type`: Product type of the product.
- `product_id`: Id of the product in this export. Empty for custom lines.
- `variant_id`: Id of the variant in this export. Empty for custom lines.
- `requires_shipping`: true if the line is a physical item that needs shipping.
- `taxable`: true if the line is taxable.
- `selling_plan_name`: Name of the selling plan (subscription, pre-order and similar) the line was bought on.
- `original_unit_price`: Unit price of the line before discounts.
- `discounted_unit_price`: Unit price after line-level discounts.
- `original_total`: Line total before discounts (unit price times quantity).
- `discounted_total`: Line total after line-level discounts.
- `variant_price`: Price of the variant in the catalog.
- `variant_compare_at_price`: Compare-at price of the variant in the catalog.
- `variant_inventory_quantity`: Inventory quantity of the variant in the catalog.

## line_discount_allocations.csv (22,764 rows)

- `order_id`: The order.
- `line_id`: The line item the amount was taken off.
- `discount_application_index`: Which of the order's discount applications this amount belongs to (see discount_applications.index).
- `amount`: Discount amount allocated to the line.

## line_tax_lines.csv (13,699 rows)

- `order_id`: The order.
- `line_id`: The line item the tax was charged on.
- `title`: Name of the tax.
- `rate`: Tax rate.
- `amount`: Tax amount on the line.

## discount_applications.csv (21,512 rows)

- `order_id`: The order.
- `index`: Position of the discount application on the order, starting at 0.
- `allocation_method`: How the discount is spread: ACROSS, EACH or ONE.
- `target_selection`: Which lines the discount targets: ALL, ENTITLED or EXPLICIT.
- `target_type`: LINE_ITEM or SHIPPING_LINE.
- `code`: The discount code, when the discount was applied with a code.
- `title`: The discount's title, when it was applied automatically or by hand.
- `value_amount`: Fixed value of the discount, when it is a fixed amount.
- `value_percentage`: Percentage of the discount, when it is a percentage.

## shipping_lines.csv (28,583 rows)

- `order_id`: The order.
- `shipping_line_id`: Id of the shipping line in this export.
- `title`: Name of the shipping option.
- `code`: Code of the shipping option.
- `source`: Source of the shipping rate.
- `carrier_identifier`: Carrier service identifier.
- `original_price`: Price of the shipping option before discounts.
- `discounted_price`: Price of the shipping option after discounts.

## order_tax_lines.csv (13,093 rows)

- `order_id`: The order.
- `title`: Name of the tax.
- `rate`: Tax rate.
- `amount`: Tax amount on the order, before returns.

## fulfillments.csv (28,492 rows)

- `order_id`: The order.
- `fulfillment_id`: Id of the fulfillment in this export.
- `status`: Status of the fulfillment.
- `display_status`: Shipment status shown for the fulfillment.
- `created_at`: When the fulfillment was created (UTC).
- `updated_at`: When the fulfillment was last updated (UTC).
- `in_transit_at`: When the shipment was first scanned in transit (UTC).
- `delivered_at`: When the shipment was scanned as delivered (UTC).
- `estimated_delivery_at`: The carrier's estimated delivery time (UTC).
- `tracking_company`: Carrier.
- `tracking_number_count`: Number of tracking numbers on the fulfillment.

## refunds.csv (615 rows)

- `order_id`: The order.
- `refund_id`: Id of the refund record in this export.
- `created_at`: When the refund record was created (UTC).
- `note`: Note on the refund record.
- `amount`: Amount on the refund record.

## transactions.csv (53,805 rows)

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

## payouts.csv (33 rows)

- `payout_id`: Id of the payout: a transfer of the card processor balance to the store's bank account.
- `status`: paid (arrived in the bank account), in_transit (sent, not yet arrived) or failed (rejected by the bank; the money went back to the processor balance).
- `issued_at`: When the processor sent the payout (UTC).
- `arrival_date`: The day the payout arrives, or was due to arrive, in the bank account (store time zone).
- `amount`: Amount of the payout: the total net of the balance transactions it includes.
- `currency`: Currency of the payout.
- `charges_gross`: Card charges included in the payout, before fees.
- `refunds_gross`: Refunds included in the payout (negative).
- `fees_total`: Processing fees withheld from the charges included in the payout.
- `adjustments_gross`: Other balance transactions included in the payout: dispute fees (negative) and money returned from failed payouts (positive).
- `disputes_gross`: Disputed amounts taken back (negative) and amounts returned on disputes won (positive) included in the payout.

## balance_transactions.csv (24,862 rows)

- `balance_transaction_id`: Id of the balance transaction: one movement of money in the store's card processor balance.
- `type`: charge (a card payment), refund (money paid back to a card), dispute (a disputed charge taken back), dispute_fee (the processor's fee for a dispute), dispute_reversal (a disputed amount returned when the store won), payout (money sent to the bank) or payout_failure (a failed payout's money returned to the balance).
- `order_id`: The order, for card activity.
- `transaction_id`: The order transaction (transactions.csv): the charge or refund itself, or the disputed charge.
- `amount`: Amount before fees: positive adds to the balance, negative takes from it.
- `fee`: Processing fee withheld.
- `net`: Amount less fee.
- `created_at`: When the movement happened (UTC).
- `available_on`: The day the money can be paid out (store time zone): the second business day (Monday to Friday) after card activity, the same day for money returned from a failed payout.
- `payout_id`: The payout that included the movement (for a payout row, the payout itself). Blank while not yet paid out.

## disputes.csv (96 rows)

- `dispute_id`: Id of the dispute (chargeback): a customer's bank reversing a card charge.
- `order_id`: The order.
- `transaction_id`: The disputed charge (transactions.csv).
- `amount`: Amount disputed.
- `reason`: Reason given by the customer's bank: fraudulent, product_not_received, product_unacceptable, duplicate, subscription_canceled or unrecognized.
- `status`: needs_response (waiting for the store's evidence), under_review (with the bank), won or lost.
- `opened_at`: When the dispute was opened (UTC).
- `evidence_due_by`: Deadline for the store's evidence (UTC).
- `resolved_at`: When the bank decided the dispute (UTC); blank while it is open.
