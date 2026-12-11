# About this export

These files are an export of one online store's order records from its ecommerce platform.

- Each file is a table. `order_id` links every table to `orders.csv`.
- Every row shows the record as it stood when the export was taken (1 December 2026).
- All timestamps are in UTC (ISO 8601).
- Amounts are in the currency given by `amounts_currency_code` on the order (the shop's currency unless that column says otherwise).
- Customer details have been removed. Ids are export ids, not the platform's own.
- The export holds every order record created in the store's system from 1 June to 31 October 2026.
- `fx_rates.csv` is not part of the store's records. It is a table of daily exchange rates supplied with the export: one row per calendar day from 1 June to 31 October 2026.

## orders.csv (16,235 rows)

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

## line_items.csv (39,545 rows)

- `order_id`: The order the line belongs to.
- `line_id`: Id of the line item in this export.
- `title`: Product title of the line.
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

## line_discount_allocations.csv (12,529 rows)

- `order_id`: The order.
- `line_id`: The line item the amount was taken off.
- `discount_application_index`: Which of the order's discount applications this amount belongs to (see discount_applications.index).
- `amount`: Discount amount allocated to the line.

## line_tax_lines.csv (56,916 rows)

- `order_id`: The order.
- `line_id`: The line item the tax was charged on.
- `title`: Name of the tax.
- `rate`: Tax rate.
- `amount`: Tax amount on the line.

## discount_applications.csv (6,740 rows)

- `order_id`: The order.
- `index`: Position of the discount application on the order, starting at 0.
- `allocation_method`: How the discount is spread: ACROSS, EACH or ONE.
- `target_selection`: Which lines the discount targets: ALL, ENTITLED or EXPLICIT.
- `target_type`: LINE_ITEM or SHIPPING_LINE.
- `code`: The discount code, when the discount was applied with a code.
- `title`: The discount's title, when it was applied automatically or by hand.
- `value_amount`: Fixed value of the discount, when it is a fixed amount.
- `value_percentage`: Percentage of the discount, when it is a percentage.

## shipping_lines.csv (16,335 rows)

- `order_id`: The order.
- `shipping_line_id`: Id of the shipping line in this export.
- `title`: Name of the shipping option.
- `code`: Code of the shipping option.
- `source`: Source of the shipping rate.
- `carrier_identifier`: Carrier service identifier.
- `original_price`: Price of the shipping option before discounts.
- `discounted_price`: Price of the shipping option after discounts.

## order_tax_lines.csv (18,105 rows)

- `order_id`: The order.
- `title`: Name of the tax.
- `rate`: Tax rate.
- `amount`: Tax amount on the order, before returns.

## fulfillments.csv (16,037 rows)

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

## refunds.csv (446 rows)

- `order_id`: The order.
- `refund_id`: Id of the refund record in this export.
- `created_at`: When the refund record was created (UTC).
- `note`: Note on the refund record.
- `amount`: Amount on the refund record.

## transactions.csv (29,336 rows)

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

## fx_rates.csv (153 rows)

- `date`: Calendar day.
- `gbp_to_usd`: Value of one pound sterling in US dollars on that day.
- `eur_to_usd`: Value of one euro in US dollars on that day.
- `aud_to_usd`: Value of one Australian dollar in US dollars on that day.
- `cad_to_usd`: Value of one Canadian dollar in US dollars on that day.
- `nzd_to_usd`: Value of one New Zealand dollar in US dollars on that day.
