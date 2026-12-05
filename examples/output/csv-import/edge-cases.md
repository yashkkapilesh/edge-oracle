# You forgot 93 edge cases: Import contacts from a CSV file

> 27 high, 59 medium, 7 low risk. Generated deterministically by [edge-oracle](https://github.com/yashkkapilesh/edge-oracle) v0.1.0.

## Story model

| | |
|---|---|
| Actor(s) | account manager |
| Roles | account manager |
| Main action | import contacts |
| Verbs | import, upload, map |
| Data fields | csv file (file, max_size_mb=10, max_items=10000), first name (name), last name (name), email address (email), phone number (phone), company name (name), country (country), date of birth (date), category (list) |
| States | processing, completed, failed |

## Permission x state matrix

Each cell answers: _Can &lt;role&gt; import the contacts in the &lt;state&gt; state?_

| role \ state | processing | completed | failed |
|---|---|---|---|
| **account manager** | decide | decide | decide |
| **anonymous** | deny | deny | deny |

## Product decisions needed (19)

- [ ] In which time zone is the date of birth evaluated (user, account or UTC)? (`EO-002`)
- [ ] Should duplicate rows be skipped, update existing records, or fail the import? (`EO-003`)
- [ ] Is the import all-or-nothing, or are valid rows imported? (`EO-004`)
- [ ] Can the account manager import the contacts in the 'completed' state? (`EO-014`)
- [ ] Can the account manager import the contacts in the 'failed' state? (`EO-015`)
- [ ] Can the account manager import the contacts in the 'processing' state? (`EO-016`)
- [ ] Which state transitions are allowed for the contacts? (`EO-017`)
- [ ] What is the maximum size for the CSV file? (`EO-028`)
- [ ] Which past/future values of the date of birth are allowed? (`EO-035`)
- [ ] What happens when the plan limit is reached? (`EO-051`)
- [ ] Should a duplicate CSV file replace, rename or be rejected? (`EO-053`)
- [ ] What is the maximum length of the company name, and is it identical in UI, API and database? (`EO-055`)
- [ ] Which values of the country are supported? (`EO-057`)
- [ ] What is the maximum length of the email address, and is it identical in UI, API and database? (`EO-060`)
- [ ] Must the email address be unique, and is the comparison case-insensitive? (`EO-061`)
- [ ] What is the maximum length of the first name, and is it identical in UI, API and database? (`EO-063`)
- [ ] What is the maximum length of the last name, and is it identical in UI, API and database? (`EO-065`)
- [ ] Can an import be undone as a unit? (`EO-069`)
- [ ] Does 'import contacts' need an audit-trail entry? (`EO-080`)

## Edge-case checklist

### Inputs & data boundaries (43)

- [ ] **HIGH** `EO-001` CSV file has the wrong type or a spoofed extension
  - Given the account manager has chosen a file; when the account manager uploads &lt;value&gt;; then the type is validated by content, not only by extension, and allowed types are listed.
  - Examples: `.exe renamed to .csv`, `PNG saved as .jpg`, `.CSV (uppercase extension)`, `PDF with a wrong MIME header`
  - Evidence: story: '10 mb'
- [ ] **HIGH** `EO-002` Date of birth is evaluated in a different time zone than the account manager's
  - Given the account manager is in &lt;value&gt;; when the account manager relies on the date of birth; then values are stored in UTC, shown in the user's zone, and 'end of day' rules state which zone they use.
  - Examples: `UTC+14 (Kiribati)`, `UTC-12`, `server UTC vs browser local`, `travelling across zones`
- [ ] **HIGH** `EO-007` CSV file contains spreadsheet formulas
  - Given the account manager has a file to import; when a cell contains &lt;value&gt;; then formula-like cells are stored as text and neutralised when exported again.
  - Examples: `"=cmd|' /C calc'!A0"`, `"+SUM(1,2)"`, `"@HYPERLINK(\"http://x\")"`, `"-2+3"`
  - Evidence: story: '10 mb'
- [ ] **HIGH** `EO-008` CSV file has a hostile or very long file name
  - Given the account manager has chosen a file; when the account manager uploads a file named &lt;value&gt;; then the stored name is sanitised, paths cannot escape storage, and the name is escaped when displayed.
  - Examples: `"../../etc/passwd"`, `"<img src=x onerror=alert(1)>.png"`, `"résumé final (2) & copy.pdf"`, `255-character file name`
  - Evidence: story: '10 mb'
- [ ] **HIGH** `EO-009` Company name contains markup or injection-like characters
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the company name and submits; then the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Examples: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
- [ ] **HIGH** `EO-010` Email address contains markup or injection-like characters
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the email address and submits; then the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Examples: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
- [ ] **HIGH** `EO-011` First name contains markup or injection-like characters
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the first name and submits; then the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Examples: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
- [ ] **HIGH** `EO-012` Last name contains markup or injection-like characters
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the last name and submits; then the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Examples: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
- [ ] **MEDIUM** `EO-028` CSV file at and above the size limit (10 MB)
  - Given the account manager has chosen a file; when the account manager uploads &lt;value&gt;; then the limit is checked before the upload finishes and the message states the limit.
  - Examples: `exactly 10 MB`, `10 MB + 1 byte`, `2 GB`
  - Evidence: story: '10 mb'
- [ ] **MEDIUM** `EO-029` CSV file has missing, reordered or unexpected columns
  - Given the account manager has a file to import; when the account manager uploads a file with &lt;value&gt;; then required columns are checked first with a clear error, column order does not matter, and extra columns are ignored or reported.
  - Examples: `a required column missing`, `columns in a different order`, `extra unknown columns`, `duplicate header names`
  - Evidence: story: '10 mb'
- [ ] **MEDIUM** `EO-030` CSV file uses a different encoding or delimiter
  - Given the account manager exported the file from a spreadsheet tool; when the account manager uploads a file saved as &lt;value&gt;; then the file is parsed correctly or the account manager is told exactly which setting to change.
  - Examples: `UTF-8 with BOM`, `Windows-1252 (Excel default)`, `semicolon-delimited (EU locale)`, `quoted fields containing commas and newlines`
  - Evidence: story: '10 mb'
- [ ] **MEDIUM** `EO-031` Category has no selection, a tampered value or a removed option
  - Given the account manager is on the import contacts screen; when the account manager submits with &lt;value&gt; for the category; then the server validates the choice against the current allowed options.
  - Examples: `nothing selected`, `an option value edited in the request`, `an option deleted since the page loaded`, `several values where one is allowed`
- [ ] **MEDIUM** `EO-032` Company name has leading or trailing whitespace
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the company name and submits; then the value is trimmed the same way on save, on lookup and on comparison.
  - Examples: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
- [ ] **MEDIUM** `EO-033` Company name is empty or only whitespace
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the company name and submits; then an inline error says the company name is required and nothing is saved.
  - Examples: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **MEDIUM** `EO-034` Country is empty or only whitespace
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the country and submits; then an inline error says the country is required and nothing is saved.
  - Examples: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **MEDIUM** `EO-035` Date of birth is in the past or far in the future
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the date of birth and submits; then the allowed window is enforced with a clear message.
  - Examples: `yesterday`, `today 23:59`, `10 years from now`, `1900-01-01`
- [ ] **MEDIUM** `EO-036` Email address has an invalid format
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the email address and submits; then the address is rejected with a specific, friendly message.
  - Examples: `"alex@"`, `"alex@@example.com"`, `"alex example.com"`, `"alex@example"`
- [ ] **MEDIUM** `EO-037` Email address has leading or trailing whitespace
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the email address and submits; then the value is trimmed the same way on save, on lookup and on comparison.
  - Examples: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
- [ ] **MEDIUM** `EO-038` Email address is empty or only whitespace
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the email address and submits; then an inline error says the email address is required and nothing is saved.
  - Examples: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **MEDIUM** `EO-039` First name has leading or trailing whitespace
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the first name and submits; then the value is trimmed the same way on save, on lookup and on comparison.
  - Examples: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
- [ ] **MEDIUM** `EO-040` First name is empty or only whitespace
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the first name and submits; then an inline error says the first name is required and nothing is saved.
  - Examples: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **MEDIUM** `EO-041` Last name has leading or trailing whitespace
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the last name and submits; then the value is trimmed the same way on save, on lookup and on comparison.
  - Examples: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
- [ ] **MEDIUM** `EO-042` Last name is empty or only whitespace
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the last name and submits; then an inline error says the last name is required and nothing is saved.
  - Examples: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **MEDIUM** `EO-043` Phone number has leading or trailing whitespace
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the phone number and submits; then the value is trimmed the same way on save, on lookup and on comparison.
  - Examples: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
- [ ] **MEDIUM** `EO-044` Phone number is empty or only whitespace
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the phone number and submits; then an inline error says the phone number is required and nothing is saved.
  - Examples: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **MEDIUM** `EO-053` CSV file has the same name as an existing upload
  - Given a file with the same name was uploaded before; when the account manager uploads &lt;value&gt;; then the behaviour (replace, rename, reject) is explicit and nothing is overwritten silently.
  - Examples: `same name uploaded twice`, `name differs only by case`, `same content, different name`
  - Evidence: story: '10 mb'
- [ ] **MEDIUM** `EO-054` CSV file is empty
  - Given the account manager has chosen a file; when the account manager uploads &lt;value&gt;; then the upload is rejected with a message instead of creating an empty record.
  - Examples: `a 0-byte file`, `a file with only a header row`
  - Evidence: story: '10 mb'
- [ ] **MEDIUM** `EO-055` Company name at and beyond the maximum length (255 chars)
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the company name and submits; then the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Examples: `255 characters`, `256 characters`, `10,000 characters (pasted)`
- [ ] **MEDIUM** `EO-056` Company name contains emoji, accents, CJK or right-to-left text
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the company name and submits; then the value is stored and displayed unchanged (no mojibake) and RTL or combining characters do not break the layout.
  - Examples: `"José Ñúñez"`, `"李小龍"`, `"محمد"`, `"🎉 Launch party"`, `"Z̷a̷l̷g̷o̷"`
- [ ] **MEDIUM** `EO-057` Country is unsupported, renamed or restricted
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the country and submits; then unsupported or restricted regions are handled with a clear message and legal rules are applied.
  - Examples: `a country you do not ship/sell to`, `a renamed country (Türkiye)`, `a sanctioned region`, `territories (Puerto Rico, Åland)`
- [ ] **MEDIUM** `EO-058` Date of birth is a leap day or month/year boundary
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the date of birth and submits; then calendar arithmetic (e.g. '+1 month') gives the documented result.
  - Examples: `2028-02-29`, `2027-02-29 (invalid)`, `Jan 31 + 1 month`, `Dec 31 23:59 → Jan 1`
- [ ] **MEDIUM** `EO-059` Date of birth is typed in an ambiguous or invalid format
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the date of birth and submits; then the expected format is shown and ambiguous input is rejected or confirmed.
  - Examples: `03/04/2026 (March 4 or April 3?)`, `2026-13-01`, `"tomorrow"`
- [ ] **MEDIUM** `EO-060` Email address at and beyond the maximum length (255 chars)
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the email address and submits; then the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Examples: `255 characters`, `256 characters`, `10,000 characters (pasted)`
- [ ] **MEDIUM** `EO-061` Email address duplicates an existing value (case or spacing variant)
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the email address and submits; then the uniqueness rule is applied consistently and the message says what to do next.
  - Examples: `exact duplicate`, `same value, different case`, `same value with trailing space`
- [ ] **MEDIUM** `EO-062` Email address is valid but unusual
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the email address and submits; then plus-addressing, apostrophes, subdomains and IDN are accepted and matched case-insensitively.
  - Examples: `"alex+test@example.com"`, `"ALEX@EXAMPLE.COM"`, `"o'neil@mail.example.co.uk"`, `"user@bücher.example"`
- [ ] **MEDIUM** `EO-063` First name at and beyond the maximum length (255 chars)
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the first name and submits; then the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Examples: `255 characters`, `256 characters`, `10,000 characters (pasted)`
- [ ] **MEDIUM** `EO-064` First name contains emoji, accents, CJK or right-to-left text
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the first name and submits; then the value is stored and displayed unchanged (no mojibake) and RTL or combining characters do not break the layout.
  - Examples: `"José Ñúñez"`, `"李小龍"`, `"محمد"`, `"🎉 Launch party"`, `"Z̷a̷l̷g̷o̷"`
- [ ] **MEDIUM** `EO-065` Last name at and beyond the maximum length (255 chars)
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the last name and submits; then the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Examples: `255 characters`, `256 characters`, `10,000 characters (pasted)`
- [ ] **MEDIUM** `EO-066` Last name contains emoji, accents, CJK or right-to-left text
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the last name and submits; then the value is stored and displayed unchanged (no mojibake) and RTL or combining characters do not break the layout.
  - Examples: `"José Ñúñez"`, `"李小龍"`, `"محمد"`, `"🎉 Launch party"`, `"Z̷a̷l̷g̷o̷"`
- [ ] **MEDIUM** `EO-067` Phone number uses international or unusual formatting
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the phone number and submits; then numbers are normalised (e.g. E.164) and displayed back in a readable local format.
  - Examples: `"+44 20 7946 0958"`, `"(555) 010-0199"`, `"0044 20 7946 0958"`, `"555-0199 ext. 12"`
- [ ] **LOW** `EO-087` Category offers zero or hundreds of options
  - Given the account manager is on the import contacts screen; when the category contains &lt;value&gt;; then the control stays usable (search/typeahead) and an empty list explains why.
  - Examples: `0 options`, `500+ options`, `options with identical labels`
- [ ] **LOW** `EO-089` First name with real-world name shapes
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the first name and submits; then names are accepted as typed: no forced first/last split, no 'invalid character' for apostrophes or hyphens.
  - Examples: `"O'Brien-Smith"`, `"Prince" (mononym)`, `"X Æ A-12"`, `"Dr. Ana María de la Cruz"`
- [ ] **LOW** `EO-090` Last name with real-world name shapes
  - Given the account manager is on the import contacts screen; when the account manager enters &lt;value&gt; as the last name and submits; then names are accepted as typed: no forced first/last split, no 'invalid character' for apostrophes or hyphens.
  - Examples: `"O'Brien-Smith"`, `"Prince" (mononym)`, `"X Æ A-12"`, `"Dr. Ana María de la Cruz"`

### Business rules (5)

- [ ] **HIGH** `EO-003` Rows duplicate each other or existing records
  - Given the file contains &lt;value&gt;; when the account manager runs the import; then the duplicate rule (skip, update or fail) is applied and reported per row.
  - Examples: `two identical rows`, `a row matching an existing record`, `rows differing only by case`
- [ ] **HIGH** `EO-004` Some rows are valid and some are invalid
  - Given the file has a mix of valid and invalid rows; when the account manager runs the import; then a per-row error report with line numbers is shown and the account manager chooses to import valid rows or fix and retry.
- [ ] **MEDIUM** `EO-045` The same file is imported twice
  - Given the file was already imported; when the account manager imports it again; then no duplicates are created, or the account manager is warned first.
- [ ] **MEDIUM** `EO-068` File exceeds the row limit (10,000 rows)
  - Given the file is very large; when the account manager imports &lt;value&gt;; then the limit is checked up front, with a message, rather than timing out mid-import.
  - Examples: `exactly 10,000 rows`, `10,000 rows + 1`, `1,000,000 rows`
- [ ] **MEDIUM** `EO-069` Undo or roll back a completed import
  - Given an import finished but used the wrong file; when the account manager wants to undo it; then the import can be rolled back as a unit, or the account manager knows up front that it cannot.

### States & lifecycle (9)

- [ ] **HIGH** `EO-013` A record linked to the contacts is deleted
  - Given a record linked to the contacts has been deleted; when the account manager tries to import the contacts; then the dangling reference is handled gracefully and nobody sees a crash or another user's data.
- [ ] **HIGH** `EO-014` Import the contacts in the 'completed' state
  - Given the contacts is in the 'completed' state; when the account manager tries to import the contacts; then the behaviour for 'completed' is defined, enforced on the server, and explained in the UI.
- [ ] **HIGH** `EO-015` Import the contacts in the 'failed' state
  - Given the contacts is in the 'failed' state; when the account manager tries to import the contacts; then the behaviour for 'failed' is defined, enforced on the server, and explained in the UI.
- [ ] **HIGH** `EO-016` Import the contacts in the 'processing' state
  - Given the contacts is in the 'processing' state; when the account manager tries to import the contacts; then the behaviour for 'processing' is defined, enforced on the server, and explained in the UI.
- [ ] **HIGH** `EO-017` Invalid lifecycle transition
  - Given the contacts can be in these states: processing, completed, failed; when the account manager triggers the transition &lt;value&gt;; then only allowed transitions succeed, others are rejected server-side with a clear message.
  - Examples: `completed → processing`, `completed → failed`
- [ ] **HIGH** `EO-018` State changes while the account manager is mid-way through the import flow
  - Given the account manager has started to import the contacts; when another user or a background job archives, deletes or expires it before the account manager submits; then submit fails safely with an explanation and leaves no half-applied changes.
- [ ] **MEDIUM** `EO-046` Back button, refresh or deep link in the middle of the flow
  - Given the account manager is half-way through the import flow; when the account manager presses back, refreshes or opens a bookmarked step; then the flow resumes or restarts cleanly without duplicating or losing work.
- [ ] **MEDIUM** `EO-047` First-time account manager with no existing data
  - Given the account manager has never used this feature before; when the account manager opens the import flow; then a helpful empty state explains what to do instead of errors or a blank screen.
- [ ] **MEDIUM** `EO-070` Account manager abandons the flow and returns days later
  - Given the account manager left the import flow unfinished; when the account manager comes back days later; then progress is restored or cleanly discarded, and stale prices, tokens or permissions are re-validated.

### Permissions & access (4)

- [ ] **HIGH** `EO-005` Signed-out visitor tries to import the contacts
  - Given the visitor is not signed in; when the visitor opens the import URL or calls the API; then they are sent to sign in and returned to the same place afterwards without losing input.
- [ ] **HIGH** `EO-019` Access is revoked or downgraded mid-session
  - Given the account manager has the page open; when an admin removes or downgrades the account manager's access, then the account manager submits; then the next request is denied even with an open tab or cached token.
- [ ] **HIGH** `EO-020` Accessing another account's contacts by changing an ID
  - Given the account manager belongs to one account or workspace; when the account manager changes an ID in the URL or request to &lt;value&gt;; then the request is rejected with 'not found' and the attempt is logged.
  - Examples: `an ID from another workspace`, `the next sequential ID`, `a guessed UUID`
- [ ] **MEDIUM** `EO-048` Session expires while the account manager is filling in the form
  - Given the account manager has been idle long enough for the session to expire; when the account manager submits; then the account manager re-authenticates and the input is preserved; no silent data loss.

### Concurrency (5)

- [ ] **HIGH** `EO-006` Double-click or double-submit when trying to import the contacts
  - Given the account manager is about to import the contacts; when the account manager clicks submit twice quickly, or the request is retried; then exactly one result is created or charged: the button is disabled while pending and the server is idempotent.
- [ ] **HIGH** `EO-021` Two people import the same contacts at the same time
  - Given two users have the same contacts open; when both submit changes within seconds; then the second save detects the conflict (version check) instead of silently overwriting.
- [ ] **MEDIUM** `EO-049` Account manager acts on stale data
  - Given the page has been open for hours; when the account manager submits after &lt;value&gt;; then the server re-validates and shows what changed before committing.
  - Examples: `the price changed`, `the item went out of stock`, `the account manager's permissions changed`, `the record was deleted`
- [ ] **MEDIUM** `EO-071` Same flow open in two tabs or devices
  - Given the account manager has the flow open on two devices; when the account manager completes it on one and then on the other; then the second attempt sees the current state instead of repeating the action.
- [ ] **MEDIUM** `EO-083` A background job runs while the account manager tries to import the contacts
  - Given a scheduled job (expiry, sync, cleanup) is due; when the job runs while the account manager submits; then the job and the user action are serialised so neither overwrites the other.

### Network & integrations (5)

- [ ] **HIGH** `EO-022` A third-party dependency fails
  - Given the import flow depends on an external service; when &lt;value&gt;; then the account manager sees a graceful message, the work is safely retried or queued, and nothing is left half-done.
  - Examples: `the provider returns 5xx`, `the provider rate-limits us`, `a webhook never arrives`, `the provider responds after 30 s`
- [ ] **HIGH** `EO-023` Partial failure: some steps succeed and others fail
  - Given the import flow has several steps; when &lt;value&gt;; then the system is consistent: rolled back, or the partial result is reported with a way to finish.
  - Examples: `charged but no order created`, `3 of 5 invites sent`, `200 of 1,000 rows imported`
- [ ] **HIGH** `EO-024` Request times out but the server actually completed it
  - Given the server finishes the work after the client gave up; when the account manager retries; then the retry is recognised (idempotency key) and the true result is shown.
- [ ] **MEDIUM** `EO-050` Connection drops or is very slow while trying to import the contacts
  - Given the account manager is on a flaky connection; when the request is slow or the connection drops; then the UI shows a pending state, retries do not duplicate, and the account manager can tell whether it worked.
- [ ] **MEDIUM** `EO-072` Upload of CSV file is interrupted
  - Given the account manager is uploading a large file; when &lt;value&gt;; then no partially uploaded file is processed and the account manager can retry or resume.
  - Examples: `the network drops at 90%`, `the tab is closed`, `the user presses cancel`
  - Evidence: story: '10 mb'

### Limits & scale (5)

- [ ] **HIGH** `EO-025` Rapidly repeated attempts to import the contacts (scripts or abuse)
  - Given a script or impatient user repeats the action; when the action is performed &lt;value&gt;; then per-user and per-IP rate limits apply with a clear retry-after message.
  - Examples: `100 times a minute`, `with thousands of guessed codes`
- [ ] **MEDIUM** `EO-051` Plan or quota limit reached
  - Given the account is at its plan limit; when the account manager tries to import when &lt;value&gt;; then the limit is explained with an upgrade path, and partial batches are handled predictably.
  - Examples: `the last free seat is used`, `storage is full`, `the monthly limit is hit mid-batch`, `the batch exceeds 10,000`
- [ ] **MEDIUM** `EO-073` Pagination boundaries
  - Given the list has more items than one page; when the account manager views &lt;value&gt;; then no item is skipped or duplicated between pages and out-of-range pages are handled.
  - Examples: `exactly one full page`, `page size + 1 items`, `the last page after an item is deleted`, `a page number beyond the end`
- [ ] **MEDIUM** `EO-074` Very large data volume (10,000+ records)
  - Given the account holds a very large number of records; when the account manager performs the import flow; then screens stay responsive, exports stream, and bulk actions are batched.
- [ ] **MEDIUM** `EO-086` Empty list or zero results
  - Given there are no matching items; when the account manager opens the list or searches; then an empty state explains why and offers the next step.

### Notifications & side effects (6)

- [ ] **HIGH** `EO-026` User-entered text appears inside the notification
  - Given the notification includes text typed by a user; when the text contains HTML, links or very long content; then content is escaped in HTML email, links cannot be injected, and the message cannot be used for phishing.
- [ ] **MEDIUM** `EO-075` Account manager undoes or cancels after the notification went out
  - Given a notification has already been sent; when &lt;value&gt;; then a follow-up is sent or the link is invalidated, and the old link shows a friendly 'no longer valid' page.
  - Examples: `the invite is revoked after the email was sent`, `the order is cancelled after the receipt`, `the change is undone`
- [ ] **MEDIUM** `EO-076` Notification is sent twice
  - Given the import triggers a notification; when the request is retried or double-submitted; then notifications are deduplicated per event: at most one message per event.
- [ ] **MEDIUM** `EO-077` Recipient bounces or has unsubscribed
  - Given the recipient address is invalid or unsubscribed; when the system sends the notification; then the bounce is surfaced to the account manager and transactional vs marketing rules are respected.
- [ ] **MEDIUM** `EO-078` Resend is abused to spam a recipient
  - Given the account manager can resend the notification; when the account manager presses resend many times or targets many addresses; then resend is rate-limited and abuse is detectable.
- [ ] **LOW** `EO-091` Notification uses the recipient's language and time zone
  - Given the recipient's locale differs from the sender's; when the notification is sent; then dates, times and language follow the recipient's preferences.

### Security & privacy (5)

- [ ] **HIGH** `EO-027` Personal data leaks into URLs, logs, errors or analytics
  - Given the import flow handles personal data; when an error occurs or analytics fire; then PII is masked in logs, absent from URLs and never shown in error messages.
- [ ] **MEDIUM** `EO-079` Responses reveal whether an account or code exists
  - Given an attacker probes the import flow; when they compare responses for &lt;value&gt;; then messages and response times do not reveal which values are valid.
  - Examples: `a known vs unknown email`, `a valid vs invalid code`
- [ ] **MEDIUM** `EO-080` Sensitive change is missing from the audit log
  - Given the account manager performs the import; when an admin later investigates what happened; then who, what, when and before/after values are recorded.
- [ ] **MEDIUM** `EO-084` Data erasure after account deletion
  - Given a user involved in the import deletes their account; when the contacts is viewed later; then personal data is erased or anonymised per policy while business records remain consistent.
- [ ] **MEDIUM** `EO-085` Request is replayed or forged (CSRF)
  - Given the account manager is signed in; when a malicious page or an old captured request repeats the import; then CSRF protection and one-time tokens reject the replay.

### Localization & accessibility (6)

- [ ] **MEDIUM** `EO-052` Locale-specific number, date and currency formats
  - Given the account manager uses the &lt;value&gt; locale; when the account manager completes the import flow; then numbers, dates and currencies are parsed and displayed in the user's locale.
  - Examples: `de-DE (1.234,56)`, `en-GB (12/03/2026)`, `ja-JP (¥1,000)`, `ar-EG (RTL, Arabic-Indic digits)`
- [ ] **MEDIUM** `EO-081` Keyboard-only user tries to import the contacts
  - Given the account manager cannot use a mouse; when the account manager completes the import flow with the keyboard; then every control is reachable with Tab, focus is visible, and there are no keyboard traps.
- [ ] **MEDIUM** `EO-082` Screen-reader user tries to import the contacts
  - Given the account manager uses a screen reader; when the account manager completes the import flow and triggers an error; then every field has a label, errors are announced (aria-live) and focus moves to the first error.
- [ ] **LOW** `EO-088` Status shown by colour alone
  - Given the flow shows success, warning or error states; when a colour-blind account manager reads the status; then status is conveyed with text or icons as well as colour, with sufficient contrast.
- [ ] **LOW** `EO-092` 200% zoom or a small mobile screen
  - Given the account manager uses 200% zoom or a 320 px wide screen; when the account manager completes the import flow; then nothing is cut off and no horizontal scrolling is needed for core actions.
- [ ] **LOW** `EO-093` Translated text is longer or right-to-left
  - Given the UI is translated; when the account manager views the import flow in German or Arabic; then labels wrap rather than truncate and the layout mirrors correctly for RTL.

---
Share it: 93 forgotten edge cases, 27 high risk. Made with [edge-oracle](https://github.com/yashkkapilesh/edge-oracle).
