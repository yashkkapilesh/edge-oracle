# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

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
