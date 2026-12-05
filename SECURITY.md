# Security Policy

## Supported versions

| Version | Supported |
|---------|-----------|
| 0.1.x   | Yes       |
| < 0.1   | No        |

## Reporting a vulnerability

Please **do not open a public issue**. Use GitHub private vulnerability reporting:
go to the repository's **Security** tab, then **Report a vulnerability**.

- We acknowledge reports within **3 business days**.
- We aim to ship a fix or mitigation for confirmed high-severity issues within **14 days**, and to credit reporters who want credit.

## Scope

In scope:

- XSS or script injection in the generated HTML report, SVG card or Markdown/issue comment.
- CSV/formula injection in generated CSV files.
- Any path where edge-oracle executes, imports or evaluates code from scanned repositories, stories, `.feature` files or pattern packs.
- Path traversal, symlink following or unbounded resource use in the `--code` scanner or input loaders.
- Leaking API keys (logs, files, error messages) or sending data to a network endpoint without `--llm`.
- The composite GitHub Action (`action.yml`): script injection from issue titles/bodies, excessive token permissions.

Out of scope: the quality of generated edge cases, vulnerabilities in third-party LLM providers, and issues requiring a malicious local user who already controls your machine.

## Threat model (local-first)

- edge-oracle runs entirely on your machine and makes **no network calls** unless you pass `--llm`.
- All inputs (stories, CSV exports, `.feature` files, code, packs) are treated as untrusted: size-capped, parsed with regex/stdlib parsers, never executed. Pattern packs are JSON data; templates are substituted with plain string replacement (no `eval`, no `str.format`).
- The code scanner skips `node_modules`, `.git`, `vendor`, build directories and hidden directories, does not follow symlinks, and caps file size (512 KB), file count (2,000) and total bytes (20 MB).
- Generated HTML has a strict Content-Security-Policy (`default-src 'none'; style-src 'unsafe-inline'; img-src data:`) and no JavaScript; all user-derived text is HTML-escaped.
- API keys are read only from environment variables, sent only in request headers to the configured provider over HTTPS (plain HTTP is allowed only for localhost / Ollama), and never written to disk or logs. Requests time out after 60 seconds.
