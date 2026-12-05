# Jira / Linear comment bot over MCP

edge-oracle has no Jira or Linear client of its own (that keeps it dependency-free and keyless).
Instead, an agent that already has a Jira or Linear **MCP server** connected can use the
[edge-oracle skill](../skill/edge-oracle/SKILL.md) to read a ticket, run the deterministic CLI and
post the result back as a comment.

For GitHub issues there is a ready-made composite Action instead: see [`action.yml`](../action.yml)
and [`examples/github-action/edge-cases.yml`](../examples/github-action/edge-cases.yml).

## Setup

1. Install the CLI: `pip install edge-oracle`.
2. Install the skill: `cp -r skill/edge-oracle ~/.claude/skills/` (or point Codex, Cursor or
   Gemini CLI at `skill/edge-oracle/SKILL.md`).
3. Connect your tracker's MCP server in your agent (for example the Atlassian remote MCP server for
   Jira, or Linear's MCP server). Authentication is handled by that server, not by edge-oracle.

## Prompt

```text
Fetch Jira issue SHOP-101 (summary, description, acceptance criteria). Save it as story.md.
Run `edge-oracle story.md --format comment --max 15 -q` and post the output as a comment on
SHOP-101. Then add a second short comment with the product decisions from
`edge-oracle story.md --format json -q` (cases where needs_decision is true).
```

What happens:

| Step | Tool | Data flow |
|---|---|---|
| Read ticket | Jira/Linear MCP `get issue` | tracker -> agent |
| Analyse | `edge-oracle` CLI (local, deterministic) | agent -> local process, nothing leaves the machine |
| Comment | Jira/Linear MCP `add comment` | agent -> tracker |

## Batch mode with a CSV export

No MCP needed: export issues from Jira (Filters -> Export CSV) or Linear (Export -> CSV), then

```bash
edge-oracle jira-export.csv --out edge-report/        # one folder per issue key
edge-oracle jira-export.csv --format csv > edge-cases.csv   # one CSV for bulk import into Jira/TestRail/Xray
```

The CSV contains `summary`, `labels` (`edge-case risk-high inputs ...`) and a `story` column with the
issue key, so it can be re-imported as sub-tasks or test cases. Cells that start with `=`, `+`, `-`,
`@` are prefixed with `'` to prevent spreadsheet formula injection.

## Example comment

See [`examples/output/checkout-coupon/edge-cases.md`](../examples/output/checkout-coupon/edge-cases.md)
for the full checklist, or run `edge-oracle --demo --format comment` for the compact comment format.
