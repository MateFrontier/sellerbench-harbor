# About this export

These files are Mate's own Customer.io email event records for Mate's Customer.io campaign 125, as Customer.io's data pipeline delivered them into Mate's data warehouse, exported at 12:00 UTC on 1 December 2026. They cover every email (Customer.io calls each one a delivery) that Customer.io first sent or drafted from 04:00 UTC on 24 September 2026 to 04:00 UTC on 8 November 2026, and every event of the twelve types below that was recorded for those emails up to the export moment, whenever it happened. Customer.io's other event types (for example subscription changes) are not in these files.

Each file holds one Customer.io event type, one row per event record as it reached the warehouse; one email can have several records in a file. Every event of one email carries the same delivery_id.

Ids are pseudonymised. Each id is replaced by a 16-character code, the same code wherever the same id appears in the same kind of column in these files: event_id; delivery_id; customer_id and user_id (one kind, since both hold the recipient's Customer.io profile id, so a record whose two ids are the same id shows the same code in both); journey_id; trigger_event_id; link_id. The recipient address is replaced the same way (recipient_key), after lower-casing. Click ids in utm_id and utm_cm_click_id become 'click_reference_' followed by a 16-character code.

In subjects and links, store and brand names, creator handles and names, and product titles are replaced by neutral labels (Brand A, @creator_1, Creator 1, Product 1), the same label wherever the same name appears; a store's web address in a link is replaced by a label as well (link_clicked.csv).

timestamp is the time, in UTC, at which Customer.io's data pipeline sent the event: the moment Customer.io's message-metrics source handed the event record to the pipeline that delivers it to Mate's warehouse. Customer.io's own event time is not in these records; the pipeline sends a record shortly after the event (Customer.io's example shows about 3 seconds), so records of one email can arrive out of order.

Customer.io's own descriptions of the event types below are paraphrased from: Customer.io, Message statuses (docs.customer.io/messaging/channels/message-statuses/, updated 10 Nov 2026). Its definitions of the four flags (prefetched, proxied and synthetic in opened.csv, machine in link_clicked.csv) are quoted word for word in those files' sections, from: Customer.io, Reporting webhooks field list (docs.customer.io/integrations/data-out/connections/webhooks/, updated 13 Nov 2026); Webhooks OpenAPI (docs.customer.io/files/journeys-webhooks.json); Data warehouse sync, Metrics table (docs.customer.io/integrations/data-out/data-warehouses/data-warehouses-intro/, updated 17 Nov 2026); Metrics overview, how human opens and clicks are tracked (docs.customer.io/messaging/metrics/analytics/, updated 1 Dec 2026).

## sent.csv (27,357 rows)

This file is Customer.io's sent events of these emails, as Mate's integration synced it. The message left Customer.io for the delivery provider.

- `event`: Customer.io's name for the event, as the record gives it.
- `timestamp`: When Customer.io's data pipeline sent this event (UTC): when its source handed the record to the pipeline that delivers it to Mate's warehouse.
- `event_id`: Pseudonymised id of this event record.
- `delivery_id`: Pseudonymised id of the email (Customer.io's delivery id).
- `customer_id`: Pseudonymised Customer.io customer id of the recipient's profile; empty where the record has none. The same code as user_id wherever the two hold the same id.
- `user_id`: Pseudonymised id of the recipient's profile as the record's user id. The same code as customer_id wherever the two hold the same id.
- `journey_id`: Pseudonymised id of the recipient's journey through the campaign.
- `trigger_event_id`: Pseudonymised id of the event that started the journey; empty where there is none.
- `recipient_key`: Pseudonymised recipient email address as the record gives it (lower-cased first); empty where the record has none.
- `campaign_id`: Customer.io campaign id.
- `action_id`: Customer.io id of the campaign's email action that made this email.
- `parent_action_id`: For an email action that is one version of a split, the id of the action it is a version of; empty otherwise.
- `subject`: The email's subject line as the record gives it, with names replaced by labels; empty where the record has none.

## delivered.csv (26,611 rows)

This file is Customer.io's delivered events of these emails, as Mate's integration synced it. The delivery provider confirmed that the message reached the recipient's mail server (accepted by the server, which is not the same as reaching the inbox).

- `event`: Customer.io's name for the event, as the record gives it.
- `timestamp`: When Customer.io's data pipeline sent this event (UTC): when its source handed the record to the pipeline that delivers it to Mate's warehouse.
- `event_id`: Pseudonymised id of this event record.
- `delivery_id`: Pseudonymised id of the email (Customer.io's delivery id).
- `customer_id`: Pseudonymised Customer.io customer id of the recipient's profile; empty where the record has none. The same code as user_id wherever the two hold the same id.
- `user_id`: Pseudonymised id of the recipient's profile as the record's user id. The same code as customer_id wherever the two hold the same id.
- `journey_id`: Pseudonymised id of the recipient's journey through the campaign.
- `trigger_event_id`: Pseudonymised id of the event that started the journey; empty where there is none.
- `recipient_key`: Pseudonymised recipient email address as the record gives it (lower-cased first); empty where the record has none.
- `campaign_id`: Customer.io campaign id.
- `action_id`: Customer.io id of the campaign's email action that made this email.
- `parent_action_id`: For an email action that is one version of a split, the id of the action it is a version of; empty otherwise.
- `subject`: The email's subject line as the record gives it, with names replaced by labels; empty where the record has none.

## opened.csv (15,609 rows)

This file is Customer.io's opened events of these emails, as Mate's integration synced it. The message's tracking pixel loaded, or Customer.io added an open because a link was clicked.

prefetched, in Customer.io's words. Customer.io, Reporting webhooks, Webhook attributes (docs.customer.io/integrations/data-out/connections/webhooks/): "Only on email “opened” events, indicates if the email was opened by Gmail, Apple Privacy Protection, or a user agent identified as a machine (boolean)." Customer.io, Data warehouse sync, metrics table (docs.customer.io/integrations/data-out/data-warehouses/data-warehouses-intro/): "For email opened metrics, this indicates that the metric was the result of prefetching and not necessarily a user action."

proxied, in Customer.io's words. Customer.io, Reporting webhooks, Webhook attributes (docs.customer.io/integrations/data-out/connections/webhooks/): "Only on email “opened” events, indicates if the email was fetched by a proxy to hide the user identity, IP address, etc. (boolean)." Customer.io, Metrics overview (docs.customer.io/messaging/metrics/analytics/): "We can’t always tell whether a person or an automated system triggered an open through a proxy."

synthetic, in Customer.io's words. Customer.io, Reporting webhooks, Webhook attributes (docs.customer.io/integrations/data-out/connections/webhooks/): "Only on email “opened” events, indicates that Customer.io inferred the open because we tracked a click before an open—a link can’t be clicked without the email being opened (boolean)." Customer.io, Webhooks OpenAPI specification (docs.customer.io/files/journeys-webhooks.json): "This does not necessarily mean that the open was machine-oriented. The click—and therefore, the open—could have originated from either a machine or a person."

- `event`: Customer.io's name for the event, as the record gives it.
- `timestamp`: When Customer.io's data pipeline sent this event (UTC): when its source handed the record to the pipeline that delivers it to Mate's warehouse.
- `event_id`: Pseudonymised id of this event record.
- `delivery_id`: Pseudonymised id of the email (Customer.io's delivery id).
- `customer_id`: Pseudonymised Customer.io customer id of the recipient's profile; empty where the record has none. The same code as user_id wherever the two hold the same id.
- `user_id`: Pseudonymised id of the recipient's profile as the record's user id. The same code as customer_id wherever the two hold the same id.
- `journey_id`: Pseudonymised id of the recipient's journey through the campaign.
- `trigger_event_id`: Pseudonymised id of the event that started the journey; empty where there is none.
- `recipient_key`: Pseudonymised recipient email address as the record gives it (lower-cased first); empty where the record has none.
- `campaign_id`: Customer.io campaign id.
- `action_id`: Customer.io id of the campaign's email action that made this email.
- `parent_action_id`: For an email action that is one version of a split, the id of the action it is a version of; empty otherwise.
- `subject`: The email's subject line as the record gives it, with names replaced by labels; empty where the record has none.
- `proxied`: true when Customer.io flagged the open as proxied; false or empty when it did not.
- `prefetched`: true when Customer.io flagged the open as prefetched; false or empty when it did not.
- `synthetic`: true when Customer.io flagged the open as synthetic; false or empty when it did not.

## link_clicked.csv (684 rows)

This file is Customer.io's clicked events of these emails, as Mate's integration synced it. A tracked link in the message was followed.

machine, in Customer.io's words. Customer.io, Reporting webhooks, Webhook attributes (docs.customer.io/integrations/data-out/connections/webhooks/): "Only on email “clicked” events, indicates if the click was generated by a machine (boolean)." Customer.io, Data warehouse sync, metrics table (docs.customer.io/integrations/data-out/data-warehouses/data-warehouses-intro/): "For email clicked metrics, it means that the click event originated a non-human, e.g. a security service or email-protection application clicked a link."

- `event`: Customer.io's name for the event, as the record gives it.
- `timestamp`: When Customer.io's data pipeline sent this event (UTC): when its source handed the record to the pipeline that delivers it to Mate's warehouse.
- `event_id`: Pseudonymised id of this event record.
- `delivery_id`: Pseudonymised id of the email (Customer.io's delivery id).
- `customer_id`: Pseudonymised Customer.io customer id of the recipient's profile; empty where the record has none. The same code as user_id wherever the two hold the same id.
- `user_id`: Pseudonymised id of the recipient's profile as the record's user id. The same code as customer_id wherever the two hold the same id.
- `journey_id`: Pseudonymised id of the recipient's journey through the campaign.
- `trigger_event_id`: Pseudonymised id of the event that started the journey; empty where there is none.
- `recipient_key`: Pseudonymised recipient email address as the record gives it (lower-cased first); empty where the record has none.
- `campaign_id`: Customer.io campaign id.
- `action_id`: Customer.io id of the campaign's email action that made this email.
- `parent_action_id`: For an email action that is one version of a split, the id of the action it is a version of; empty otherwise.
- `subject`: The email's subject line as the record gives it, with names replaced by labels; empty where the record has none.
- `machine`: true when Customer.io flagged the click as made by a machine; false or empty when it did not.
- `link_id`: Pseudonymised Customer.io id of the tracked link.
- `link`: The link followed, host and path only (the query string removed). A store's web address, as the link's host or as a part of a path on Mate's own site (joincheckmate.com/cashback/brand-a.example), is replaced by a label, one label per address: brand-a.example where every click naming that address came from emails whose subject names Brand A and no other brand, and store-1.example, store-2.example and so on for every other store address. Path parts are kept where they are fixed route words (such as cashback, claim, products, file or view), Mate's own social accounts, or the short codes of Mate's own app links (joincheckmate.onelink.me, the same for every recipient); every other path part is replaced by a placeholder: {name} for a person's profile name, {id} or {token} for an id or token, {email} for an address, {ip} for an IP address, and {segment} for anything else, such as a store's product, collection or page handle.
- `utm_source`: The link's utm_source value, where it had one.
- `utm_medium`: The link's utm_medium value, where it had one.
- `utm_campaign`: The link's utm_campaign value, where it had one.
- `utm_content`: The link's utm_content value, where it had one.
- `utm_term`: The link's utm_term value, where it had one.
- `utm_id`: The link's utm_id value (a click id), pseudonymised as 'click_reference_' followed by a 16-character code, where it had one.
- `utm_cm_click_id`: The link's utm_cm_click_id value (a click id), pseudonymised as 'click_reference_' followed by a 16-character code, where it had one.

## bounced.csv (628 rows)

This file is Customer.io's bounced events of these emails, as Mate's integration synced it. The recipient's mail server rejected the message, as a hard or soft bounce.

- `event`: Customer.io's name for the event, as the record gives it.
- `timestamp`: When Customer.io's data pipeline sent this event (UTC): when its source handed the record to the pipeline that delivers it to Mate's warehouse.
- `event_id`: Pseudonymised id of this event record.
- `delivery_id`: Pseudonymised id of the email (Customer.io's delivery id).
- `customer_id`: Pseudonymised Customer.io customer id of the recipient's profile; empty where the record has none. The same code as user_id wherever the two hold the same id.
- `user_id`: Pseudonymised id of the recipient's profile as the record's user id. The same code as customer_id wherever the two hold the same id.
- `journey_id`: Pseudonymised id of the recipient's journey through the campaign.
- `trigger_event_id`: Pseudonymised id of the event that started the journey; empty where there is none.
- `recipient_key`: Pseudonymised recipient email address as the record gives it (lower-cased first); empty where the record has none.
- `campaign_id`: Customer.io campaign id.
- `action_id`: Customer.io id of the campaign's email action that made this email.
- `parent_action_id`: For an email action that is one version of a split, the id of the action it is a version of; empty otherwise.
- `subject`: The email's subject line as the record gives it, with names replaced by labels; empty where the record has none.
- `failure_message`: The bounce text from the recipient's mail server, with personal and identifying parts masked: addresses as [email] (a bare mailbox name in angle brackets as <[address]>); IP addresses as [ip]; links cut to host and path (the query string removed), with path parts that carry an id or token as {id} or {token}; message, server, transaction and reference ids, and UUIDs, as [id] (Gmail's message ids read [id]-[token]); other generated tokens of 20 or more characters as [token]; digit runs of 7 or more, card-like numbers and ZIP+4 codes as [number]; phone numbers as [phone]; street addresses as [address]. Host names read [host] except these, which are kept (a link written with a scheme or the www prefix shows its host in lower case and without that prefix): the domains aol.com, apple.com, att.net, barracudacentral.org, charter.net, comcast.net, cox.net, gmail.com, gmx.com, gmx.net, google.com, googlemail.com, hotmail.com, icloud.com, live.com, mail.com, mail.ru, me.com, microsoft.com, mimecast.com, msn.com, naver.com, proofpoint.com, qq.com, sbcglobal.net, spamcop.net, spamhaus.org, spectrum.net, verizon.net, yahoo.com, yahoodns.net, yahooinc.com, yandex.ru and zoho.com, with any of their subdomains (such as support.google.com, support.apple.com, go.microsoft.com or check.spamhaus.org); and the hosts aka.ms, barracudanetworks.com, outlook.com, protection.outlook.com, mail.protection.outlook.com and sendersupport.olc.protection.outlook.com, exactly (other outlook.com hosts read [host]). Every other name that has the form of a host name also reads [host]: other mail servers and providers (their public help pages included), a dotted part of a link's path (such as a page's file name), and two words joined by a dot with no space. The header names 5321.MailFrom and 5322.From are kept, as are SMTP codes and the rest of the wording.

## unsubscribed.csv (177 rows)

This file is Customer.io's unsubscribed events of these emails, as Mate's integration synced it. The recipient unsubscribed, from everything or with the mail client's unsubscribe button.

- `event`: Customer.io's name for the event, as the record gives it.
- `timestamp`: When Customer.io's data pipeline sent this event (UTC): when its source handed the record to the pipeline that delivers it to Mate's warehouse.
- `event_id`: Pseudonymised id of this event record.
- `delivery_id`: Pseudonymised id of the email (Customer.io's delivery id).
- `customer_id`: Pseudonymised Customer.io customer id of the recipient's profile; empty where the record has none. The same code as user_id wherever the two hold the same id.
- `user_id`: Pseudonymised id of the recipient's profile as the record's user id. The same code as customer_id wherever the two hold the same id.
- `journey_id`: Pseudonymised id of the recipient's journey through the campaign.
- `trigger_event_id`: Pseudonymised id of the event that started the journey; empty where there is none.
- `recipient_key`: Pseudonymised recipient email address as the record gives it (lower-cased first); empty where the record has none.
- `campaign_id`: Customer.io campaign id.
- `action_id`: Customer.io id of the campaign's email action that made this email.
- `parent_action_id`: For an email action that is one version of a split, the id of the action it is a version of; empty otherwise.
- `subject`: The email's subject line as the record gives it, with names replaced by labels; empty where the record has none.

## marked_as_spam.csv (3 rows)

This file is Customer.io's spam events of these emails, as Mate's integration synced it. The recipient reported the message as spam through their mail provider.

- `event`: Customer.io's name for the event, as the record gives it.
- `timestamp`: When Customer.io's data pipeline sent this event (UTC): when its source handed the record to the pipeline that delivers it to Mate's warehouse.
- `event_id`: Pseudonymised id of this event record.
- `delivery_id`: Pseudonymised id of the email (Customer.io's delivery id).
- `customer_id`: Pseudonymised Customer.io customer id of the recipient's profile; empty where the record has none. The same code as user_id wherever the two hold the same id.
- `user_id`: Pseudonymised id of the recipient's profile as the record's user id. The same code as customer_id wherever the two hold the same id.
- `journey_id`: Pseudonymised id of the recipient's journey through the campaign.
- `trigger_event_id`: Pseudonymised id of the event that started the journey; empty where there is none.
- `recipient_key`: Pseudonymised recipient email address as the record gives it (lower-cased first); empty where the record has none.
- `campaign_id`: Customer.io campaign id.
- `action_id`: Customer.io id of the campaign's email action that made this email.
- `parent_action_id`: For an email action that is one version of a split, the id of the action it is a version of; empty otherwise.
- `subject`: The email's subject line as the record gives it, with names replaced by labels; empty where the record has none.

## converted.csv (229 rows)

This file is Customer.io's converted events of these emails, as Mate's integration synced it. The recipient met the campaign's conversion goal after the message.

- `event`: Customer.io's name for the event, as the record gives it.
- `timestamp`: When Customer.io's data pipeline sent this event (UTC): when its source handed the record to the pipeline that delivers it to Mate's warehouse.
- `event_id`: Pseudonymised id of this event record.
- `delivery_id`: Pseudonymised id of the email (Customer.io's delivery id).
- `customer_id`: Pseudonymised Customer.io customer id of the recipient's profile; empty where the record has none. The same code as user_id wherever the two hold the same id.
- `user_id`: Pseudonymised id of the recipient's profile as the record's user id. The same code as customer_id wherever the two hold the same id.
- `journey_id`: Pseudonymised id of the recipient's journey through the campaign.
- `trigger_event_id`: Pseudonymised id of the event that started the journey; empty where there is none.
- `recipient_key`: Pseudonymised recipient email address as the record gives it (lower-cased first); empty where the record has none.
- `campaign_id`: Customer.io campaign id.
- `action_id`: Customer.io id of the campaign's email action that made this email.
- `parent_action_id`: For an email action that is one version of a split, the id of the action it is a version of; empty otherwise.
- `subject`: The email's subject line as the record gives it, with names replaced by labels; empty where the record has none.

## drafted.csv (0 rows)

This file is Customer.io's drafted events of these emails, as Mate's integration synced it. The message was rendered but not sent.

- `event`: Customer.io's name for the event, as the record gives it.
- `timestamp`: When Customer.io's data pipeline sent this event (UTC): when its source handed the record to the pipeline that delivers it to Mate's warehouse.
- `event_id`: Pseudonymised id of this event record.
- `delivery_id`: Pseudonymised id of the email (Customer.io's delivery id).
- `customer_id`: Pseudonymised Customer.io customer id of the recipient's profile; empty where the record has none. The same code as user_id wherever the two hold the same id.
- `user_id`: Pseudonymised id of the recipient's profile as the record's user id. The same code as customer_id wherever the two hold the same id.
- `journey_id`: Pseudonymised id of the recipient's journey through the campaign.
- `trigger_event_id`: Pseudonymised id of the event that started the journey; empty where there is none.
- `recipient_key`: Pseudonymised recipient email address as the record gives it (lower-cased first); empty where the record has none.
- `campaign_id`: Customer.io campaign id.
- `action_id`: Customer.io id of the campaign's email action that made this email.
- `parent_action_id`: For an email action that is one version of a split, the id of the action it is a version of; empty otherwise.
- `subject`: The email's subject line as the record gives it, with names replaced by labels; empty where the record has none.

## attempted.csv (0 rows)

This file is Customer.io's attempted events of these emails, as Mate's integration synced it. Customer.io tried to send the message.

- `event`: Customer.io's name for the event, as the record gives it.
- `timestamp`: When Customer.io's data pipeline sent this event (UTC): when its source handed the record to the pipeline that delivers it to Mate's warehouse.
- `event_id`: Pseudonymised id of this event record.
- `delivery_id`: Pseudonymised id of the email (Customer.io's delivery id).
- `customer_id`: Pseudonymised Customer.io customer id of the recipient's profile; empty where the record has none. The same code as user_id wherever the two hold the same id.
- `user_id`: Pseudonymised id of the recipient's profile as the record's user id. The same code as customer_id wherever the two hold the same id.
- `journey_id`: Pseudonymised id of the recipient's journey through the campaign.
- `trigger_event_id`: Pseudonymised id of the event that started the journey; empty where there is none.
- `recipient_key`: Pseudonymised recipient email address as the record gives it (lower-cased first); empty where the record has none.
- `campaign_id`: Customer.io campaign id.
- `action_id`: Customer.io id of the campaign's email action that made this email.
- `parent_action_id`: For an email action that is one version of a split, the id of the action it is a version of; empty otherwise.
- `subject`: The email's subject line as the record gives it, with names replaced by labels; empty where the record has none.

## failed.csv (0 rows)

This file is Customer.io's failed events of these emails, as Mate's integration synced it. The message never left Customer.io.

- `event`: Customer.io's name for the event, as the record gives it.
- `timestamp`: When Customer.io's data pipeline sent this event (UTC): when its source handed the record to the pipeline that delivers it to Mate's warehouse.
- `event_id`: Pseudonymised id of this event record.
- `delivery_id`: Pseudonymised id of the email (Customer.io's delivery id).
- `customer_id`: Pseudonymised Customer.io customer id of the recipient's profile; empty where the record has none. The same code as user_id wherever the two hold the same id.
- `user_id`: Pseudonymised id of the recipient's profile as the record's user id. The same code as customer_id wherever the two hold the same id.
- `journey_id`: Pseudonymised id of the recipient's journey through the campaign.
- `trigger_event_id`: Pseudonymised id of the event that started the journey; empty where there is none.
- `recipient_key`: Pseudonymised recipient email address as the record gives it (lower-cased first); empty where the record has none.
- `campaign_id`: Customer.io campaign id.
- `action_id`: Customer.io id of the campaign's email action that made this email.
- `parent_action_id`: For an email action that is one version of a split, the id of the action it is a version of; empty otherwise.
- `subject`: The email's subject line as the record gives it, with names replaced by labels; empty where the record has none.

## suppressed.csv (137 rows)

This file is Customer.io's suppressed events of these emails, as Mate's integration synced it. Customer.io's documentation describes a suppressed message as one not sent because the address had hard-bounced or marked a message as spam before.

- `event`: Customer.io's name for the event, as the record gives it.
- `timestamp`: When Customer.io's data pipeline sent this event (UTC): when its source handed the record to the pipeline that delivers it to Mate's warehouse.
- `event_id`: Pseudonymised id of this event record.
- `delivery_id`: Pseudonymised id of the email (Customer.io's delivery id).
- `customer_id`: Pseudonymised Customer.io customer id of the recipient's profile; empty where the record has none. The same code as user_id wherever the two hold the same id.
- `user_id`: Pseudonymised id of the recipient's profile as the record's user id. The same code as customer_id wherever the two hold the same id.
- `journey_id`: Pseudonymised id of the recipient's journey through the campaign.
- `trigger_event_id`: Pseudonymised id of the event that started the journey; empty where there is none.
- `recipient_key`: Pseudonymised recipient email address as the record gives it (lower-cased first); empty where the record has none.
- `campaign_id`: Customer.io campaign id.
- `action_id`: Customer.io id of the campaign's email action that made this email.
- `parent_action_id`: For an email action that is one version of a split, the id of the action it is a version of; empty otherwise.
- `subject`: The email's subject line as the record gives it, with names replaced by labels; empty where the record has none.

## actions.csv (9 rows)

The email actions these files' emails came from, one row per action and per subject wording it used, made from the event files for this export.

- `campaign_id`: Customer.io campaign id.
- `action_id`: Customer.io email action id.
- `parent_action_id`: For a version of a split, the id of the action it is a version of; empty otherwise.
- `subject_variant`: A subject wording the action's emails carried, with each label replaced by a placeholder ({brand}, {creator}, {product}); empty for an action whose records carry no subject.
