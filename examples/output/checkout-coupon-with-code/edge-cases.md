# You forgot 75 edge cases: Apply a coupon code at checkout

> 42 high, 29 medium, 4 low risk; 6 already covered by checkout-coupon.feature. Generated deterministically by [edge-oracle](https://github.com/yashkkapilesh/edge-oracle) v0.1.0.

## Story model

| | |
|---|---|
| Actor(s) | shopper |
| Roles | shopper, store admin, owner, support agent |
| Main action | apply coupon code |
| Verbs | apply, checkout, order, enter, archive, update, remove, pay, redeem |
| Data fields | coupon code (id, max_length=20, min_length=3), order total (money), discount percentage (percentage, max_value=90, min_value=1), amount (money) |
| States | active, expired, archived, redeemed, draft, paused, pending, paid |
| Code scan | 31 findings (states, roles, enums, limits) |

## Permission x state matrix

Each cell answers: _Can &lt;role&gt; apply the coupon code in the &lt;state&gt; state?_

| role \ state | active | expired | archived | redeemed | draft | paused | pending | paid |
|---|---|---|---|---|---|---|---|---|
| **shopper** | decide | decide | decide | decide | decide | decide | decide | decide |
| **store admin** | decide | decide | decide | decide | decide | decide | decide | decide |
| **owner** | allow? | allow? | allow? | allow? | allow? | allow? | allow? | allow? |
| **support agent** | decide | decide | decide | decide | decide | decide | decide | decide |
| **anonymous** | deny | deny | deny | deny | deny | deny | deny | deny |

## Product decisions needed (22)

- [ ] Which limit for the coupon code is correct? (story says max_length=20, code web/checkout.ts:14 says 16) (`EO-001`)
- [ ] Which rounding rule and which currencies apply to the amount? (`EO-004`)
- [ ] Which rounding rule and which currencies apply to the order total? (`EO-005`)
- [ ] Can coupons be combined with each other or with sale prices? (`EO-008`)
- [ ] What happens when discounts exceed the amount? (`EO-012`)
- [ ] What happens when discounts exceed the order total? (`EO-016`)
- [ ] How is a discount allocated when part of the order is refunded, and can the coupon be reused? (`EO-018`)
- [ ] Can the shopper apply the coupon code in the 'archived' state? (`EO-020`)
- [ ] Can the shopper apply the coupon code in the 'draft' state? (`EO-021`)
- [ ] Can the shopper apply the coupon code in the 'paid' state? (`EO-022`)
- [ ] Can the shopper apply the coupon code in the 'paused' state? (`EO-023`)
- [ ] Can the shopper apply the coupon code in the 'pending' state? (`EO-024`)
- [ ] Can the shopper apply the coupon code in the 'redeemed' state? (`EO-025`)
- [ ] Which state transitions are allowed for the coupon code? (`EO-026`)
- [ ] Which actions on the coupon code may an owner perform? (`EO-030`)
- [ ] Which actions on the coupon code may a shopper perform? (`EO-031`)
- [ ] Which actions on the coupon code may a store admin perform? (`EO-032`)
- [ ] Which actions on the coupon code may a support agent perform? (`EO-033`)
- [ ] What is the maximum length of the coupon code, and is it identical in UI, API and database? (`EO-044`)
- [ ] What are the allowed minimum and maximum for the discount percentage? (`EO-045`)
- [ ] Must the coupon code be unique, and is the comparison case-insensitive? (`EO-055`)
- [ ] Does 'apply coupon code' need an audit-trail entry? (`EO-065`)

## Edge-case checklist

### Inputs & data boundaries (21)

- [ ] **HIGH** `EO-001` Story and code disagree on the coupon code limit
  - Given the story and the code define different limits (story says max_length=20, code web/checkout.ts:14 says 16); when the shopper enters a coupon code between the two limits; then one source of truth is agreed and UI, API, database and acceptance criteria all match it.
  - Evidence: conflict: story says max_length=20, code web/checkout.ts:14 says 16
- [ ] **HIGH** `EO-002` Coupon code does not exist, belongs to someone else, or is malformed
  - Given the shopper is on the apply coupon code screen; when the shopper enters &lt;value&gt; as the coupon code and submits; then a generic 'not found / not valid' message is shown without revealing other accounts' data.
  - Examples: `a value that does not exist`, `a value from another account or tenant`, `a lower/upper-case variant`, `a value with surrounding spaces`
  - Evidence: story: '20 characters'; conflict: story says max_length=20, code web/checkout.ts:14 says 16; code: web/checkout.ts:14 couponCode min_length=3
- [ ] **HIGH** `EO-003` Discount percentage is negative
  - Given the shopper is on the apply coupon code screen; when the discount percentage is set to &lt;value&gt; (via the UI, the API or an admin setting); then negative values are rejected server-side even if the UI blocks them.
  - Examples: `-1`, `-0.01`
  - Evidence: code: backend/models.py:23 discount_percentage max_value=90; code: backend/models.py:23 discount_percentage min_value=1
- [ ] **HIGH** `EO-004` Rounding of amount across discounts, tax and currencies
  - Given the order contains discounted and taxed lines; when the amount is calculated for &lt;value&gt;; then the rounding rule is defined, the total equals the sum of displayed lines, and zero- and three-decimal currencies render correctly.
  - Examples: `€10.005`, `¥1000 (zero-decimal currency)`, `$0.01 after a 33% discount`, `BHD 1.234 (three-decimal currency)`
- [ ] **HIGH** `EO-005` Rounding of order total across discounts, tax and currencies
  - Given the order contains discounted and taxed lines; when the order total is calculated for &lt;value&gt;; then the rounding rule is defined, the total equals the sum of displayed lines, and zero- and three-decimal currencies render correctly.
  - Examples: `€10.005`, `¥1000 (zero-decimal currency)`, `$0.01 after a 33% discount`, `BHD 1.234 (three-decimal currency)`
- [ ] **HIGH** `EO-010` Amount has unexpected decimal precision
  - Given the shopper is on the apply coupon code screen; when the amount is set to &lt;value&gt; (via the UI, the API or an admin setting); then whole-number fields reject fractions and money keeps exact precision (no floating-point drift).
  - Examples: `1.5`, `0.005`, `1e3`, `0.1 + 0.2`
- [ ] **HIGH** `EO-011` Amount is negative
  - Given the shopper is on the apply coupon code screen; when the amount is set to &lt;value&gt; (via the UI, the API or an admin setting); then negative values are rejected server-side even if the UI blocks them.
  - Examples: `-1`, `-0.01`
- [ ] **HIGH** `EO-012` Amount would go below zero after discounts or credits
  - Given discounts and credits are applied; when the amount is recalculated for &lt;value&gt;; then the amount is floored at zero (or blocked) and never produces a negative charge or payout.
  - Examples: `discount larger than subtotal`, `100% discount plus shipping`, `refund larger than amount paid`
- [ ] **HIGH** `EO-013` Coupon code contains markup or injection-like characters
  - Given the shopper is on the apply coupon code screen; when the shopper enters &lt;value&gt; as the coupon code and submits; then the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Examples: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
  - Evidence: story: '20 characters'; conflict: story says max_length=20, code web/checkout.ts:14 says 16; code: web/checkout.ts:14 couponCode min_length=3
- [ ] **HIGH** `EO-014` Discount percentage has unexpected decimal precision
  - Given the shopper is on the apply coupon code screen; when the discount percentage is set to &lt;value&gt; (via the UI, the API or an admin setting); then whole-number fields reject fractions and money keeps exact precision (no floating-point drift).
  - Examples: `1.5`, `0.005`, `1e3`, `0.1 + 0.2`
  - Evidence: code: backend/models.py:23 discount_percentage max_value=90; code: backend/models.py:23 discount_percentage min_value=1
- [ ] **HIGH** `EO-015` Discount percentage is extremely large
  - Given the shopper is on the apply coupon code screen; when the discount percentage is set to &lt;value&gt; (via the UI, the API or an admin setting); then the value is rejected or capped before it overflows storage or downstream systems.
  - Examples: `999999999999`, `2147483648`, `9.99e+20`
  - Evidence: code: backend/models.py:23 discount_percentage max_value=90; code: backend/models.py:23 discount_percentage min_value=1
- [ ] **HIGH** `EO-016` Order total would go below zero after discounts or credits
  - Given discounts and credits are applied; when the order total is recalculated for &lt;value&gt;; then the order total is floored at zero (or blocked) and never produces a negative charge or payout.
  - Examples: `discount larger than subtotal`, `100% discount plus shipping`, `refund larger than amount paid`
- [ ] **MEDIUM** `EO-043` Amount is zero
  - Given the shopper is on the apply coupon code screen; when the amount is set to &lt;value&gt; (via the UI, the API or an admin setting); then zero is either accepted with a defined meaning or rejected with a clear message.
  - Examples: `0`, `0.00`
- [ ] **MEDIUM** `EO-044` Coupon code at and beyond the maximum length (20 chars)
  - Given the shopper is on the apply coupon code screen; when the shopper enters &lt;value&gt; as the coupon code and submits; then the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Examples: `20 characters`, `21 characters`, `10,000 characters (pasted)`
  - Evidence: story: '20 characters'; conflict: story says max_length=20, code web/checkout.ts:14 says 16; code: web/checkout.ts:14 couponCode min_length=3
- [ ] **MEDIUM** `EO-045` Discount percentage at the edges of the allowed range (1 to 90)
  - Given the shopper is on the apply coupon code screen; when the discount percentage is set to &lt;value&gt; (via the UI, the API or an admin setting); then inclusive/exclusive bounds are explicit and identical in UI, API and validation messages.
  - Examples: `0`, `1`, `90`, `91`
  - Evidence: code: backend/models.py:23 discount_percentage max_value=90; code: backend/models.py:23 discount_percentage min_value=1
- [ ] **MEDIUM** `EO-046` Discount percentage is zero
  - Given the shopper is on the apply coupon code screen; when the discount percentage is set to &lt;value&gt; (via the UI, the API or an admin setting); then zero is either accepted with a defined meaning or rejected with a clear message.
  - Examples: `0`, `0.00`
  - Evidence: code: backend/models.py:23 discount_percentage max_value=90; code: backend/models.py:23 discount_percentage min_value=1
- [ ] **MEDIUM** `EO-047` Discount percentage outside 0-100 or with long decimals
  - Given the shopper is on the apply coupon code screen; when the discount percentage is set to &lt;value&gt; (via the UI, the API or an admin setting); then percentages are bounded and stored with defined precision.
  - Examples: `100`, `100.01`, `-5`, `33.3333`
  - Evidence: code: backend/models.py:23 discount_percentage max_value=90; code: backend/models.py:23 discount_percentage min_value=1
- [ ] **MEDIUM** `EO-054` Amount contains non-numeric or locale-formatted input
  - Given the shopper is on the apply coupon code screen; when the amount is set to &lt;value&gt; (via the UI, the API or an admin setting); then input is parsed predictably (or rejected) regardless of locale separators.
  - Examples: `"abc"`, `"1,5" (comma decimal)`, `"1.000" (thousands dot)`, `"١٢" (Arabic-Indic digits)`
- [ ] **MEDIUM** `EO-055` Coupon code duplicates an existing value (case or spacing variant)
  - Given the shopper is on the apply coupon code screen; when the shopper enters &lt;value&gt; as the coupon code and submits; then the uniqueness rule is applied consistently and the message says what to do next.
  - Examples: `exact duplicate`, `same value, different case`, `same value with trailing space`
  - Evidence: story: '20 characters'; conflict: story says max_length=20, code web/checkout.ts:14 says 16; code: web/checkout.ts:14 couponCode min_length=3
- [ ] **MEDIUM** `EO-056` Discount percentage contains non-numeric or locale-formatted input
  - Given the shopper is on the apply coupon code screen; when the discount percentage is set to &lt;value&gt; (via the UI, the API or an admin setting); then input is parsed predictably (or rejected) regardless of locale separators.
  - Examples: `"abc"`, `"1,5" (comma decimal)`, `"1.000" (thousands dot)`, `"١٢" (Arabic-Indic digits)`
  - Evidence: code: backend/models.py:23 discount_percentage max_value=90; code: backend/models.py:23 discount_percentage min_value=1
- [ ] **MEDIUM** `EO-068` Amount is extremely large
  - Given the shopper is on the apply coupon code screen; when the amount is set to &lt;value&gt; (via the UI, the API or an admin setting); then the value is rejected or capped before it overflows storage or downstream systems.
  - Examples: `999999999999`, `2147483648`, `9.99e+20`

### Business rules (5)

- [ ] **HIGH** `EO-006` Cart changes after the coupon is applied
  - Given a coupon is applied; when the shopper &lt;value&gt;; then the discount is recalculated and re-validated on every change and again at payment.
  - Examples: `changes the quantity`, `removes the discounted item`, `adds an excluded item`, `changes the shipping country`
- [ ] **HIGH** `EO-007` Coupon on ineligible items or below the minimum order
  - Given the coupon has eligibility rules; when &lt;value&gt;; then the coupon is rejected or removed with a reason and the total is recalculated.
  - Examples: `the cart only contains excluded items`, `the subtotal is below the minimum`, `items are removed so the minimum is no longer met`
- [ ] **HIGH** `EO-008` Multiple coupons or coupon plus sale price
  - Given a coupon is already applied or items are on sale; when the shopper applies &lt;value&gt;; then the stacking rule is enforced and the better/allowed combination is explained.
  - Examples: `a second coupon`, `a coupon on sale items`, `a coupon plus a gift card`
- [ ] **HIGH** `EO-017` Price, tax or shipping changes between cart and payment
  - Given the cart was built earlier; when the price, tax or shipping changes before payment; then the shopper sees and confirms the new total before being charged.
- [ ] **HIGH** `EO-018` Refund or partial return of a discounted order
  - Given the order was paid with a discount; when the shopper returns &lt;value&gt;; then the refund respects how the discount was allocated, and the coupon reuse rule is defined.
  - Examples: `one of several items`, `everything`

### States & lifecycle (12)

- [ ] **HIGH** `EO-019` A record linked to the coupon code is deleted
  - Given a record linked to the coupon code has been deleted; when the shopper tries to apply the coupon code; then the dangling reference is handled gracefully and nobody sees a crash or another user's data.
- [ ] **HIGH** `EO-020` Apply the coupon code in the 'archived' state
  - Given the coupon code is in the 'archived' state; when the shopper tries to apply the coupon code; then the behaviour for 'archived' is defined, enforced on the server, and explained in the UI.
- [ ] **HIGH** `EO-021` Apply the coupon code in the 'draft' state
  - Given the coupon code is in the 'draft' state; when the shopper tries to apply the coupon code; then the behaviour for 'draft' is defined, enforced on the server, and explained in the UI.
- [ ] **HIGH** `EO-022` Apply the coupon code in the 'paid' state
  - Given the coupon code is in the 'paid' state; when the shopper tries to apply the coupon code; then the behaviour for 'paid' is defined, enforced on the server, and explained in the UI.
- [ ] **HIGH** `EO-023` Apply the coupon code in the 'paused' state
  - Given the coupon code is in the 'paused' state; when the shopper tries to apply the coupon code; then the behaviour for 'paused' is defined, enforced on the server, and explained in the UI.
- [ ] **HIGH** `EO-024` Apply the coupon code in the 'pending' state
  - Given the coupon code is in the 'pending' state; when the shopper tries to apply the coupon code; then the behaviour for 'pending' is defined, enforced on the server, and explained in the UI.
- [ ] **HIGH** `EO-025` Apply the coupon code in the 'redeemed' state
  - Given the coupon code is in the 'redeemed' state; when the shopper tries to apply the coupon code; then the behaviour for 'redeemed' is defined, enforced on the server, and explained in the UI.
- [ ] **HIGH** `EO-026` Invalid lifecycle transition
  - Given the coupon code can be in these states: active, expired, archived, redeemed, draft, paused, pending, paid; when the shopper triggers the transition &lt;value&gt;; then only allowed transitions succeed, others are rejected server-side with a clear message.
  - Examples: `expired → active`, `expired → draft`, `expired → paused`, `expired → pending`, `expired → paid`
- [ ] **HIGH** `EO-027` State changes while the shopper is mid-way through the apply flow
  - Given the shopper has started to apply the coupon code; when another user or a background job archives, deletes or expires it before the shopper submits; then submit fails safely with an explanation and leaves no half-applied changes.
- [ ] **MEDIUM** `EO-048` Back button, refresh or deep link in the middle of the flow
  - Given the shopper is half-way through the apply flow; when the shopper presses back, refreshes or opens a bookmarked step; then the flow resumes or restarts cleanly without duplicating or losing work.
- [ ] **MEDIUM** `EO-049` First-time shopper with no existing data
  - Given the shopper has never used this feature before; when the shopper opens the apply flow; then a helpful empty state explains what to do instead of errors or a blank screen.
- [ ] **MEDIUM** `EO-057` Shopper abandons the flow and returns days later
  - Given the shopper left the apply flow unfinished; when the shopper comes back days later; then progress is restored or cleanly discarded, and stale prices, tokens or permissions are re-validated.

### Permissions & access (8)

- [ ] **HIGH** `EO-009` Signed-out visitor tries to apply the coupon code
  - Given the visitor is not signed in; when the visitor opens the apply URL or calls the API; then they are sent to sign in and returned to the same place afterwards without losing input.
- [ ] **HIGH** `EO-028` Access is revoked or downgraded mid-session
  - Given the shopper has the page open; when an admin removes or downgrades the shopper's access, then the shopper submits; then the next request is denied even with an open tab or cached token.
- [ ] **HIGH** `EO-029` Accessing another account's coupon code by changing an ID
  - Given the shopper belongs to one account or workspace; when the shopper changes an ID in the URL or request to &lt;value&gt;; then the request is rejected with 'not found' and the attempt is logged.
  - Examples: `an ID from another workspace`, `the next sequential ID`, `a guessed UUID`
- [ ] **HIGH** `EO-030` Owner tries to apply the coupon code beyond their permissions
  - Given the shopper is signed in as an owner; when the owner calls the action directly (URL or API), bypassing hidden buttons; then the server enforces the owner's permissions and the UI hides or disables what they cannot do.
- [ ] **HIGH** `EO-031` Shopper tries to apply the coupon code beyond their permissions
  - Given the shopper is signed in as a shopper; when the shopper calls the action directly (URL or API), bypassing hidden buttons; then the server enforces the shopper's permissions and the UI hides or disables what they cannot do.
- [ ] **HIGH** `EO-032` Store admin tries to apply the coupon code beyond their permissions
  - Given the shopper is signed in as a store admin; when the store admin calls the action directly (URL or API), bypassing hidden buttons; then the server enforces the store admin's permissions and the UI hides or disables what they cannot do.
- [ ] **HIGH** `EO-033` Support agent tries to apply the coupon code beyond their permissions
  - Given the shopper is signed in as a support agent; when the support agent calls the action directly (URL or API), bypassing hidden buttons; then the server enforces the support agent's permissions and the UI hides or disables what they cannot do.
- [ ] **MEDIUM** `EO-050` Session expires while the shopper is filling in the form
  - Given the shopper has been idle long enough for the session to expire; when the shopper submits; then the shopper re-authenticates and the input is preserved; no silent data loss.

### Concurrency (5)

- [ ] **HIGH** `EO-034` Two people apply the same coupon code at the same time
  - Given two users have the same coupon code open; when both submit changes within seconds; then the second save detects the conflict (version check) instead of silently overwriting.
- [ ] **HIGH** `EO-035` Two users claim the last available unit at the same moment
  - Given only one unit is left; when two users submit for &lt;value&gt; within the same second; then exactly one succeeds and the other gets a clear 'no longer available' message (no overselling).
  - Examples: `the last coupon redemption`, `the last seat`, `the last item in stock`
- [ ] **MEDIUM** `EO-051` Shopper acts on stale data
  - Given the page has been open for hours; when the shopper submits after &lt;value&gt;; then the server re-validates and shows what changed before committing.
  - Examples: `the price changed`, `the item went out of stock`, `the shopper's permissions changed`, `the record was deleted`
- [ ] **MEDIUM** `EO-058` Same flow open in two tabs or devices
  - Given the shopper has the flow open on two devices; when the shopper completes it on one and then on the other; then the second attempt sees the current state instead of repeating the action.
- [ ] **MEDIUM** `EO-069` A background job runs while the shopper tries to apply the coupon code
  - Given a scheduled job (expiry, sync, cleanup) is due; when the job runs while the shopper submits; then the job and the user action are serialised so neither overwrites the other.

### Network & integrations (5)

- [ ] **HIGH** `EO-036` A third-party dependency fails
  - Given the apply flow depends on an external service; when &lt;value&gt;; then the shopper sees a graceful message, the work is safely retried or queued, and nothing is left half-done.
  - Examples: `the provider returns 5xx`, `the provider rate-limits us`, `a webhook never arrives`, `the provider responds after 30 s`
- [ ] **HIGH** `EO-037` Partial failure: some steps succeed and others fail
  - Given the apply flow has several steps; when &lt;value&gt;; then the system is consistent: rolled back, or the partial result is reported with a way to finish.
  - Examples: `charged but no order created`, `3 of 5 invites sent`, `200 of 1,000 rows imported`
- [ ] **HIGH** `EO-038` Request times out but the server actually completed it
  - Given the server finishes the work after the client gave up; when the shopper retries; then the retry is recognised (idempotency key) and the true result is shown.
- [ ] **HIGH** `EO-039` Webhook or callback arrives twice, late or out of order
  - Given an external event confirms the apply; when the event is &lt;value&gt;; then events are processed idempotently and in the right order.
  - Examples: `delivered twice`, `delivered after a newer event`, `never delivered`
- [ ] **MEDIUM** `EO-052` Connection drops or is very slow while trying to apply the coupon code
  - Given the shopper is on a flaky connection; when the request is slow or the connection drops; then the UI shows a pending state, retries do not duplicate, and the shopper can tell whether it worked.

### Limits & scale (2)

- [ ] **HIGH** `EO-040` Rapidly repeated attempts to apply the coupon code (scripts or abuse)
  - Given a script or impatient user repeats the action; when the action is performed &lt;value&gt;; then per-user and per-IP rate limits apply with a clear retry-after message.
  - Examples: `100 times a minute`, `with thousands of guessed codes`
- [ ] **MEDIUM** `EO-059` Very large data volume (10,000+ records)
  - Given the account holds a very large number of records; when the shopper performs the apply flow; then screens stay responsive, exports stream, and bulk actions are batched.

### Notifications & side effects (6)

- [ ] **HIGH** `EO-041` User-entered text appears inside the notification
  - Given the notification includes text typed by a user; when the text contains HTML, links or very long content; then content is escaped in HTML email, links cannot be injected, and the message cannot be used for phishing.
- [ ] **MEDIUM** `EO-060` Notification is sent twice
  - Given the apply triggers a notification; when the request is retried or double-submitted; then notifications are deduplicated per event: at most one message per event.
- [ ] **MEDIUM** `EO-061` Recipient bounces or has unsubscribed
  - Given the recipient address is invalid or unsubscribed; when the system sends the notification; then the bounce is surfaced to the shopper and transactional vs marketing rules are respected.
- [ ] **MEDIUM** `EO-062` Resend is abused to spam a recipient
  - Given the shopper can resend the notification; when the shopper presses resend many times or targets many addresses; then resend is rate-limited and abuse is detectable.
- [ ] **MEDIUM** `EO-063` Shopper undoes or cancels after the notification went out
  - Given a notification has already been sent; when &lt;value&gt;; then a follow-up is sent or the link is invalidated, and the old link shows a friendly 'no longer valid' page.
  - Examples: `the invite is revoked after the email was sent`, `the order is cancelled after the receipt`, `the change is undone`
- [ ] **LOW** `EO-073` Notification uses the recipient's language and time zone
  - Given the recipient's locale differs from the sender's; when the notification is sent; then dates, times and language follow the recipient's preferences.

### Security & privacy (5)

- [ ] **HIGH** `EO-042` Personal data leaks into URLs, logs, errors or analytics
  - Given the apply flow handles personal data; when an error occurs or analytics fire; then PII is masked in logs, absent from URLs and never shown in error messages.
- [ ] **MEDIUM** `EO-064` Responses reveal whether an account or code exists
  - Given an attacker probes the apply flow; when they compare responses for &lt;value&gt;; then messages and response times do not reveal which values are valid.
  - Examples: `a known vs unknown email`, `a valid vs invalid code`
- [ ] **MEDIUM** `EO-065` Sensitive change is missing from the audit log
  - Given the shopper performs the apply; when an admin later investigates what happened; then who, what, when and before/after values are recorded.
- [ ] **MEDIUM** `EO-070` Data erasure after account deletion
  - Given a user involved in the apply deletes their account; when the coupon code is viewed later; then personal data is erased or anonymised per policy while business records remain consistent.
- [ ] **MEDIUM** `EO-071` Request is replayed or forged (CSRF)
  - Given the shopper is signed in; when a malicious page or an old captured request repeats the apply; then CSRF protection and one-time tokens reject the replay.

### Localization & accessibility (6)

- [ ] **MEDIUM** `EO-053` Locale-specific number, date and currency formats
  - Given the shopper uses the &lt;value&gt; locale; when the shopper completes the apply flow; then numbers, dates and currencies are parsed and displayed in the user's locale.
  - Examples: `de-DE (1.234,56)`, `en-GB (12/03/2026)`, `ja-JP (¥1,000)`, `ar-EG (RTL, Arabic-Indic digits)`
- [ ] **MEDIUM** `EO-066` Keyboard-only user tries to apply the coupon code
  - Given the shopper cannot use a mouse; when the shopper completes the apply flow with the keyboard; then every control is reachable with Tab, focus is visible, and there are no keyboard traps.
- [ ] **MEDIUM** `EO-067` Screen-reader user tries to apply the coupon code
  - Given the shopper uses a screen reader; when the shopper completes the apply flow and triggers an error; then every field has a label, errors are announced (aria-live) and focus moves to the first error.
- [ ] **LOW** `EO-072` Status shown by colour alone
  - Given the flow shows success, warning or error states; when a colour-blind shopper reads the status; then status is conveyed with text or icons as well as colour, with sufficient contrast.
- [ ] **LOW** `EO-074` 200% zoom or a small mobile screen
  - Given the shopper uses 200% zoom or a 320 px wide screen; when the shopper completes the apply flow; then nothing is cut off and no horizontal scrolling is needed for core actions.
- [ ] **LOW** `EO-075` Translated text is longer or right-to-left
  - Given the UI is translated; when the shopper views the apply flow in German or Arabic; then labels wrap rather than truncate and the layout mirrors correctly for RTL.

## Already covered by checkout-coupon.feature (6)

- [x] `EO-076` Payment is declined or 3-D Secure is abandoned ← checkout-coupon.feature:24 Payment declined keeps the coupon unused
- [x] `EO-077` Double-click or double-submit when trying to apply the coupon code ← checkout-coupon.feature:29 Double click on Pay
- [x] `EO-078` Apply the coupon code in the 'expired' state ← checkout-coupon.feature:14 Expired coupon is rejected
- [x] `EO-079` Coupon code has leading or trailing whitespace ← checkout-coupon.feature:20 Coupon code with surrounding spaces
- [x] `EO-080` Coupon code is empty or only whitespace ← checkout-coupon.feature:9 Coupon code left empty
- [x] `EO-081` Coupon is expired, not yet active, or fully redeemed ← checkout-coupon.feature:14 Expired coupon is rejected

---
Share it: 75 forgotten edge cases, 42 high risk. Made with [edge-oracle](https://github.com/yashkkapilesh/edge-oracle).
