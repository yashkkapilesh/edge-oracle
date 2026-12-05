# You forgot 75 edge cases

**Apply a coupon code at checkout**. 75 of the 81 edge cases checked for this story are not covered by checkout-coupon.feature.

| High risk | Medium | Low | Product decisions | Role x state cells open | Already covered |
|---:|---:|---:|---:|---:|---:|
| **42** | 29 | 4 | 22 | 32 | 6 |

## Where the risk sits

Forgotten edge cases by likelihood and impact. Bold cells are high risk.

| Likelihood \ impact | Minor | Moderate | Severe |
|---|---:|---:|---:|
| **Likely** | · | 11 | **9** |
| **Possible** | 3 | 14 | **33** |
| **Unlikely** | · | 1 | 4 |

## Product decisions to make (22)

- [ ] Which limit for the coupon code is correct? (story says max_length=20, code web/checkout.ts:14 says 16) `EO-001`
- [ ] Which rounding rule and which currencies apply to the amount? `EO-004`
- [ ] Which rounding rule and which currencies apply to the order total? `EO-005`
- [ ] Can coupons be combined with each other or with sale prices? `EO-008`
- [ ] What happens when discounts exceed the amount? `EO-012`
- [ ] What happens when discounts exceed the order total? `EO-016`
- [ ] How is a discount allocated when part of the order is refunded, and can the coupon be reused? `EO-018`
- [ ] Can the shopper apply the coupon code in the 'archived' state? `EO-020`
- [ ] Can the shopper apply the coupon code in the 'draft' state? `EO-021`
- [ ] Can the shopper apply the coupon code in the 'paid' state? `EO-022`
- [ ] Can the shopper apply the coupon code in the 'paused' state? `EO-023`
- [ ] Can the shopper apply the coupon code in the 'pending' state? `EO-024`
- [ ] Can the shopper apply the coupon code in the 'redeemed' state? `EO-025`
- [ ] Which state transitions are allowed for the coupon code? `EO-026`
- [ ] Which actions on the coupon code may an owner perform? `EO-030`
- [ ] Which actions on the coupon code may a shopper perform? `EO-031`
- [ ] Which actions on the coupon code may a store admin perform? `EO-032`
- [ ] Which actions on the coupon code may a support agent perform? `EO-033`
- [ ] What is the maximum length of the coupon code, and is it identical in UI, API and database? `EO-044`
- [ ] What are the allowed minimum and maximum for the discount percentage? `EO-045`
- [ ] Must the coupon code be unique, and is the comparison case-insensitive? `EO-055`
- [ ] Does 'apply coupon code' need an audit-trail entry? `EO-065`

## Who can do what, in which state

Each cell answers: _Can &lt;role&gt; apply the coupon code in the &lt;state&gt; state?_ **Decide** means nobody has said yet, _Allow?_ means probably allowed (confirm it), _Deny_ means expected to be blocked.

| Role | active | expired | archived | redeemed | draft | paused | pending | paid | Open |
|---|---|---|---|---|---|---|---|---|---:|
| **shopper** | **Decide** | **Decide** | **Decide** | **Decide** | **Decide** | **Decide** | **Decide** | **Decide** | 8 |
| **store admin** | **Decide** | **Decide** | **Decide** | **Decide** | **Decide** | **Decide** | **Decide** | **Decide** | 8 |
| **owner** | Allow? | Allow? | Allow? | Allow? | Allow? | Allow? | Allow? | Allow? | 8 |
| **support agent** | **Decide** | **Decide** | **Decide** | **Decide** | **Decide** | **Decide** | **Decide** | **Decide** | 8 |
| **anonymous** | Deny | Deny | Deny | Deny | Deny | Deny | Deny | Deny | 0 |

## Data boundaries per field

Case IDs per field and boundary class. Struck-through IDs are already covered.

| Field | empty | length | format | injection | duplicate | range | precision |
|---|---|---|---|---|---|---|---|
| **coupon code** (id) | ~~EO-080~~ | `EO-001` `EO-044` | `EO-002` ~~EO-079~~ | `EO-013` | `EO-055` | `EO-001` | · |
| **order total** (money) | · | · | · | · | · | `EO-016` | `EO-005` |
| **discount percentage** (percentage) | · | · | `EO-056` | · | · | `EO-003` `EO-015` `EO-045` `EO-046` `EO-047` | `EO-014` |
| **amount** (money) | · | · | `EO-054` | · | · | `EO-011` `EO-012` `EO-043` `EO-068` | `EO-004` `EO-010` |

## Edge-case checklist

### Inputs & data boundaries (21, 12 high)

- [ ] **High** Story and code disagree on the coupon code limit `EO-001`
  - _Given_ the story and the code define different limits (story says max_length=20, code web/checkout.ts:14 says 16); _when_ the shopper enters a coupon code between the two limits; _then_ one source of truth is agreed and UI, API, database and acceptance criteria all match it.
  - Decide: Which limit for the coupon code is correct? (story says max_length=20, code web/checkout.ts:14 says 16)
  - Evidence: `conflict: story says max_length=20, code web/checkout.ts:14 says 16`
- [ ] **High** Coupon code does not exist, belongs to someone else, or is malformed `EO-002`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the shopper enters &lt;value&gt; as the coupon code and submits; _then_ a generic 'not found / not valid' message is shown without revealing other accounts' data.
  - Try: `a value that does not exist`, `a value from another account or tenant`, `a lower/upper-case variant`, `a value with surrounding spaces`
  - Evidence: `story: '20 characters'`, `conflict: story says max_length=20, code web/checkout.ts:14 says 16`, `code: web/checkout.ts:14 couponCode min_length=3`
- [ ] **High** Discount percentage is negative `EO-003`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the discount percentage is set to &lt;value&gt; (via the UI, the API or an admin setting); _then_ negative values are rejected server-side even if the UI blocks them.
  - Try: `-1`, `-0.01`
  - Evidence: `code: backend/models.py:23 discount_percentage max_value=90`, `code: backend/models.py:23 discount_percentage min_value=1`
- [ ] **High** Rounding of amount across discounts, tax and currencies `EO-004`
  - _Given_ the order contains discounted and taxed lines; _when_ the amount is calculated for &lt;value&gt;; _then_ the rounding rule is defined, the total equals the sum of displayed lines, and zero- and three-decimal currencies render correctly.
  - Try: `€10.005`, `¥1000 (zero-decimal currency)`, `$0.01 after a 33% discount`, `BHD 1.234 (three-decimal currency)`
  - Decide: Which rounding rule and which currencies apply to the amount?
- [ ] **High** Rounding of order total across discounts, tax and currencies `EO-005`
  - _Given_ the order contains discounted and taxed lines; _when_ the order total is calculated for &lt;value&gt;; _then_ the rounding rule is defined, the total equals the sum of displayed lines, and zero- and three-decimal currencies render correctly.
  - Try: `€10.005`, `¥1000 (zero-decimal currency)`, `$0.01 after a 33% discount`, `BHD 1.234 (three-decimal currency)`
  - Decide: Which rounding rule and which currencies apply to the order total?
- [ ] **High** Amount has unexpected decimal precision `EO-010`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the amount is set to &lt;value&gt; (via the UI, the API or an admin setting); _then_ whole-number fields reject fractions and money keeps exact precision (no floating-point drift).
  - Try: `1.5`, `0.005`, `1e3`, `0.1 + 0.2`
- [ ] **High** Amount is negative `EO-011`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the amount is set to &lt;value&gt; (via the UI, the API or an admin setting); _then_ negative values are rejected server-side even if the UI blocks them.
  - Try: `-1`, `-0.01`
- [ ] **High** Amount would go below zero after discounts or credits `EO-012`
  - _Given_ discounts and credits are applied; _when_ the amount is recalculated for &lt;value&gt;; _then_ the amount is floored at zero (or blocked) and never produces a negative charge or payout.
  - Try: `discount larger than subtotal`, `100% discount plus shipping`, `refund larger than amount paid`
  - Decide: What happens when discounts exceed the amount?
- [ ] **High** Coupon code contains markup or injection-like characters `EO-013`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the shopper enters &lt;value&gt; as the coupon code and submits; _then_ the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Try: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
  - Evidence: `story: '20 characters'`, `conflict: story says max_length=20, code web/checkout.ts:14 says 16`, `code: web/checkout.ts:14 couponCode min_length=3`
- [ ] **High** Discount percentage has unexpected decimal precision `EO-014`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the discount percentage is set to &lt;value&gt; (via the UI, the API or an admin setting); _then_ whole-number fields reject fractions and money keeps exact precision (no floating-point drift).
  - Try: `1.5`, `0.005`, `1e3`, `0.1 + 0.2`
  - Evidence: `code: backend/models.py:23 discount_percentage max_value=90`, `code: backend/models.py:23 discount_percentage min_value=1`
- [ ] **High** Discount percentage is extremely large `EO-015`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the discount percentage is set to &lt;value&gt; (via the UI, the API or an admin setting); _then_ the value is rejected or capped before it overflows storage or downstream systems.
  - Try: `999999999999`, `2147483648`, `9.99e+20`
  - Evidence: `code: backend/models.py:23 discount_percentage max_value=90`, `code: backend/models.py:23 discount_percentage min_value=1`
- [ ] **High** Order total would go below zero after discounts or credits `EO-016`
  - _Given_ discounts and credits are applied; _when_ the order total is recalculated for &lt;value&gt;; _then_ the order total is floored at zero (or blocked) and never produces a negative charge or payout.
  - Try: `discount larger than subtotal`, `100% discount plus shipping`, `refund larger than amount paid`
  - Decide: What happens when discounts exceed the order total?
- [ ] **Medium** Amount is zero `EO-043`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the amount is set to &lt;value&gt; (via the UI, the API or an admin setting); _then_ zero is either accepted with a defined meaning or rejected with a clear message.
  - Try: `0`, `0.00`
- [ ] **Medium** Coupon code at and beyond the maximum length (20 chars) `EO-044`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the shopper enters &lt;value&gt; as the coupon code and submits; _then_ the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Try: `20 characters`, `21 characters`, `10,000 characters (pasted)`
  - Decide: What is the maximum length of the coupon code, and is it identical in UI, API and database?
  - Evidence: `story: '20 characters'`, `conflict: story says max_length=20, code web/checkout.ts:14 says 16`, `code: web/checkout.ts:14 couponCode min_length=3`
- [ ] **Medium** Discount percentage at the edges of the allowed range (1 to 90) `EO-045`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the discount percentage is set to &lt;value&gt; (via the UI, the API or an admin setting); _then_ inclusive/exclusive bounds are explicit and identical in UI, API and validation messages.
  - Try: `0`, `1`, `90`, `91`
  - Decide: What are the allowed minimum and maximum for the discount percentage?
  - Evidence: `code: backend/models.py:23 discount_percentage max_value=90`, `code: backend/models.py:23 discount_percentage min_value=1`
- [ ] **Medium** Discount percentage is zero `EO-046`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the discount percentage is set to &lt;value&gt; (via the UI, the API or an admin setting); _then_ zero is either accepted with a defined meaning or rejected with a clear message.
  - Try: `0`, `0.00`
  - Evidence: `code: backend/models.py:23 discount_percentage max_value=90`, `code: backend/models.py:23 discount_percentage min_value=1`
- [ ] **Medium** Discount percentage outside 0-100 or with long decimals `EO-047`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the discount percentage is set to &lt;value&gt; (via the UI, the API or an admin setting); _then_ percentages are bounded and stored with defined precision.
  - Try: `100`, `100.01`, `-5`, `33.3333`
  - Evidence: `code: backend/models.py:23 discount_percentage max_value=90`, `code: backend/models.py:23 discount_percentage min_value=1`
- [ ] **Medium** Amount contains non-numeric or locale-formatted input `EO-054`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the amount is set to &lt;value&gt; (via the UI, the API or an admin setting); _then_ input is parsed predictably (or rejected) regardless of locale separators.
  - Try: `"abc"`, `"1,5" (comma decimal)`, `"1.000" (thousands dot)`, `"١٢" (Arabic-Indic digits)`
- [ ] **Medium** Coupon code duplicates an existing value (case or spacing variant) `EO-055`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the shopper enters &lt;value&gt; as the coupon code and submits; _then_ the uniqueness rule is applied consistently and the message says what to do next.
  - Try: `exact duplicate`, `same value, different case`, `same value with trailing space`
  - Decide: Must the coupon code be unique, and is the comparison case-insensitive?
  - Evidence: `story: '20 characters'`, `conflict: story says max_length=20, code web/checkout.ts:14 says 16`, `code: web/checkout.ts:14 couponCode min_length=3`
- [ ] **Medium** Discount percentage contains non-numeric or locale-formatted input `EO-056`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the discount percentage is set to &lt;value&gt; (via the UI, the API or an admin setting); _then_ input is parsed predictably (or rejected) regardless of locale separators.
  - Try: `"abc"`, `"1,5" (comma decimal)`, `"1.000" (thousands dot)`, `"١٢" (Arabic-Indic digits)`
  - Evidence: `code: backend/models.py:23 discount_percentage max_value=90`, `code: backend/models.py:23 discount_percentage min_value=1`
- [ ] **Medium** Amount is extremely large `EO-068`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the amount is set to &lt;value&gt; (via the UI, the API or an admin setting); _then_ the value is rejected or capped before it overflows storage or downstream systems.
  - Try: `999999999999`, `2147483648`, `9.99e+20`

### Business rules (5, 5 high)

- [ ] **High** Cart changes after the coupon is applied `EO-006`
  - _Given_ a coupon is applied; _when_ the shopper &lt;value&gt;; _then_ the discount is recalculated and re-validated on every change and again at payment.
  - Try: `changes the quantity`, `removes the discounted item`, `adds an excluded item`, `changes the shipping country`
- [ ] **High** Coupon on ineligible items or below the minimum order `EO-007`
  - _Given_ the coupon has eligibility rules; _when_ &lt;value&gt;; _then_ the coupon is rejected or removed with a reason and the total is recalculated.
  - Try: `the cart only contains excluded items`, `the subtotal is below the minimum`, `items are removed so the minimum is no longer met`
- [ ] **High** Multiple coupons or coupon plus sale price `EO-008`
  - _Given_ a coupon is already applied or items are on sale; _when_ the shopper applies &lt;value&gt;; _then_ the stacking rule is enforced and the better/allowed combination is explained.
  - Try: `a second coupon`, `a coupon on sale items`, `a coupon plus a gift card`
  - Decide: Can coupons be combined with each other or with sale prices?
- [ ] **High** Price, tax or shipping changes between cart and payment `EO-017`
  - _Given_ the cart was built earlier; _when_ the price, tax or shipping changes before payment; _then_ the shopper sees and confirms the new total before being charged.
- [ ] **High** Refund or partial return of a discounted order `EO-018`
  - _Given_ the order was paid with a discount; _when_ the shopper returns &lt;value&gt;; _then_ the refund respects how the discount was allocated, and the coupon reuse rule is defined.
  - Try: `one of several items`, `everything`
  - Decide: How is a discount allocated when part of the order is refunded, and can the coupon be reused?

### States & lifecycle (12, 9 high)

- [ ] **High** A record linked to the coupon code is deleted `EO-019`
  - _Given_ a record linked to the coupon code has been deleted; _when_ the shopper tries to apply the coupon code; _then_ the dangling reference is handled gracefully and nobody sees a crash or another user's data.
- [ ] **High** Apply the coupon code in the 'archived' state `EO-020`
  - _Given_ the coupon code is in the 'archived' state; _when_ the shopper tries to apply the coupon code; _then_ the behaviour for 'archived' is defined, enforced on the server, and explained in the UI.
  - Decide: Can the shopper apply the coupon code in the 'archived' state?
- [ ] **High** Apply the coupon code in the 'draft' state `EO-021`
  - _Given_ the coupon code is in the 'draft' state; _when_ the shopper tries to apply the coupon code; _then_ the behaviour for 'draft' is defined, enforced on the server, and explained in the UI.
  - Decide: Can the shopper apply the coupon code in the 'draft' state?
- [ ] **High** Apply the coupon code in the 'paid' state `EO-022`
  - _Given_ the coupon code is in the 'paid' state; _when_ the shopper tries to apply the coupon code; _then_ the behaviour for 'paid' is defined, enforced on the server, and explained in the UI.
  - Decide: Can the shopper apply the coupon code in the 'paid' state?
- [ ] **High** Apply the coupon code in the 'paused' state `EO-023`
  - _Given_ the coupon code is in the 'paused' state; _when_ the shopper tries to apply the coupon code; _then_ the behaviour for 'paused' is defined, enforced on the server, and explained in the UI.
  - Decide: Can the shopper apply the coupon code in the 'paused' state?
- [ ] **High** Apply the coupon code in the 'pending' state `EO-024`
  - _Given_ the coupon code is in the 'pending' state; _when_ the shopper tries to apply the coupon code; _then_ the behaviour for 'pending' is defined, enforced on the server, and explained in the UI.
  - Decide: Can the shopper apply the coupon code in the 'pending' state?
- [ ] **High** Apply the coupon code in the 'redeemed' state `EO-025`
  - _Given_ the coupon code is in the 'redeemed' state; _when_ the shopper tries to apply the coupon code; _then_ the behaviour for 'redeemed' is defined, enforced on the server, and explained in the UI.
  - Decide: Can the shopper apply the coupon code in the 'redeemed' state?
- [ ] **High** Invalid lifecycle transition `EO-026`
  - _Given_ the coupon code can be in these states: active, expired, archived, redeemed, draft, paused, pending, paid; _when_ the shopper triggers the transition &lt;value&gt;; _then_ only allowed transitions succeed, others are rejected server-side with a clear message.
  - Try: `expired → active`, `expired → draft`, `expired → paused`, `expired → pending`, `expired → paid`
  - Decide: Which state transitions are allowed for the coupon code?
- [ ] **High** State changes while the shopper is mid-way through the apply flow `EO-027`
  - _Given_ the shopper has started to apply the coupon code; _when_ another user or a background job archives, deletes or expires it before the shopper submits; _then_ submit fails safely with an explanation and leaves no half-applied changes.
- [ ] **Medium** Back button, refresh or deep link in the middle of the flow `EO-048`
  - _Given_ the shopper is half-way through the apply flow; _when_ the shopper presses back, refreshes or opens a bookmarked step; _then_ the flow resumes or restarts cleanly without duplicating or losing work.
- [ ] **Medium** First-time shopper with no existing data `EO-049`
  - _Given_ the shopper has never used this feature before; _when_ the shopper opens the apply flow; _then_ a helpful empty state explains what to do instead of errors or a blank screen.
- [ ] **Medium** Shopper abandons the flow and returns days later `EO-057`
  - _Given_ the shopper left the apply flow unfinished; _when_ the shopper comes back days later; _then_ progress is restored or cleanly discarded, and stale prices, tokens or permissions are re-validated.

### Permissions & access (8, 7 high)

- [ ] **High** Signed-out visitor tries to apply the coupon code `EO-009`
  - _Given_ the visitor is not signed in; _when_ the visitor opens the apply URL or calls the API; _then_ they are sent to sign in and returned to the same place afterwards without losing input.
- [ ] **High** Access is revoked or downgraded mid-session `EO-028`
  - _Given_ the shopper has the page open; _when_ an admin removes or downgrades the shopper's access, then the shopper submits; _then_ the next request is denied even with an open tab or cached token.
- [ ] **High** Accessing another account's coupon code by changing an ID `EO-029`
  - _Given_ the shopper belongs to one account or workspace; _when_ the shopper changes an ID in the URL or request to &lt;value&gt;; _then_ the request is rejected with 'not found' and the attempt is logged.
  - Try: `an ID from another workspace`, `the next sequential ID`, `a guessed UUID`
- [ ] **High** Owner tries to apply the coupon code beyond their permissions `EO-030`
  - _Given_ the shopper is signed in as an owner; _when_ the owner calls the action directly (URL or API), bypassing hidden buttons; _then_ the server enforces the owner's permissions and the UI hides or disables what they cannot do.
  - Decide: Which actions on the coupon code may an owner perform?
- [ ] **High** Shopper tries to apply the coupon code beyond their permissions `EO-031`
  - _Given_ the shopper is signed in as a shopper; _when_ the shopper calls the action directly (URL or API), bypassing hidden buttons; _then_ the server enforces the shopper's permissions and the UI hides or disables what they cannot do.
  - Decide: Which actions on the coupon code may a shopper perform?
- [ ] **High** Store admin tries to apply the coupon code beyond their permissions `EO-032`
  - _Given_ the shopper is signed in as a store admin; _when_ the store admin calls the action directly (URL or API), bypassing hidden buttons; _then_ the server enforces the store admin's permissions and the UI hides or disables what they cannot do.
  - Decide: Which actions on the coupon code may a store admin perform?
- [ ] **High** Support agent tries to apply the coupon code beyond their permissions `EO-033`
  - _Given_ the shopper is signed in as a support agent; _when_ the support agent calls the action directly (URL or API), bypassing hidden buttons; _then_ the server enforces the support agent's permissions and the UI hides or disables what they cannot do.
  - Decide: Which actions on the coupon code may a support agent perform?
- [ ] **Medium** Session expires while the shopper is filling in the form `EO-050`
  - _Given_ the shopper has been idle long enough for the session to expire; _when_ the shopper submits; _then_ the shopper re-authenticates and the input is preserved; no silent data loss.

### Concurrency (5, 2 high)

- [ ] **High** Two people apply the same coupon code at the same time `EO-034`
  - _Given_ two users have the same coupon code open; _when_ both submit changes within seconds; _then_ the second save detects the conflict (version check) instead of silently overwriting.
- [ ] **High** Two users claim the last available unit at the same moment `EO-035`
  - _Given_ only one unit is left; _when_ two users submit for &lt;value&gt; within the same second; _then_ exactly one succeeds and the other gets a clear 'no longer available' message (no overselling).
  - Try: `the last coupon redemption`, `the last seat`, `the last item in stock`
- [ ] **Medium** Shopper acts on stale data `EO-051`
  - _Given_ the page has been open for hours; _when_ the shopper submits after &lt;value&gt;; _then_ the server re-validates and shows what changed before committing.
  - Try: `the price changed`, `the item went out of stock`, `the shopper's permissions changed`, `the record was deleted`
- [ ] **Medium** Same flow open in two tabs or devices `EO-058`
  - _Given_ the shopper has the flow open on two devices; _when_ the shopper completes it on one and then on the other; _then_ the second attempt sees the current state instead of repeating the action.
- [ ] **Medium** A background job runs while the shopper tries to apply the coupon code `EO-069`
  - _Given_ a scheduled job (expiry, sync, cleanup) is due; _when_ the job runs while the shopper submits; _then_ the job and the user action are serialised so neither overwrites the other.

### Network & integrations (5, 4 high)

- [ ] **High** A third-party dependency fails `EO-036`
  - _Given_ the apply flow depends on an external service; _when_ &lt;value&gt;; _then_ the shopper sees a graceful message, the work is safely retried or queued, and nothing is left half-done.
  - Try: `the provider returns 5xx`, `the provider rate-limits us`, `a webhook never arrives`, `the provider responds after 30 s`
- [ ] **High** Partial failure: some steps succeed and others fail `EO-037`
  - _Given_ the apply flow has several steps; _when_ &lt;value&gt;; _then_ the system is consistent: rolled back, or the partial result is reported with a way to finish.
  - Try: `charged but no order created`, `3 of 5 invites sent`, `200 of 1,000 rows imported`
- [ ] **High** Request times out but the server actually completed it `EO-038`
  - _Given_ the server finishes the work after the client gave up; _when_ the shopper retries; _then_ the retry is recognised (idempotency key) and the true result is shown.
- [ ] **High** Webhook or callback arrives twice, late or out of order `EO-039`
  - _Given_ an external event confirms the apply; _when_ the event is &lt;value&gt;; _then_ events are processed idempotently and in the right order.
  - Try: `delivered twice`, `delivered after a newer event`, `never delivered`
- [ ] **Medium** Connection drops or is very slow while trying to apply the coupon code `EO-052`
  - _Given_ the shopper is on a flaky connection; _when_ the request is slow or the connection drops; _then_ the UI shows a pending state, retries do not duplicate, and the shopper can tell whether it worked.

### Limits & scale (2, 1 high)

- [ ] **High** Rapidly repeated attempts to apply the coupon code (scripts or abuse) `EO-040`
  - _Given_ a script or impatient user repeats the action; _when_ the action is performed &lt;value&gt;; _then_ per-user and per-IP rate limits apply with a clear retry-after message.
  - Try: `100 times a minute`, `with thousands of guessed codes`
- [ ] **Medium** Very large data volume (10,000+ records) `EO-059`
  - _Given_ the account holds a very large number of records; _when_ the shopper performs the apply flow; _then_ screens stay responsive, exports stream, and bulk actions are batched.

### Notifications & side effects (6, 1 high)

- [ ] **High** User-entered text appears inside the notification `EO-041`
  - _Given_ the notification includes text typed by a user; _when_ the text contains HTML, links or very long content; _then_ content is escaped in HTML email, links cannot be injected, and the message cannot be used for phishing.
- [ ] **Medium** Notification is sent twice `EO-060`
  - _Given_ the apply triggers a notification; _when_ the request is retried or double-submitted; _then_ notifications are deduplicated per event: at most one message per event.
- [ ] **Medium** Recipient bounces or has unsubscribed `EO-061`
  - _Given_ the recipient address is invalid or unsubscribed; _when_ the system sends the notification; _then_ the bounce is surfaced to the shopper and transactional vs marketing rules are respected.
- [ ] **Medium** Resend is abused to spam a recipient `EO-062`
  - _Given_ the shopper can resend the notification; _when_ the shopper presses resend many times or targets many addresses; _then_ resend is rate-limited and abuse is detectable.
- [ ] **Medium** Shopper undoes or cancels after the notification went out `EO-063`
  - _Given_ a notification has already been sent; _when_ &lt;value&gt;; _then_ a follow-up is sent or the link is invalidated, and the old link shows a friendly 'no longer valid' page.
  - Try: `the invite is revoked after the email was sent`, `the order is cancelled after the receipt`, `the change is undone`
- [ ] **Low** Notification uses the recipient's language and time zone `EO-073`
  - _Given_ the recipient's locale differs from the sender's; _when_ the notification is sent; _then_ dates, times and language follow the recipient's preferences.

### Security & privacy (5, 1 high)

- [ ] **High** Personal data leaks into URLs, logs, errors or analytics `EO-042`
  - _Given_ the apply flow handles personal data; _when_ an error occurs or analytics fire; _then_ PII is masked in logs, absent from URLs and never shown in error messages.
- [ ] **Medium** Responses reveal whether an account or code exists `EO-064`
  - _Given_ an attacker probes the apply flow; _when_ they compare responses for &lt;value&gt;; _then_ messages and response times do not reveal which values are valid.
  - Try: `a known vs unknown email`, `a valid vs invalid code`
- [ ] **Medium** Sensitive change is missing from the audit log `EO-065`
  - _Given_ the shopper performs the apply; _when_ an admin later investigates what happened; _then_ who, what, when and before/after values are recorded.
  - Decide: Does 'apply coupon code' need an audit-trail entry?
- [ ] **Medium** Data erasure after account deletion `EO-070`
  - _Given_ a user involved in the apply deletes their account; _when_ the coupon code is viewed later; _then_ personal data is erased or anonymised per policy while business records remain consistent.
- [ ] **Medium** Request is replayed or forged (CSRF) `EO-071`
  - _Given_ the shopper is signed in; _when_ a malicious page or an old captured request repeats the apply; _then_ CSRF protection and one-time tokens reject the replay.

### Localization & accessibility (6, 0 high)

- [ ] **Medium** Locale-specific number, date and currency formats `EO-053`
  - _Given_ the shopper uses the &lt;value&gt; locale; _when_ the shopper completes the apply flow; _then_ numbers, dates and currencies are parsed and displayed in the user's locale.
  - Try: `de-DE (1.234,56)`, `en-GB (12/03/2026)`, `ja-JP (¥1,000)`, `ar-EG (RTL, Arabic-Indic digits)`
- [ ] **Medium** Keyboard-only user tries to apply the coupon code `EO-066`
  - _Given_ the shopper cannot use a mouse; _when_ the shopper completes the apply flow with the keyboard; _then_ every control is reachable with Tab, focus is visible, and there are no keyboard traps.
- [ ] **Medium** Screen-reader user tries to apply the coupon code `EO-067`
  - _Given_ the shopper uses a screen reader; _when_ the shopper completes the apply flow and triggers an error; _then_ every field has a label, errors are announced (aria-live) and focus moves to the first error.
- [ ] **Low** Status shown by colour alone `EO-072`
  - _Given_ the flow shows success, warning or error states; _when_ a colour-blind shopper reads the status; _then_ status is conveyed with text or icons as well as colour, with sufficient contrast.
- [ ] **Low** 200% zoom or a small mobile screen `EO-074`
  - _Given_ the shopper uses 200% zoom or a 320 px wide screen; _when_ the shopper completes the apply flow; _then_ nothing is cut off and no horizontal scrolling is needed for core actions.
- [ ] **Low** Translated text is longer or right-to-left `EO-075`
  - _Given_ the UI is translated; _when_ the shopper views the apply flow in German or Arabic; _then_ labels wrap rather than truncate and the layout mirrors correctly for RTL.

## Already covered by checkout-coupon.feature (6)

- [x] Payment is declined or 3-D Secure is abandoned `EO-076`, covered by `checkout-coupon.feature:24 Payment declined keeps the coupon unused`
- [x] Double-click or double-submit when trying to apply the coupon code `EO-077`, covered by `checkout-coupon.feature:29 Double click on Pay`
- [x] Apply the coupon code in the 'expired' state `EO-078`, covered by `checkout-coupon.feature:14 Expired coupon is rejected`
- [x] Coupon code has leading or trailing whitespace `EO-079`, covered by `checkout-coupon.feature:20 Coupon code with surrounding spaces`
- [x] Coupon code is empty or only whitespace `EO-080`, covered by `checkout-coupon.feature:9 Coupon code left empty`
- [x] Coupon is expired, not yet active, or fully redeemed `EO-081`, covered by `checkout-coupon.feature:14 Expired coupon is rejected`

## What edge-oracle read in the story

| What | Found |
|---|---|
| Actors | shopper |
| Roles | shopper, store admin, owner, support agent |
| Main action | apply coupon code |
| Verbs | apply, checkout, order, enter, archive, update, remove, pay, redeem |
| Data fields | coupon code (id, up to 20 characters, at least 3 characters), order total (money), discount percentage (percentage, max 90, min 1), amount (money) |
| States | active, expired, archived, redeemed, draft, paused, pending, paid |
| Code scan | 31 findings (states, roles, enums, limits) |

---

<sub>**edge-oracle** v0.1.0. Part of the PM tools family. [github.com/yashkkapilesh/edge-oracle](https://github.com/yashkkapilesh/edge-oracle). Generated locally and deterministically.</sub>
