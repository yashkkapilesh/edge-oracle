---
name: edge-oracle
description: Generates the edge cases a user story forgot (unhappy paths) from a state x permission x data-boundary matrix, ranked by risk, as a checklist, Gherkin .feature, CSV or HTML report. Use when the user asks "what edge cases am I missing", "what could go wrong with this story", "harden these acceptance criteria", "generate negative test cases", "write unhappy-path Gherkin scenarios", "QA this ticket", or pastes a Jira/Linear story and wants test scenarios.
---

# edge-oracle: the unhappy-path generator

edge-oracle computes edge cases **deterministically** (regex, lexicons and JSON pattern packs), so the
same story always gives the same list. Your job is to run it, then add judgment on top.

## 1. Get the story

Accept a pasted story, a `.md`/`.txt` file, a Jira/Linear CSV export, or a ticket fetched via an MCP
tool (Jira, Linear, GitHub). Save pasted text to a temporary file, e.g. `story.md`. Include the title,
description and acceptance criteria.

## 2. Run the CLI (preferred)

```bash
edge-oracle story.md --format json -q > edge-cases.json        # machine-readable, for you
edge-oracle story.md --max 23 -q                                 # Markdown checklist, for the human
```

Useful flags:

- `--feature path/to/existing.feature`: marks cases the existing scenarios already cover, so the
  headline becomes "You forgot N edge cases".
- `--code ./src`: if a codebase is available, scan it (regex only, never executed) for real
  status enums, roles and validation limits. Conflicts between story and code are ranked first.
- `--min-risk high`, `--categories inputs,permissions`, `--max N` to focus.
- `--format gherkin` for a ready `.feature` file, `--format csv` for Jira/TestRail import,
  `--format comment` for a compact ticket comment, `--out DIR` for every format including the
  HTML report and the SVG share card.

If `edge-oracle` is not on PATH, try `python -m edge_oracle ...`, or install it:
`pip install edge-oracle` (or `pip install git+https://github.com/yashkkapilesh/edge-oracle`).
Never pass `--llm` unless the user explicitly asks for it: it sends the story to an external model.

## 3. Write commentary (your added value)

Read the JSON (`stats`, `story`, `matrix`, `cases`). Then reply with:

1. **Headline**: "You forgot N edge cases (H high risk, D product decisions)".
2. **Top 5 to fix before development**, in your own words, tied to this story's domain.
3. **Product decisions**: turn `needs_decision` questions and the permission x state matrix cells
   marked `decide` into a short list of questions for the PM.
4. **What the tool cannot know**: flag 2-4 story-specific risks the packs do not cover (label them as
   your suggestions, not tool output), and drop generated cases that clearly do not apply.
5. Offer the Gherkin/CSV output or to post the comment back to the ticket.

Keep the critique about the story, never about the people who wrote it.

## Fallback (CLI unavailable and cannot be installed)

Apply the same method by hand: identify actors/roles, lifecycle states and data fields with types;
sweep categories (inputs and data boundaries per field type, states, permissions per role plus
anonymous/expired session/revoked/cross-tenant, concurrency, network/integrations, limits, notifications,
security/privacy, localization/accessibility); rate likelihood x impact (1-3 each); dedupe; output a
ranked checklist and Gherkin scenarios for the high-risk items. Say clearly that the list was produced
manually and is not deterministic.
