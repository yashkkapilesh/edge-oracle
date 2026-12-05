# Changelog

## Unreleased

- Add a script-free report section index, keyboard skip link, mobile navigation, print styles, and explicit table header scope.

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- New visual design for every surface: caution-yellow hazard header, likelihood x impact risk matrix as the main picture, readable permission x state and field x boundary grids, light and dark mode in the HTML report.
- Share card redrawn around the risk matrix; badge colour is now caution yellow.
- Markdown checklist and issue comment lead with the finding and the risk matrix; risk words in sentence case.
- Terminal summary on stderr: bold finding, aligned figures, risk matrix and top categories in 80 columns; respects `NO_COLOR`.
- Reports and cards embed Schibsted Grotesk and JetBrains Mono (SIL OFL 1.1).

## [0.1.0] - 2026-12-05

### Added

- Deterministic story extraction: actors, roles, verbs, objects, lifecycle states and data fields with 17 inferred types (email, phone, name, free text, quantity, number, money, percentage, date/time, file, URL, password, address, country, ID, boolean, list).
- State x permission x data-boundary matrix expansion over 17 JSON pattern packs (108 case templates) in `src/edge_oracle/packs/`, plus `--packs DIR` for community packs.
- Risk ranking (likelihood x impact, impact-weighted labels), dedupe, `--max`, `--categories`, `--min-risk`.
- Coverage against an existing Gherkin `.feature` file ("You forgot N edge cases").
- Optional `--code DIR` regex scan (Python, JS/TS, Java, Go, Ruby, C#, SQL) for enums, status constants, roles and validation limits; flags story-vs-code limit conflicts.
- Inputs: story text, `.md`/`.txt` files, stdin, Jira and Linear CSV exports (`--row`).
- Outputs: Markdown checklist, compact issue comment, Gherkin `.feature`, JSON, CSV (formula-injection safe), self-contained HTML report with strict CSP, SVG share card, shields.io badge snippet.
- Optional BYOK `--llm` (Anthropic, OpenAI-compatible, Ollama) for extra story-specific cases, labelled and deduped.
- Composite GitHub Action that comments edge cases on issues labelled `needs-edge-cases`.
- Agent Skill (`skill/edge-oracle/SKILL.md`) and a Jira/Linear MCP comment-bot guide.

[Unreleased]: https://github.com/yashkkapilesh/edge-oracle/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/yashkkapilesh/edge-oracle/releases/tag/v0.1.0
