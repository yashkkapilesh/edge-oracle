# You forgot 42 edge cases

**Save a shipping address**. The story does not mention these 42 edge cases yet. Add a .feature file to see which ones your tests already cover.

| High risk | Medium | Low | Product decisions | Role x state cells open |
|---:|---:|---:|---:|---:|
| **14** | 25 | 3 | 3 | 2 |

## Where the risk sits

Forgotten edge cases by likelihood and impact. Bold cells are high risk.

| Likelihood \ impact | Minor | Moderate | Severe |
|---|---:|---:|---:|
| **Likely** | · | 11 | **2** |
| **Possible** | 2 | 11 | **12** |
| **Unlikely** | · | 1 | 3 |

## Product decisions to make (3)

- [ ] Which values of the country are supported? `EO-026`
- [ ] What is the maximum length of the shipping address, and is it identical in UI, API and database? `EO-028`
- [ ] Does 'save shipping address' need an audit-trail entry? `EO-034`

## Who can do what, in which state

Each cell answers: _Can &lt;role&gt; save the shipping address in the &lt;state&gt; state?_ **Decide** means nobody has said yet, _Allow?_ means probably allowed (confirm it), _Deny_ means expected to be blocked. No states were found in the story or code, so three generic ones are shown.

| Role | new | existing | deleted | Open |
|---|---|---|---|---:|
| **customer** | **Decide** | **Decide** | Deny | 2 |
| **anonymous** | Deny | Deny | Deny | 0 |

## Data boundaries per field

Case IDs per field and boundary class. Struck-through IDs are already covered.

| Field | empty | length | format | unicode | injection |
|---|---|---|---|---|---|
| **shipping address** (address) | `EO-019` | `EO-028` | `EO-018` `EO-030` | `EO-029` | `EO-003` |
| **phone number** (phone) | `EO-017` | · | `EO-016` `EO-027` | · | · |
| **country** (country) | `EO-015` | · | `EO-026` | · | · |

## Edge-case checklist

### Inputs & data boundaries (11, 1 high)

- [ ] **High** Shipping address contains markup or injection-like characters `EO-003`
  - _Given_ the customer is on the save shipping address screen; _when_ the customer enters &lt;value&gt; as the shipping address and submits; _then_ the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Try: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
- [ ] **Medium** Country is empty or only whitespace `EO-015`
  - _Given_ the customer is on the save shipping address screen; _when_ the customer enters &lt;value&gt; as the country and submits; _then_ an inline error says the country is required and nothing is saved.
  - Try: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **Medium** Phone number has leading or trailing whitespace `EO-016`
  - _Given_ the customer is on the save shipping address screen; _when_ the customer enters &lt;value&gt; as the phone number and submits; _then_ the value is trimmed the same way on save, on lookup and on comparison.
  - Try: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
- [ ] **Medium** Phone number is empty or only whitespace `EO-017`
  - _Given_ the customer is on the save shipping address screen; _when_ the customer enters &lt;value&gt; as the phone number and submits; _then_ an inline error says the phone number is required and nothing is saved.
  - Try: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **Medium** Shipping address has leading or trailing whitespace `EO-018`
  - _Given_ the customer is on the save shipping address screen; _when_ the customer enters &lt;value&gt; as the shipping address and submits; _then_ the value is trimmed the same way on save, on lookup and on comparison.
  - Try: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
- [ ] **Medium** Shipping address is empty or only whitespace `EO-019`
  - _Given_ the customer is on the save shipping address screen; _when_ the customer enters &lt;value&gt; as the shipping address and submits; _then_ an inline error says the shipping address is required and nothing is saved.
  - Try: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **Medium** Country is unsupported, renamed or restricted `EO-026`
  - _Given_ the customer is on the save shipping address screen; _when_ the customer enters &lt;value&gt; as the country and submits; _then_ unsupported or restricted regions are handled with a clear message and legal rules are applied.
  - Try: `a country you do not ship/sell to`, `a renamed country (Türkiye)`, `a sanctioned region`, `territories (Puerto Rico, Åland)`
  - Decide: Which values of the country are supported?
- [ ] **Medium** Phone number uses international or unusual formatting `EO-027`
  - _Given_ the customer is on the save shipping address screen; _when_ the customer enters &lt;value&gt; as the phone number and submits; _then_ numbers are normalised (e.g. E.164) and displayed back in a readable local format.
  - Try: `"+44 20 7946 0958"`, `"(555) 010-0199"`, `"0044 20 7946 0958"`, `"555-0199 ext. 12"`
- [ ] **Medium** Shipping address at and beyond the maximum length (255 chars) `EO-028`
  - _Given_ the customer is on the save shipping address screen; _when_ the customer enters &lt;value&gt; as the shipping address and submits; _then_ the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Try: `255 characters`, `256 characters`, `10,000 characters (pasted)`
  - Decide: What is the maximum length of the shipping address, and is it identical in UI, API and database?
- [ ] **Medium** Shipping address contains emoji, accents, CJK or right-to-left text `EO-029`
  - _Given_ the customer is on the save shipping address screen; _when_ the customer enters &lt;value&gt; as the shipping address and submits; _then_ the value is stored and displayed unchanged (no mojibake) and RTL or combining characters do not break the layout.
  - Try: `"José Ñúñez"`, `"李小龍"`, `"محمد"`, `"🎉 Launch party"`, `"Z̷a̷l̷g̷o̷"`
- [ ] **Medium** Shipping address in an international or unusual format `EO-030`
  - _Given_ the customer is on the save shipping address screen; _when_ the customer enters &lt;value&gt; as the shipping address and submits; _then_ the form accepts real-world addresses without forcing a US/UK shape.
  - Try: `a PO Box`, `no postcode (e.g. Hong Kong)`, `a long line with building and unit`, `non-Latin script`

### States & lifecycle (5, 2 high)

- [ ] **High** A record linked to the shipping address is deleted `EO-004`
  - _Given_ a record linked to the shipping address has been deleted; _when_ the customer tries to save the shipping address; _then_ the dangling reference is handled gracefully and nobody sees a crash or another user's data.
- [ ] **High** State changes while the customer is mid-way through the save flow `EO-005`
  - _Given_ the customer has started to save the shipping address; _when_ another user or a background job archives, deletes or expires it before the customer submits; _then_ submit fails safely with an explanation and leaves no half-applied changes.
- [ ] **Medium** Back button, refresh or deep link in the middle of the flow `EO-020`
  - _Given_ the customer is half-way through the save flow; _when_ the customer presses back, refreshes or opens a bookmarked step; _then_ the flow resumes or restarts cleanly without duplicating or losing work.
- [ ] **Medium** First-time customer with no existing data `EO-021`
  - _Given_ the customer has never used this feature before; _when_ the customer opens the save flow; _then_ a helpful empty state explains what to do instead of errors or a blank screen.
- [ ] **Medium** Customer abandons the flow and returns days later `EO-031`
  - _Given_ the customer left the save flow unfinished; _when_ the customer comes back days later; _then_ progress is restored or cleanly discarded, and stale prices, tokens or permissions are re-validated.

### Permissions & access (4, 3 high)

- [ ] **High** Signed-out visitor tries to save the shipping address `EO-001`
  - _Given_ the visitor is not signed in; _when_ the visitor opens the save URL or calls the API; _then_ they are sent to sign in and returned to the same place afterwards without losing input.
- [ ] **High** Access is revoked or downgraded mid-session `EO-006`
  - _Given_ the customer has the page open; _when_ an admin removes or downgrades the customer's access, then the customer submits; _then_ the next request is denied even with an open tab or cached token.
- [ ] **High** Accessing another account's shipping address by changing an ID `EO-007`
  - _Given_ the customer belongs to one account or workspace; _when_ the customer changes an ID in the URL or request to &lt;value&gt;; _then_ the request is rejected with 'not found' and the attempt is logged.
  - Try: `an ID from another workspace`, `the next sequential ID`, `a guessed UUID`
- [ ] **Medium** Session expires while the customer is filling in the form `EO-022`
  - _Given_ the customer has been idle long enough for the session to expire; _when_ the customer submits; _then_ the customer re-authenticates and the input is preserved; no silent data loss.

### Concurrency (5, 2 high)

- [ ] **High** Double-click or double-submit when trying to save the shipping address `EO-002`
  - _Given_ the customer is about to save the shipping address; _when_ the customer clicks submit twice quickly, or the request is retried; _then_ exactly one result is created or charged: the button is disabled while pending and the server is idempotent.
- [ ] **High** Two people save the same shipping address at the same time `EO-008`
  - _Given_ two users have the same shipping address open; _when_ both submit changes within seconds; _then_ the second save detects the conflict (version check) instead of silently overwriting.
- [ ] **Medium** Customer acts on stale data `EO-023`
  - _Given_ the page has been open for hours; _when_ the customer submits after &lt;value&gt;; _then_ the server re-validates and shows what changed before committing.
  - Try: `the price changed`, `the item went out of stock`, `the customer's permissions changed`, `the record was deleted`
- [ ] **Medium** Same flow open in two tabs or devices `EO-032`
  - _Given_ the customer has the flow open on two devices; _when_ the customer completes it on one and then on the other; _then_ the second attempt sees the current state instead of repeating the action.
- [ ] **Medium** A background job runs while the customer tries to save the shipping address `EO-037`
  - _Given_ a scheduled job (expiry, sync, cleanup) is due; _when_ the job runs while the customer submits; _then_ the job and the user action are serialised so neither overwrites the other.

### Network & integrations (5, 4 high)

- [ ] **High** A third-party dependency fails `EO-009`
  - _Given_ the save flow depends on an external service; _when_ &lt;value&gt;; _then_ the customer sees a graceful message, the work is safely retried or queued, and nothing is left half-done.
  - Try: `the provider returns 5xx`, `the provider rate-limits us`, `a webhook never arrives`, `the provider responds after 30 s`
- [ ] **High** Partial failure: some steps succeed and others fail `EO-010`
  - _Given_ the save flow has several steps; _when_ &lt;value&gt;; _then_ the system is consistent: rolled back, or the partial result is reported with a way to finish.
  - Try: `charged but no order created`, `3 of 5 invites sent`, `200 of 1,000 rows imported`
- [ ] **High** Request times out but the server actually completed it `EO-011`
  - _Given_ the server finishes the work after the client gave up; _when_ the customer retries; _then_ the retry is recognised (idempotency key) and the true result is shown.
- [ ] **High** Webhook or callback arrives twice, late or out of order `EO-012`
  - _Given_ an external event confirms the save; _when_ the event is &lt;value&gt;; _then_ events are processed idempotently and in the right order.
  - Try: `delivered twice`, `delivered after a newer event`, `never delivered`
- [ ] **Medium** Connection drops or is very slow while trying to save the shipping address `EO-024`
  - _Given_ the customer is on a flaky connection; _when_ the request is slow or the connection drops; _then_ the UI shows a pending state, retries do not duplicate, and the customer can tell whether it worked.

### Limits & scale (2, 1 high)

- [ ] **High** Rapidly repeated attempts to save the shipping address (scripts or abuse) `EO-013`
  - _Given_ a script or impatient user repeats the action; _when_ the action is performed &lt;value&gt;; _then_ per-user and per-IP rate limits apply with a clear retry-after message.
  - Try: `100 times a minute`, `with thousands of guessed codes`
- [ ] **Medium** Very large data volume (10,000+ records) `EO-033`
  - _Given_ the account holds a very large number of records; _when_ the customer performs the save flow; _then_ screens stay responsive, exports stream, and bulk actions are batched.

### Security & privacy (4, 1 high)

- [ ] **High** Personal data leaks into URLs, logs, errors or analytics `EO-014`
  - _Given_ the save flow handles personal data; _when_ an error occurs or analytics fire; _then_ PII is masked in logs, absent from URLs and never shown in error messages.
- [ ] **Medium** Sensitive change is missing from the audit log `EO-034`
  - _Given_ the customer performs the save; _when_ an admin later investigates what happened; _then_ who, what, when and before/after values are recorded.
  - Decide: Does 'save shipping address' need an audit-trail entry?
- [ ] **Medium** Data erasure after account deletion `EO-038`
  - _Given_ a user involved in the save deletes their account; _when_ the shipping address is viewed later; _then_ personal data is erased or anonymised per policy while business records remain consistent.
- [ ] **Medium** Request is replayed or forged (CSRF) `EO-039`
  - _Given_ the customer is signed in; _when_ a malicious page or an old captured request repeats the save; _then_ CSRF protection and one-time tokens reject the replay.

### Localization & accessibility (6, 0 high)

- [ ] **Medium** Locale-specific number, date and currency formats `EO-025`
  - _Given_ the customer uses the &lt;value&gt; locale; _when_ the customer completes the save flow; _then_ numbers, dates and currencies are parsed and displayed in the user's locale.
  - Try: `de-DE (1.234,56)`, `en-GB (12/03/2026)`, `ja-JP (¥1,000)`, `ar-EG (RTL, Arabic-Indic digits)`
- [ ] **Medium** Keyboard-only user tries to save the shipping address `EO-035`
  - _Given_ the customer cannot use a mouse; _when_ the customer completes the save flow with the keyboard; _then_ every control is reachable with Tab, focus is visible, and there are no keyboard traps.
- [ ] **Medium** Screen-reader user tries to save the shipping address `EO-036`
  - _Given_ the customer uses a screen reader; _when_ the customer completes the save flow and triggers an error; _then_ every field has a label, errors are announced (aria-live) and focus moves to the first error.
- [ ] **Low** Status shown by colour alone `EO-040`
  - _Given_ the flow shows success, warning or error states; _when_ a colour-blind customer reads the status; _then_ status is conveyed with text or icons as well as colour, with sufficient contrast.
- [ ] **Low** 200% zoom or a small mobile screen `EO-041`
  - _Given_ the customer uses 200% zoom or a 320 px wide screen; _when_ the customer completes the save flow; _then_ nothing is cut off and no horizontal scrolling is needed for core actions.
- [ ] **Low** Translated text is longer or right-to-left `EO-042`
  - _Given_ the UI is translated; _when_ the customer views the save flow in German or Arabic; _then_ labels wrap rather than truncate and the layout mirrors correctly for RTL.

## What edge-oracle read in the story

| What | Found |
|---|---|
| Actors | customer |
| Roles | customer |
| Main action | save shipping address |
| Verbs | save, checkout |
| Data fields | shipping address (address), phone number (phone), country (country) |
| States | none detected |

---

<sub>**edge-oracle** v0.1.0. Part of the PM tools family. [github.com/yashkkapilesh/edge-oracle](https://github.com/yashkkapilesh/edge-oracle). Generated locally and deterministically.</sub>
