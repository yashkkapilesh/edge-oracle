"""Markdown checklist and compact issue-comment renderers."""

from __future__ import annotations

import re

from edge_oracle import __version__
from edge_oracle.models import EdgeCase, Report
from edge_oracle.render.common import REPO_URL, by_category, headline, label, subline


def md_escape(text: str) -> str:
    """Neutralise table pipes, HTML and @mentions in user-derived text."""
    text = text.replace("|", "\\|").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"@(?=\w)", "@\u200b", text)


def code_span(text: str) -> str:
    """Inline code is rendered literally by Markdown, so only backticks need care."""
    text = text.replace("\n", " ")
    fence = "``" if "`" in text else "`"
    pad = " " if text.startswith("`") or text.endswith("`") else ""
    return f"{fence}{pad}{text}{pad}{fence}"


def _risk(c: EdgeCase) -> str:
    return c.risk_label.upper()


def _case_line(c: EdgeCase, checkbox: bool = True) -> list[str]:
    box = "- [ ] " if checkbox else "- "
    llm = " _(LLM-suggested)_" if c.source == "llm" else ""
    lines = [f"{box}**{_risk(c)}** `{c.id}` {md_escape(c.title)}{llm}"]
    gwt = f"Given {c.given}; when {c.when}; then {c.then}."
    lines.append(f"  - {md_escape(gwt)}")
    if c.examples:
        lines.append("  - Examples: " + ", ".join(code_span(e) for e in c.examples))
    if c.evidence:
        lines.append("  - Evidence: " + "; ".join(md_escape(e) for e in c.evidence))
    return lines


def _model_table(report: Report) -> list[str]:
    m = report.model
    fields = (
        ", ".join(f"{md_escape(f.name)} ({f.type}{', ' + ', '.join(f'{k}={v:g}' for k, v in f.limits.items()) if f.limits else ''})" for f in m.fields) or "none detected"
    )
    states = ", ".join(m.states) or "none detected"
    rows = [
        ("Actor(s)", ", ".join(m.actors)),
        ("Roles", ", ".join(m.roles)),
        ("Main action", f"{m.action} {m.object}"),
        ("Verbs", ", ".join(m.verbs) or "-"),
        ("Data fields", fields),
        ("States", states),
    ]
    if m.code_findings:
        n = len(m.code_findings)
        rows.append(("Code scan", f"{n} findings (states, roles, enums, limits)"))
    out = ["| | |", "|---|---|"]
    out += [f"| {k} | {md_escape(v)} |" for k, v in rows]
    return out


def _matrix_table(report: Report) -> list[str]:
    ps = report.matrix["permission_state"]
    head = "| role \\ state | " + " | ".join(md_escape(s) for s in ps["states"]) + " |"
    sep = "|---" * (len(ps["states"]) + 1) + "|"
    rows = [head, sep]
    for role, cells in zip(ps["roles"], ps["cells"], strict=True):
        rows.append(f"| **{md_escape(role)}** | " + " | ".join(cells) + " |")
    note = " (states inferred: none found in story or code)" if ps["states_inferred"] else ""
    return [f"Each cell answers: _{md_escape(ps['question'])}_{note}", "", *rows]


def to_markdown(report: Report) -> str:
    m = report.model
    s = report.stats
    out = [
        f"# {headline(report)}: {md_escape(m.title)}",
        "",
        f"> {subline(report)}. Generated deterministically by [edge-oracle]({REPO_URL}) v{__version__}.",
        "",
    ]
    for w in report.warnings:
        out.append(f"> Warning: {md_escape(w)}")
    out += ["## Story model", "", *_model_table(report), ""]
    out += ["## Permission x state matrix", "", *_matrix_table(report), ""]
    decisions = [c for c in report.cases if c.needs_decision and c.question]
    if decisions:
        out += [f"## Product decisions needed ({len(decisions)})", ""]
        seen: set[str] = set()
        for c in decisions:
            if c.question in seen:
                continue
            seen.add(c.question)
            out.append(f"- [ ] {md_escape(c.question)} (`{c.id}`)")
        out.append("")
    out += ["## Edge-case checklist", ""]
    for cat, cases in by_category(report.cases):
        out += [f"### {label(cat)} ({len(cases)})", ""]
        for c in cases:
            out += _case_line(c)
        out.append("")
    if report.covered:
        out += [f"## Already covered by {md_escape(report.feature_file)} ({len(report.covered)})", ""]
        for c in report.covered:
            out.append(f"- [x] `{c.id}` {md_escape(c.title)} ← {md_escape(c.covered_by)}")
        out.append("")
    out += [
        "---",
        f"Share it: {s['forgotten']} forgotten edge cases, {s['high']} high risk. Made with [edge-oracle]({REPO_URL}).",
        "",
    ]
    return "\n".join(out)


def to_comment(report: Report, top: int = 10) -> str:
    """Compact Markdown for GitHub/Jira/Linear comments."""
    m = report.model
    out = [
        f"### {headline(report)}",
        "",
        f"**{md_escape(m.title)}** ({subline(report)})",
        "",
    ]
    for c in report.cases[:top]:
        out.append(f"- [ ] **{_risk(c)}** {md_escape(c.title)}")
    rest = report.cases[top:]
    if rest:
        out += ["", f"<details><summary>{len(rest)} more edge cases</summary>", ""]
        for c in rest:
            out.append(f"- [ ] **{_risk(c)}** {md_escape(c.title)}")
        out += ["", "</details>"]
    decisions = list(dict.fromkeys(c.question for c in report.cases if c.needs_decision and c.question))
    if decisions:
        out += ["", "<details><summary>Product decisions needed</summary>", ""]
        out += [f"- {md_escape(q)}" for q in decisions]
        out += ["", "</details>"]
    hint = "" if report.feature_file else " Add a `.feature` file to see what is already covered."
    out += ["", f"<sub>Generated deterministically by [edge-oracle]({REPO_URL}) v{__version__}.{hint}</sub>", ""]
    return "\n".join(out)
