# You forgot 42 edge cases: Save a shipping address

> 14 high, 25 medium, 3 low risk. Generated deterministically by [edge-oracle](https://github.com/yashkkapilesh/edge-oracle) v0.1.0.

## Story model

| | |
|---|---|
| Actor(s) | customer |
| Roles | customer |
| Main action | save shipping address |
| Verbs | save, checkout |
| Data fields | shipping address (address), phone number (phone), country (country) |
| States | none detected |

## Permission x state matrix

Each cell answers: _Can &lt;role&gt; save the shipping address in the &lt;state&gt; state?_ (states inferred: none found in story or code)

| role \ state | new | existing | deleted |
|---|---|---|---|
| **customer** | decide | decide | deny |
| **anonymous** | deny | deny | deny |

## Product decisions needed (3)

- [ ] Which values of the country are supported? (`EO-026`)
- [ ] What is the maximum length of the shipping address, and is it identical in UI, API and database? (`EO-028`)
- [ ] Does 'save shipping address' need an audit-trail entry? (`EO-034`)

## Edge-case checklist

### Inputs & data boundaries (11)

- [ ] **HIGH** `EO-003` Shipping address contains markup or injection-like characters
  - Given the customer is on the save shipping address screen; when the customer enters &lt;value&gt; as the shipping address and submits; then the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Examples: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
- [ ] **MEDIUM** `EO-015` Country is empty or only whitespace
  - Given the customer is on the save shipping address screen; when the customer enters &lt;value&gt; as the country and submits; then an inline error says the country is required and nothing is saved.
  - Examples: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **MEDIUM** `EO-016` Phone number has leading or trailing whitespace
  - Given the customer is on the save shipping address screen; when the customer enters &lt;value&gt; as the phone number and submits; then the value is trimmed the same way on save, on lookup and on comparison.
  - Examples: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
- [ ] **MEDIUM** `EO-017` Phone number is empty or only whitespace
  - Given the customer is on the save shipping address screen; when the customer enters &lt;value&gt; as the phone number and submits; then an inline error says the phone number is required and nothing is saved.
  - Examples: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **MEDIUM** `EO-018` Shipping address has leading or trailing whitespace
  - Given the customer is on the save shipping address screen; when the customer enters &lt;value&gt; as the shipping address and submits; then the value is trimmed the same way on save, on lookup and on comparison.
  - Examples: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
- [ ] **MEDIUM** `EO-019` Shipping address is empty or only whitespace
  - Given the customer is on the save shipping address screen; when the customer enters &lt;value&gt; as the shipping address and submits; then an inline error says the shipping address is required and nothing is saved.
  - Examples: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **MEDIUM** `EO-026` Country is unsupported, renamed or restricted
  - Given the customer is on the save shipping address screen; when the customer enters &lt;value&gt; as the country and submits; then unsupported or restricted regions are handled with a clear message and legal rules are applied.
  - Examples: `a country you do not ship/sell to`, `a renamed country (Türkiye)`, `a sanctioned region`, `territories (Puerto Rico, Åland)`
- [ ] **MEDIUM** `EO-027` Phone number uses international or unusual formatting
  - Given the customer is on the save shipping address screen; when the customer enters &lt;value&gt; as the phone number and submits; then numbers are normalised (e.g. E.164) and displayed back in a readable local format.
  - Examples: `"+44 20 7946 0958"`, `"(555) 010-0199"`, `"0044 20 7946 0958"`, `"555-0199 ext. 12"`
- [ ] **MEDIUM** `EO-028` Shipping address at and beyond the maximum length (255 chars)
  - Given the customer is on the save shipping address screen; when the customer enters &lt;value&gt; as the shipping address and submits; then the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Examples: `255 characters`, `256 characters`, `10,000 characters (pasted)`
- [ ] **MEDIUM** `EO-029` Shipping address contains emoji, accents, CJK or right-to-left text
  - Given the customer is on the save shipping address screen; when the customer enters &lt;value&gt; as the shipping address and submits; then the value is stored and displayed unchanged (no mojibake) and RTL or combining characters do not break the layout.
  - Examples: `"José Ñúñez"`, `"李小龍"`, `"محمد"`, `"🎉 Launch party"`, `"Z̷a̷l̷g̷o̷"`
- [ ] **MEDIUM** `EO-030` Shipping address in an international or unusual format
  - Given the customer is on the save shipping address screen; when the customer enters &lt;value&gt; as the shipping address and submits; then the form accepts real-world addresses without forcing a US/UK shape.
  - Examples: `a PO Box`, `no postcode (e.g. Hong Kong)`, `a long line with building and unit`, `non-Latin script`

### States & lifecycle (5)

- [ ] **HIGH** `EO-004` A record linked to the shipping address is deleted
  - Given a record linked to the shipping address has been deleted; when the customer tries to save the shipping address; then the dangling reference is handled gracefully and nobody sees a crash or another user's data.
- [ ] **HIGH** `EO-005` State changes while the customer is mid-way through the save flow
  - Given the customer has started to save the shipping address; when another user or a background job archives, deletes or expires it before the customer submits; then submit fails safely with an explanation and leaves no half-applied changes.
- [ ] **MEDIUM** `EO-020` Back button, refresh or deep link in the middle of the flow
  - Given the customer is half-way through the save flow; when the customer presses back, refreshes or opens a bookmarked step; then the flow resumes or restarts cleanly without duplicating or losing work.
- [ ] **MEDIUM** `EO-021` First-time customer with no existing data
  - Given the customer has never used this feature before; when the customer opens the save flow; then a helpful empty state explains what to do instead of errors or a blank screen.
- [ ] **MEDIUM** `EO-031` Customer abandons the flow and returns days later
  - Given the customer left the save flow unfinished; when the customer comes back days later; then progress is restored or cleanly discarded, and stale prices, tokens or permissions are re-validated.

### Permissions & access (4)

- [ ] **HIGH** `EO-001` Signed-out visitor tries to save the shipping address
  - Given the visitor is not signed in; when the visitor opens the save URL or calls the API; then they are sent to sign in and returned to the same place afterwards without losing input.
- [ ] **HIGH** `EO-006` Access is revoked or downgraded mid-session
  - Given the customer has the page open; when an admin removes or downgrades the customer's access, then the customer submits; then the next request is denied even with an open tab or cached token.
- [ ] **HIGH** `EO-007` Accessing another account's shipping address by changing an ID
  - Given the customer belongs to one account or workspace; when the customer changes an ID in the URL or request to &lt;value&gt;; then the request is rejected with 'not found' and the attempt is logged.
  - Examples: `an ID from another workspace`, `the next sequential ID`, `a guessed UUID`
- [ ] **MEDIUM** `EO-022` Session expires while the customer is filling in the form
  - Given the customer has been idle long enough for the session to expire; when the customer submits; then the customer re-authenticates and the input is preserved; no silent data loss.

### Concurrency (5)

- [ ] **HIGH** `EO-002` Double-click or double-submit when trying to save the shipping address
  - Given the customer is about to save the shipping address; when the customer clicks submit twice quickly, or the request is retried; then exactly one result is created or charged: the button is disabled while pending and the server is idempotent.
- [ ] **HIGH** `EO-008` Two people save the same shipping address at the same time
  - Given two users have the same shipping address open; when both submit changes within seconds; then the second save detects the conflict (version check) instead of silently overwriting.
- [ ] **MEDIUM** `EO-023` Customer acts on stale data
  - Given the page has been open for hours; when the customer submits after &lt;value&gt;; then the server re-validates and shows what changed before committing.
  - Examples: `the price changed`, `the item went out of stock`, `the customer's permissions changed`, `the record was deleted`
- [ ] **MEDIUM** `EO-032` Same flow open in two tabs or devices
  - Given the customer has the flow open on two devices; when the customer completes it on one and then on the other; then the second attempt sees the current state instead of repeating the action.
- [ ] **MEDIUM** `EO-037` A background job runs while the customer tries to save the shipping address
  - Given a scheduled job (expiry, sync, cleanup) is due; when the job runs while the customer submits; then the job and the user action are serialised so neither overwrites the other.

### Network & integrations (5)

- [ ] **HIGH** `EO-009` A third-party dependency fails
  - Given the save flow depends on an external service; when &lt;value&gt;; then the customer sees a graceful message, the work is safely retried or queued, and nothing is left half-done.
  - Examples: `the provider returns 5xx`, `the provider rate-limits us`, `a webhook never arrives`, `the provider responds after 30 s`
- [ ] **HIGH** `EO-010` Partial failure: some steps succeed and others fail
  - Given the save flow has several steps; when &lt;value&gt;; then the system is consistent: rolled back, or the partial result is reported with a way to finish.
  - Examples: `charged but no order created`, `3 of 5 invites sent`, `200 of 1,000 rows imported`
- [ ] **HIGH** `EO-011` Request times out but the server actually completed it
  - Given the server finishes the work after the client gave up; when the customer retries; then the retry is recognised (idempotency key) and the true result is shown.
- [ ] **HIGH** `EO-012` Webhook or callback arrives twice, late or out of order
  - Given an external event confirms the save; when the event is &lt;value&gt;; then events are processed idempotently and in the right order.
  - Examples: `delivered twice`, `delivered after a newer event`, `never delivered`
- [ ] **MEDIUM** `EO-024` Connection drops or is very slow while trying to save the shipping address
  - Given the customer is on a flaky connection; when the request is slow or the connection drops; then the UI shows a pending state, retries do not duplicate, and the customer can tell whether it worked.

### Limits & scale (2)

- [ ] **HIGH** `EO-013` Rapidly repeated attempts to save the shipping address (scripts or abuse)
  - Given a script or impatient user repeats the action; when the action is performed &lt;value&gt;; then per-user and per-IP rate limits apply with a clear retry-after message.
  - Examples: `100 times a minute`, `with thousands of guessed codes`
- [ ] **MEDIUM** `EO-033` Very large data volume (10,000+ records)
  - Given the account holds a very large number of records; when the customer performs the save flow; then screens stay responsive, exports stream, and bulk actions are batched.

### Security & privacy (4)

- [ ] **HIGH** `EO-014` Personal data leaks into URLs, logs, errors or analytics
  - Given the save flow handles personal data; when an error occurs or analytics fire; then PII is masked in logs, absent from URLs and never shown in error messages.
- [ ] **MEDIUM** `EO-034` Sensitive change is missing from the audit log
  - Given the customer performs the save; when an admin later investigates what happened; then who, what, when and before/after values are recorded.
- [ ] **MEDIUM** `EO-038` Data erasure after account deletion
  - Given a user involved in the save deletes their account; when the shipping address is viewed later; then personal data is erased or anonymised per policy while business records remain consistent.
- [ ] **MEDIUM** `EO-039` Request is replayed or forged (CSRF)
  - Given the customer is signed in; when a malicious page or an old captured request repeats the save; then CSRF protection and one-time tokens reject the replay.

### Localization & accessibility (6)

- [ ] **MEDIUM** `EO-025` Locale-specific number, date and currency formats
  - Given the customer uses the &lt;value&gt; locale; when the customer completes the save flow; then numbers, dates and currencies are parsed and displayed in the user's locale.
  - Examples: `de-DE (1.234,56)`, `en-GB (12/03/2026)`, `ja-JP (¥1,000)`, `ar-EG (RTL, Arabic-Indic digits)`
- [ ] **MEDIUM** `EO-035` Keyboard-only user tries to save the shipping address
  - Given the customer cannot use a mouse; when the customer completes the save flow with the keyboard; then every control is reachable with Tab, focus is visible, and there are no keyboard traps.
- [ ] **MEDIUM** `EO-036` Screen-reader user tries to save the shipping address
  - Given the customer uses a screen reader; when the customer completes the save flow and triggers an error; then every field has a label, errors are announced (aria-live) and focus moves to the first error.
- [ ] **LOW** `EO-040` Status shown by colour alone
  - Given the flow shows success, warning or error states; when a colour-blind customer reads the status; then status is conveyed with text or icons as well as colour, with sufficient contrast.
- [ ] **LOW** `EO-041` 200% zoom or a small mobile screen
  - Given the customer uses 200% zoom or a 320 px wide screen; when the customer completes the save flow; then nothing is cut off and no horizontal scrolling is needed for core actions.
- [ ] **LOW** `EO-042` Translated text is longer or right-to-left
  - Given the UI is translated; when the customer views the save flow in German or Arabic; then labels wrap rather than truncate and the layout mirrors correctly for RTL.

---
Share it: 42 forgotten edge cases, 14 high risk. Made with [edge-oracle](https://github.com/yashkkapilesh/edge-oracle).
