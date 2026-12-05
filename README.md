# edge-oracle

Turns a user story into the ranked edge cases your PM, BA or QA team forgot, built from a state x permission x data-boundary matrix and exported as a checklist, Gherkin `.feature`, CSV, HTML report and share card.

![You forgot 68 edge cases: share card with the likelihood by impact risk matrix](examples/output/checkout-coupon/card.svg)

[![CI](https://github.com/yashkkapilesh/edge-oracle/actions/workflows/ci.yml/badge.svg)](https://github.com/yashkkapilesh/edge-oracle/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![edge cases: 68 forgotten](https://img.shields.io/badge/edge%20cases-68%20forgotten-ffcc00)](examples/output/checkout-coupon/report.html)

The HTML report ([`examples/output/checkout-coupon/report.html`](examples/output/checkout-coupon/report.html)) opens with the finding, the risk matrix and the categories, then the product decisions, the role x state grid, the field x boundary grid and every case:

![edge-oracle HTML report: caution-yellow header with the finding, risk matrix and categories](docs/report.png)

## What's New

- **v0.1.0 (2026-12-05)**: first release. 17 pattern packs (108 templates), story-vs-code limit conflict detection, Gherkin coverage ("you forgot N"), Jira/Linear CSV input, HTML report, SVG share card, GitHub Action, Agent Skill. See [CHANGELOG](CHANGELOG.md).

## Why

Stories describe the happy path. Edge cases turn up in QA, or in production: the coupon that stacks, the viewer who can call the API directly, the import file saved by Excel in Windows-1252, the "expires at midnight" that midnight nobody specified. edge-oracle sweeps all of them **deterministically**, so the same story always gives the same list and you can gate CI on it.

## Quickstart

```bash
pip install edge-oracle            # or: pipx install edge-oracle
edge-oracle --demo                 # keyless demo on a bundled checkout story
edge-oracle "As a shopper I want to apply a coupon code at checkout"
```

From source:

```bash
git clone https://github.com/yashkkapilesh/edge-oracle && cd edge-oracle
PYTHONPATH=src python -m edge_oracle --demo     # no install needed (stdlib only)
pip install -e . && edge-oracle --demo         # or install the console script
```

Real-world use:

```bash
# story + existing tests + codebase -> every format in one folder
edge-oracle story.md --feature tests/checkout.feature --code ./src --out edge-report/

# Jira/Linear CSV export -> one CSV to import as test cases or sub-tasks
edge-oracle jira-export.csv --format csv > edge-cases.csv

# the shareable 23
edge-oracle story.md --max 23 --format gherkin > edge-cases.feature
```

## Sample output

Real output of `edge-oracle --demo --max 5` (the bundled story plus a 6-scenario `.feature` file). The summary goes to stderr:

```text
Apply a coupon code at checkout
You forgot 5 edge cases
5 high   0 medium   0 low risk   2 decisions   6 already covered
Top 5 of 68 shown.

  Likelihood    Minor Moderate   Severe  Inputs & data boundaries   3 ██████████
  Likely            .        .        5  Business rules             2 ███████
  Possible          .        .        .
  Unlikely          .        .        .
                                 Impact
```

The Markdown checklist goes to stdout, ready to paste into a GitHub issue or Jira ticket (excerpt):

```markdown
# You forgot 5 edge cases

**Apply a coupon code at checkout**. 68 of the 74 edge cases checked for this story are not covered by checkout-coupon.feature. Showing the top 5 by risk.

| High risk | Medium | Low | Product decisions | Role x state cells open | Already covered |
|---:|---:|---:|---:|---:|---:|
| **5** | 0 | 0 | 2 | 8 | 6 |

## Where the risk sits

| Likelihood \ impact | Minor | Moderate | Severe |
|---|---:|---:|---:|
| **Likely** | · | · | **5** |
| **Possible** | · | · | · |
| **Unlikely** | · | · | · |

## Edge-case checklist

### Inputs & data boundaries (3, 3 high)

- [ ] **High** Coupon code does not exist, belongs to someone else, or is malformed `EO-001`
  - _Given_ the shopper is on the apply coupon code screen; _when_ the shopper enters &lt;value&gt; as the coupon code and submits; _then_ a generic 'not found / not valid' message is shown without revealing other accounts' data.
  - Try: `a value that does not exist`, `a value from another account or tenant`, `a lower/upper-case variant`, `a value with surrounding spaces`
...
```

`--format comment` gives the compact version used by the GitHub Action: the finding, the risk matrix, the top 10 cases and the rest folded under `<details>`.

With `--code examples/code`, the scanner reads the sample app's enums, roles and validation limits, and finds that the story says the coupon code is up to 20 characters while `web/checkout.ts` says 16. That conflict ranks first:

```gherkin
  @edge-case @inputs @risk-high @EO-001 @needs-decision @field-coupon-code
  Scenario: Story and code disagree on the coupon code limit
    Given the story and the code define different limits (story says max_length=20, code web/checkout.ts:14 says 16)
    When the shopper enters a coupon code between the two limits
    Then one source of truth is agreed and UI, API, database and acceptance criteria all match it
```

Browse all committed outputs in [`examples/output/`](examples/output/): checkout with coupon (with and without code scan), invite a teammate with roles, CSV import and a Jira CSV export. Each folder has `edge-cases.md`, `edge-cases.feature`, `edge-cases.json`, `edge-cases.csv`, `report.html`, `card.svg` and `badge.md`.

## How it works

1. **Extract** (regex and lexicons, no LLM): actor(s) from "As a ...", roles, action verbs, objects, lifecycle states, and **data fields with inferred types**: email, phone, name, free text, quantity, number, money, percentage, date/time, file, URL, password, address, country, ID, boolean, list. Limits in the story ("up to 20 characters", "maximum 10 MB", "up to 10,000 rows") are attached to the right field.
2. **Enrich (optional `--code DIR`)**: scan `py, js, ts, java, go, rb, cs, sql` for enums, status constants, union types, SQL `CHECK ... IN`, role enums and validation limits (`max_length`, `maxLength`, `@Size`, `VARCHAR(n)`, zod `.max()`). Code is never executed; `node_modules`, `.git`, `vendor` and build dirs are skipped; sizes are capped.
3. **Expand the matrix** with [pattern packs](src/edge_oracle/packs/): each template is applied once per story, per data field of a matching type, per lifecycle state, or per role. Domain packs (payments, invites, imports) switch on by keyword.
4. **Rank, dedupe, filter**: risk = likelihood x impact, then `--categories`, `--min-risk`, `--max`.
5. **Coverage (optional `--feature`)**: a scenario covers a case when it mentions the case's field/state/role and one of its coverage signals. Whatever is left is what you forgot.
6. **Optional `--llm`**: adds story-specific cases from your own model key, labelled *LLM-suggested* and deduped against the deterministic list.

### Risk scoring

| Likelihood x Impact (1-3 each) | Label |
|---|---|
| 9, or 6 with impact 3 | **high** |
| 3 to 6 (impact below 3) | medium |
| 1 to 2 | low |

Modifiers: `money`-tagged cases in payment stories get +1 impact; boundary cases on fields whose limit was **confirmed in code** get +1 likelihood; a story-vs-code limit conflict is always 9.

### Categories and what the packs cover

| Category | Examples of generated cases |
|---|---|
| Inputs & data boundaries | empty/whitespace, max length (+1), emoji/CJK/RTL, injection-like strings, duplicates, invalid/unusual email, international phone, unsafe URL schemes, zero/negative/precision/overflow, currency rounding, totals below zero, DST, leap day, time zones, inclusive boundaries, file size 0/huge, spoofed MIME, duplicate or hostile file names, CSV encoding/headers/formulas |
| Business rules | coupon validity/stacking/eligibility, cart changes, declined payment, refunds of discounted orders, existing invitees, invite link misuse, duplicate import rows, partial imports, undo |
| States & lifecycle | acting in every non-happy state, invalid transitions, state change mid-flow, first-time empty state, deleted references, back/refresh, abandon and return |
| Permissions & access | every role beyond its rights, signed-out visitor, expired session, revoked access, cross-tenant ID tampering, last owner, privilege escalation |
| Concurrency | double submit, two editors, stale data, two tabs, background job races, last unit claimed twice |
| Network & integrations | offline/slow, timeout with unknown outcome, third-party failure, partial failure, duplicate or out-of-order webhooks |
| Limits & scale | pagination edges, empty lists, 10k+ records, rate limits, plan quotas |
| Notifications & side effects | sent twice, undo after send, bounces, injected content, recipient locale, resend spam |
| Security & privacy | PII in logs/URLs, audit trail, enumeration, erasure, CSRF/replay |
| Localization & accessibility | locale formats, translation length/RTL, screen reader, keyboard-only, zoom, colour-only status |

The **permission x state grid** in every report lists each role (plus anonymous) against each state as Decide, Allow? or Deny, so the PM can answer "Can a viewer apply the coupon when it is archived?" before development starts. The **field x boundary grid** shows, per data field, which boundary classes (empty, length, format, unicode, injection, range, precision, time, file) have open cases, shaded by their highest risk.

## CLI reference

```text
edge-oracle [story | file.md | export.csv | -] [options]
  --demo                 bundled example, no setup
  --feature FILE         existing .feature file for coverage
  --code DIR             regex scan of source code
  -f, --format FMT       md (default) | comment | gherkin | json | csv | html | svg | badge
  -o, --out DIR          write all formats
  --max N                top N forgotten cases
  --categories LIST      e.g. inputs,permissions
  --min-risk LEVEL       low | medium | high | 1-9
  --packs DIR            extra pattern packs (repeatable)
  --only-packs LIST      restrict to pack ids
  --row KEY              one row of a CSV export
  --max-forgotten N      exit 1 if more than N forgotten (CI gate)
  --llm [--llm-provider anthropic|openai|ollama]
```

Exit codes: `0` ok, `1` gate failed, `2` usage or input error.

## Install for your agent

- **Claude Code**: `cp -r skill/edge-oracle ~/.claude/skills/` then ask "what edge cases am I missing in this story?"
- **Codex, Cursor, Gemini CLI**: point the agent at [`skill/edge-oracle/SKILL.md`](skill/edge-oracle/SKILL.md) (e.g. add it to `AGENTS.md`, `.cursor/rules`, or `GEMINI.md`).

The skill runs the deterministic CLI first and then asks the agent to add commentary: top 5 risks, product decisions and story-specific gaps the packs cannot know.

**Jira / Linear comment bot**: an agent with a Jira or Linear MCP server can read a ticket, run edge-oracle and post the result as a comment. See [docs/mcp-comment-bot.md](docs/mcp-comment-bot.md).

## GitHub Action

Label an issue `needs-edge-cases` and get a comment with the edge cases it forgot. Uses only `GITHUB_TOKEN`; no API key.

```yaml
# .github/workflows/edge-cases.yml
name: Edge cases
on:
  issues:
    types: [labeled]
permissions:
  contents: read
  issues: write
jobs:
  edge-cases:
    if: github.event.label.name == 'needs-edge-cases'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
      - uses: yashkkapilesh/edge-oracle@v0.1.0
        with:
          max: "23"
          # feature: tests/features/checkout.feature
          # code: src
```

Inputs: `issue-number`, `max`, `min-risk`, `categories`, `feature`, `code`, `token`. Output: `forgotten`. Full example: [examples/github-action/edge-cases.yml](examples/github-action/edge-cases.yml).

## Why not ChatPRD, Dovetail or "just ask ChatGPT"?

Chat tools give a different list every time, can't tell you what your existing tests already cover, and never look at your code's real enums and limits. Research tools like Dovetail analyse customers, not acceptance criteria. edge-oracle is a free, local, deterministic CLI: same story, same 68 cases, diffable in PRs, gateable in CI, with real `.feature` coverage and story-vs-code conflict detection. Use an LLM on top if you like (`--llm` or the Agent Skill), not instead.

## Privacy

- **Nothing leaves your machine by default.** No telemetry, no login, no network calls.
- `--llm` is opt-in. It sends **only the story text** (truncated to 12,000 characters) and the titles of the generated cases to the provider you configured. No code, no `.feature` content, no file paths. The CLI prints exactly this to stderr before sending.
- API keys are read from environment variables only and never written to disk or logs. Remote providers must use HTTPS; requests time out after 60 s.
- Reports are self-contained files (HTML with a strict CSP, embedded fonts and no JavaScript). The badge snippet points to shields.io only when someone renders it.

## Configuration

| Variable | Used for |
|---|---|
| `ANTHROPIC_API_KEY` | `--llm` with Anthropic (default when set) |
| `OPENAI_API_KEY`, `OPENAI_BASE_URL` | `--llm` with any OpenAI-compatible endpoint |
| `OLLAMA_HOST` | `--llm` with a local Ollama (e.g. `http://localhost:11434`) |
| `EDGE_ORACLE_MODEL` | override the model name for the chosen provider |

Custom patterns: `--packs ./my-packs/` (JSON, same format as the built-ins). Pack ids override built-ins with the same id.

## Roadmap

- More domain packs (subscriptions, bookings/scheduling, search, approvals, healthcare/PII-heavy flows)
- SARIF output for code-scanning dashboards
- Linear/Jira CSV round-trip (import generated cases as sub-tasks)
- Coverage against pytest/Jest/Cypress test names, not only Gherkin
- PNG share card when a local converter is available

## Contributing

New patterns from real incidents are the best contribution, and they are just JSON. See [CONTRIBUTING.md](CONTRIBUTING.md) for the pack format, then open a PR or a [new pattern issue](.github/ISSUE_TEMPLATE/new_pattern.yml). Please follow the [Code of Conduct](CODE_OF_CONDUCT.md). Security reports: [SECURITY.md](SECURITY.md).

After changing a renderer, run `make examples` (CI checks the committed outputs are reproducible). A terminal demo can be recorded with [vhs](https://github.com/charmbracelet/vhs) from [`docs/demo.tape`](docs/demo.tape).

## Part of the PM tools family

Local-first, deterministic, free tools for product people:

- [momtest-lint](https://github.com/yashkkapilesh/momtest-lint): grades the interviewer, not the interview: a deterministic Interviewer Score for customer-interview transcripts
- [contradiction-miner](https://github.com/yashkkapilesh/contradiction-miner): research synthesis that surfaces disagreement (tensions backed by verified quotes) instead of averaging it away
- [pulse](https://github.com/yashkkapilesh/pulse): what the internet said about your product in the last 30 days, as a weekly digest
- [churn-autopsy](https://github.com/yashkkapilesh/churn-autopsy): a cause-of-death certificate and coroner's report for every customer you lost
- [interview-copilot](https://github.com/yashkkapilesh/interview-copilot): a quiet Chrome side-panel co-pilot for live interviews, with a coverage heatmap
- [prdroast](https://github.com/yashkkapilesh/prdroast): roast my PRD: a deterministic 12-dimension critic with a shareable score card
- [reqlint](https://github.com/yashkkapilesh/reqlint): ESLint for requirements: 25 EARS/INCOSE rules, SARIF, GitHub Action and VS Code extension
- [spec-bridge](https://github.com/yashkkapilesh/spec-bridge): compiles a PRD into GitHub Spec Kit / OpenSpec specs with EARS criteria and a gap report
- [receipts](https://github.com/yashkkapilesh/receipts): an evidence-graded PRD: every claim tagged Evidence / Assumption / Opinion and linked to its source
- [edge-oracle](https://github.com/yashkkapilesh/edge-oracle): **this repo**
- [rice-calibrate](https://github.com/yashkkapilesh/rice-calibrate): a forecasting score for PMs
- [hippo-detector](https://github.com/yashkkapilesh/hippo-detector): roadmap provenance for PMs and product ops: tags every roadmap item by where it came from (customer evidence, product data, exec request, competitor parity, tech debt, unknown) with a confidence and the reason, then prints your Roadmap DNA: '38% HiPPO'
- [roadmap-timemachine](https://github.com/yashkkapilesh/roadmap-timemachine): churn analytics for roadmaps
- [statusd](https://github.com/yashkkapilesh/statusd): cross-tool status diffs for PMs and TPMs
- [trace-graph](https://github.com/yashkkapilesh/trace-graph): why does this feature exist?
- [premortem](https://github.com/yashkkapilesh/premortem): a red-team panel for product bets
- [spec-drift](https://github.com/yashkkapilesh/spec-drift): did we build what we specified?
- [decision-ledger](https://github.com/yashkkapilesh/decision-ledger): product decisions vanish into Slack
- [meeting-receipt](https://github.com/yashkkapilesh/meeting-receipt): the cost and outcome of every meeting
- [launch-gate](https://github.com/yashkkapilesh/launch-gate): launch readiness in CI
- [alignment-radar](https://github.com/yashkkapilesh/alignment-radar): do we actually agree?
- [exec-lens](https://github.com/yashkkapilesh/exec-lens): read any PRD or spec through three lenses: a 3-line exec brief, a sales FAQ and a legal/risk view, each line linked to its source paragraph
- [ab-sanity](https://github.com/yashkkapilesh/ab-sanity): would your A/B test survive a stats reviewer?
- [metric-tree](https://github.com/yashkkapilesh/metric-tree): north-star decomposition for PMs
- [post-launch-review](https://github.com/yashkkapilesh/post-launch-review): the post-launch review nobody runs, in one command
- [track-audit](https://github.com/yashkkapilesh/track-audit): tracking plan vs code
- [uat-runner](https://github.com/yashkkapilesh/uat-runner): from acceptance criteria to a recorded UAT run
- [screen2process](https://github.com/yashkkapilesh/screen2process): as-is processes from screen recordings and click logs
- [rules-archaeologist](https://github.com/yashkkapilesh/rules-archaeologist): business rules dug out of legacy code
- [change-impact](https://github.com/yashkkapilesh/change-impact): diff two versions of a BRD or PRD and see which Jira/Linear stories, tests and API endpoints the change reaches
- [pm-wrapped](https://github.com/yashkkapilesh/pm-wrapped): your year in product as eight bold story cards
- [pm-bench](https://github.com/yashkkapilesh/pm-bench): an open benchmark of LLMs on real PM work: 100 tasks across PRD critique, prioritisation, synthesis faithfulness, metric reasoning and requirement quality
- [product-sense-daily](https://github.com/yashkkapilesh/product-sense-daily): a daily product-sense puzzle for PMs
- [pm-interview-gym](https://github.com/yashkkapilesh/pm-interview-gym): mock PM interviews scored like a boxing judge
- [product-md](https://github.com/yashkkapilesh/product-md): product.md: an open standard for a /product/ folder (product, personas, metrics, strategy, decisions) that every agent and PM tool can read

If edge-oracle caught something before QA did, a star helps other teams find it. Thank you!

## License

[MIT](LICENSE) © 2026 yashkkapilesh

Reports and cards embed two fonts under the SIL Open Font License 1.1: Schibsted Grotesk ([licence](src/edge_oracle/assets/fonts/OFL-SchibstedGrotesk.txt)) and JetBrains Mono ([licence](src/edge_oracle/assets/fonts/OFL-JetBrainsMono.txt)).
