# You forgot 45 edge cases

**Apply a coupon code at checkout**. The story does not mention these 45 edge cases yet. Add a .feature file to see which ones your tests already cover.

| High risk | Medium | Low | Product decisions | Role x state cells open |
|---:|---:|---:|---:|---:|
| **22** | 20 | 3 | 7 | 2 |

## Where the risk sits

Forgotten edge cases by likelihood and impact. Bold cells are high risk.

| Likelihood \ impact | Minor | Moderate | Severe |
|---|---:|---:|---:|
| **Likely** | · | 9 | **6** |
| **Possible** | 2 | 9 | **16** |
| **Unlikely** | · | 1 | 2 |

## Product decisions to make (7)

- [ ] Can coupons be combined with each other or with sale prices? `EO-004`
- [ ] How is a discount allocated when part of the order is refunded, and can the coupon be reused? `EO-008`
- [ ] Can the shopper apply the coupon code in the 'expired' state? `EO-010`
- [ ] Which state transitions are allowed for the coupon code? `EO-011`
- [ ] What is the maximum length of the coupon code, and is it identical in UI, API and database? `EO-032`
- [ ] Must the coupon code be unique, and is the comparison case-insensitive? `EO-033`
- [ ] Does 'apply coupon code' need an audit-trail entry? `EO-038`

## Who can do what, in which state

Each cell answers: _Can &lt;role&gt; apply the coupon code in the &lt;state&gt; state?_ **Decide** means nobody has said yet, _Allow?_ means probably allowed (confirm it), _Deny_ means expected to be blocked.

| Role | active | expired | Open |
|---|---|---|---:|
| **shopper** | **Decide** | **Decide** | 2 |
| **anonymous** | Deny | Deny | 0 |

## Data boundaries per field

Case IDs per field and boundary class. Struck-through IDs are already covered.

| Field | empty | length | format | injection | duplicate |
|---|---|---|---|---|---|
| **coupon code** (id) | `EO-024` | `EO-032` | `EO-001` `EO-023` | `EO-007` | `EO-033` |

## Edge-case checklist

### Inputs & data boundaries (6, 2 high)

- [ ] **High** Coupon code does not exist, belongs to someone else, or is malformed `EO-001`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the shopper enters &lt;value&gt; as the coupon code and submits; _then_ a generic 'not found / not valid' message is shown without revealing other accounts' data.
  - Try: `a value that does not exist`, `a value from another account or tenant`, `a lower/upper-case variant`, `a value with surrounding spaces`
  - Evidence: `story: '20 characters'`
- [ ] **High** Coupon code contains markup or injection-like characters `EO-007`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the shopper enters &lt;value&gt; as the coupon code and submits; _then_ the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Try: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
  - Evidence: `story: '20 characters'`
- [ ] **Medium** Coupon code has leading or trailing whitespace `EO-023`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the shopper enters &lt;value&gt; as the coupon code and submits; _then_ the value is trimmed the same way on save, on lookup and on comparison.
  - Try: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
  - Evidence: `story: '20 characters'`
- [ ] **Medium** Coupon code is empty or only whitespace `EO-024`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the shopper enters &lt;value&gt; as the coupon code and submits; _then_ an inline error says the coupon code is required and nothing is saved.
  - Try: `""`, `"   " (spaces only)`, `"\t" (tab)`
  - Evidence: `story: '20 characters'`
- [ ] **Medium** Coupon code at and beyond the maximum length (20 chars) `EO-032`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the shopper enters &lt;value&gt; as the coupon code and submits; _then_ the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Try: `20 characters`, `21 characters`, `10,000 characters (pasted)`
  - Decide: What is the maximum length of the coupon code, and is it identical in UI, API and database?
  - Evidence: `story: '20 characters'`
- [ ] **Medium** Coupon code duplicates an existing value (case or spacing variant) `EO-033`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the shopper enters &lt;value&gt; as the coupon code and submits; _then_ the uniqueness rule is applied consistently and the message says what to do next.
  - Try: `exact duplicate`, `same value, different case`, `same value with trailing space`
  - Decide: Must the coupon code be unique, and is the comparison case-insensitive?
  - Evidence: `story: '20 characters'`

### Business rules (5, 4 high)

- [ ] **High** Cart changes after the coupon is applied `EO-002`
  - _Given_ a coupon is applied; _when_ the shopper &lt;value&gt;; _then_ the discount is recalculated and re-validated on every change and again at payment.
  - Try: `changes the quantity`, `removes the discounted item`, `adds an excluded item`, `changes the shipping country`
- [ ] **High** Coupon on ineligible items or below the minimum order `EO-003`
  - _Given_ the coupon has eligibility rules; _when_ &lt;value&gt;; _then_ the coupon is rejected or removed with a reason and the total is recalculated.
  - Try: `the cart only contains excluded items`, `the subtotal is below the minimum`, `items are removed so the minimum is no longer met`
- [ ] **High** Multiple coupons or coupon plus sale price `EO-004`
  - _Given_ a coupon is already applied or items are on sale; _when_ the shopper applies &lt;value&gt;; _then_ the stacking rule is enforced and the better/allowed combination is explained.
  - Try: `a second coupon`, `a coupon on sale items`, `a coupon plus a gift card`
  - Decide: Can coupons be combined with each other or with sale prices?
- [ ] **High** Refund or partial return of a discounted order `EO-008`
  - _Given_ the order was paid with a discount; _when_ the shopper returns &lt;value&gt;; _then_ the refund respects how the discount was allocated, and the coupon reuse rule is defined.
  - Try: `one of several items`, `everything`
  - Decide: How is a discount allocated when part of the order is refunded, and can the coupon be reused?
- [ ] **Medium** Coupon is expired, not yet active, or fully redeemed `EO-025`
  - _Given_ the shopper has items in the cart; _when_ the shopper applies a coupon that is &lt;value&gt;; _then_ the specific reason is shown and the order total is unchanged.
  - Try: `expired yesterday`, `valid from tomorrow`, `at its total usage limit`, `already used by this customer`

### States & lifecycle (7, 4 high)

- [ ] **High** A record linked to the coupon code is deleted `EO-009`
  - _Given_ a record linked to the coupon code has been deleted; _when_ the shopper tries to apply the coupon code; _then_ the dangling reference is handled gracefully and nobody sees a crash or another user's data.
- [ ] **High** Apply the coupon code in the 'expired' state `EO-010`
  - _Given_ the coupon code is in the 'expired' state; _when_ the shopper tries to apply the coupon code; _then_ the behaviour for 'expired' is defined, enforced on the server, and explained in the UI.
  - Decide: Can the shopper apply the coupon code in the 'expired' state?
- [ ] **High** Invalid lifecycle transition `EO-011`
  - _Given_ the coupon code can be in these states: active, expired; _when_ the shopper triggers the transition &lt;value&gt;; _then_ only allowed transitions succeed, others are rejected server-side with a clear message.
  - Try: `expired → active`
  - Decide: Which state transitions are allowed for the coupon code?
- [ ] **High** State changes while the shopper is mid-way through the apply flow `EO-012`
  - _Given_ the shopper has started to apply the coupon code; _when_ another user or a background job archives, deletes or expires it before the shopper submits; _then_ submit fails safely with an explanation and leaves no half-applied changes.
- [ ] **Medium** Back button, refresh or deep link in the middle of the flow `EO-026`
  - _Given_ the shopper is half-way through the apply flow; _when_ the shopper presses back, refreshes or opens a bookmarked step; _then_ the flow resumes or restarts cleanly without duplicating or losing work.
- [ ] **Medium** First-time shopper with no existing data `EO-027`
  - _Given_ the shopper has never used this feature before; _when_ the shopper opens the apply flow; _then_ a helpful empty state explains what to do instead of errors or a blank screen.
- [ ] **Medium** Shopper abandons the flow and returns days later `EO-034`
  - _Given_ the shopper left the apply flow unfinished; _when_ the shopper comes back days later; _then_ progress is restored or cleanly discarded, and stale prices, tokens or permissions are re-validated.

### Permissions & access (4, 3 high)

- [ ] **High** Signed-out visitor tries to apply the coupon code `EO-005`
  - _Given_ the visitor is not signed in; _when_ the visitor opens the apply URL or calls the API; _then_ they are sent to sign in and returned to the same place afterwards without losing input.
- [ ] **High** Access is revoked or downgraded mid-session `EO-013`
  - _Given_ the shopper has the page open; _when_ an admin removes or downgrades the shopper's access, then the shopper submits; _then_ the next request is denied even with an open tab or cached token.
- [ ] **High** Accessing another account's coupon code by changing an ID `EO-014`
  - _Given_ the shopper belongs to one account or workspace; _when_ the shopper changes an ID in the URL or request to &lt;value&gt;; _then_ the request is rejected with 'not found' and the attempt is logged.
  - Try: `an ID from another workspace`, `the next sequential ID`, `a guessed UUID`
- [ ] **Medium** Session expires while the shopper is filling in the form `EO-028`
  - _Given_ the shopper has been idle long enough for the session to expire; _when_ the shopper submits; _then_ the shopper re-authenticates and the input is preserved; no silent data loss.

### Concurrency (6, 3 high)

- [ ] **High** Double-click or double-submit when trying to apply the coupon code `EO-006`
  - _Given_ the shopper is about to apply the coupon code; _when_ the shopper clicks submit twice quickly, or the request is retried; _then_ exactly one result is created or charged: the button is disabled while pending and the server is idempotent.
- [ ] **High** Two people apply the same coupon code at the same time `EO-015`
  - _Given_ two users have the same coupon code open; _when_ both submit changes within seconds; _then_ the second save detects the conflict (version check) instead of silently overwriting.
- [ ] **High** Two users claim the last available unit at the same moment `EO-016`
  - _Given_ only one unit is left; _when_ two users submit for &lt;value&gt; within the same second; _then_ exactly one succeeds and the other gets a clear 'no longer available' message (no overselling).
  - Try: `the last coupon redemption`, `the last seat`, `the last item in stock`
- [ ] **Medium** Shopper acts on stale data `EO-029`
  - _Given_ the page has been open for hours; _when_ the shopper submits after &lt;value&gt;; _then_ the server re-validates and shows what changed before committing.
  - Try: `the price changed`, `the item went out of stock`, `the shopper's permissions changed`, `the record was deleted`
- [ ] **Medium** Same flow open in two tabs or devices `EO-035`
  - _Given_ the shopper has the flow open on two devices; _when_ the shopper completes it on one and then on the other; _then_ the second attempt sees the current state instead of repeating the action.
- [ ] **Medium** A background job runs while the shopper tries to apply the coupon code `EO-041`
  - _Given_ a scheduled job (expiry, sync, cleanup) is due; _when_ the job runs while the shopper submits; _then_ the job and the user action are serialised so neither overwrites the other.

### Network & integrations (5, 4 high)

- [ ] **High** A third-party dependency fails `EO-017`
  - _Given_ the apply flow depends on an external service; _when_ &lt;value&gt;; _then_ the shopper sees a graceful message, the work is safely retried or queued, and nothing is left half-done.
  - Try: `the provider returns 5xx`, `the provider rate-limits us`, `a webhook never arrives`, `the provider responds after 30 s`
- [ ] **High** Partial failure: some steps succeed and others fail `EO-018`
  - _Given_ the apply flow has several steps; _when_ &lt;value&gt;; _then_ the system is consistent: rolled back, or the partial result is reported with a way to finish.
  - Try: `charged but no order created`, `3 of 5 invites sent`, `200 of 1,000 rows imported`
- [ ] **High** Request times out but the server actually completed it `EO-019`
  - _Given_ the server finishes the work after the client gave up; _when_ the shopper retries; _then_ the retry is recognised (idempotency key) and the true result is shown.
- [ ] **High** Webhook or callback arrives twice, late or out of order `EO-020`
  - _Given_ an external event confirms the apply; _when_ the event is &lt;value&gt;; _then_ events are processed idempotently and in the right order.
  - Try: `delivered twice`, `delivered after a newer event`, `never delivered`
- [ ] **Medium** Connection drops or is very slow while trying to apply the coupon code `EO-030`
  - _Given_ the shopper is on a flaky connection; _when_ the request is slow or the connection drops; _then_ the UI shows a pending state, retries do not duplicate, and the shopper can tell whether it worked.

### Limits & scale (2, 1 high)

- [ ] **High** Rapidly repeated attempts to apply the coupon code (scripts or abuse) `EO-021`
  - _Given_ a script or impatient user repeats the action; _when_ the action is performed &lt;value&gt;; _then_ per-user and per-IP rate limits apply with a clear retry-after message.
  - Try: `100 times a minute`, `with thousands of guessed codes`
- [ ] **Medium** Very large data volume (10,000+ records) `EO-036`
  - _Given_ the account holds a very large number of records; _when_ the shopper performs the apply flow; _then_ screens stay responsive, exports stream, and bulk actions are batched.

### Security & privacy (4, 1 high)

- [ ] **High** Personal data leaks into URLs, logs, errors or analytics `EO-022`
  - _Given_ the apply flow handles personal data; _when_ an error occurs or analytics fire; _then_ PII is masked in logs, absent from URLs and never shown in error messages.
- [ ] **Medium** Responses reveal whether an account or code exists `EO-037`
  - _Given_ an attacker probes the apply flow; _when_ they compare responses for &lt;value&gt;; _then_ messages and response times do not reveal which values are valid.
  - Try: `a known vs unknown email`, `a valid vs invalid code`
- [ ] **Medium** Sensitive change is missing from the audit log `EO-038`
  - _Given_ the shopper performs the apply; _when_ an admin later investigates what happened; _then_ who, what, when and before/after values are recorded.
  - Decide: Does 'apply coupon code' need an audit-trail entry?
- [ ] **Medium** Request is replayed or forged (CSRF) `EO-042`
  - _Given_ the shopper is signed in; _when_ a malicious page or an old captured request repeats the apply; _then_ CSRF protection and one-time tokens reject the replay.

### Localization & accessibility (6, 0 high)

- [ ] **Medium** Locale-specific number, date and currency formats `EO-031`
  - _Given_ the shopper uses the &lt;value&gt; locale; _when_ the shopper completes the apply flow; _then_ numbers, dates and currencies are parsed and displayed in the user's locale.
  - Try: `de-DE (1.234,56)`, `en-GB (12/03/2026)`, `ja-JP (¥1,000)`, `ar-EG (RTL, Arabic-Indic digits)`
- [ ] **Medium** Keyboard-only user tries to apply the coupon code `EO-039`
  - _Given_ the shopper cannot use a mouse; _when_ the shopper completes the apply flow with the keyboard; _then_ every control is reachable with Tab, focus is visible, and there are no keyboard traps.
- [ ] **Medium** Screen-reader user tries to apply the coupon code `EO-040`
  - _Given_ the shopper uses a screen reader; _when_ the shopper completes the apply flow and triggers an error; _then_ every field has a label, errors are announced (aria-live) and focus moves to the first error.
- [ ] **Low** Status shown by colour alone `EO-043`
  - _Given_ the flow shows success, warning or error states; _when_ a colour-blind shopper reads the status; _then_ status is conveyed with text or icons as well as colour, with sufficient contrast.
- [ ] **Low** 200% zoom or a small mobile screen `EO-044`
  - _Given_ the shopper uses 200% zoom or a 320 px wide screen; _when_ the shopper completes the apply flow; _then_ nothing is cut off and no horizontal scrolling is needed for core actions.
- [ ] **Low** Translated text is longer or right-to-left `EO-045`
  - _Given_ the UI is translated; _when_ the shopper views the apply flow in German or Arabic; _then_ labels wrap rather than truncate and the layout mirrors correctly for RTL.

## What edge-oracle read in the story

| What | Found |
|---|---|
| Actors | shopper |
| Roles | shopper |
| Main action | apply coupon code |
| Verbs | apply, checkout |
| Data fields | coupon code (id, up to 20 characters) |
| States | active, expired |

---

<sub>**edge-oracle** v0.1.0. Part of the PM tools family. [github.com/yashkkapilesh/edge-oracle](https://github.com/yashkkapilesh/edge-oracle). Generated locally and deterministically.</sub>
