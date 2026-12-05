"""Self-contained HTML report (no JS, no external assets, strict CSP)."""

from __future__ import annotations

from html import escape

from edge_oracle import __version__
from edge_oracle.models import EdgeCase, Report
from edge_oracle.render.card import to_badge, to_svg
from edge_oracle.render.common import REPO_URL, by_category, headline, label, subline

CSP = "default-src 'none'; style-src 'unsafe-inline'; img-src data:"

CSS = """
:root{--bg:#0b1020;--panel:#121a33;--ink:#e5e7eb;--muted:#94a3b8;--line:#24304f;--hi:#f97316;--med:#facc15;--lo:#34d399}
*{box-sizing:border-box}body{margin:0;font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;background:var(--bg);color:var(--ink)}
main{max-width:1100px;margin:0 auto;padding:32px 20px 64px}h1{font-size:40px;margin:0 0 4px}h1 b{color:var(--hi)}
h2{margin:36px 0 12px;font-size:22px;border-bottom:1px solid var(--line);padding-bottom:6px}.muted{color:var(--muted)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:20px 0}
.stat{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px}.stat b{display:block;font-size:28px}
table{width:100%;border-collapse:collapse;background:var(--panel);border-radius:10px;overflow:hidden;margin:8px 0}
th,td{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}th{color:var(--muted);font-weight:600}
td.deny{color:#fca5a5}td.allow{color:#86efac}td.decide{color:var(--med);font-weight:600}td.n{text-align:center}
.pill{display:inline-block;border-radius:999px;padding:1px 9px;font-size:12px;font-weight:700;color:#0b1020}
.high{background:var(--hi)}.medium{background:var(--med)}.low{background:var(--lo)}
details{background:var(--panel);border:1px solid var(--line);border-radius:10px;margin:10px 0;padding:6px 14px}
summary{cursor:pointer;font-weight:700;padding:6px 0}.case{border-top:1px solid var(--line);padding:10px 0}
.case h3{font-size:15px;margin:0 0 4px}.gwt{color:#cbd5e1;margin:2px 0}.gwt b{color:var(--muted);font-weight:600}
code{background:#0b1226;border:1px solid var(--line);border-radius:5px;padding:0 5px;font-size:13px;word-break:break-word}
.card svg{width:100%;height:auto;border-radius:14px;margin-top:16px}footer{margin-top:40px;color:var(--muted);font-size:13px}
a{color:#93c5fd}
"""


def _e(text: object) -> str:
    return escape(str(text), quote=True)


def _case(c: EdgeCase) -> str:
    tags = f'<span class="pill {c.risk_label}">{_e(c.risk_label.upper())} {c.risk}</span>'
    extra = " <em class='muted'>(LLM-suggested)</em>" if c.source == "llm" else ""
    ex = ""
    if c.examples:
        ex = "<p class='gwt'><b>Examples</b> " + " ".join(f"<code>{_e(e)}</code>" for e in c.examples) + "</p>"
    ev = ""
    if c.evidence:
        ev = "<p class='gwt muted'><b>Evidence</b> " + _e("; ".join(c.evidence)) + "</p>"
    q = f"<p class='gwt'><b>Decision</b> {_e(c.question)}</p>" if c.needs_decision and c.question else ""
    return (
        f"<div class='case'><h3>{tags} <code>{_e(c.id)}</code> {_e(c.title)}{extra}</h3>"
        f"<p class='gwt'><b>Given</b> {_e(c.given)}</p><p class='gwt'><b>When</b> {_e(c.when)}</p>"
        f"<p class='gwt'><b>Then</b> {_e(c.then)}</p>{ex}{q}{ev}</div>"
    )


def _perm_matrix(report: Report) -> str:
    ps = report.matrix["permission_state"]
    head = "".join(f"<th>{_e(s)}</th>" for s in ps["states"])
    rows = []
    for role, cells in zip(ps["roles"], ps["cells"], strict=True):
        tds = "".join(f"<td class='{'allow' if v == 'allow?' else v} n'>{_e(v)}</td>" for v in cells)
        rows.append(f"<tr><th>{_e(role)}</th>{tds}</tr>")
    note = " States were inferred (none found in story or code)." if ps["states_inferred"] else ""
    return (
        f"<p class='muted'>Each cell answers <em>{_e(ps['question'])}</em> "
        f"<b>decide</b> = nobody has said yet; <b>allow?</b> = probably, confirm; <b>deny</b> = expected to be blocked.{_e(note)}</p>"
        f"<table><tr><th>role \\ state</th>{head}</tr>{''.join(rows)}</table>"
    )


def _field_matrix(report: Report) -> str:
    fb = report.matrix["field_boundary"]
    if not fb["rows"]:
        return "<p class='muted'>No data fields detected in the story.</p>"
    cols = [c for c in fb["columns"] if any(r["cells"][c] for r in fb["rows"])]
    head = "".join(f"<th>{_e(c)}</th>" for c in cols)
    rows = []
    for r in fb["rows"]:
        lim = ", ".join(f"{k}={v:g}" for k, v in r["limits"].items())
        name = f"{_e(r['field'])} <span class='muted'>({_e(r['type'])}{', ' + _e(lim) if lim else ''})</span>"
        tds = "".join(f"<td class='n'>{_e(' '.join(r['cells'][c])) if r['cells'][c] else '·'}</td>" for c in cols)
        rows.append(f"<tr><td>{name}</td>{tds}</tr>")
    return f"<table><tr><th>field</th>{head}</tr>{''.join(rows)}</table>"


def to_html(report: Report) -> str:
    m = report.model
    s = report.stats
    model_rows = [
        ("Actor(s)", ", ".join(m.actors)),
        ("Roles", ", ".join(m.roles)),
        ("Main action", f"{m.action} {m.object}"),
        ("Verbs", ", ".join(m.verbs) or "-"),
        ("States", ", ".join(m.states) or "none detected"),
    ]
    model_html = "".join(f"<tr><th>{_e(k)}</th><td>{_e(v)}</td></tr>" for k, v in model_rows)
    groups = "".join(
        f"<details open><summary>{_e(label(cat))} ({len(cases)})</summary>{''.join(_case(c) for c in cases)}</details>" for cat, cases in by_category(report.cases)
    )
    decisions = list(dict.fromkeys(c.question for c in report.cases if c.needs_decision and c.question))
    dec_html = "".join(f"<li>{_e(q)}</li>" for q in decisions)
    covered = ""
    if report.covered:
        items = "".join(f"<li><code>{_e(c.id)}</code> {_e(c.title)} <span class='muted'>← {_e(c.covered_by)}</span></li>" for c in report.covered)
        covered = f"<h2>Already covered by {_e(report.feature_file)} ({len(report.covered)})</h2><ul>{items}</ul>"
    warn = "".join(f"<p class='muted'>Warning: {_e(w)}</p>" for w in report.warnings)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>{_e(headline(report))}: {_e(m.title)}</title>
<style>{CSS}</style>
</head>
<body><main>
<p class="muted">edge-oracle report · v{_e(__version__)}</p>
<h1>You forgot <b>{report.forgotten}</b> edge case{"s" if report.forgotten != 1 else ""}</h1>
<p class="muted">{_e(m.title)}: {_e(subline(report))}</p>
{warn}
<div class="grid">
<div class="stat"><b>{s["forgotten"]}</b>forgotten</div><div class="stat"><b>{s["high"]}</b>high risk</div>
<div class="stat"><b>{s["decisions"]}</b>product decisions</div><div class="stat"><b>{s["covered"]}</b>already covered</div>
<div class="stat"><b>{s["matrix_decisions"]}</b>role×state cells to decide</div>
</div>
<h2>Story model</h2><table>{model_html}</table>
<h2>Permission × state matrix</h2>{_perm_matrix(report)}
<h2>Data-boundary matrix</h2><p class="muted">Edge-case IDs per field and boundary class.</p>{_field_matrix(report)}
{"<h2>Product decisions needed</h2><ul>" + dec_html + "</ul>" if decisions else ""}
<h2>Edge cases by category</h2>{groups}
{covered}
<h2>Share</h2><div class="card">{to_svg(report)}</div>
<p class="muted">Badge snippet:</p><p><code>{_e(to_badge(report).strip())}</code></p>
<footer>Generated locally and deterministically by <a href="{REPO_URL}">edge-oracle</a>. Same input, same output. No data left your machine.</footer>
</main></body></html>
"""
