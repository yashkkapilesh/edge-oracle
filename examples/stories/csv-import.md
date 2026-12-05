# Import contacts from a CSV file

As an account manager, I want to import contacts from a CSV file so that I don't have to type them in one by one.

## Acceptance criteria

- The manager uploads a CSV file (maximum 10 MB, up to 10,000 rows).
- Required columns: first name, last name, email address. Optional: phone number, company name, country, date of birth.
- The manager maps CSV columns to contact fields before importing.
- The import runs in the background; its status is processing, completed or failed.
- When the import finishes, the manager gets a notification with a summary of imported and skipped rows.
- Imported contacts can be tagged with a category chosen from a dropdown.
