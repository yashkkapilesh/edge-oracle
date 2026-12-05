"""Markdown checklist and compact issue-comment renderers."""

from __future__ import annotations

import re

from edge_oracle import __version__
from edge_oracle.models import EdgeCase, Report
from edge_oracle.render.common import REPO_URL, by_category, context_sentence, headline, label, limits_text, open_cells
from edge_oracle.render.theme import IMPACT_WORDS, LIKELIHOOD_WORDS, REPO_SHORT, RISK_WORDS, cell_risk, risk_grid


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


RISK_ORDER = ("high", "medium", "low")


def _risk(c: EdgeCase) -> str:
    return RISK_WORDS[c.risk_label]


def _case_line(c: EdgeCase) -> list[str]:
    llm = " _(LLM-suggested)_" if c.source == "llm" else ""
    lines = [f"- [ ] **{_risk(c)}** {md_escape(c.title)} `{c.id}`{llm}"]
    lines.append(f"  - _Given_ {md_escape(c.given)}; _when_ {md_escape(c.when)}; _then_ {md_escape(c.then)}.")
    if c.examples:
        lines.append("  - Try: " + ", ".join(code_span(e) for e in c.examples))
    if c.needs_decision and c.question:
        lines.append(f"  - Decide: {md_escape(c.question)}")
    if c.evidence:
        lines.append("  - Evidence: " + ", ".join(code_span(e) for e in c.evidence))
    return lines


def _figures_table(report: Report) -> list[str]:
    s = report.stats
    heads = ["High risk", "Medium", "Low", "Product decisions", "Role x state cells open"]
    vals = [f"**{s['high']}**", str(s["medium"]), str(s["low"]), str(s["decisions"]), str(open_cells(report))]
    if report.feature_file:
        heads.append("Already covered")
        vals.append(str(s["covered"]))
    return ["| " + " | ".join(heads) + " |", "|" + "---:|" * len(heads), "| " + " | ".join(vals) + " |"]


def risk_matrix_table(report: Report) -> list[str]:
    """The likelihood x impact grid as a Markdown table (high-risk cells in bold)."""
    grid = risk_grid(report.cases)
    out = ["| Likelihood \\ impact | " + " | ".join(IMPACT_WORDS[i] for i in (1, 2, 3)) + " |", "|---|---:|---:|---:|"]
    for li in (3, 2, 1):
        cells = []
        for im in (1, 2, 3):
            n = len(grid[(li, im)])
            risk = cell_risk(li, im)
            cells.append(f"**{n}**" if risk == "high" and n else (str(n) if n else "·"))
        out.append(f"| **{LIKELIHOOD_WORDS[li]}** | " + " | ".join(cells) + " |")
    return out


def _model_table(report: Report) -> list[str]:
    m = report.model
    fields = ", ".join(f"{md_escape(f.name)} ({f.type.replace('_', ' ')}{', ' + limits_text(f.limits) if f.limits else ''})" for f in m.fields) or "none detected"
    rows = [
        ("Actors", ", ".join(m.actors)),
        ("Roles", ", ".join(m.roles)),
        ("Main action", f"{m.action} {m.object}"),
        ("Verbs", ", ".join(m.verbs) or "none detected"),
        ("Data fields", fields),
        ("States", ", ".join(m.states) or "none detected"),
    ]
    if m.code_findings:
        rows.append(("Code scan", f"{len(m.code_findings)} findings (states, roles, enums, limits)"))
    out = ["| What | Found |", "|---|---|"]
    out += [f"| {k} | {v if k == 'Data fields' else md_escape(v)} |" for k, v in rows]
    return out


PERM_WORDS = {"decide": "**Decide**", "allow?": "Allow?", "deny": "Deny"}


def _matrix_table(report: Report) -> list[str]:
    ps = report.matrix["permission_state"]
    head = "| Role | " + " | ".join(md_escape(s) for s in ps["states"]) + " | Open |"
    sep = "|---" * (len(ps["states"]) + 1) + "|---:|"
    rows = [head, sep]
    for role, cells in zip(ps["roles"], ps["cells"], strict=True):
        n_open = sum(1 for v in cells if v != "deny")
        rows.append(f"| **{md_escape(role)}** | " + " | ".join(PERM_WORDS.get(v, v) for v in cells) + f" | {n_open} |")
    note = " No states were found in the story or code, so three generic ones are shown." if ps["states_inferred"] else ""
    intro = (
        f"Each cell answers: _{md_escape(ps['question'])}_ **Decide** means nobody has said yet, "
        f"_Allow?_ means probably allowed (confirm it), _Deny_ means expected to be blocked.{note}"
    )
    return [intro, "", *rows]


def _field_table(report: Report) -> list[str]:
    fb = report.matrix["field_boundary"]
    if not fb["rows"]:
        return []
    open_ids = {c.id for c in report.cases}
    cols = [c for c in fb["columns"] if any(r["cells"][c] for r in fb["rows"])]
    out = ["| Field | " + " | ".join(cols) + " |", "|---" * (len(cols) + 1) + "|"]
    for r in fb["rows"]:
        cells = []
        for col in cols:
            ids = r["cells"][col]
            cells.append(" ".join(f"`{i}`" if i in open_ids else f"~~{i}~~" for i in ids) or "·")
        out.append(f"| **{md_escape(r['field'])}** ({r['type'].replace('_', ' ')}) | " + " | ".join(cells) + " |")
    return ["Case IDs per field and boundary class. Struck-through IDs are already covered.", "", *out]


def _decision_list(report: Report) -> list[tuple[str, list[str]]]:
    seen: dict[str, list[str]] = {}
    for c in report.cases:
        if c.needs_decision and c.question:
            seen.setdefault(c.question, []).append(c.id)
    return list(seen.items())


def to_markdown(report: Report) -> str:
    m = report.model
    out = [
        f"# {headline(report)}",
        "",
        f"**{md_escape(m.title)}**. {md_escape(context_sentence(report))}",
        "",
        *_figures_table(report),
        "",
    ]
    for w in report.warnings:
        out += [f"> Warning: {md_escape(w)}", ""]
    out += ["## Where the risk sits", "", "Forgotten edge cases by likelihood and impact. Bold cells are high risk.", "", *risk_matrix_table(report), ""]
    decisions = _decision_list(report)
    if decisions:
        out += [f"## Product decisions to make ({len(decisions)})", ""]
        out += [f"- [ ] {md_escape(q)} " + " ".join(f"`{i}`" for i in ids) for q, ids in decisions]
        out.append("")
    out += ["## Who can do what, in which state", "", *_matrix_table(report), ""]
    fields = _field_table(report)
    if fields:
        out += ["## Data boundaries per field", "", *fields, ""]
    out += ["## Edge-case checklist", ""]
    for cat, cases in by_category(report.cases):
        high = sum(1 for c in cases if c.risk_label == "high")
        out += [f"### {label(cat)} ({len(cases)}, {high} high)", ""]
        for c in cases:
            out += _case_line(c)
        out.append("")
    if report.covered:
        out += [f"## Already covered by {md_escape(report.feature_file)} ({len(report.covered)})", ""]
        for c in report.covered:
            out.append(f"- [x] {md_escape(c.title)} `{c.id}`, covered by {code_span(c.covered_by)}")
        out.append("")
    out += ["## What edge-oracle read in the story", "", *_model_table(report), ""]
    lockup = f"<sub>**edge-oracle** v{__version__}. Part of the PM tools family. [{REPO_SHORT}]({REPO_URL}). Generated locally and deterministically.</sub>"
    out += ["---", "", lockup, ""]
    return "\n".join(out)


def to_comment(report: Report, top: int = 10) -> str:
    """Compact Markdown for GitHub/Jira/Linear comments: finding, risk matrix, top cases, the rest folded."""
    m = report.model
    s = report.stats
    cov = f", {s['covered']} already covered by `{md_escape(report.feature_file)}`" if report.feature_file else ""
    out = [
        f"### {headline(report)}",
        "",
        f"**{md_escape(m.title)}**: {s['high']} high, {s['medium']} medium and {s['low']} low risk{cov}.",
        "",
        *risk_matrix_table(report),
        "",
    ]
    shown = report.cases[:top]
    if shown:
        out += [f"**Top {len(shown)} to add to the acceptance criteria**", ""]
        out += [f"- [ ] **{_risk(c)}** {md_escape(c.title)} `{c.id}`" for c in shown]
    rest = report.cases[top:]
    if rest:
        out += ["", f"<details><summary>{len(rest)} more edge cases</summary>", ""]
        out += [f"- [ ] **{_risk(c)}** {md_escape(c.title)} `{c.id}`" for c in rest]
        out += ["", "</details>"]
    decisions = _decision_list(report)
    if decisions:
        out += ["", f"<details><summary>{len(decisions)} product decisions to make</summary>", ""]
        out += [f"- [ ] {md_escape(q)}" for q, _ in decisions]
        out += ["", "</details>"]
    hint = "" if report.feature_file else " Add a `.feature` file to see what is already covered."
    out += ["", f"<sub>**edge-oracle** v{__version__}, generated deterministically. [{REPO_SHORT}]({REPO_URL}).{hint}</sub>", ""]
    return "\n".join(out)
