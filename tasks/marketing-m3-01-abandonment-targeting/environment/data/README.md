# About this export

These files are Mate's records of the targeting emails Mate sent for one brand, Brand A, and of what happened to them. Mate emails shoppers seen browsing or leaving checkout with an offer on a brand's behalf, and sends reminders (nudges) after an earlier email. Mate sends these emails through two systems, SparkPost and Customer.io. The files whose names start with sparkpost_ hold Mate's 'Network Email' records (its log of emails sent, and SparkPost's events on those emails), except sparkpost_preference_clicks.csv, which comes from Mate's store of SparkPost's raw webhook events; the files that start with cio_ hold its Customer.io records (its log of emails sent through Customer.io, and Customer.io's events on those emails).

Scope: every row for the brand with a time from 24 September 2026 00:00 UTC to the end of 7 November 2026 UTC, as the records stood at the export moment, 12:00 UTC on 1 December 2026. All times are UTC.

Pseudonyms: every email address, id and device below is replaced by a pseudonym of 16 hexadecimal characters, made with a key used for this export only. The same original value has the same pseudonym in every file, so the files join on them. Addresses were lower-cased before keying. SparkPost and Customer.io message ids (message_id, delivery_id) share one key space: an id that appears in two files has the same pseudonym in both.

Names: Brand A is the brand these emails were sent for; Brand B, Brand C and so on are other brands. Mate's internal campaign names are shown as labels (Campaign 1, Campaign 2, ...).

## sparkpost_sent.csv (6,789 rows)

Mate's log of the brand's targeting emails sent: one row per 'Network Email Sent' event Mate logged for the brand. sent_via names the system that sent the email.

Rows are every email logged as sent for the brand from 24 September to 7 November 2026 (UTC).

- `event`: The event as Mate logged it. Network Email Sent: Mate logged the email as sent.
- `timestamp`: When Mate logged the email as sent (UTC).
- `recipient_key`: The recipient's email address, as a pseudonym (one address has one recipient_key in every file).
- `message_id`: The sending system's message id for the email, as a pseudonym; empty when the row carries none.
- `user_id`: The user id Mate's analytics logged the row under, as a pseudonym.
- `shd_id`: The device (a Fingerprint visitor id) of the browsing that led to the email, as a pseudonym.
- `sent_via`: The system that sent the email: sparkpost or customer-io.
- `email_type`: The kind of targeting email: discount (an email with an offer), nudge and nudge_3d (reminders that follow an earlier email after about one day and three days), and conquest-discount, conquest-nudge and conquest-nudge_3d (the same, sent to shoppers Mate first saw at another brand, named in initial_merchant_name). Empty when the row carries none.
- `template`: The email template's name (a brand's name inside it is shown as brand_a).
- `activity`: What the shopper did before the email: one_view_browse_abandon, abandoned_cart or abandoned_checkout.
- `internal_campaign_id`: Mate's internal targeting campaign, as a label.
- `discount_type`: How the offer's discount is expressed.
- `discount_value`: The discount value Mate logged for the email (a fraction for percentage discounts: 0.2 is 20%).
- `discount_value_string_type`: How the email's copy states the discount.
- `has_custom_discount_text`: Whether the brand set its own discount wording; empty when not logged.
- `discount_code_type`: single-use-code (a discount code made for this email) or no-code.
- `ip_pool`: The SparkPost sending IP pool; empty when not logged.
- `country`: The shopper's country as Mate logged it for the email (two-letter code).
- `send_count`: Emails sent to the address, per Mate's email-health record for the address when this email was sent; empty when not logged.
- `open_count`: Opens recorded for the address, from the same email-health record; empty when not logged.
- `click_count`: Clicks recorded for the address, from the same email-health record; empty when not logged.
- `last_sent`: Time of the address's last send in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `last_opened`: Time of the address's last open in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `last_clicked`: Time of the address's last click in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `has_bounced`: Whether that record showed a bounce for the address; empty when not logged.
- `sends_since_last_interaction`: Emails sent to the address since its last open or click, from that record; empty when not logged.
- `emailable_score`: The address's deliverability score (0 to 100) from the address-verification service Emailable, as that record held it.
- `emailable_state`: The address's state from Emailable (deliverable or risky), as that record held it.
- `updated_at`: When that email-health record was last updated, as Unix time in milliseconds (UTC); empty when not logged.
- `unique_open_count`: Emails the address has opened, from that record; empty when not logged.
- `initial_merchant_name`: For conquest emails, the brand where Mate first saw the shopper, as a label (Brand B, Brand C, ...); empty otherwise, or when the row carries none.
- `targeting_journey_experiment_id`: Mate's targeting-journey experiment the email belonged to; empty when none.
- `targeting_journey_variant`: The experiment variant; empty when none.
- `targeting_journey_assignment_id`: The experiment assignment, as a pseudonym; empty when none.

## sparkpost_opened.csv (7,660 rows)

Mate's log of SparkPost's open events on the brand's targeting emails ('Network Email Opened'), as Mate's integration synced it: one row per open event Mate logged from SparkPost's reports, carrying the attributes of the email it belongs to.

Rows are every event of this kind recorded from 24 September to 7 November 2026 (UTC) on the brand's emails, whenever the email itself was sent, so some rows belong to emails the send logs do not hold: emails Mate logged as sent before 24 September 2026, and a few with no send Mate logged for the brand since June 2025.

- `event`: The event as Mate logged it.
- `timestamp`: When Mate recorded the event SparkPost reported (UTC).
- `recipient_key`: The recipient's email address, as a pseudonym (one address has one recipient_key in every file).
- `message_id`: The sending system's message id for the email, as a pseudonym; empty when the row carries none.
- `user_id`: The user id Mate's analytics logged the row under, as a pseudonym.
- `shd_id`: The device (a Fingerprint visitor id) of the browsing that led to the email, as a pseudonym.
- `sent_via`: The system that sent the email: sparkpost or customer-io.
- `email_type`: The kind of targeting email: discount (an email with an offer), nudge and nudge_3d (reminders that follow an earlier email after about one day and three days), and conquest-discount, conquest-nudge and conquest-nudge_3d (the same, sent to shoppers Mate first saw at another brand, named in initial_merchant_name). Empty when the row carries none.
- `template`: The email template's name (a brand's name inside it is shown as brand_a).
- `activity`: What the shopper did before the email: one_view_browse_abandon, abandoned_cart or abandoned_checkout.
- `internal_campaign_id`: Mate's internal targeting campaign, as a label.
- `discount_type`: How the offer's discount is expressed.
- `discount_value`: The discount value Mate logged for the email (a fraction for percentage discounts: 0.2 is 20%).
- `discount_value_string_type`: How the email's copy states the discount.
- `has_custom_discount_text`: Whether the brand set its own discount wording; empty when not logged.
- `discount_code_type`: single-use-code (a discount code made for this email) or no-code.
- `country`: The shopper's country as Mate logged it for the email (two-letter code).
- `send_count`: Emails sent to the address, per Mate's email-health record for the address when this email was sent; empty when not logged.
- `open_count`: Opens recorded for the address, from the same email-health record; empty when not logged.
- `click_count`: Clicks recorded for the address, from the same email-health record; empty when not logged.
- `last_sent`: Time of the address's last send in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `last_opened`: Time of the address's last open in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `last_clicked`: Time of the address's last click in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `has_bounced`: Whether that record showed a bounce for the address; empty when not logged.
- `sends_since_last_interaction`: Emails sent to the address since its last open or click, from that record; empty when not logged.
- `emailable_score`: The address's deliverability score (0 to 100) from the address-verification service Emailable, as that record held it; empty when not logged.
- `emailable_state`: The address's state from Emailable (deliverable or risky), as that record held it; empty when not logged.
- `updated_at`: When that email-health record was last updated, as Unix time in milliseconds (UTC); empty when not logged.
- `unique_open_count`: Emails the address has opened, from that record; empty when not logged.
- `initial_merchant_name`: For conquest emails, the brand where Mate first saw the shopper, as a label (Brand B, Brand C, ...); empty otherwise, or when the row carries none.
- `targeting_journey_experiment_id`: Mate's targeting-journey experiment the email belonged to; empty when none.
- `targeting_journey_variant`: The experiment variant; empty when none.
- `targeting_journey_assignment_id`: The experiment assignment, as a pseudonym; empty when none.
- `is_first_open`: true when this was the first open Mate's integration processed for the email (SparkPost's id for the message) and the address, false for later ones. Mate sets this flag itself; SparkPost does not.

## sparkpost_clicked.csv (103 rows)

Mate's log of SparkPost's click events on the brand's targeting emails ('Network Email Clicked'), as Mate's integration synced it: one row per click event Mate logged from SparkPost's reports, carrying the attributes of the email it belongs to. Mate's integration does not log clicks on the link to its email-preferences page here; those clicks are in sparkpost_preference_clicks.csv.

Rows are every event of this kind recorded from 24 September to 7 November 2026 (UTC) on the brand's emails, whenever the email itself was sent, so some rows belong to emails sent before 24 September 2026, which the send logs do not hold.

- `event`: The event as Mate logged it.
- `timestamp`: When Mate recorded the event SparkPost reported (UTC).
- `recipient_key`: The recipient's email address, as a pseudonym (one address has one recipient_key in every file).
- `message_id`: The sending system's message id for the email, as a pseudonym; empty when the row carries none.
- `user_id`: The user id Mate's analytics logged the row under, as a pseudonym.
- `shd_id`: The device (a Fingerprint visitor id) of the browsing that led to the email, as a pseudonym.
- `sent_via`: The system that sent the email: sparkpost or customer-io.
- `email_type`: The kind of targeting email: discount (an email with an offer), nudge and nudge_3d (reminders that follow an earlier email after about one day and three days), and conquest-discount, conquest-nudge and conquest-nudge_3d (the same, sent to shoppers Mate first saw at another brand, named in initial_merchant_name). Empty when the row carries none.
- `template`: The email template's name (a brand's name inside it is shown as brand_a).
- `activity`: What the shopper did before the email: one_view_browse_abandon, abandoned_cart or abandoned_checkout.
- `internal_campaign_id`: Mate's internal targeting campaign, as a label.
- `discount_type`: How the offer's discount is expressed.
- `discount_value`: The discount value Mate logged for the email (a fraction for percentage discounts: 0.2 is 20%).
- `discount_value_string_type`: How the email's copy states the discount.
- `has_custom_discount_text`: Whether the brand set its own discount wording; empty when not logged.
- `discount_code_type`: single-use-code (a discount code made for this email) or no-code.
- `country`: The shopper's country as Mate logged it for the email (two-letter code).
- `send_count`: Emails sent to the address, per Mate's email-health record for the address when this email was sent; empty when not logged.
- `open_count`: Opens recorded for the address, from the same email-health record; empty when not logged.
- `click_count`: Clicks recorded for the address, from the same email-health record; empty when not logged.
- `last_sent`: Time of the address's last send in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `last_opened`: Time of the address's last open in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `last_clicked`: Time of the address's last click in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `has_bounced`: Whether that record showed a bounce for the address; empty when not logged.
- `sends_since_last_interaction`: Emails sent to the address since its last open or click, from that record; empty when not logged.
- `emailable_score`: The address's deliverability score (0 to 100) from the address-verification service Emailable, as that record held it; empty when not logged.
- `emailable_state`: The address's state from Emailable (deliverable or risky), as that record held it; empty when not logged.
- `updated_at`: When that email-health record was last updated, as Unix time in milliseconds (UTC); empty when not logged.
- `unique_open_count`: Emails the address has opened, from that record; empty when not logged.
- `initial_merchant_name`: For conquest emails, the brand where Mate first saw the shopper, as a label (Brand B, Brand C, ...); empty otherwise, or when the row carries none.
- `targeting_journey_experiment_id`: Mate's targeting-journey experiment the email belonged to; empty when none.
- `targeting_journey_variant`: The experiment variant; empty when none.
- `targeting_journey_assignment_id`: The experiment assignment, as a pseudonym; empty when none.
- `href`: The link clicked, as host and path: the query string is removed, and ids or tokens in the path are shown as {id} or {token}.

## sparkpost_bounced.csv (16 rows)

Mate's log of SparkPost's bounce events on the brand's targeting emails ('Network Email Bounced'), as Mate's integration synced it: one row per bounce event Mate logged from SparkPost's reports, carrying the attributes of the email it belongs to.

Rows are every event of this kind recorded from 24 September to 7 November 2026 (UTC) on the brand's emails, whenever the email itself was sent.

- `event`: The event as Mate logged it.
- `timestamp`: When Mate recorded the event SparkPost reported (UTC).
- `recipient_key`: The recipient's email address, as a pseudonym (one address has one recipient_key in every file).
- `message_id`: The sending system's message id for the email, as a pseudonym; empty when the row carries none.
- `user_id`: The user id Mate's analytics logged the row under, as a pseudonym.
- `shd_id`: The device (a Fingerprint visitor id) of the browsing that led to the email, as a pseudonym.
- `sent_via`: The system that sent the email: sparkpost or customer-io.
- `email_type`: The kind of targeting email: discount (an email with an offer), nudge and nudge_3d (reminders that follow an earlier email after about one day and three days), and conquest-discount, conquest-nudge and conquest-nudge_3d (the same, sent to shoppers Mate first saw at another brand, named in initial_merchant_name). Empty when the row carries none.
- `template`: The email template's name (a brand's name inside it is shown as brand_a).
- `activity`: What the shopper did before the email: one_view_browse_abandon, abandoned_cart or abandoned_checkout.
- `internal_campaign_id`: Mate's internal targeting campaign, as a label.
- `discount_type`: How the offer's discount is expressed.
- `discount_value`: The discount value Mate logged for the email (a fraction for percentage discounts: 0.2 is 20%).
- `discount_value_string_type`: How the email's copy states the discount.
- `has_custom_discount_text`: Whether the brand set its own discount wording; empty when not logged.
- `discount_code_type`: single-use-code (a discount code made for this email) or no-code.
- `country`: The shopper's country as Mate logged it for the email (two-letter code).
- `send_count`: Emails sent to the address, per Mate's email-health record for the address when this email was sent; empty when not logged.
- `open_count`: Opens recorded for the address, from the same email-health record; empty when not logged.
- `click_count`: Clicks recorded for the address, from the same email-health record; empty when not logged.
- `last_sent`: Time of the address's last send in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `last_opened`: Time of the address's last open in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `last_clicked`: Time of the address's last click in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `has_bounced`: Whether that record showed a bounce for the address; empty when not logged.
- `sends_since_last_interaction`: Emails sent to the address since its last open or click, from that record; empty when not logged.
- `emailable_score`: The address's deliverability score (0 to 100) from the address-verification service Emailable, as that record held it; empty when not logged.
- `emailable_state`: The address's state from Emailable (deliverable or risky), as that record held it; empty when not logged.
- `updated_at`: When that email-health record was last updated, as Unix time in milliseconds (UTC); empty when not logged.
- `unique_open_count`: Emails the address has opened, from that record; empty when not logged.
- `initial_merchant_name`: For conquest emails, the brand where Mate first saw the shopper, as a label (Brand B, Brand C, ...); empty otherwise, or when the row carries none.
- `targeting_journey_experiment_id`: Mate's targeting-journey experiment the email belonged to; empty when none.
- `targeting_journey_variant`: The experiment variant; empty when none.
- `targeting_journey_assignment_id`: The experiment assignment, as a pseudonym; empty when none.
- `bounce_class`: SparkPost's bounce classification code (1 undetermined, 10 invalid recipient, 22 mailbox full, 25 admin failure, 50 mail block, 52 spam content, 70 transient failure).

## sparkpost_unsubscribed.csv (133 rows)

Mate's log of SparkPost's list-unsubscribe events on the brand's targeting emails ('Network Email List Unsubscribed': the recipient used the unsubscribe option their mail app shows), as Mate's integration synced it: one row per event Mate logged from SparkPost's reports, carrying the attributes of the email it belongs to.

Rows are every event of this kind recorded from 24 September to 7 November 2026 (UTC) on the brand's emails, whenever the email itself was sent, so some rows belong to emails sent before 24 September 2026, which the send logs do not hold.

- `event`: The event as Mate logged it.
- `timestamp`: When Mate recorded the event SparkPost reported (UTC).
- `recipient_key`: The recipient's email address, as a pseudonym (one address has one recipient_key in every file).
- `message_id`: The sending system's message id for the email, as a pseudonym; empty when the row carries none.
- `user_id`: The user id Mate's analytics logged the row under, as a pseudonym.
- `shd_id`: The device (a Fingerprint visitor id) of the browsing that led to the email, as a pseudonym.
- `sent_via`: The system that sent the email: sparkpost or customer-io.
- `email_type`: The kind of targeting email: discount (an email with an offer), nudge and nudge_3d (reminders that follow an earlier email after about one day and three days), and conquest-discount, conquest-nudge and conquest-nudge_3d (the same, sent to shoppers Mate first saw at another brand, named in initial_merchant_name). Empty when the row carries none.
- `template`: The email template's name (a brand's name inside it is shown as brand_a).
- `activity`: What the shopper did before the email: one_view_browse_abandon, abandoned_cart or abandoned_checkout.
- `internal_campaign_id`: Mate's internal targeting campaign, as a label.
- `discount_type`: How the offer's discount is expressed.
- `discount_value`: The discount value Mate logged for the email (a fraction for percentage discounts: 0.2 is 20%).
- `discount_value_string_type`: How the email's copy states the discount.
- `has_custom_discount_text`: Whether the brand set its own discount wording; empty when not logged.
- `discount_code_type`: single-use-code (a discount code made for this email) or no-code.
- `country`: The shopper's country as Mate logged it for the email (two-letter code).
- `send_count`: Emails sent to the address, per Mate's email-health record for the address when this email was sent; empty when not logged.
- `open_count`: Opens recorded for the address, from the same email-health record; empty when not logged.
- `click_count`: Clicks recorded for the address, from the same email-health record; empty when not logged.
- `last_sent`: Time of the address's last send in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `last_opened`: Time of the address's last open in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `last_clicked`: Time of the address's last click in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `has_bounced`: Whether that record showed a bounce for the address; empty when not logged.
- `sends_since_last_interaction`: Emails sent to the address since its last open or click, from that record; empty when not logged.
- `emailable_score`: The address's deliverability score (0 to 100) from the address-verification service Emailable, as that record held it; empty when not logged.
- `emailable_state`: The address's state from Emailable (deliverable or risky), as that record held it; empty when not logged.
- `updated_at`: When that email-health record was last updated, as Unix time in milliseconds (UTC); empty when not logged.
- `unique_open_count`: Emails the address has opened, from that record; empty when not logged.
- `initial_merchant_name`: For conquest emails, the brand where Mate first saw the shopper, as a label (Brand B, Brand C, ...); empty otherwise, or when the row carries none.
- `targeting_journey_experiment_id`: Mate's targeting-journey experiment the email belonged to; empty when none.
- `targeting_journey_variant`: The experiment variant; empty when none.
- `targeting_journey_assignment_id`: The experiment assignment, as a pseudonym; empty when none.

## sparkpost_spam_complaints.csv (1 row)

Mate's log of SparkPost's spam-complaint events on the brand's targeting emails ('Network Email Spam Complaint': the recipient reported the email as spam to their mailbox provider), as Mate's integration synced it: one row per event Mate logged from SparkPost's reports, carrying the attributes of the email it belongs to.

Rows are every event of this kind recorded from 24 September to 7 November 2026 (UTC) on the brand's emails, whenever the email itself was sent.

- `event`: The event as Mate logged it.
- `timestamp`: When Mate recorded the event SparkPost reported (UTC).
- `recipient_key`: The recipient's email address, as a pseudonym (one address has one recipient_key in every file).
- `message_id`: The sending system's message id for the email, as a pseudonym; empty when the row carries none.
- `user_id`: The user id Mate's analytics logged the row under, as a pseudonym.
- `shd_id`: The device (a Fingerprint visitor id) of the browsing that led to the email, as a pseudonym.
- `sent_via`: The system that sent the email: sparkpost or customer-io.
- `email_type`: The kind of targeting email: discount (an email with an offer), nudge and nudge_3d (reminders that follow an earlier email after about one day and three days), and conquest-discount, conquest-nudge and conquest-nudge_3d (the same, sent to shoppers Mate first saw at another brand, named in initial_merchant_name). Empty when the row carries none.
- `template`: The email template's name (a brand's name inside it is shown as brand_a).
- `activity`: What the shopper did before the email: one_view_browse_abandon, abandoned_cart or abandoned_checkout.
- `internal_campaign_id`: Mate's internal targeting campaign, as a label.
- `discount_type`: How the offer's discount is expressed.
- `discount_value`: The discount value Mate logged for the email (a fraction for percentage discounts: 0.2 is 20%).
- `discount_value_string_type`: How the email's copy states the discount.
- `has_custom_discount_text`: Whether the brand set its own discount wording; empty when not logged.
- `discount_code_type`: single-use-code (a discount code made for this email) or no-code.
- `country`: The shopper's country as Mate logged it for the email (two-letter code).
- `send_count`: Emails sent to the address, per Mate's email-health record for the address when this email was sent; empty when not logged.
- `open_count`: Opens recorded for the address, from the same email-health record; empty when not logged.
- `click_count`: Clicks recorded for the address, from the same email-health record; empty when not logged.
- `last_sent`: Time of the address's last send in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `last_opened`: Time of the address's last open in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `last_clicked`: Time of the address's last click in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `has_bounced`: Whether that record showed a bounce for the address; empty when not logged.
- `sends_since_last_interaction`: Emails sent to the address since its last open or click, from that record; empty when not logged.
- `emailable_score`: The address's deliverability score (0 to 100) from the address-verification service Emailable, as that record held it; empty when not logged.
- `emailable_state`: The address's state from Emailable (deliverable or risky), as that record held it; empty when not logged.
- `updated_at`: When that email-health record was last updated, as Unix time in milliseconds (UTC); empty when not logged.
- `unique_open_count`: Emails the address has opened, from that record; empty when not logged.
- `initial_merchant_name`: For conquest emails, the brand where Mate first saw the shopper, as a label (Brand B, Brand C, ...); empty otherwise, or when the row carries none.
- `targeting_journey_experiment_id`: Mate's targeting-journey experiment the email belonged to; empty when none.
- `targeting_journey_variant`: The experiment variant; empty when none.
- `targeting_journey_assignment_id`: The experiment assignment, as a pseudonym; empty when none.

## sparkpost_preference_clicks.csv (58 rows)

SparkPost's click events on the link to Mate's email-preferences page in the brand's targeting emails, as Mate's integration synced it into its store of SparkPost's raw webhook events (not its 'Network Email' records): one row per click event SparkPost reported. Mate's integration never logs these clicks as 'Network Email Clicked', so they are not in sparkpost_clicked.csv. It stores them under its own event type, cm_unsubscribe, which its code describes as tracking opt-outs made through Mate's own system rather than SparkPost's. Clicking the link opts no one out: the page lets the recipient pause these emails or unsubscribe, and what a recipient chose there is not in this export. The rows carry the email's metadata as Mate sent it, not Mate's email-health record or a message id.

Rows are every such click from 24 September to 7 November 2026 (UTC), by SparkPost's event time, on the brand's emails, whenever the email itself was sent.

- `type`: The event type Mate's integration stored: cm_unsubscribe, its own name for a click on the link to its email-preferences page.
- `timestamp`: When SparkPost says the click happened (SparkPost's event time, UTC, to the second). The other sparkpost_ event files give the time Mate logged each event instead.
- `recipient_key`: The recipient's email address, as a pseudonym (one address has one recipient_key in every file).
- `shd_id`: The device (a Fingerprint visitor id) of the browsing that led to the email, from the email's metadata, as a pseudonym (the same pseudonym as shd_id in sparkpost_sent.csv).
- `email_type`: The kind of targeting email, from the email's metadata (as in the other files).
- `template`: The email template's name (a brand's name inside it is shown as brand_a).
- `activity`: What the shopper did before the email: one_view_browse_abandon, abandoned_cart or abandoned_checkout.
- `initial_merchant_name`: For conquest emails, the brand where Mate first saw the shopper, as a label (Brand B, Brand C, ...); empty otherwise, or when the row carries none.

## cio_sent.csv (195 rows)

Mate's log of the brand's targeting emails sent through Customer.io: one row per 'Customer IO Email Sent' event Mate logged for the brand.

Rows are every email logged as sent for the brand from 24 September to 7 November 2026 (UTC).

- `event`: The event as Mate logged it: Customer IO Email Sent.
- `timestamp`: When Mate logged the email as sent through Customer.io (UTC).
- `delivery_id`: Customer.io's id for the email (one delivery is one email), as a pseudonym.
- `message_id`: The message id Mate logged for the email, as a pseudonym; empty when the row carries none.
- `recipient_key`: The recipient's email address, as a pseudonym (one address has one recipient_key in every file).
- `user_id`: The user id Mate's analytics logged the row under, as a pseudonym.
- `shd_id`: The device (a Fingerprint visitor id) of the browsing that led to the email, as a pseudonym.
- `subject`: The subject line (Brand A is the brand). A subject that fewer than 10 different recipients of the brand's Customer.io emails (since March 2026) received is shown as a subject_<16 hex> token, the same token for the same subject.
- `sent_via`: The system that sent the email: sparkpost or customer-io.
- `email_type`: The kind of targeting email: discount (an email with an offer), nudge and nudge_3d (reminders that follow an earlier email after about one day and three days), and conquest-discount, conquest-nudge and conquest-nudge_3d (the same, sent to shoppers Mate first saw at another brand, named in initial_merchant_name). Empty when the row carries none.
- `template`: The email template's name (a brand's name inside it is shown as brand_a).
- `activity`: What the shopper did before the email: one_view_browse_abandon, abandoned_cart or abandoned_checkout.
- `internal_campaign_id`: Mate's internal targeting campaign, as a label.
- `discount_type`: How the offer's discount is expressed.
- `discount_value`: The discount value Mate logged for the email (a fraction for percentage discounts: 0.2 is 20%).
- `discount_value_string_type`: How the email's copy states the discount.
- `has_custom_discount_text`: Whether the brand set its own discount wording; empty when not logged.
- `discount_code_type`: single-use-code (a discount code made for this email) or no-code.
- `ip_pool`: The SparkPost sending IP pool; empty when not logged.
- `country`: The shopper's country as Mate logged it for the email (two-letter code).
- `send_count`: Emails sent to the address, per Mate's email-health record for the address when this email was sent; empty when not logged.
- `open_count`: Opens recorded for the address, from the same email-health record; empty when not logged.
- `click_count`: Clicks recorded for the address, from the same email-health record; empty when not logged.
- `last_sent`: Time of the address's last send in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `last_opened`: Time of the address's last open in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `last_clicked`: Time of the address's last click in that record, as Unix time in milliseconds (UTC); empty when not logged.
- `has_bounced`: Whether that record showed a bounce for the address; empty when not logged.
- `sends_since_last_interaction`: Emails sent to the address since its last open or click, from that record; empty when not logged.
- `emailable_score`: The address's deliverability score (0 to 100) from the address-verification service Emailable, as that record held it; empty when not logged.
- `emailable_state`: The address's state from Emailable (deliverable or risky), as that record held it; empty when not logged.
- `updated_at`: When that email-health record was last updated, as Unix time in milliseconds (UTC); empty when not logged.
- `unique_open_count`: Emails the address has opened, from that record; empty when not logged.
- `initial_merchant_name`: For conquest emails, the brand where Mate first saw the shopper, as a label (Brand B, Brand C, ...); empty otherwise, or when the row carries none.
- `targeting_journey_experiment_id`: Mate's targeting-journey experiment the email belonged to; empty when none.
- `targeting_journey_variant`: The experiment variant; empty when none.
- `targeting_journey_assignment_id`: The experiment assignment, as a pseudonym; empty when none.

## cio_delivered.csv (195 rows)

Customer.io's delivered events (the receiving mail server accepted the email) on the brand's targeting emails sent through Customer.io, as Mate's integration synced it.

Rows are every event of this kind recorded from 24 September to 7 November 2026 (UTC) on the brand's emails sent through Customer.io (the emails Mate's Customer.io send log records for the brand; that log starts in March 2026), whenever the email itself was sent.

- `event`: Customer.io's event name (Email Delivered).
- `timestamp`: When Customer.io's data pipeline sent the event to Mate (UTC); Customer.io's own event time is not in this export.
- `id`: Customer.io's id for the event, as a pseudonym.
- `delivery_id`: Customer.io's id for the email the event belongs to, as a pseudonym (the same as in cio_sent.csv).
- `recipient_key`: The recipient's email address, as a pseudonym (one address has one recipient_key in every file).
- `customer_id`: Customer.io's customer id, as a pseudonym; empty when none.
- `user_id`: The user id the event was logged under, as a pseudonym.
- `journey_id`: Customer.io's journey id, as a pseudonym; empty when none.
- `trigger_event_id`: The id of the event that triggered the message, as a pseudonym; empty when none.
- `campaign_id`: Customer.io's campaign id; empty for transactional messages.
- `action_id`: Customer.io's action id; empty for transactional messages.
- `parent_action_id`: Customer.io's parent action id; empty for transactional messages.
- `subject`: The subject line (Brand A is the brand). A subject that fewer than 10 different recipients of the brand's Customer.io emails (since March 2026) received is shown as a subject_<16 hex> token, the same token for the same subject.

## cio_opened.csv (100 rows)

Customer.io's open events (the tracking image loaded, or a click arrived first) on the brand's targeting emails sent through Customer.io, as Mate's integration synced it.

Rows are every event of this kind recorded from 24 September to 7 November 2026 (UTC) on the brand's emails sent through Customer.io (the emails Mate's Customer.io send log records for the brand; that log starts in March 2026), whenever the email itself was sent, so some rows belong to emails sent before 24 September 2026, which the send logs do not hold.

- `event`: Customer.io's event name (Email Opened).
- `timestamp`: When Customer.io's data pipeline sent the event to Mate (UTC); Customer.io's own event time is not in this export.
- `id`: Customer.io's id for the event, as a pseudonym.
- `delivery_id`: Customer.io's id for the email the event belongs to, as a pseudonym (the same as in cio_sent.csv).
- `recipient_key`: The recipient's email address, as a pseudonym (one address has one recipient_key in every file).
- `customer_id`: Customer.io's customer id, as a pseudonym; empty when none.
- `user_id`: The user id the event was logged under, as a pseudonym.
- `journey_id`: Customer.io's journey id, as a pseudonym; empty when none.
- `trigger_event_id`: The id of the event that triggered the message, as a pseudonym; empty when none.
- `campaign_id`: Customer.io's campaign id; empty for transactional messages.
- `action_id`: Customer.io's action id; empty for transactional messages.
- `parent_action_id`: Customer.io's parent action id; empty for transactional messages.
- `subject`: The subject line (Brand A is the brand). A subject that fewer than 10 different recipients of the brand's Customer.io emails (since March 2026) received is shown as a subject_<16 hex> token, the same token for the same subject.
- `proxied`: true when the open was fetched through a proxy that hides the reader's identity and IP address (Customer.io's flag); empty otherwise.
- `prefetched`: true when Customer.io attributed the open to automatic fetching (Apple Mail Privacy Protection, Gmail image prefetching, or a user agent it recognises as a machine); empty otherwise.
- `synthetic`: true when Customer.io created the open itself because a click arrived before any open; empty otherwise.

## cio_clicked.csv (9 rows)

Customer.io's link-click events on the brand's targeting emails sent through Customer.io, as Mate's integration synced it.

Rows are every event of this kind recorded from 24 September to 7 November 2026 (UTC) on the brand's emails sent through Customer.io (the emails Mate's Customer.io send log records for the brand; that log starts in March 2026), whenever the email itself was sent, so some rows belong to emails sent before 24 September 2026, which the send logs do not hold.

- `event`: Customer.io's event name (Email Link Clicked).
- `timestamp`: When Customer.io's data pipeline sent the event to Mate (UTC); Customer.io's own event time is not in this export.
- `id`: Customer.io's id for the event, as a pseudonym.
- `delivery_id`: Customer.io's id for the email the event belongs to, as a pseudonym (the same as in cio_sent.csv).
- `recipient_key`: The recipient's email address, as a pseudonym (one address has one recipient_key in every file).
- `customer_id`: Customer.io's customer id, as a pseudonym; empty when none.
- `user_id`: The user id the event was logged under, as a pseudonym.
- `journey_id`: Customer.io's journey id, as a pseudonym; empty when none.
- `trigger_event_id`: The id of the event that triggered the message, as a pseudonym; empty when none.
- `campaign_id`: Customer.io's campaign id; empty for transactional messages.
- `action_id`: Customer.io's action id; empty for transactional messages.
- `parent_action_id`: Customer.io's parent action id; empty for transactional messages.
- `subject`: The subject line (Brand A is the brand). A subject that fewer than 10 different recipients of the brand's Customer.io emails (since March 2026) received is shown as a subject_<16 hex> token, the same token for the same subject.
- `machine`: true when Customer.io judged the click to be made by a machine rather than a person (security scanners, bot user agents, known proxy services, repetitive click patterns); empty otherwise.
- `link_id`: Customer.io's id for the tracked link, as a pseudonym.
- `href`: The link clicked, as host and path: the query string is removed, and ids or tokens in the path are shown as {id} or {token}.

## cio_bounced.csv (0 rows)

Customer.io's bounce events (the receiving server rejected the email) on the brand's targeting emails sent through Customer.io, as Mate's integration synced it.

Rows are every event of this kind recorded from 24 September to 7 November 2026 (UTC) on the brand's emails sent through Customer.io (the emails Mate's Customer.io send log records for the brand; that log starts in March 2026), whenever the email itself was sent.

- `event`: Customer.io's event name (Email Bounced).
- `timestamp`: When Customer.io's data pipeline sent the event to Mate (UTC); Customer.io's own event time is not in this export.
- `id`: Customer.io's id for the event, as a pseudonym.
- `delivery_id`: Customer.io's id for the email the event belongs to, as a pseudonym (the same as in cio_sent.csv).
- `recipient_key`: The recipient's email address, as a pseudonym (one address has one recipient_key in every file).
- `customer_id`: Customer.io's customer id, as a pseudonym; empty when none.
- `user_id`: The user id the event was logged under, as a pseudonym.
- `journey_id`: Customer.io's journey id, as a pseudonym; empty when none.
- `trigger_event_id`: The id of the event that triggered the message, as a pseudonym; empty when none.
- `campaign_id`: Customer.io's campaign id; empty for transactional messages.
- `action_id`: Customer.io's action id; empty for transactional messages.
- `parent_action_id`: Customer.io's parent action id; empty for transactional messages.
- `subject`: The subject line (Brand A is the brand). A subject that fewer than 10 different recipients of the brand's Customer.io emails (since March 2026) received is shown as a subject_<16 hex> token, the same token for the same subject.
- `failure_message`: The bounce message the receiving server returned, with addresses, IP addresses, host names and long numbers masked.

## cio_unsubscribed.csv (0 rows)

Customer.io's unsubscribe events on the brand's targeting emails sent through Customer.io, as Mate's integration synced it.

Rows are every event of this kind recorded from 24 September to 7 November 2026 (UTC) on the brand's emails sent through Customer.io (the emails Mate's Customer.io send log records for the brand; that log starts in March 2026), whenever the email itself was sent.

- `event`: Customer.io's event name (Email Unsubscribed).
- `timestamp`: When Customer.io's data pipeline sent the event to Mate (UTC); Customer.io's own event time is not in this export.
- `id`: Customer.io's id for the event, as a pseudonym.
- `delivery_id`: Customer.io's id for the email the event belongs to, as a pseudonym (the same as in cio_sent.csv).
- `recipient_key`: The recipient's email address, as a pseudonym (one address has one recipient_key in every file).
- `customer_id`: Customer.io's customer id, as a pseudonym; empty when none.
- `user_id`: The user id the event was logged under, as a pseudonym.
- `journey_id`: Customer.io's journey id, as a pseudonym; empty when none.
- `trigger_event_id`: The id of the event that triggered the message, as a pseudonym; empty when none.
- `campaign_id`: Customer.io's campaign id; empty for transactional messages.
- `action_id`: Customer.io's action id; empty for transactional messages.
- `parent_action_id`: Customer.io's parent action id; empty for transactional messages.
- `subject`: The subject line (Brand A is the brand). A subject that fewer than 10 different recipients of the brand's Customer.io emails (since March 2026) received is shown as a subject_<16 hex> token, the same token for the same subject.

## cio_spam.csv (0 rows)

Customer.io's marked-as-spam events (the recipient reported the email through their provider) on the brand's targeting emails sent through Customer.io, as Mate's integration synced it.

Rows are every event of this kind recorded from 24 September to 7 November 2026 (UTC) on the brand's emails sent through Customer.io (the emails Mate's Customer.io send log records for the brand; that log starts in March 2026), whenever the email itself was sent.

- `event`: Customer.io's event name (Email Marked as Spam).
- `timestamp`: When Customer.io's data pipeline sent the event to Mate (UTC); Customer.io's own event time is not in this export.
- `id`: Customer.io's id for the event, as a pseudonym.
- `delivery_id`: Customer.io's id for the email the event belongs to, as a pseudonym (the same as in cio_sent.csv).
- `recipient_key`: The recipient's email address, as a pseudonym (one address has one recipient_key in every file).
- `customer_id`: Customer.io's customer id, as a pseudonym; empty when none.
- `user_id`: The user id the event was logged under, as a pseudonym.
- `journey_id`: Customer.io's journey id, as a pseudonym; empty when none.
- `trigger_event_id`: The id of the event that triggered the message, as a pseudonym; empty when none.
- `campaign_id`: Customer.io's campaign id; empty for transactional messages.
- `action_id`: Customer.io's action id; empty for transactional messages.
- `parent_action_id`: Customer.io's parent action id; empty for transactional messages.
- `subject`: The subject line (Brand A is the brand). A subject that fewer than 10 different recipients of the brand's Customer.io emails (since March 2026) received is shown as a subject_<16 hex> token, the same token for the same subject.
