# You forgot 68 edge cases

**Invite a teammate with a role**. The story does not mention these 68 edge cases yet. Add a .feature file to see which ones your tests already cover.

| High risk | Medium | Low | Product decisions | Role x state cells open |
|---:|---:|---:|---:|---:|
| **25** | 37 | 6 | 13 | 5 |

## Where the risk sits

Forgotten edge cases by likelihood and impact. Bold cells are high risk.

| Likelihood \ impact | Minor | Moderate | Severe |
|---|---:|---:|---:|
| **Likely** | 1 | 14 | **3** |
| **Possible** | 4 | 19 | **22** |
| **Unlikely** | · | 2 | 3 |

## Product decisions to make (13)

- [ ] Can the workspace admin invite the teammate in the 'pending' state? `EO-007`
- [ ] Which actions on the teammate may a member perform? `EO-011`
- [ ] Which actions on the teammate may an owner perform? `EO-012`
- [ ] Must there always be at least one owner/admin? `EO-013`
- [ ] Which actions on the teammate may a teammate perform? `EO-014`
- [ ] Which actions on the teammate may a viewer perform? `EO-015`
- [ ] Which actions on the teammate may a workspace admin perform? `EO-017`
- [ ] What happens when the plan limit is reached? `EO-038`
- [ ] What is the maximum length of the email address, and is it identical in UI, API and database? `EO-040`
- [ ] Must the email address be unique, and is the comparison case-insensitive? `EO-041`
- [ ] What is the maximum length of the message, and is it identical in UI, API and database? `EO-043`
- [ ] Does a pending invite survive if the inviter is removed or downgraded? `EO-046`
- [ ] Does 'invite teammate' need an audit-trail entry? `EO-056`

## Who can do what, in which state

Each cell answers: _Can &lt;role&gt; invite the teammate in the &lt;state&gt; state?_ **Decide** means nobody has said yet, _Allow?_ means probably allowed (confirm it), _Deny_ means expected to be blocked.

| Role | pending | Open |
|---|---|---:|
| **workspace admin** | Allow? | 1 |
| **owner** | Allow? | 1 |
| **member** | **Decide** | 1 |
| **viewer** | **Decide** | 1 |
| **teammate** | **Decide** | 1 |
| **anonymous** | Deny | 0 |

## Data boundaries per field

Case IDs per field and boundary class. Struck-through IDs are already covered.

| Field | empty | length | format | unicode | injection | duplicate |
|---|---|---|---|---|---|---|
| **role** (list) | `EO-063` | · | `EO-031` | · | · | · |
| **email address** (email) | `EO-028` | `EO-040` | `EO-026` `EO-027` `EO-042` | · | `EO-004` | `EO-041` |
| **message** (free text) | `EO-030` | `EO-043` | `EO-029` | `EO-044` | `EO-005` | · |

## Edge-case checklist

### Inputs & data boundaries (14, 2 high)

- [ ] **High** Email address contains markup or injection-like characters `EO-004`
  - _Given_ the workspace admin is on the invite teammate screen; _when_ the workspace admin enters &lt;value&gt; as the email address and submits; _then_ the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Try: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
- [ ] **High** Message contains markup or injection-like characters `EO-005`
  - _Given_ the workspace admin is on the invite teammate screen; _when_ the workspace admin enters &lt;value&gt; as the message and submits; _then_ the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Try: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
  - Evidence: `story: '500 characters'`
- [ ] **Medium** Email address has an invalid format `EO-026`
  - _Given_ the workspace admin is on the invite teammate screen; _when_ the workspace admin enters &lt;value&gt; as the email address and submits; _then_ the address is rejected with a specific, friendly message.
  - Try: `"alex@"`, `"alex@@example.com"`, `"alex example.com"`, `"alex@example"`
- [ ] **Medium** Email address has leading or trailing whitespace `EO-027`
  - _Given_ the workspace admin is on the invite teammate screen; _when_ the workspace admin enters &lt;value&gt; as the email address and submits; _then_ the value is trimmed the same way on save, on lookup and on comparison.
  - Try: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
- [ ] **Medium** Email address is empty or only whitespace `EO-028`
  - _Given_ the workspace admin is on the invite teammate screen; _when_ the workspace admin enters &lt;value&gt; as the email address and submits; _then_ an inline error says the email address is required and nothing is saved.
  - Try: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **Medium** Message has leading or trailing whitespace `EO-029`
  - _Given_ the workspace admin is on the invite teammate screen; _when_ the workspace admin enters &lt;value&gt; as the message and submits; _then_ the value is trimmed the same way on save, on lookup and on comparison.
  - Try: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
  - Evidence: `story: '500 characters'`
- [ ] **Medium** Message is empty or only whitespace `EO-030`
  - _Given_ the workspace admin is on the invite teammate screen; _when_ the workspace admin enters &lt;value&gt; as the message and submits; _then_ an inline error says the message is required and nothing is saved.
  - Try: `""`, `"   " (spaces only)`, `"\t" (tab)`
  - Evidence: `story: '500 characters'`
- [ ] **Medium** Role has no selection, a tampered value or a removed option `EO-031`
  - _Given_ the workspace admin is on the invite teammate screen; _when_ the workspace admin submits with &lt;value&gt; for the role; _then_ the server validates the choice against the current allowed options.
  - Try: `nothing selected`, `an option value edited in the request`, `an option deleted since the page loaded`, `several values where one is allowed`
- [ ] **Medium** Email address at and beyond the maximum length (255 chars) `EO-040`
  - _Given_ the workspace admin is on the invite teammate screen; _when_ the workspace admin enters &lt;value&gt; as the email address and submits; _then_ the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Try: `255 characters`, `256 characters`, `10,000 characters (pasted)`
  - Decide: What is the maximum length of the email address, and is it identical in UI, API and database?
- [ ] **Medium** Email address duplicates an existing value (case or spacing variant) `EO-041`
  - _Given_ the workspace admin is on the invite teammate screen; _when_ the workspace admin enters &lt;value&gt; as the email address and submits; _then_ the uniqueness rule is applied consistently and the message says what to do next.
  - Try: `exact duplicate`, `same value, different case`, `same value with trailing space`
  - Decide: Must the email address be unique, and is the comparison case-insensitive?
- [ ] **Medium** Email address is valid but unusual `EO-042`
  - _Given_ the workspace admin is on the invite teammate screen; _when_ the workspace admin enters &lt;value&gt; as the email address and submits; _then_ plus-addressing, apostrophes, subdomains and IDN are accepted and matched case-insensitively.
  - Try: `"alex+test@example.com"`, `"ALEX@EXAMPLE.COM"`, `"o'neil@mail.example.co.uk"`, `"user@bücher.example"`
- [ ] **Medium** Message at and beyond the maximum length (500 chars) `EO-043`
  - _Given_ the workspace admin is on the invite teammate screen; _when_ the workspace admin enters &lt;value&gt; as the message and submits; _then_ the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Try: `500 characters`, `501 characters`, `10,000 characters (pasted)`
  - Decide: What is the maximum length of the message, and is it identical in UI, API and database?
  - Evidence: `story: '500 characters'`
- [ ] **Medium** Message contains emoji, accents, CJK or right-to-left text `EO-044`
  - _Given_ the workspace admin is on the invite teammate screen; _when_ the workspace admin enters &lt;value&gt; as the message and submits; _then_ the value is stored and displayed unchanged (no mojibake) and RTL or combining characters do not break the layout.
  - Try: `"José Ñúñez"`, `"李小龍"`, `"محمد"`, `"🎉 Launch party"`, `"Z̷a̷l̷g̷o̷"`
  - Evidence: `story: '500 characters'`
- [ ] **Low** Role offers zero or hundreds of options `EO-063`
  - _Given_ the workspace admin is on the invite teammate screen; _when_ the role contains &lt;value&gt;; _then_ the control stays usable (search/typeahead) and an empty list explains why.
  - Try: `0 options`, `500+ options`, `options with identical labels`

### Business rules (5, 1 high)

- [ ] **High** Invite is accepted by someone else or after it was used `EO-001`
  - _Given_ an invite link was sent; _when_ &lt;value&gt;; _then_ invites are single-use, bound to the invited email, and expired links explain how to get a new one.
  - Try: `the email is forwarded and accepted by a different address`, `the link is used a second time`, `the link is used after expiry`
- [ ] **Medium** Invitee is already a member or already invited `EO-032`
  - _Given_ the invitee &lt;value&gt;; _when_ the workspace admin sends the invite; _then_ no duplicate membership or invite is created and the workspace admin is told why.
  - Try: `is already a member`, `has a pending invite`, `was removed last week`
- [ ] **Medium** Invitee already has an account in another workspace `EO-045`
  - _Given_ the invitee belongs to another workspace; _when_ they accept the invite; _then_ they can join without creating a second account and data stays separated per workspace.
- [ ] **Medium** Inviter loses rights while the invite is pending `EO-046`
  - _Given_ an invite is pending; _when_ the inviter is removed or downgraded before the invite is accepted; _then_ the defined rule applies: the invite is still valid or is automatically revoked.
  - Decide: Does a pending invite survive if the inviter is removed or downgraded?
- [ ] **Low** Workspace admin invites themselves `EO-065`
  - _Given_ the workspace admin is signed in; _when_ the workspace admin enters their own email; _then_ the invite is blocked with a friendly message.

### States & lifecycle (6, 3 high)

- [ ] **High** A record linked to the teammate is deleted `EO-006`
  - _Given_ a record linked to the teammate has been deleted; _when_ the workspace admin tries to invite the teammate; _then_ the dangling reference is handled gracefully and nobody sees a crash or another user's data.
- [ ] **High** Invite the teammate in the 'pending' state `EO-007`
  - _Given_ the teammate is in the 'pending' state; _when_ the workspace admin tries to invite the teammate; _then_ the behaviour for 'pending' is defined, enforced on the server, and explained in the UI.
  - Decide: Can the workspace admin invite the teammate in the 'pending' state?
- [ ] **High** State changes while the workspace admin is mid-way through the invite flow `EO-008`
  - _Given_ the workspace admin has started to invite the teammate; _when_ another user or a background job archives, deletes or expires it before the workspace admin submits; _then_ submit fails safely with an explanation and leaves no half-applied changes.
- [ ] **Medium** Back button, refresh or deep link in the middle of the flow `EO-033`
  - _Given_ the workspace admin is half-way through the invite flow; _when_ the workspace admin presses back, refreshes or opens a bookmarked step; _then_ the flow resumes or restarts cleanly without duplicating or losing work.
- [ ] **Medium** First-time workspace admin with no existing data `EO-034`
  - _Given_ the workspace admin has never used this feature before; _when_ the workspace admin opens the invite flow; _then_ a helpful empty state explains what to do instead of errors or a blank screen.
- [ ] **Medium** Workspace admin abandons the flow and returns days later `EO-047`
  - _Given_ the workspace admin left the invite flow unfinished; _when_ the workspace admin comes back days later; _then_ progress is restored or cleanly discarded, and stale prices, tokens or permissions are re-validated.

### Permissions & access (11, 10 high)

- [ ] **High** Signed-out visitor tries to invite the teammate `EO-002`
  - _Given_ the visitor is not signed in; _when_ the visitor opens the invite URL or calls the API; _then_ they are sent to sign in and returned to the same place afterwards without losing input.
- [ ] **High** Access is revoked or downgraded mid-session `EO-009`
  - _Given_ the workspace admin has the page open; _when_ an admin removes or downgrades the workspace admin's access, then the workspace admin submits; _then_ the next request is denied even with an open tab or cached token.
- [ ] **High** Accessing another account's teammate by changing an ID `EO-010`
  - _Given_ the workspace admin belongs to one account or workspace; _when_ the workspace admin changes an ID in the URL or request to &lt;value&gt;; _then_ the request is rejected with 'not found' and the attempt is logged.
  - Try: `an ID from another workspace`, `the next sequential ID`, `a guessed UUID`
- [ ] **High** Member tries to invite the teammate beyond their permissions `EO-011`
  - _Given_ the workspace admin is signed in as a member; _when_ the member calls the action directly (URL or API), bypassing hidden buttons; _then_ the server enforces the member's permissions and the UI hides or disables what they cannot do.
  - Decide: Which actions on the teammate may a member perform?
- [ ] **High** Owner tries to invite the teammate beyond their permissions `EO-012`
  - _Given_ the workspace admin is signed in as an owner; _when_ the owner calls the action directly (URL or API), bypassing hidden buttons; _then_ the server enforces the owner's permissions and the UI hides or disables what they cannot do.
  - Decide: Which actions on the teammate may an owner perform?
- [ ] **High** Removing or demoting the last owner or admin `EO-013`
  - _Given_ the workspace has exactly one owner/admin; _when_ that person is removed, demoted or leaves; _then_ the action is blocked: there must always be at least one owner.
  - Decide: Must there always be at least one owner/admin?
- [ ] **High** Teammate tries to invite the teammate beyond their permissions `EO-014`
  - _Given_ the workspace admin is signed in as a teammate; _when_ the teammate calls the action directly (URL or API), bypassing hidden buttons; _then_ the server enforces the teammate's permissions and the UI hides or disables what they cannot do.
  - Decide: Which actions on the teammate may a teammate perform?
- [ ] **High** Viewer tries to invite the teammate beyond their permissions `EO-015`
  - _Given_ the workspace admin is signed in as a viewer; _when_ the viewer calls the action directly (URL or API), bypassing hidden buttons; _then_ the server enforces the viewer's permissions and the UI hides or disables what they cannot do.
  - Decide: Which actions on the teammate may a viewer perform?
- [ ] **High** Workspace admin grants a higher role than they hold `EO-016`
  - _Given_ the workspace admin has a limited role; _when_ the workspace admin assigns a role above their own (via UI or API); _then_ role assignment is capped at the assigner's own level.
- [ ] **High** Workspace admin tries to invite the teammate beyond their permissions `EO-017`
  - _Given_ the workspace admin is signed in as a workspace admin; _when_ the workspace admin calls the action directly (URL or API), bypassing hidden buttons; _then_ the server enforces the workspace admin's permissions and the UI hides or disables what they cannot do.
  - Decide: Which actions on the teammate may a workspace admin perform?
- [ ] **Medium** Session expires while the workspace admin is filling in the form `EO-035`
  - _Given_ the workspace admin has been idle long enough for the session to expire; _when_ the workspace admin submits; _then_ the workspace admin re-authenticates and the input is preserved; no silent data loss.

### Concurrency (6, 3 high)

- [ ] **High** Double-click or double-submit when trying to invite the teammate `EO-003`
  - _Given_ the workspace admin is about to invite the teammate; _when_ the workspace admin clicks submit twice quickly, or the request is retried; _then_ exactly one result is created or charged: the button is disabled while pending and the server is idempotent.
- [ ] **High** Two people invite the same teammate at the same time `EO-018`
  - _Given_ two users have the same teammate open; _when_ both submit changes within seconds; _then_ the second save detects the conflict (version check) instead of silently overwriting.
- [ ] **High** Two users claim the last available unit at the same moment `EO-019`
  - _Given_ only one unit is left; _when_ two users submit for &lt;value&gt; within the same second; _then_ exactly one succeeds and the other gets a clear 'no longer available' message (no overselling).
  - Try: `the last coupon redemption`, `the last seat`, `the last item in stock`
- [ ] **Medium** Workspace admin acts on stale data `EO-036`
  - _Given_ the page has been open for hours; _when_ the workspace admin submits after &lt;value&gt;; _then_ the server re-validates and shows what changed before committing.
  - Try: `the price changed`, `the item went out of stock`, `the workspace admin's permissions changed`, `the record was deleted`
- [ ] **Medium** Same flow open in two tabs or devices `EO-048`
  - _Given_ the workspace admin has the flow open on two devices; _when_ the workspace admin completes it on one and then on the other; _then_ the second attempt sees the current state instead of repeating the action.
- [ ] **Medium** A background job runs while the workspace admin tries to invite the teammate `EO-059`
  - _Given_ a scheduled job (expiry, sync, cleanup) is due; _when_ the job runs while the workspace admin submits; _then_ the job and the user action are serialised so neither overwrites the other.

### Network & integrations (4, 3 high)

- [ ] **High** A third-party dependency fails `EO-020`
  - _Given_ the invite flow depends on an external service; _when_ &lt;value&gt;; _then_ the workspace admin sees a graceful message, the work is safely retried or queued, and nothing is left half-done.
  - Try: `the provider returns 5xx`, `the provider rate-limits us`, `a webhook never arrives`, `the provider responds after 30 s`
- [ ] **High** Partial failure: some steps succeed and others fail `EO-021`
  - _Given_ the invite flow has several steps; _when_ &lt;value&gt;; _then_ the system is consistent: rolled back, or the partial result is reported with a way to finish.
  - Try: `charged but no order created`, `3 of 5 invites sent`, `200 of 1,000 rows imported`
- [ ] **High** Request times out but the server actually completed it `EO-022`
  - _Given_ the server finishes the work after the client gave up; _when_ the workspace admin retries; _then_ the retry is recognised (idempotency key) and the true result is shown.
- [ ] **Medium** Connection drops or is very slow while trying to invite the teammate `EO-037`
  - _Given_ the workspace admin is on a flaky connection; _when_ the request is slow or the connection drops; _then_ the UI shows a pending state, retries do not duplicate, and the workspace admin can tell whether it worked.

### Limits & scale (5, 1 high)

- [ ] **High** Rapidly repeated attempts to invite the teammate (scripts or abuse) `EO-023`
  - _Given_ a script or impatient user repeats the action; _when_ the action is performed &lt;value&gt;; _then_ per-user and per-IP rate limits apply with a clear retry-after message.
  - Try: `100 times a minute`, `with thousands of guessed codes`
- [ ] **Medium** Plan or quota limit reached `EO-038`
  - _Given_ the account is at its plan limit; _when_ the workspace admin tries to invite when &lt;value&gt;; _then_ the limit is explained with an upgrade path, and partial batches are handled predictably.
  - Try: `the last free seat is used`, `storage is full`, `the monthly limit is hit mid-batch`, `the batch exceeds the item limit`
  - Decide: What happens when the plan limit is reached?
- [ ] **Medium** Pagination boundaries `EO-049`
  - _Given_ the list has more items than one page; _when_ the workspace admin views &lt;value&gt;; _then_ no item is skipped or duplicated between pages and out-of-range pages are handled.
  - Try: `exactly one full page`, `page size + 1 items`, `the last page after an item is deleted`, `a page number beyond the end`
- [ ] **Medium** Very large data volume (10,000+ records) `EO-050`
  - _Given_ the account holds a very large number of records; _when_ the workspace admin performs the invite flow; _then_ screens stay responsive, exports stream, and bulk actions are batched.
- [ ] **Medium** Empty list or zero results `EO-062`
  - _Given_ there are no matching items; _when_ the workspace admin opens the list or searches; _then_ an empty state explains why and offers the next step.

### Notifications & side effects (6, 1 high)

- [ ] **High** User-entered text appears inside the notification `EO-024`
  - _Given_ the notification includes text typed by a user; _when_ the text contains HTML, links or very long content; _then_ content is escaped in HTML email, links cannot be injected, and the message cannot be used for phishing.
- [ ] **Medium** Notification is sent twice `EO-051`
  - _Given_ the invite triggers a notification; _when_ the request is retried or double-submitted; _then_ notifications are deduplicated per event: at most one message per event.
- [ ] **Medium** Recipient bounces or has unsubscribed `EO-052`
  - _Given_ the recipient address is invalid or unsubscribed; _when_ the system sends the notification; _then_ the bounce is surfaced to the workspace admin and transactional vs marketing rules are respected.
- [ ] **Medium** Resend is abused to spam a recipient `EO-053`
  - _Given_ the workspace admin can resend the notification; _when_ the workspace admin presses resend many times or targets many addresses; _then_ resend is rate-limited and abuse is detectable.
- [ ] **Medium** Workspace admin undoes or cancels after the notification went out `EO-054`
  - _Given_ a notification has already been sent; _when_ &lt;value&gt;; _then_ a follow-up is sent or the link is invalidated, and the old link shows a friendly 'no longer valid' page.
  - Try: `the invite is revoked after the email was sent`, `the order is cancelled after the receipt`, `the change is undone`
- [ ] **Low** Notification uses the recipient's language and time zone `EO-066`
  - _Given_ the recipient's locale differs from the sender's; _when_ the notification is sent; _then_ dates, times and language follow the recipient's preferences.

### Security & privacy (5, 1 high)

- [ ] **High** Personal data leaks into URLs, logs, errors or analytics `EO-025`
  - _Given_ the invite flow handles personal data; _when_ an error occurs or analytics fire; _then_ PII is masked in logs, absent from URLs and never shown in error messages.
- [ ] **Medium** Responses reveal whether an account or code exists `EO-055`
  - _Given_ an attacker probes the invite flow; _when_ they compare responses for &lt;value&gt;; _then_ messages and response times do not reveal which values are valid.
  - Try: `a known vs unknown email`, `a valid vs invalid code`
- [ ] **Medium** Sensitive change is missing from the audit log `EO-056`
  - _Given_ the workspace admin performs the invite; _when_ an admin later investigates what happened; _then_ who, what, when and before/after values are recorded.
  - Decide: Does 'invite teammate' need an audit-trail entry?
- [ ] **Medium** Data erasure after account deletion `EO-060`
  - _Given_ a user involved in the invite deletes their account; _when_ the teammate is viewed later; _then_ personal data is erased or anonymised per policy while business records remain consistent.
- [ ] **Medium** Request is replayed or forged (CSRF) `EO-061`
  - _Given_ the workspace admin is signed in; _when_ a malicious page or an old captured request repeats the invite; _then_ CSRF protection and one-time tokens reject the replay.

### Localization & accessibility (6, 0 high)

- [ ] **Medium** Locale-specific number, date and currency formats `EO-039`
  - _Given_ the workspace admin uses the &lt;value&gt; locale; _when_ the workspace admin completes the invite flow; _then_ numbers, dates and currencies are parsed and displayed in the user's locale.
  - Try: `de-DE (1.234,56)`, `en-GB (12/03/2026)`, `ja-JP (¥1,000)`, `ar-EG (RTL, Arabic-Indic digits)`
- [ ] **Medium** Keyboard-only user tries to invite the teammate `EO-057`
  - _Given_ the workspace admin cannot use a mouse; _when_ the workspace admin completes the invite flow with the keyboard; _then_ every control is reachable with Tab, focus is visible, and there are no keyboard traps.
- [ ] **Medium** Screen-reader user tries to invite the teammate `EO-058`
  - _Given_ the workspace admin uses a screen reader; _when_ the workspace admin completes the invite flow and triggers an error; _then_ every field has a label, errors are announced (aria-live) and focus moves to the first error.
- [ ] **Low** Status shown by colour alone `EO-064`
  - _Given_ the flow shows success, warning or error states; _when_ a colour-blind workspace admin reads the status; _then_ status is conveyed with text or icons as well as colour, with sufficient contrast.
- [ ] **Low** 200% zoom or a small mobile screen `EO-067`
  - _Given_ the workspace admin uses 200% zoom or a 320 px wide screen; _when_ the workspace admin completes the invite flow; _then_ nothing is cut off and no horizontal scrolling is needed for core actions.
- [ ] **Low** Translated text is longer or right-to-left `EO-068`
  - _Given_ the UI is translated; _when_ the workspace admin views the invite flow in German or Arabic; _then_ labels wrap rather than truncate and the layout mirrors correctly for RTL.

## What edge-oracle read in the story

| What | Found |
|---|---|
| Actors | workspace admin |
| Roles | workspace admin, owner, member, viewer, teammate |
| Main action | invite teammate |
| Verbs | invite, enter, select, accept, revoke, join, add |
| Data fields | role (list), email address (email), message (free text, up to 500 characters) |
| States | pending |

---

<sub>**edge-oracle** v0.1.0. Part of the PM tools family. [github.com/yashkkapilesh/edge-oracle](https://github.com/yashkkapilesh/edge-oracle). Generated locally and deterministically.</sub>
