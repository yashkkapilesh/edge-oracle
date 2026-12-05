# You forgot 68 edge cases: Invite a teammate with a role

> 25 high, 37 medium, 6 low risk. Generated deterministically by [edge-oracle](https://github.com/yashkkapilesh/edge-oracle) v0.1.0.

## Story model

| | |
|---|---|
| Actor(s) | workspace admin |
| Roles | workspace admin, owner, member, viewer, teammate |
| Main action | invite teammate |
| Verbs | invite, enter, select, accept, revoke, join, add |
| Data fields | role (list), email address (email), message (free_text, max_length=500) |
| States | pending |

## Permission x state matrix

Each cell answers: _Can &lt;role&gt; invite the teammate in the &lt;state&gt; state?_

| role \ state | pending |
|---|---|
| **workspace admin** | allow? |
| **owner** | allow? |
| **member** | decide |
| **viewer** | decide |
| **teammate** | decide |
| **anonymous** | deny |

## Product decisions needed (13)

- [ ] Can the workspace admin invite the teammate in the 'pending' state? (`EO-007`)
- [ ] Which actions on the teammate may a member perform? (`EO-011`)
- [ ] Which actions on the teammate may an owner perform? (`EO-012`)
- [ ] Must there always be at least one owner/admin? (`EO-013`)
- [ ] Which actions on the teammate may a teammate perform? (`EO-014`)
- [ ] Which actions on the teammate may a viewer perform? (`EO-015`)
- [ ] Which actions on the teammate may a workspace admin perform? (`EO-017`)
- [ ] What happens when the plan limit is reached? (`EO-038`)
- [ ] What is the maximum length of the email address, and is it identical in UI, API and database? (`EO-040`)
- [ ] Must the email address be unique, and is the comparison case-insensitive? (`EO-041`)
- [ ] What is the maximum length of the message, and is it identical in UI, API and database? (`EO-043`)
- [ ] Does a pending invite survive if the inviter is removed or downgraded? (`EO-046`)
- [ ] Does 'invite teammate' need an audit-trail entry? (`EO-056`)

## Edge-case checklist

### Inputs & data boundaries (14)

- [ ] **HIGH** `EO-004` Email address contains markup or injection-like characters
  - Given the workspace admin is on the invite teammate screen; when the workspace admin enters &lt;value&gt; as the email address and submits; then the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Examples: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
- [ ] **HIGH** `EO-005` Message contains markup or injection-like characters
  - Given the workspace admin is on the invite teammate screen; when the workspace admin enters &lt;value&gt; as the message and submits; then the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Examples: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
  - Evidence: story: '500 characters'
- [ ] **MEDIUM** `EO-026` Email address has an invalid format
  - Given the workspace admin is on the invite teammate screen; when the workspace admin enters &lt;value&gt; as the email address and submits; then the address is rejected with a specific, friendly message.
  - Examples: `"alex@"`, `"alex@@example.com"`, `"alex example.com"`, `"alex@example"`
- [ ] **MEDIUM** `EO-027` Email address has leading or trailing whitespace
  - Given the workspace admin is on the invite teammate screen; when the workspace admin enters &lt;value&gt; as the email address and submits; then the value is trimmed the same way on save, on lookup and on comparison.
  - Examples: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
- [ ] **MEDIUM** `EO-028` Email address is empty or only whitespace
  - Given the workspace admin is on the invite teammate screen; when the workspace admin enters &lt;value&gt; as the email address and submits; then an inline error says the email address is required and nothing is saved.
  - Examples: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **MEDIUM** `EO-029` Message has leading or trailing whitespace
  - Given the workspace admin is on the invite teammate screen; when the workspace admin enters &lt;value&gt; as the message and submits; then the value is trimmed the same way on save, on lookup and on comparison.
  - Examples: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
  - Evidence: story: '500 characters'
- [ ] **MEDIUM** `EO-030` Message is empty or only whitespace
  - Given the workspace admin is on the invite teammate screen; when the workspace admin enters &lt;value&gt; as the message and submits; then an inline error says the message is required and nothing is saved.
  - Examples: `""`, `"   " (spaces only)`, `"\t" (tab)`
  - Evidence: story: '500 characters'
- [ ] **MEDIUM** `EO-031` Role has no selection, a tampered value or a removed option
  - Given the workspace admin is on the invite teammate screen; when the workspace admin submits with &lt;value&gt; for the role; then the server validates the choice against the current allowed options.
  - Examples: `nothing selected`, `an option value edited in the request`, `an option deleted since the page loaded`, `several values where one is allowed`
- [ ] **MEDIUM** `EO-040` Email address at and beyond the maximum length (255 chars)
  - Given the workspace admin is on the invite teammate screen; when the workspace admin enters &lt;value&gt; as the email address and submits; then the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Examples: `255 characters`, `256 characters`, `10,000 characters (pasted)`
- [ ] **MEDIUM** `EO-041` Email address duplicates an existing value (case or spacing variant)
  - Given the workspace admin is on the invite teammate screen; when the workspace admin enters &lt;value&gt; as the email address and submits; then the uniqueness rule is applied consistently and the message says what to do next.
  - Examples: `exact duplicate`, `same value, different case`, `same value with trailing space`
- [ ] **MEDIUM** `EO-042` Email address is valid but unusual
  - Given the workspace admin is on the invite teammate screen; when the workspace admin enters &lt;value&gt; as the email address and submits; then plus-addressing, apostrophes, subdomains and IDN are accepted and matched case-insensitively.
  - Examples: `"alex+test@example.com"`, `"ALEX@EXAMPLE.COM"`, `"o'neil@mail.example.co.uk"`, `"user@bücher.example"`
- [ ] **MEDIUM** `EO-043` Message at and beyond the maximum length (500 chars)
  - Given the workspace admin is on the invite teammate screen; when the workspace admin enters &lt;value&gt; as the message and submits; then the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Examples: `500 characters`, `501 characters`, `10,000 characters (pasted)`
  - Evidence: story: '500 characters'
- [ ] **MEDIUM** `EO-044` Message contains emoji, accents, CJK or right-to-left text
  - Given the workspace admin is on the invite teammate screen; when the workspace admin enters &lt;value&gt; as the message and submits; then the value is stored and displayed unchanged (no mojibake) and RTL or combining characters do not break the layout.
  - Examples: `"José Ñúñez"`, `"李小龍"`, `"محمد"`, `"🎉 Launch party"`, `"Z̷a̷l̷g̷o̷"`
  - Evidence: story: '500 characters'
- [ ] **LOW** `EO-063` Role offers zero or hundreds of options
  - Given the workspace admin is on the invite teammate screen; when the role contains &lt;value&gt;; then the control stays usable (search/typeahead) and an empty list explains why.
  - Examples: `0 options`, `500+ options`, `options with identical labels`

### Business rules (5)

- [ ] **HIGH** `EO-001` Invite is accepted by someone else or after it was used
  - Given an invite link was sent; when &lt;value&gt;; then invites are single-use, bound to the invited email, and expired links explain how to get a new one.
  - Examples: `the email is forwarded and accepted by a different address`, `the link is used a second time`, `the link is used after expiry`
- [ ] **MEDIUM** `EO-032` Invitee is already a member or already invited
  - Given the invitee &lt;value&gt;; when the workspace admin sends the invite; then no duplicate membership or invite is created and the workspace admin is told why.
  - Examples: `is already a member`, `has a pending invite`, `was removed last week`
- [ ] **MEDIUM** `EO-045` Invitee already has an account in another workspace
  - Given the invitee belongs to another workspace; when they accept the invite; then they can join without creating a second account and data stays separated per workspace.
- [ ] **MEDIUM** `EO-046` Inviter loses rights while the invite is pending
  - Given an invite is pending; when the inviter is removed or downgraded before the invite is accepted; then the defined rule applies: the invite is still valid or is automatically revoked.
- [ ] **LOW** `EO-065` Workspace admin invites themselves
  - Given the workspace admin is signed in; when the workspace admin enters their own email; then the invite is blocked with a friendly message.

### States & lifecycle (6)

- [ ] **HIGH** `EO-006` A record linked to the teammate is deleted
  - Given a record linked to the teammate has been deleted; when the workspace admin tries to invite the teammate; then the dangling reference is handled gracefully and nobody sees a crash or another user's data.
- [ ] **HIGH** `EO-007` Invite the teammate in the 'pending' state
  - Given the teammate is in the 'pending' state; when the workspace admin tries to invite the teammate; then the behaviour for 'pending' is defined, enforced on the server, and explained in the UI.
- [ ] **HIGH** `EO-008` State changes while the workspace admin is mid-way through the invite flow
  - Given the workspace admin has started to invite the teammate; when another user or a background job archives, deletes or expires it before the workspace admin submits; then submit fails safely with an explanation and leaves no half-applied changes.
- [ ] **MEDIUM** `EO-033` Back button, refresh or deep link in the middle of the flow
  - Given the workspace admin is half-way through the invite flow; when the workspace admin presses back, refreshes or opens a bookmarked step; then the flow resumes or restarts cleanly without duplicating or losing work.
- [ ] **MEDIUM** `EO-034` First-time workspace admin with no existing data
  - Given the workspace admin has never used this feature before; when the workspace admin opens the invite flow; then a helpful empty state explains what to do instead of errors or a blank screen.
- [ ] **MEDIUM** `EO-047` Workspace admin abandons the flow and returns days later
  - Given the workspace admin left the invite flow unfinished; when the workspace admin comes back days later; then progress is restored or cleanly discarded, and stale prices, tokens or permissions are re-validated.

### Permissions & access (11)

- [ ] **HIGH** `EO-002` Signed-out visitor tries to invite the teammate
  - Given the visitor is not signed in; when the visitor opens the invite URL or calls the API; then they are sent to sign in and returned to the same place afterwards without losing input.
- [ ] **HIGH** `EO-009` Access is revoked or downgraded mid-session
  - Given the workspace admin has the page open; when an admin removes or downgrades the workspace admin's access, then the workspace admin submits; then the next request is denied even with an open tab or cached token.
- [ ] **HIGH** `EO-010` Accessing another account's teammate by changing an ID
  - Given the workspace admin belongs to one account or workspace; when the workspace admin changes an ID in the URL or request to &lt;value&gt;; then the request is rejected with 'not found' and the attempt is logged.
  - Examples: `an ID from another workspace`, `the next sequential ID`, `a guessed UUID`
- [ ] **HIGH** `EO-011` Member tries to invite the teammate beyond their permissions
  - Given the workspace admin is signed in as a member; when the member calls the action directly (URL or API), bypassing hidden buttons; then the server enforces the member's permissions and the UI hides or disables what they cannot do.
- [ ] **HIGH** `EO-012` Owner tries to invite the teammate beyond their permissions
  - Given the workspace admin is signed in as an owner; when the owner calls the action directly (URL or API), bypassing hidden buttons; then the server enforces the owner's permissions and the UI hides or disables what they cannot do.
- [ ] **HIGH** `EO-013` Removing or demoting the last owner or admin
  - Given the workspace has exactly one owner/admin; when that person is removed, demoted or leaves; then the action is blocked: there must always be at least one owner.
- [ ] **HIGH** `EO-014` Teammate tries to invite the teammate beyond their permissions
  - Given the workspace admin is signed in as a teammate; when the teammate calls the action directly (URL or API), bypassing hidden buttons; then the server enforces the teammate's permissions and the UI hides or disables what they cannot do.
- [ ] **HIGH** `EO-015` Viewer tries to invite the teammate beyond their permissions
  - Given the workspace admin is signed in as a viewer; when the viewer calls the action directly (URL or API), bypassing hidden buttons; then the server enforces the viewer's permissions and the UI hides or disables what they cannot do.
- [ ] **HIGH** `EO-016` Workspace admin grants a higher role than they hold
  - Given the workspace admin has a limited role; when the workspace admin assigns a role above their own (via UI or API); then role assignment is capped at the assigner's own level.
- [ ] **HIGH** `EO-017` Workspace admin tries to invite the teammate beyond their permissions
  - Given the workspace admin is signed in as a workspace admin; when the workspace admin calls the action directly (URL or API), bypassing hidden buttons; then the server enforces the workspace admin's permissions and the UI hides or disables what they cannot do.
- [ ] **MEDIUM** `EO-035` Session expires while the workspace admin is filling in the form
  - Given the workspace admin has been idle long enough for the session to expire; when the workspace admin submits; then the workspace admin re-authenticates and the input is preserved; no silent data loss.

### Concurrency (6)

- [ ] **HIGH** `EO-003` Double-click or double-submit when trying to invite the teammate
  - Given the workspace admin is about to invite the teammate; when the workspace admin clicks submit twice quickly, or the request is retried; then exactly one result is created or charged: the button is disabled while pending and the server is idempotent.
- [ ] **HIGH** `EO-018` Two people invite the same teammate at the same time
  - Given two users have the same teammate open; when both submit changes within seconds; then the second save detects the conflict (version check) instead of silently overwriting.
- [ ] **HIGH** `EO-019` Two users claim the last available unit at the same moment
  - Given only one unit is left; when two users submit for &lt;value&gt; within the same second; then exactly one succeeds and the other gets a clear 'no longer available' message (no overselling).
  - Examples: `the last coupon redemption`, `the last seat`, `the last item in stock`
- [ ] **MEDIUM** `EO-036` Workspace admin acts on stale data
  - Given the page has been open for hours; when the workspace admin submits after &lt;value&gt;; then the server re-validates and shows what changed before committing.
  - Examples: `the price changed`, `the item went out of stock`, `the workspace admin's permissions changed`, `the record was deleted`
- [ ] **MEDIUM** `EO-048` Same flow open in two tabs or devices
  - Given the workspace admin has the flow open on two devices; when the workspace admin completes it on one and then on the other; then the second attempt sees the current state instead of repeating the action.
- [ ] **MEDIUM** `EO-059` A background job runs while the workspace admin tries to invite the teammate
  - Given a scheduled job (expiry, sync, cleanup) is due; when the job runs while the workspace admin submits; then the job and the user action are serialised so neither overwrites the other.

### Network & integrations (4)

- [ ] **HIGH** `EO-020` A third-party dependency fails
  - Given the invite flow depends on an external service; when &lt;value&gt;; then the workspace admin sees a graceful message, the work is safely retried or queued, and nothing is left half-done.
  - Examples: `the provider returns 5xx`, `the provider rate-limits us`, `a webhook never arrives`, `the provider responds after 30 s`
- [ ] **HIGH** `EO-021` Partial failure: some steps succeed and others fail
  - Given the invite flow has several steps; when &lt;value&gt;; then the system is consistent: rolled back, or the partial result is reported with a way to finish.
  - Examples: `charged but no order created`, `3 of 5 invites sent`, `200 of 1,000 rows imported`
- [ ] **HIGH** `EO-022` Request times out but the server actually completed it
  - Given the server finishes the work after the client gave up; when the workspace admin retries; then the retry is recognised (idempotency key) and the true result is shown.
- [ ] **MEDIUM** `EO-037` Connection drops or is very slow while trying to invite the teammate
  - Given the workspace admin is on a flaky connection; when the request is slow or the connection drops; then the UI shows a pending state, retries do not duplicate, and the workspace admin can tell whether it worked.

### Limits & scale (5)

- [ ] **HIGH** `EO-023` Rapidly repeated attempts to invite the teammate (scripts or abuse)
  - Given a script or impatient user repeats the action; when the action is performed &lt;value&gt;; then per-user and per-IP rate limits apply with a clear retry-after message.
  - Examples: `100 times a minute`, `with thousands of guessed codes`
- [ ] **MEDIUM** `EO-038` Plan or quota limit reached
  - Given the account is at its plan limit; when the workspace admin tries to invite when &lt;value&gt;; then the limit is explained with an upgrade path, and partial batches are handled predictably.
  - Examples: `the last free seat is used`, `storage is full`, `the monthly limit is hit mid-batch`, `the batch exceeds the item limit`
- [ ] **MEDIUM** `EO-049` Pagination boundaries
  - Given the list has more items than one page; when the workspace admin views &lt;value&gt;; then no item is skipped or duplicated between pages and out-of-range pages are handled.
  - Examples: `exactly one full page`, `page size + 1 items`, `the last page after an item is deleted`, `a page number beyond the end`
- [ ] **MEDIUM** `EO-050` Very large data volume (10,000+ records)
  - Given the account holds a very large number of records; when the workspace admin performs the invite flow; then screens stay responsive, exports stream, and bulk actions are batched.
- [ ] **MEDIUM** `EO-062` Empty list or zero results
  - Given there are no matching items; when the workspace admin opens the list or searches; then an empty state explains why and offers the next step.

### Notifications & side effects (6)

- [ ] **HIGH** `EO-024` User-entered text appears inside the notification
  - Given the notification includes text typed by a user; when the text contains HTML, links or very long content; then content is escaped in HTML email, links cannot be injected, and the message cannot be used for phishing.
- [ ] **MEDIUM** `EO-051` Notification is sent twice
  - Given the invite triggers a notification; when the request is retried or double-submitted; then notifications are deduplicated per event: at most one message per event.
- [ ] **MEDIUM** `EO-052` Recipient bounces or has unsubscribed
  - Given the recipient address is invalid or unsubscribed; when the system sends the notification; then the bounce is surfaced to the workspace admin and transactional vs marketing rules are respected.
- [ ] **MEDIUM** `EO-053` Resend is abused to spam a recipient
  - Given the workspace admin can resend the notification; when the workspace admin presses resend many times or targets many addresses; then resend is rate-limited and abuse is detectable.
- [ ] **MEDIUM** `EO-054` Workspace admin undoes or cancels after the notification went out
  - Given a notification has already been sent; when &lt;value&gt;; then a follow-up is sent or the link is invalidated, and the old link shows a friendly 'no longer valid' page.
  - Examples: `the invite is revoked after the email was sent`, `the order is cancelled after the receipt`, `the change is undone`
- [ ] **LOW** `EO-066` Notification uses the recipient's language and time zone
  - Given the recipient's locale differs from the sender's; when the notification is sent; then dates, times and language follow the recipient's preferences.

### Security & privacy (5)

- [ ] **HIGH** `EO-025` Personal data leaks into URLs, logs, errors or analytics
  - Given the invite flow handles personal data; when an error occurs or analytics fire; then PII is masked in logs, absent from URLs and never shown in error messages.
- [ ] **MEDIUM** `EO-055` Responses reveal whether an account or code exists
  - Given an attacker probes the invite flow; when they compare responses for &lt;value&gt;; then messages and response times do not reveal which values are valid.
  - Examples: `a known vs unknown email`, `a valid vs invalid code`
- [ ] **MEDIUM** `EO-056` Sensitive change is missing from the audit log
  - Given the workspace admin performs the invite; when an admin later investigates what happened; then who, what, when and before/after values are recorded.
- [ ] **MEDIUM** `EO-060` Data erasure after account deletion
  - Given a user involved in the invite deletes their account; when the teammate is viewed later; then personal data is erased or anonymised per policy while business records remain consistent.
- [ ] **MEDIUM** `EO-061` Request is replayed or forged (CSRF)
  - Given the workspace admin is signed in; when a malicious page or an old captured request repeats the invite; then CSRF protection and one-time tokens reject the replay.

### Localization & accessibility (6)

- [ ] **MEDIUM** `EO-039` Locale-specific number, date and currency formats
  - Given the workspace admin uses the &lt;value&gt; locale; when the workspace admin completes the invite flow; then numbers, dates and currencies are parsed and displayed in the user's locale.
  - Examples: `de-DE (1.234,56)`, `en-GB (12/03/2026)`, `ja-JP (¥1,000)`, `ar-EG (RTL, Arabic-Indic digits)`
- [ ] **MEDIUM** `EO-057` Keyboard-only user tries to invite the teammate
  - Given the workspace admin cannot use a mouse; when the workspace admin completes the invite flow with the keyboard; then every control is reachable with Tab, focus is visible, and there are no keyboard traps.
- [ ] **MEDIUM** `EO-058` Screen-reader user tries to invite the teammate
  - Given the workspace admin uses a screen reader; when the workspace admin completes the invite flow and triggers an error; then every field has a label, errors are announced (aria-live) and focus moves to the first error.
- [ ] **LOW** `EO-064` Status shown by colour alone
  - Given the flow shows success, warning or error states; when a colour-blind workspace admin reads the status; then status is conveyed with text or icons as well as colour, with sufficient contrast.
- [ ] **LOW** `EO-067` 200% zoom or a small mobile screen
  - Given the workspace admin uses 200% zoom or a 320 px wide screen; when the workspace admin completes the invite flow; then nothing is cut off and no horizontal scrolling is needed for core actions.
- [ ] **LOW** `EO-068` Translated text is longer or right-to-left
  - Given the UI is translated; when the workspace admin views the invite flow in German or Arabic; then labels wrap rather than truncate and the layout mirrors correctly for RTL.

---
Share it: 68 forgotten edge cases, 25 high risk. Made with [edge-oracle](https://github.com/yashkkapilesh/edge-oracle).
