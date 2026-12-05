# You forgot 93 edge cases

**Import contacts from a CSV file**. The story does not mention these 93 edge cases yet. Add a .feature file to see which ones your tests already cover.

| High risk | Medium | Low | Product decisions | Role x state cells open |
|---:|---:|---:|---:|---:|
| **27** | 59 | 7 | 19 | 3 |

## Where the risk sits

Forgotten edge cases by likelihood and impact. Bold cells are high risk.

| Likelihood \ impact | Minor | Moderate | Severe |
|---|---:|---:|---:|
| **Likely** | 1 | 25 | **6** |
| **Possible** | 5 | 30 | **21** |
| **Unlikely** | · | 2 | 3 |

## Product decisions to make (19)

- [ ] In which time zone is the date of birth evaluated (user, account or UTC)? `EO-002`
- [ ] Should duplicate rows be skipped, update existing records, or fail the import? `EO-003`
- [ ] Is the import all-or-nothing, or are valid rows imported? `EO-004`
- [ ] Can the account manager import the contacts in the 'completed' state? `EO-014`
- [ ] Can the account manager import the contacts in the 'failed' state? `EO-015`
- [ ] Can the account manager import the contacts in the 'processing' state? `EO-016`
- [ ] Which state transitions are allowed for the contacts? `EO-017`
- [ ] What is the maximum size for the CSV file? `EO-028`
- [ ] Which past/future values of the date of birth are allowed? `EO-035`
- [ ] What happens when the plan limit is reached? `EO-051`
- [ ] Should a duplicate CSV file replace, rename or be rejected? `EO-053`
- [ ] What is the maximum length of the company name, and is it identical in UI, API and database? `EO-055`
- [ ] Which values of the country are supported? `EO-057`
- [ ] What is the maximum length of the email address, and is it identical in UI, API and database? `EO-060`
- [ ] Must the email address be unique, and is the comparison case-insensitive? `EO-061`
- [ ] What is the maximum length of the first name, and is it identical in UI, API and database? `EO-063`
- [ ] What is the maximum length of the last name, and is it identical in UI, API and database? `EO-065`
- [ ] Can an import be undone as a unit? `EO-069`
- [ ] Does 'import contacts' need an audit-trail entry? `EO-080`

## Who can do what, in which state

Each cell answers: _Can &lt;role&gt; import the contacts in the &lt;state&gt; state?_ **Decide** means nobody has said yet, _Allow?_ means probably allowed (confirm it), _Deny_ means expected to be blocked.

| Role | processing | completed | failed | Open |
|---|---|---|---|---:|
| **account manager** | **Decide** | **Decide** | **Decide** | 3 |
| **anonymous** | Deny | Deny | Deny | 0 |

## Data boundaries per field

Case IDs per field and boundary class. Struck-through IDs are already covered.

| Field | empty | length | format | unicode | injection | duplicate | time | file |
|---|---|---|---|---|---|---|---|---|
| **csv file** (file) | `EO-054` | `EO-028` | `EO-001` `EO-029` `EO-030` | · | `EO-007` `EO-008` | `EO-053` | · | `EO-072` |
| **first name** (name) | `EO-040` | `EO-063` | `EO-039` `EO-089` | `EO-064` | `EO-011` | · | · | · |
| **last name** (name) | `EO-042` | `EO-065` | `EO-041` `EO-090` | `EO-066` | `EO-012` | · | · | · |
| **email address** (email) | `EO-038` | `EO-060` | `EO-036` `EO-037` `EO-062` | · | `EO-010` | `EO-061` | · | · |
| **phone number** (phone) | `EO-044` | · | `EO-043` `EO-067` | · | · | · | · | · |
| **company name** (name) | `EO-033` | `EO-055` | `EO-032` | `EO-056` | `EO-009` | · | · | · |
| **country** (country) | `EO-034` | · | `EO-057` | · | · | · | · | · |
| **date of birth** (date) | · | · | `EO-059` | · | · | · | `EO-002` `EO-035` `EO-058` | · |
| **category** (list) | `EO-087` | · | `EO-031` | · | · | · | · | · |

## Edge-case checklist

### Inputs & data boundaries (43, 8 high)

- [ ] **High** CSV file has the wrong type or a spoofed extension `EO-001`
  - _Given_ the account manager has chosen a file; _when_ the account manager uploads &lt;value&gt;; _then_ the type is validated by content, not only by extension, and allowed types are listed.
  - Try: `.exe renamed to .csv`, `PNG saved as .jpg`, `.CSV (uppercase extension)`, `PDF with a wrong MIME header`
  - Evidence: `story: '10 mb'`
- [ ] **High** Date of birth is evaluated in a different time zone than the account manager's `EO-002`
  - _Given_ the account manager is in &lt;value&gt;; _when_ the account manager relies on the date of birth; _then_ values are stored in UTC, shown in the user's zone, and 'end of day' rules state which zone they use.
  - Try: `UTC+14 (Kiribati)`, `UTC-12`, `server UTC vs browser local`, `travelling across zones`
  - Decide: In which time zone is the date of birth evaluated (user, account or UTC)?
- [ ] **High** CSV file contains spreadsheet formulas `EO-007`
  - _Given_ the account manager has a file to import; _when_ a cell contains &lt;value&gt;; _then_ formula-like cells are stored as text and neutralised when exported again.
  - Try: `"=cmd|' /C calc'!A0"`, `"+SUM(1,2)"`, `"@HYPERLINK(\"http://x\")"`, `"-2+3"`
  - Evidence: `story: '10 mb'`
- [ ] **High** CSV file has a hostile or very long file name `EO-008`
  - _Given_ the account manager has chosen a file; _when_ the account manager uploads a file named &lt;value&gt;; _then_ the stored name is sanitised, paths cannot escape storage, and the name is escaped when displayed.
  - Try: `"../../etc/passwd"`, `"<img src=x onerror=alert(1)>.png"`, `"résumé final (2) & copy.pdf"`, `255-character file name`
  - Evidence: `story: '10 mb'`
- [ ] **High** Company name contains markup or injection-like characters `EO-009`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the company name and submits; _then_ the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Try: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
- [ ] **High** Email address contains markup or injection-like characters `EO-010`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the email address and submits; _then_ the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Try: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
- [ ] **High** First name contains markup or injection-like characters `EO-011`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the first name and submits; _then_ the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Try: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
- [ ] **High** Last name contains markup or injection-like characters `EO-012`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the last name and submits; _then_ the value is treated as plain text everywhere it appears (UI, emails, exports, logs) and is never executed.
  - Try: `"<script>alert(1)</script>"`, `"' OR 1=1 --"`, `"=HYPERLINK(\"http://x\")"`, `"{{7*7}}"`
- [ ] **Medium** CSV file at and above the size limit (10 MB) `EO-028`
  - _Given_ the account manager has chosen a file; _when_ the account manager uploads &lt;value&gt;; _then_ the limit is checked before the upload finishes and the message states the limit.
  - Try: `exactly 10 MB`, `10 MB + 1 byte`, `2 GB`
  - Decide: What is the maximum size for the CSV file?
  - Evidence: `story: '10 mb'`
- [ ] **Medium** CSV file has missing, reordered or unexpected columns `EO-029`
  - _Given_ the account manager has a file to import; _when_ the account manager uploads a file with &lt;value&gt;; _then_ required columns are checked first with a clear error, column order does not matter, and extra columns are ignored or reported.
  - Try: `a required column missing`, `columns in a different order`, `extra unknown columns`, `duplicate header names`
  - Evidence: `story: '10 mb'`
- [ ] **Medium** CSV file uses a different encoding or delimiter `EO-030`
  - _Given_ the account manager exported the file from a spreadsheet tool; _when_ the account manager uploads a file saved as &lt;value&gt;; _then_ the file is parsed correctly or the account manager is told exactly which setting to change.
  - Try: `UTF-8 with BOM`, `Windows-1252 (Excel default)`, `semicolon-delimited (EU locale)`, `quoted fields containing commas and newlines`
  - Evidence: `story: '10 mb'`
- [ ] **Medium** Category has no selection, a tampered value or a removed option `EO-031`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager submits with &lt;value&gt; for the category; _then_ the server validates the choice against the current allowed options.
  - Try: `nothing selected`, `an option value edited in the request`, `an option deleted since the page loaded`, `several values where one is allowed`
- [ ] **Medium** Company name has leading or trailing whitespace `EO-032`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the company name and submits; _then_ the value is trimmed the same way on save, on lookup and on comparison.
  - Try: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
- [ ] **Medium** Company name is empty or only whitespace `EO-033`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the company name and submits; _then_ an inline error says the company name is required and nothing is saved.
  - Try: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **Medium** Country is empty or only whitespace `EO-034`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the country and submits; _then_ an inline error says the country is required and nothing is saved.
  - Try: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **Medium** Date of birth is in the past or far in the future `EO-035`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the date of birth and submits; _then_ the allowed window is enforced with a clear message.
  - Try: `yesterday`, `today 23:59`, `10 years from now`, `1900-01-01`
  - Decide: Which past/future values of the date of birth are allowed?
- [ ] **Medium** Email address has an invalid format `EO-036`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the email address and submits; _then_ the address is rejected with a specific, friendly message.
  - Try: `"alex@"`, `"alex@@example.com"`, `"alex example.com"`, `"alex@example"`
- [ ] **Medium** Email address has leading or trailing whitespace `EO-037`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the email address and submits; _then_ the value is trimmed the same way on save, on lookup and on comparison.
  - Try: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
- [ ] **Medium** Email address is empty or only whitespace `EO-038`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the email address and submits; _then_ an inline error says the email address is required and nothing is saved.
  - Try: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **Medium** First name has leading or trailing whitespace `EO-039`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the first name and submits; _then_ the value is trimmed the same way on save, on lookup and on comparison.
  - Try: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
- [ ] **Medium** First name is empty or only whitespace `EO-040`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the first name and submits; _then_ an inline error says the first name is required and nothing is saved.
  - Try: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **Medium** Last name has leading or trailing whitespace `EO-041`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the last name and submits; _then_ the value is trimmed the same way on save, on lookup and on comparison.
  - Try: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
- [ ] **Medium** Last name is empty or only whitespace `EO-042`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the last name and submits; _then_ an inline error says the last name is required and nothing is saved.
  - Try: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **Medium** Phone number has leading or trailing whitespace `EO-043`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the phone number and submits; _then_ the value is trimmed the same way on save, on lookup and on comparison.
  - Try: `"  value"`, `"value  "`, `"value\n" (pasted with newline)`
- [ ] **Medium** Phone number is empty or only whitespace `EO-044`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the phone number and submits; _then_ an inline error says the phone number is required and nothing is saved.
  - Try: `""`, `"   " (spaces only)`, `"\t" (tab)`
- [ ] **Medium** CSV file has the same name as an existing upload `EO-053`
  - _Given_ a file with the same name was uploaded before; _when_ the account manager uploads &lt;value&gt;; _then_ the behaviour (replace, rename, reject) is explicit and nothing is overwritten silently.
  - Try: `same name uploaded twice`, `name differs only by case`, `same content, different name`
  - Decide: Should a duplicate CSV file replace, rename or be rejected?
  - Evidence: `story: '10 mb'`
- [ ] **Medium** CSV file is empty `EO-054`
  - _Given_ the account manager has chosen a file; _when_ the account manager uploads &lt;value&gt;; _then_ the upload is rejected with a message instead of creating an empty record.
  - Try: `a 0-byte file`, `a file with only a header row`
  - Evidence: `story: '10 mb'`
- [ ] **Medium** Company name at and beyond the maximum length (255 chars) `EO-055`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the company name and submits; _then_ the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Try: `255 characters`, `256 characters`, `10,000 characters (pasted)`
  - Decide: What is the maximum length of the company name, and is it identical in UI, API and database?
- [ ] **Medium** Company name contains emoji, accents, CJK or right-to-left text `EO-056`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the company name and submits; _then_ the value is stored and displayed unchanged (no mojibake) and RTL or combining characters do not break the layout.
  - Try: `"José Ñúñez"`, `"李小龍"`, `"محمد"`, `"🎉 Launch party"`, `"Z̷a̷l̷g̷o̷"`
- [ ] **Medium** Country is unsupported, renamed or restricted `EO-057`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the country and submits; _then_ unsupported or restricted regions are handled with a clear message and legal rules are applied.
  - Try: `a country you do not ship/sell to`, `a renamed country (Türkiye)`, `a sanctioned region`, `territories (Puerto Rico, Åland)`
  - Decide: Which values of the country are supported?
- [ ] **Medium** Date of birth is a leap day or month/year boundary `EO-058`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the date of birth and submits; _then_ calendar arithmetic (e.g. '+1 month') gives the documented result.
  - Try: `2028-02-29`, `2027-02-29 (invalid)`, `Jan 31 + 1 month`, `Dec 31 23:59 → Jan 1`
- [ ] **Medium** Date of birth is typed in an ambiguous or invalid format `EO-059`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the date of birth and submits; _then_ the expected format is shown and ambiguous input is rejected or confirmed.
  - Try: `03/04/2026 (March 4 or April 3?)`, `2026-13-01`, `"tomorrow"`
- [ ] **Medium** Email address at and beyond the maximum length (255 chars) `EO-060`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the email address and submits; _then_ the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Try: `255 characters`, `256 characters`, `10,000 characters (pasted)`
  - Decide: What is the maximum length of the email address, and is it identical in UI, API and database?
- [ ] **Medium** Email address duplicates an existing value (case or spacing variant) `EO-061`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the email address and submits; _then_ the uniqueness rule is applied consistently and the message says what to do next.
  - Try: `exact duplicate`, `same value, different case`, `same value with trailing space`
  - Decide: Must the email address be unique, and is the comparison case-insensitive?
- [ ] **Medium** Email address is valid but unusual `EO-062`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the email address and submits; _then_ plus-addressing, apostrophes, subdomains and IDN are accepted and matched case-insensitively.
  - Try: `"alex+test@example.com"`, `"ALEX@EXAMPLE.COM"`, `"o'neil@mail.example.co.uk"`, `"user@bücher.example"`
- [ ] **Medium** First name at and beyond the maximum length (255 chars) `EO-063`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the first name and submits; _then_ the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Try: `255 characters`, `256 characters`, `10,000 characters (pasted)`
  - Decide: What is the maximum length of the first name, and is it identical in UI, API and database?
- [ ] **Medium** First name contains emoji, accents, CJK or right-to-left text `EO-064`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the first name and submits; _then_ the value is stored and displayed unchanged (no mojibake) and RTL or combining characters do not break the layout.
  - Try: `"José Ñúñez"`, `"李小龍"`, `"محمد"`, `"🎉 Launch party"`, `"Z̷a̷l̷g̷o̷"`
- [ ] **Medium** Last name at and beyond the maximum length (255 chars) `EO-065`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the last name and submits; _then_ the same limit is enforced in the UI, the API and the database, with a message instead of silent truncation.
  - Try: `255 characters`, `256 characters`, `10,000 characters (pasted)`
  - Decide: What is the maximum length of the last name, and is it identical in UI, API and database?
- [ ] **Medium** Last name contains emoji, accents, CJK or right-to-left text `EO-066`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the last name and submits; _then_ the value is stored and displayed unchanged (no mojibake) and RTL or combining characters do not break the layout.
  - Try: `"José Ñúñez"`, `"李小龍"`, `"محمد"`, `"🎉 Launch party"`, `"Z̷a̷l̷g̷o̷"`
- [ ] **Medium** Phone number uses international or unusual formatting `EO-067`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the phone number and submits; _then_ numbers are normalised (e.g. E.164) and displayed back in a readable local format.
  - Try: `"+44 20 7946 0958"`, `"(555) 010-0199"`, `"0044 20 7946 0958"`, `"555-0199 ext. 12"`
- [ ] **Low** Category offers zero or hundreds of options `EO-087`
  - _Given_ the account manager is on the import contacts screen; _when_ the category contains &lt;value&gt;; _then_ the control stays usable (search/typeahead) and an empty list explains why.
  - Try: `0 options`, `500+ options`, `options with identical labels`
- [ ] **Low** First name with real-world name shapes `EO-089`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the first name and submits; _then_ names are accepted as typed: no forced first/last split, no 'invalid character' for apostrophes or hyphens.
  - Try: `"O'Brien-Smith"`, `"Prince" (mononym)`, `"X Æ A-12"`, `"Dr. Ana María de la Cruz"`
- [ ] **Low** Last name with real-world name shapes `EO-090`
  - _Given_ the account manager is on the import contacts screen; _when_ the account manager enters &lt;value&gt; as the last name and submits; _then_ names are accepted as typed: no forced first/last split, no 'invalid character' for apostrophes or hyphens.
  - Try: `"O'Brien-Smith"`, `"Prince" (mononym)`, `"X Æ A-12"`, `"Dr. Ana María de la Cruz"`

### Business rules (5, 2 high)

- [ ] **High** Rows duplicate each other or existing records `EO-003`
  - _Given_ the file contains &lt;value&gt;; _when_ the account manager runs the import; _then_ the duplicate rule (skip, update or fail) is applied and reported per row.
  - Try: `two identical rows`, `a row matching an existing record`, `rows differing only by case`
  - Decide: Should duplicate rows be skipped, update existing records, or fail the import?
- [ ] **High** Some rows are valid and some are invalid `EO-004`
  - _Given_ the file has a mix of valid and invalid rows; _when_ the account manager runs the import; _then_ a per-row error report with line numbers is shown and the account manager chooses to import valid rows or fix and retry.
  - Decide: Is the import all-or-nothing, or are valid rows imported?
- [ ] **Medium** The same file is imported twice `EO-045`
  - _Given_ the file was already imported; _when_ the account manager imports it again; _then_ no duplicates are created, or the account manager is warned first.
- [ ] **Medium** File exceeds the row limit (10,000 rows) `EO-068`
  - _Given_ the file is very large; _when_ the account manager imports &lt;value&gt;; _then_ the limit is checked up front, with a message, rather than timing out mid-import.
  - Try: `exactly 10,000 rows`, `10,000 rows + 1`, `1,000,000 rows`
- [ ] **Medium** Undo or roll back a completed import `EO-069`
  - _Given_ an import finished but used the wrong file; _when_ the account manager wants to undo it; _then_ the import can be rolled back as a unit, or the account manager knows up front that it cannot.
  - Decide: Can an import be undone as a unit?

### States & lifecycle (9, 6 high)

- [ ] **High** A record linked to the contacts is deleted `EO-013`
  - _Given_ a record linked to the contacts has been deleted; _when_ the account manager tries to import the contacts; _then_ the dangling reference is handled gracefully and nobody sees a crash or another user's data.
- [ ] **High** Import the contacts in the 'completed' state `EO-014`
  - _Given_ the contacts is in the 'completed' state; _when_ the account manager tries to import the contacts; _then_ the behaviour for 'completed' is defined, enforced on the server, and explained in the UI.
  - Decide: Can the account manager import the contacts in the 'completed' state?
- [ ] **High** Import the contacts in the 'failed' state `EO-015`
  - _Given_ the contacts is in the 'failed' state; _when_ the account manager tries to import the contacts; _then_ the behaviour for 'failed' is defined, enforced on the server, and explained in the UI.
  - Decide: Can the account manager import the contacts in the 'failed' state?
- [ ] **High** Import the contacts in the 'processing' state `EO-016`
  - _Given_ the contacts is in the 'processing' state; _when_ the account manager tries to import the contacts; _then_ the behaviour for 'processing' is defined, enforced on the server, and explained in the UI.
  - Decide: Can the account manager import the contacts in the 'processing' state?
- [ ] **High** Invalid lifecycle transition `EO-017`
  - _Given_ the contacts can be in these states: processing, completed, failed; _when_ the account manager triggers the transition &lt;value&gt;; _then_ only allowed transitions succeed, others are rejected server-side with a clear message.
  - Try: `completed → processing`, `completed → failed`
  - Decide: Which state transitions are allowed for the contacts?
- [ ] **High** State changes while the account manager is mid-way through the import flow `EO-018`
  - _Given_ the account manager has started to import the contacts; _when_ another user or a background job archives, deletes or expires it before the account manager submits; _then_ submit fails safely with an explanation and leaves no half-applied changes.
- [ ] **Medium** Back button, refresh or deep link in the middle of the flow `EO-046`
  - _Given_ the account manager is half-way through the import flow; _when_ the account manager presses back, refreshes or opens a bookmarked step; _then_ the flow resumes or restarts cleanly without duplicating or losing work.
- [ ] **Medium** First-time account manager with no existing data `EO-047`
  - _Given_ the account manager has never used this feature before; _when_ the account manager opens the import flow; _then_ a helpful empty state explains what to do instead of errors or a blank screen.
- [ ] **Medium** Account manager abandons the flow and returns days later `EO-070`
  - _Given_ the account manager left the import flow unfinished; _when_ the account manager comes back days later; _then_ progress is restored or cleanly discarded, and stale prices, tokens or permissions are re-validated.

### Permissions & access (4, 3 high)

- [ ] **High** Signed-out visitor tries to import the contacts `EO-005`
  - _Given_ the visitor is not signed in; _when_ the visitor opens the import URL or calls the API; _then_ they are sent to sign in and returned to the same place afterwards without losing input.
- [ ] **High** Access is revoked or downgraded mid-session `EO-019`
  - _Given_ the account manager has the page open; _when_ an admin removes or downgrades the account manager's access, then the account manager submits; _then_ the next request is denied even with an open tab or cached token.
- [ ] **High** Accessing another account's contacts by changing an ID `EO-020`
  - _Given_ the account manager belongs to one account or workspace; _when_ the account manager changes an ID in the URL or request to &lt;value&gt;; _then_ the request is rejected with 'not found' and the attempt is logged.
  - Try: `an ID from another workspace`, `the next sequential ID`, `a guessed UUID`
- [ ] **Medium** Session expires while the account manager is filling in the form `EO-048`
  - _Given_ the account manager has been idle long enough for the session to expire; _when_ the account manager submits; _then_ the account manager re-authenticates and the input is preserved; no silent data loss.

### Concurrency (5, 2 high)

- [ ] **High** Double-click or double-submit when trying to import the contacts `EO-006`
  - _Given_ the account manager is about to import the contacts; _when_ the account manager clicks submit twice quickly, or the request is retried; _then_ exactly one result is created or charged: the button is disabled while pending and the server is idempotent.
- [ ] **High** Two people import the same contacts at the same time `EO-021`
  - _Given_ two users have the same contacts open; _when_ both submit changes within seconds; _then_ the second save detects the conflict (version check) instead of silently overwriting.
- [ ] **Medium** Account manager acts on stale data `EO-049`
  - _Given_ the page has been open for hours; _when_ the account manager submits after &lt;value&gt;; _then_ the server re-validates and shows what changed before committing.
  - Try: `the price changed`, `the item went out of stock`, `the account manager's permissions changed`, `the record was deleted`
- [ ] **Medium** Same flow open in two tabs or devices `EO-071`
  - _Given_ the account manager has the flow open on two devices; _when_ the account manager completes it on one and then on the other; _then_ the second attempt sees the current state instead of repeating the action.
- [ ] **Medium** A background job runs while the account manager tries to import the contacts `EO-083`
  - _Given_ a scheduled job (expiry, sync, cleanup) is due; _when_ the job runs while the account manager submits; _then_ the job and the user action are serialised so neither overwrites the other.

### Network & integrations (5, 3 high)

- [ ] **High** A third-party dependency fails `EO-022`
  - _Given_ the import flow depends on an external service; _when_ &lt;value&gt;; _then_ the account manager sees a graceful message, the work is safely retried or queued, and nothing is left half-done.
  - Try: `the provider returns 5xx`, `the provider rate-limits us`, `a webhook never arrives`, `the provider responds after 30 s`
- [ ] **High** Partial failure: some steps succeed and others fail `EO-023`
  - _Given_ the import flow has several steps; _when_ &lt;value&gt;; _then_ the system is consistent: rolled back, or the partial result is reported with a way to finish.
  - Try: `charged but no order created`, `3 of 5 invites sent`, `200 of 1,000 rows imported`
- [ ] **High** Request times out but the server actually completed it `EO-024`
  - _Given_ the server finishes the work after the client gave up; _when_ the account manager retries; _then_ the retry is recognised (idempotency key) and the true result is shown.
- [ ] **Medium** Connection drops or is very slow while trying to import the contacts `EO-050`
  - _Given_ the account manager is on a flaky connection; _when_ the request is slow or the connection drops; _then_ the UI shows a pending state, retries do not duplicate, and the account manager can tell whether it worked.
- [ ] **Medium** Upload of CSV file is interrupted `EO-072`
  - _Given_ the account manager is uploading a large file; _when_ &lt;value&gt;; _then_ no partially uploaded file is processed and the account manager can retry or resume.
  - Try: `the network drops at 90%`, `the tab is closed`, `the user presses cancel`
  - Evidence: `story: '10 mb'`

### Limits & scale (5, 1 high)

- [ ] **High** Rapidly repeated attempts to import the contacts (scripts or abuse) `EO-025`
  - _Given_ a script or impatient user repeats the action; _when_ the action is performed &lt;value&gt;; _then_ per-user and per-IP rate limits apply with a clear retry-after message.
  - Try: `100 times a minute`, `with thousands of guessed codes`
- [ ] **Medium** Plan or quota limit reached `EO-051`
  - _Given_ the account is at its plan limit; _when_ the account manager tries to import when &lt;value&gt;; _then_ the limit is explained with an upgrade path, and partial batches are handled predictably.
  - Try: `the last free seat is used`, `storage is full`, `the monthly limit is hit mid-batch`, `the batch exceeds 10,000`
  - Decide: What happens when the plan limit is reached?
- [ ] **Medium** Pagination boundaries `EO-073`
  - _Given_ the list has more items than one page; _when_ the account manager views &lt;value&gt;; _then_ no item is skipped or duplicated between pages and out-of-range pages are handled.
  - Try: `exactly one full page`, `page size + 1 items`, `the last page after an item is deleted`, `a page number beyond the end`
- [ ] **Medium** Very large data volume (10,000+ records) `EO-074`
  - _Given_ the account holds a very large number of records; _when_ the account manager performs the import flow; _then_ screens stay responsive, exports stream, and bulk actions are batched.
- [ ] **Medium** Empty list or zero results `EO-086`
  - _Given_ there are no matching items; _when_ the account manager opens the list or searches; _then_ an empty state explains why and offers the next step.

### Notifications & side effects (6, 1 high)

- [ ] **High** User-entered text appears inside the notification `EO-026`
  - _Given_ the notification includes text typed by a user; _when_ the text contains HTML, links or very long content; _then_ content is escaped in HTML email, links cannot be injected, and the message cannot be used for phishing.
- [ ] **Medium** Account manager undoes or cancels after the notification went out `EO-075`
  - _Given_ a notification has already been sent; _when_ &lt;value&gt;; _then_ a follow-up is sent or the link is invalidated, and the old link shows a friendly 'no longer valid' page.
  - Try: `the invite is revoked after the email was sent`, `the order is cancelled after the receipt`, `the change is undone`
- [ ] **Medium** Notification is sent twice `EO-076`
  - _Given_ the import triggers a notification; _when_ the request is retried or double-submitted; _then_ notifications are deduplicated per event: at most one message per event.
- [ ] **Medium** Recipient bounces or has unsubscribed `EO-077`
  - _Given_ the recipient address is invalid or unsubscribed; _when_ the system sends the notification; _then_ the bounce is surfaced to the account manager and transactional vs marketing rules are respected.
- [ ] **Medium** Resend is abused to spam a recipient `EO-078`
  - _Given_ the account manager can resend the notification; _when_ the account manager presses resend many times or targets many addresses; _then_ resend is rate-limited and abuse is detectable.
- [ ] **Low** Notification uses the recipient's language and time zone `EO-091`
  - _Given_ the recipient's locale differs from the sender's; _when_ the notification is sent; _then_ dates, times and language follow the recipient's preferences.

### Security & privacy (5, 1 high)

- [ ] **High** Personal data leaks into URLs, logs, errors or analytics `EO-027`
  - _Given_ the import flow handles personal data; _when_ an error occurs or analytics fire; _then_ PII is masked in logs, absent from URLs and never shown in error messages.
- [ ] **Medium** Responses reveal whether an account or code exists `EO-079`
  - _Given_ an attacker probes the import flow; _when_ they compare responses for &lt;value&gt;; _then_ messages and response times do not reveal which values are valid.
  - Try: `a known vs unknown email`, `a valid vs invalid code`
- [ ] **Medium** Sensitive change is missing from the audit log `EO-080`
  - _Given_ the account manager performs the import; _when_ an admin later investigates what happened; _then_ who, what, when and before/after values are recorded.
  - Decide: Does 'import contacts' need an audit-trail entry?
- [ ] **Medium** Data erasure after account deletion `EO-084`
  - _Given_ a user involved in the import deletes their account; _when_ the contacts is viewed later; _then_ personal data is erased or anonymised per policy while business records remain consistent.
- [ ] **Medium** Request is replayed or forged (CSRF) `EO-085`
  - _Given_ the account manager is signed in; _when_ a malicious page or an old captured request repeats the import; _then_ CSRF protection and one-time tokens reject the replay.

### Localization & accessibility (6, 0 high)

- [ ] **Medium** Locale-specific number, date and currency formats `EO-052`
  - _Given_ the account manager uses the &lt;value&gt; locale; _when_ the account manager completes the import flow; _then_ numbers, dates and currencies are parsed and displayed in the user's locale.
  - Try: `de-DE (1.234,56)`, `en-GB (12/03/2026)`, `ja-JP (¥1,000)`, `ar-EG (RTL, Arabic-Indic digits)`
- [ ] **Medium** Keyboard-only user tries to import the contacts `EO-081`
  - _Given_ the account manager cannot use a mouse; _when_ the account manager completes the import flow with the keyboard; _then_ every control is reachable with Tab, focus is visible, and there are no keyboard traps.
- [ ] **Medium** Screen-reader user tries to import the contacts `EO-082`
  - _Given_ the account manager uses a screen reader; _when_ the account manager completes the import flow and triggers an error; _then_ every field has a label, errors are announced (aria-live) and focus moves to the first error.
- [ ] **Low** Status shown by colour alone `EO-088`
  - _Given_ the flow shows success, warning or error states; _when_ a colour-blind account manager reads the status; _then_ status is conveyed with text or icons as well as colour, with sufficient contrast.
- [ ] **Low** 200% zoom or a small mobile screen `EO-092`
  - _Given_ the account manager uses 200% zoom or a 320 px wide screen; _when_ the account manager completes the import flow; _then_ nothing is cut off and no horizontal scrolling is needed for core actions.
- [ ] **Low** Translated text is longer or right-to-left `EO-093`
  - _Given_ the UI is translated; _when_ the account manager views the import flow in German or Arabic; _then_ labels wrap rather than truncate and the layout mirrors correctly for RTL.

## What edge-oracle read in the story

| What | Found |
|---|---|
| Actors | account manager |
| Roles | account manager |
| Main action | import contacts |
| Verbs | import, upload, map |
| Data fields | csv file (file, up to 10 MB, up to 10,000 items), first name (name), last name (name), email address (email), phone number (phone), company name (name), country (country), date of birth (date), category (list) |
| States | processing, completed, failed |

---

<sub>**edge-oracle** v0.1.0. Part of the PM tools family. [github.com/yashkkapilesh/edge-oracle](https://github.com/yashkkapilesh/edge-oracle). Generated locally and deterministically.</sub>
