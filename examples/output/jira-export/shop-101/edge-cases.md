# You forgot 45 edge cases: Apply a coupon code at checkout

> 22 high, 20 medium, 3 low risk. Generated deterministically by [edge-oracle](https://github.com/yashkkapilesh/edge-oracle) v0.1.0.

## Story model

| | |
|---|---|
| Actor(s) | shopper |
| Roles | shopper |
| Main action | apply coupon code |
| Verbs | apply, checkout |
| Data fields | coupon code (id, max_length=20) |
| States | active, expired |

## Permission x state matrix

Each cell answers: _Can &lt;role&gt; apply the coupon code in the &lt;state&gt; state?_

| role \ state | active | expired |
|---|---|---|
| **shopper** | decide | decide |
| **anonymous** | deny | deny |

## Product decisions needed (7)

- [ ] Can coupons be combined with each other or with sale prices? (`EO-004`)
- [ ] How is a discount allocated when part of the order is refunded, and can the coupon be reused? (`EO-008`)
- [ ] Can the shopper apply the coupon code in the 'expired' state? (`EO-010`)
- [ ] Which state transitions are allowed for the coupon code? (`EO-011`)
- [ ] What is the maximum length of the coupon code, and is it identical in UI, API and database? (`EO-032`)
- [ ] Must the coupon code be unique, and is the comparison case-insensitive? (`EO-033`)
- [ ] Does 'apply coupon code' need an audit-trail entry? (`EO-038`)

## Edge-case checklist

### Inputs & data boundaries (6)

- [ ] **HIGH** `EO-001` Coupon code does not exist, belongs to someone else, or is malformed
  - Given the shopper is on the apply coupon code screen; when the shopper enters &lt;value&gt; as the coupon code and submits; then a generic 'not found / not valid' message is shown without revealing other accounts' data.
  - Examples: `a value that does not exist`, `a value from another account or tenant`, `a lower/upper-case variant`, `a value with surrounding spaces`
  - Evidence: story: '20 characters'
- [ ] **HIGH** `EO-007` Coupon code contains markup or injection-like characters
  - Given the shopper is on the apply coupon code screen; when the shopper enters &lt;value&gt; as the coupon code and submits; then the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Examples: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
  - Evidence: story: '20 characters'
- [ ] **MEDIUM** `EO-023` Coupon code has leading or trailing whitespace
  - Given the shopper is on the apply coupon code screen; when the shopper enters &lt;value&gt; as the coupon code and submits; then the value is trimmed the same way on save, on lookup and on comparison.
  - Examples: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
  - Evidence: story: '20 characters'
- [ ] **MEDIUM** `EO-024` Coupon code is empty or only whitespace
  - Given the shopper is on the apply coupon code screen; when the shopper enters &lt;value&gt; as the coupon code and submits; then an inline error says the coupon code is required and nothing is saved.
  - Examples: `""`, `"   " (spaces only)`, `"\t" (tab)`
  - Evidence: story: '20 characters'
- [ ] **MEDIUM** `EO-032` Coupon code at and beyond the maximum length (20 chars)
  - Given the shopper is on the apply coupon code screen; when the shopper enters &lt;value&gt; as the coupon code and submits; then the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Examples: `20 characters`, `21 characters`, `10,000 characters (pasted)`
  - Evidence: story: '20 characters'
- [ ] **MEDIUM** `EO-033` Coupon code duplicates an existing value (case or spacing variant)
  - Given the shopper is on the apply coupon code screen; when the shopper enters &lt;value&gt; as the coupon code and submits; then the uniqueness rule is applied consistently and the message says what to do next.
  - Examples: `exact duplicate`, `same value, different case`, `same value with trailing space`
  - Evidence: story: '20 characters'

### Business rules (5)

- [ ] **HIGH** `EO-002` Cart changes after the coupon is applied
  - Given a coupon is applied; when the shopper &lt;value&gt;; then the discount is recalculated and re-validated on every change and again at payment.
  - Examples: `changes the quantity`, `removes the discounted item`, `adds an excluded item`, `changes the shipping country`
- [ ] **HIGH** `EO-003` Coupon on ineligible items or below the minimum order
  - Given the coupon has eligibility rules; when &lt;value&gt;; then the coupon is rejected or removed with a reason and the total is recalculated.
  - Examples: `the cart only contains excluded items`, `the subtotal is below the minimum`, `items are removed so the minimum is no longer met`
- [ ] **HIGH** `EO-004` Multiple coupons or coupon plus sale price
  - Given a coupon is already applied or items are on sale; when the shopper applies &lt;value&gt;; then the stacking rule is enforced and the better/allowed combination is explained.
  - Examples: `a second coupon`, `a coupon on sale items`, `a coupon plus a gift card`
- [ ] **HIGH** `EO-008` Refund or partial return of a discounted order
  - Given the order was paid with a discount; when the shopper returns &lt;value&gt;; then the refund respects how the discount was allocated, and the coupon reuse rule is defined.
  - Examples: `one of several items`, `everything`
- [ ] **MEDIUM** `EO-025` Coupon is expired, not yet active, or fully redeemed
  - Given the shopper has items in the cart; when the shopper applies a coupon that is &lt;value&gt;; then the specific reason is shown and the order total is unchanged.
  - Examples: `expired yesterday`, `valid from tomorrow`, `at its total usage limit`, `already used by this customer`

### States & lifecycle (7)

- [ ] **HIGH** `EO-009` A record linked to the coupon code is deleted
  - Given a record linked to the coupon code has been deleted; when the shopper tries to apply the coupon code; then the dangling reference is handled gracefully and nobody sees a crash or another user's data.
- [ ] **HIGH** `EO-010` Apply the coupon code in the 'expired' state
  - Given the coupon code is in the 'expired' state; when the shopper tries to apply the coupon code; then the behaviour for 'expired' is defined, enforced on the server, and explained in the UI.
- [ ] **HIGH** `EO-011` Invalid lifecycle transition
  - Given the coupon code can be in these states: active, expired; when the shopper triggers the transition &lt;value&gt;; then only allowed transitions succeed, others are rejected server-side with a clear message.
  - Examples: `expired → active`
- [ ] **HIGH** `EO-012` State changes while the shopper is mid-way through the apply flow
  - Given the shopper has started to apply the coupon code; when another user or a background job archives, deletes or expires it before the shopper submits; then submit fails safely with an explanation and leaves no half-applied changes.
- [ ] **MEDIUM** `EO-026` Back button, refresh or deep link in the middle of the flow
  - Given the shopper is half-way through the apply flow; when the shopper presses back, refreshes or opens a bookmarked step; then the flow resumes or restarts cleanly without duplicating or losing work.
- [ ] **MEDIUM** `EO-027` First-time shopper with no existing data
  - Given the shopper has never used this feature before; when the shopper opens the apply flow; then a helpful empty state explains what to do instead of errors or a blank screen.
- [ ] **MEDIUM** `EO-034` Shopper abandons the flow and returns days later
  - Given the shopper left the apply flow unfinished; when the shopper comes back days later; then progress is restored or cleanly discarded, and stale prices, tokens or permissions are re-validated.

### Permissions & access (4)

- [ ] **HIGH** `EO-005` Signed-out visitor tries to apply the coupon code
  - Given the visitor is not signed in; when the visitor opens the apply URL or calls the API; then they are sent to sign in and returned to the same place afterwards without losing input.
- [ ] **HIGH** `EO-013` Access is revoked or downgraded mid-session
  - Given the shopper has the page open; when an admin removes or downgrades the shopper's access, then the shopper submits; then the next request is denied even with an open tab or cached token.
- [ ] **HIGH** `EO-014` Accessing another account's coupon code by changing an ID
  - Given the shopper belongs to one account or workspace; when the shopper changes an ID in the URL or request to &lt;value&gt;; then the request is rejected with 'not found' and the attempt is logged.
  - Examples: `an ID from another workspace`, `the next sequential ID`, `a guessed UUID`
- [ ] **MEDIUM** `EO-028` Session expires while the shopper is filling in the form
  - Given the shopper has been idle long enough for the session to expire; when the shopper submits; then the shopper re-authenticates and the input is preserved; no silent data loss.

### Concurrency (6)

- [ ] **HIGH** `EO-006` Double-click or double-submit when trying to apply the coupon code
  - Given the shopper is about to apply the coupon code; when the shopper clicks submit twice quickly, or the request is retried; then exactly one result is created or charged: the button is disabled while pending and the server is idempotent.
- [ ] **HIGH** `EO-015` Two people apply the same coupon code at the same time
  - Given two users have the same coupon code open; when both submit changes within seconds; then the second save detects the conflict (version check) instead of silently overwriting.
- [ ] **HIGH** `EO-016` Two users claim the last available unit at the same moment
  - Given only one unit is left; when two users submit for &lt;value&gt; within the same second; then exactly one succeeds and the other gets a clear 'no longer available' message (no overselling).
  - Examples: `the last coupon redemption`, `the last seat`, `the last item in stock`
- [ ] **MEDIUM** `EO-029` Shopper acts on stale data
  - Given the page has been open for hours; when the shopper submits after &lt;value&gt;; then the server re-validates and shows what changed before committing.
  - Examples: `the price changed`, `the item went out of stock`, `the shopper's permissions changed`, `the record was deleted`
- [ ] **MEDIUM** `EO-035` Same flow open in two tabs or devices
  - Given the shopper has the flow open on two devices; when the shopper completes it on one and then on the other; then the second attempt sees the current state instead of repeating the action.
- [ ] **MEDIUM** `EO-041` A background job runs while the shopper tries to apply the coupon code
  - Given a scheduled job (expiry, sync, cleanup) is due; when the job runs while the shopper submits; then the job and the user action are serialised so neither overwrites the other.

### Network & integrations (5)

- [ ] **HIGH** `EO-017` A third-party dependency fails
  - Given the apply flow depends on an external service; when &lt;value&gt;; then the shopper sees a graceful message, the work is safely retried or queued, and nothing is left half-done.
  - Examples: `the provider returns 5xx`, `the provider rate-limits us`, `a webhook never arrives`, `the provider responds after 30 s`
- [ ] **HIGH** `EO-018` Partial failure: some steps succeed and others fail
  - Given the apply flow has several steps; when &lt;value&gt;; then the system is consistent: rolled back, or the partial result is reported with a way to finish.
  - Examples: `charged but no order created`, `3 of 5 invites sent`, `200 of 1,000 rows imported`
- [ ] **HIGH** `EO-019` Request times out but the server actually completed it
  - Given the server finishes the work after the client gave up; when the shopper retries; then the retry is recognised (idempotency key) and the true result is shown.
- [ ] **HIGH** `EO-020` Webhook or callback arrives twice, late or out of order
  - Given an external event confirms the apply; when the event is &lt;value&gt;; then events are processed idempotently and in the right order.
  - Examples: `delivered twice`, `delivered after a newer event`, `never delivered`
- [ ] **MEDIUM** `EO-030` Connection drops or is very slow while trying to apply the coupon code
  - Given the shopper is on a flaky connection; when the request is slow or the connection drops; then the UI shows a pending state, retries do not duplicate, and the shopper can tell whether it worked.

### Limits & scale (2)

- [ ] **HIGH** `EO-021` Rapidly repeated attempts to apply the coupon code (scripts or abuse)
  - Given a script or impatient user repeats the action; when the action is performed &lt;value&gt;; then per-user and per-IP rate limits apply with a clear retry-after message.
  - Examples: `100 times a minute`, `with thousands of guessed codes`
- [ ] **MEDIUM** `EO-036` Very large data volume (10,000+ records)
  - Given the account holds a very large number of records; when the shopper performs the apply flow; then screens stay responsive, exports stream, and bulk actions are batched.

### Security & privacy (4)

- [ ] **HIGH** `EO-022` Personal data leaks into URLs, logs, errors or analytics
  - Given the apply flow handles personal data; when an error occurs or analytics fire; then PII is masked in logs, absent from URLs and never shown in error messages.
- [ ] **MEDIUM** `EO-037` Responses reveal whether an account or code exists
  - Given an attacker probes the apply flow; when they compare responses for &lt;value&gt;; then messages and response times do not reveal which values are valid.
  - Examples: `a known vs unknown email`, `a valid vs invalid code`
- [ ] **MEDIUM** `EO-038` Sensitive change is missing from the audit log
  - Given the shopper performs the apply; when an admin later investigates what happened; then who, what, when and before/after values are recorded.
- [ ] **MEDIUM** `EO-042` Request is replayed or forged (CSRF)
  - Given the shopper is signed in; when a malicious page or an old captured request repeats the apply; then CSRF protection and one-time tokens reject the replay.

### Localization & accessibility (6)

- [ ] **MEDIUM** `EO-031` Locale-specific number, date and currency formats
  - Given the shopper uses the &lt;value&gt; locale; when the shopper completes the apply flow; then numbers, dates and currencies are parsed and displayed in the user's locale.
  - Examples: `de-DE (1.234,56)`, `en-GB (12/03/2026)`, `ja-JP (¥1,000)`, `ar-EG (RTL, Arabic-Indic digits)`
- [ ] **MEDIUM** `EO-039` Keyboard-only user tries to apply the coupon code
  - Given the shopper cannot use a mouse; when the shopper completes the apply flow with the keyboard; then every control is reachable with Tab, focus is visible, and there are no keyboard traps.
- [ ] **MEDIUM** `EO-040` Screen-reader user tries to apply the coupon code
  - Given the shopper uses a screen reader; when the shopper completes the apply flow and triggers an error; then every field has a label, errors are announced (aria-live) and focus moves to the first error.
- [ ] **LOW** `EO-043` Status shown by colour alone
  - Given the flow shows success, warning or error states; when a colour-blind shopper reads the status; then status is conveyed with text or icons as well as colour, with sufficient contrast.
- [ ] **LOW** `EO-044` 200% zoom or a small mobile screen
  - Given the shopper uses 200% zoom or a 320 px wide screen; when the shopper completes the apply flow; then nothing is cut off and no horizontal scrolling is needed for core actions.
- [ ] **LOW** `EO-045` Translated text is longer or right-to-left
  - Given the UI is translated; when the shopper views the apply flow in German or Arabic; then labels wrap rather than truncate and the layout mirrors correctly for RTL.

---
Share it: 45 forgotten edge cases, 22 high risk. Made with [edge-oracle](https://github.com/yashkkapilesh/edge-oracle).
