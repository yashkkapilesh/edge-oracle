# Contributing to edge-oracle

Thanks for helping people ship fewer unhappy-path bugs. The most valuable contributions are
**new edge-case patterns** from real incidents, so the pattern-pack format is designed to be edited
without touching Python.

## Dev setup

```bash
git clone https://github.com/yashkkapilesh/edge-oracle
cd edge-oracle
python -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
```

Runtime code must stay **standard library only** (Python 3.10+).

## Run tests and lint

```bash
python -m pytest -q          # or: PYTHONPATH=src python -m unittest discover -s tests
ruff check . && ruff format --check .
make examples                # regenerate committed outputs; CI fails if they drift
```

## Add an edge-case pattern (no Python required)

Packs live in [`src/edge_oracle/packs/`](src/edge_oracle/packs/). Each JSON file is one pack:

```json
{
  "id": "subscriptions",
  "name": "Subscriptions and billing cycles",
  "version": 1,
  "category": "business-rules",
  "description": "Domain pack for plans, upgrades and renewals.",
  "scope": "story",
  "keywords_any": ["subscription", "plan", "renewal", "upgrade"],
  "cases": [
    {
      "id": "mid-cycle-upgrade",
      "title": "{actor} upgrades mid billing cycle",
      "given": "the {actor} is 10 days into a monthly plan",
      "when": "the {actor} upgrades to <value>",
      "then": "proration is shown before confirming and the invoice matches it",
      "likelihood": 3,
      "impact": 3,
      "signals": ["prorat", "mid-cycle", "upgrade"],
      "tags": ["money"],
      "examples": ["the annual plan", "a plan in another currency"],
      "decision": true,
      "question": "How is a mid-cycle upgrade prorated?"
    }
  ]
}
```

| Key | Meaning |
|---|---|
| `category` | one of `inputs, business-rules, states, permissions, concurrency, network, limits, notifications, security, localization` |
| `scope` | `story` (once), `field` (once per data field whose type is in `field_types`), `state` (once per lifecycle state), `role` (once per role) |
| `field_types` | for `field` scope: `email, phone, name, free_text, quantity, number, money, percentage, date, file, url, password, address, country, id, boolean, list` |
| `keywords_any` | only generate when the story contains one of these words |
| `field_name_contains` / `field_name_excludes` | narrow `field` scope by field name substrings |
| `min_states`, `min_roles`, `states_any`, `skip_computed` | further gating (see built-in packs) |
| `likelihood`, `impact` | integers 1-3; risk = likelihood x impact |
| `signals` | lowercase phrases that, if found in an existing `.feature` scenario (together with the field/state/role), mark the case as covered |
| `tags` | boundary classes for the HTML matrix (`empty, length, format, unicode, injection, duplicate, range, precision, time, file`) and modifiers (`money`, `security`) |
| `examples` | values for the Gherkin `Examples:` table; use `<value>` in `when` |
| `decision` / `question` | the case needs a product decision; the question is listed for the PM |

Any case key overrides the pack default with the same name. Placeholders: `{actor}`, `{action}`,
`{object}`, `{field}`, `{state}`, `{role}`, `{states}`, `{max_length}`, `{max_length_plus}`,
`{min_value}`, `{min_value_minus}`, `{max_value}`, `{max_value_plus}`, `{max_size_mb}`, `{max_items}`.
Write `{name|default}` to supply a fallback. Substitution is plain text replacement: packs can never
execute code.

Try a pack without editing the repo: `edge-oracle story.md --packs ./my-packs/`. Then open a PR adding
it to `src/edge_oracle/packs/`, plus a test in `tests/` and refreshed `make examples` output.

## Add a field type, code-scan pattern or output format

- Field lexicon: `FIELD_LEXICON` in `src/edge_oracle/extract.py` (add a test in `tests/test_extract.py`).
- Code scan regexes: `src/edge_oracle/codescan.py` (pure `scan_text()` is easy to unit test). Never execute or import scanned code.
- Renderers: one module per format in `src/edge_oracle/render/`; escape all user-derived text.

## Pull requests

Keep PRs small, include tests, update `CHANGELOG.md` under *Unreleased*. By contributing you agree
your work is licensed under the MIT license and you follow the [Code of Conduct](CODE_OF_CONDUCT.md).
