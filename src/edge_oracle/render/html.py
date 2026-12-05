"""Self-contained HTML report (no JS, no external assets, strict CSP).

Layout follows the PM tools family skeleton: a caution-yellow band with the
finding, the likelihood x impact risk matrix as the picture, then plain tables.
"""

from __future__ import annotations

from html import escape

from edge_oracle import __version__
from edge_oracle.models import EdgeCase, Report
from edge_oracle.render.card import to_badge, to_svg
from edge_oracle.render.common import REPO_URL, by_category, context_sentence, headline, label, limits_text, open_cells
from edge_oracle.render.theme import (
    FAMILY_LINE,
    IMPACT_WORDS,
    LIKELIHOOD_WORDS,
    REPO_SHORT,
    RISK_WORDS,
    cell_risk,
    dot_positions,
    font_face_css,
    risk_grid,
)

from .presentation import enhance_report

CSP = "default-src 'none'; style-src 'unsafe-inline'; img-src data:; font-src data:"

RISK_CLASS = {"high": "hi", "medium": "me", "low": "lo"}
PERM_WORDS = {"decide": "Decide", "allow?": "Allow?", "deny": "Deny"}
PERM_CLASS = {"decide": "decide", "allow?": "allow", "deny": "deny"}

CSS = """
:root{color-scheme:light;--paper:#fff;--ink:#111;--ink2:#555;--rule:#e4e4e4;--tint:#fafafa;--y:#ffcc00;--on-y:#111;
--hi-bg:#111;--hi-fg:#ffcc00;--me-bg:#ffcc00;--me-fg:#111;--me-line:#111;--lo-bg:#f1f1f1;--lo-fg:#555;--link:#111;
--sans:"Schibsted Grotesk",ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;
--mono:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;--gut:max(5vw,16px)}
:root[data-theme=dark]{color-scheme:dark;--paper:#121212;--ink:#f2f2f2;--ink2:#a8a8a8;--rule:#2e2e2e;--tint:#181818;
--hi-bg:#ffcc00;--hi-fg:#111;--me-bg:#4a3c00;--me-fg:#ffcc00;--me-line:#ffcc00;--lo-bg:#242424;--lo-fg:#cfcfcf;--link:#f2f2f2}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){color-scheme:dark;--paper:#121212;--ink:#f2f2f2;--ink2:#a8a8a8;--rule:#2e2e2e;--tint:#181818;
--hi-bg:#ffcc00;--hi-fg:#111;--me-bg:#4a3c00;--me-fg:#ffcc00;--me-line:#ffcc00;--lo-bg:#242424;--lo-fg:#cfcfcf;--link:#f2f2f2}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font:400 16px/1.55 var(--sans);font-feature-settings:"tnum" 0}
a{color:var(--link);text-underline-offset:3px;text-decoration-thickness:1px}
a:hover{text-decoration-thickness:2px}
a:focus-visible,summary:focus-visible{outline:3px solid var(--ink);outline-offset:2px}
code,.mono{font-family:var(--mono);font-size:13px;overflow-wrap:anywhere}
.wrap{max-width:calc(1120px + 2 * var(--gut));margin:0 auto;padding:0 var(--gut)}
.wrap>*,.grid>*{min-width:0}
.num,td.n,th.n{font-variant-numeric:tabular-nums}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}

/* band: the hazard sign */
.band{background:var(--y);color:var(--on-y)}
.stripes{height:24px;background:repeating-linear-gradient(-45deg,#111 0 18px,var(--y) 18px 36px);border-bottom:3px solid #111}
.band-in{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:32px 48px;align-items:end;padding-top:40px;padding-bottom:40px}
.meta{margin:0 0 8px;font-size:16px}
.meta b{font-weight:700}
h1{margin:0;font-size:52px;line-height:1.05;font-weight:800;letter-spacing:-.02em;max-width:24ch}
.lede{margin:16px 0 0;max-width:70ch}
.warn{margin:8px 0 0;font-size:13px}
.figs{display:flex;flex-wrap:wrap;gap:16px 0;margin:32px 0 0;padding:0;list-style:none}
.figs li{display:flex;flex-direction:column;padding:0 32px 0 24px;border-left:1px solid rgba(17,17,17,.4)}
.figs li:first-child{padding-left:0;border-left:0}
.figs b{font-size:52px;line-height:1;font-weight:800;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.figs span{font-size:16px;margin-top:8px}
.sign{margin:0;text-align:center;font-weight:700}
.sign svg{display:block;width:184px;height:auto}
.sign figcaption{margin-top:4px}

/* picture */
.picture{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:48px;padding-top:40px;padding-bottom:16px}
h2{font-size:24px;line-height:1.25;font-weight:700;margin:0 0 8px;letter-spacing:-.01em}
.sub{color:var(--ink2);margin:0 0 16px;max-width:70ch}
.legend{display:flex;flex-wrap:wrap;gap:8px 20px;margin:0 0 16px;padding:0;list-style:none;font-size:13px;color:var(--ink2)}
.legend li{display:flex;align-items:center;gap:8px}
.sw{display:inline-block;width:14px;height:14px;flex:none}
.sw.hi{background:var(--hi-bg)}
.sw.me{background:var(--me-bg);box-shadow:inset 0 0 0 1px var(--me-line)}.sw.lo{background:var(--lo-bg);box-shadow:inset 0 0 0 1px var(--ink2)}
table.rm{width:100%;border-collapse:separate;border-spacing:6px;margin:0 -6px;table-layout:fixed}
.rm th{font-weight:400;text-align:left;font-size:16px}
.rm thead th{font-weight:700;padding:0 0 4px}
.rm col.lab{width:96px}.rm tbody th{padding-right:8px}
.rm tfoot th{text-align:center;padding-top:4px}
.rm tfoot td{height:auto;padding:0}
.rm tfoot .axis{text-align:right;font-weight:700;padding-top:0}
.rm td{height:104px;padding:10px 12px;vertical-align:top}
.rm td b{display:block;font-size:24px;line-height:1;font-weight:800;font-variant-numeric:tabular-nums}
.rm td span{display:block;font-size:13px;margin-top:4px}
.rm td svg{display:block;width:100%;max-width:200px;height:auto;margin-top:8px}
.rm td.hi{background:var(--hi-bg);color:var(--hi-fg)}
.rm td.me{background:var(--me-bg);color:var(--me-fg);box-shadow:inset 0 0 0 1px var(--me-line)}
.rm td.lo{background:var(--lo-bg);color:var(--lo-fg)}
.cats ol{list-style:none;margin:0;padding:0}
.cats li{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 12px;padding:8px 0;border-top:1px solid var(--rule)}
.cats li:last-child{border-bottom:1px solid var(--rule)}
.cats .bar{grid-column:1/-1;display:flex;height:10px}
.cats .bar i{display:block;height:100%}
.bar .hi{background:var(--hi-bg)}
.bar .me{background:var(--me-bg);box-shadow:inset 0 0 0 1px var(--me-line)}.bar .lo{background:var(--lo-bg);box-shadow:inset 0 0 0 1px var(--ink2)}

/* details */
section.part{padding-top:48px}
section.part>h2{padding-top:24px;border-top:2px solid var(--ink)}
.tw{position:relative;overflow-x:auto;-webkit-overflow-scrolling:touch;margin:0 0 8px}
table.t{width:100%;border-collapse:collapse}
.t th,.t td{text-align:left;vertical-align:top;padding:10px 16px 10px 0;border-bottom:1px solid var(--rule)}
.t thead th{font-size:13px;font-weight:700;color:var(--ink2);border-bottom:1px solid var(--ink)}
.t td.n,.t th.n{text-align:right;padding-right:0}
.t tbody th{font-weight:700}
.t .id{white-space:nowrap}
table.pg{border-collapse:separate;border-spacing:3px;margin:0 -3px;min-width:100%}
.pg th,.pg td{padding:10px 12px;font-size:13px;text-align:left;white-space:nowrap}
.pg thead th{font-weight:700;color:var(--ink2);vertical-align:bottom}
.pg tbody th{font-size:16px;font-weight:700;position:sticky;left:0;background:var(--paper);z-index:1}
.pg td{min-width:84px;font-weight:700}
.pg td.decide{background:var(--y);color:#111}
.pg td.allow{background:var(--paper);color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink2);font-weight:400}
.pg td.deny{color:var(--ink2);font-weight:400;background:repeating-linear-gradient(-45deg,var(--rule) 0 2px,transparent 2px 8px)}
.pg td.n,.pg th.n{text-align:right;background:none;box-shadow:none;font-size:16px}
.pg td.n{min-width:0}.pg thead th.n{font-size:13px}
.keys{display:flex;flex-wrap:wrap;gap:8px 24px;margin:0 0 16px;padding:0;list-style:none;font-size:13px;color:var(--ink2)}
.keys li{display:flex;align-items:center;gap:8px}
.keys .k{display:inline-block;padding:2px 8px;font-weight:700;color:var(--ink)}
.keys .k.decide{background:var(--y);color:#111}.keys .k.allow{box-shadow:inset 0 0 0 1px var(--ink2);font-weight:400}
.keys .k.deny{font-weight:400;background:repeating-linear-gradient(-45deg,var(--rule) 0 2px,transparent 2px 8px)}
table.fb{border-collapse:separate;border-spacing:3px;margin:0 -3px;min-width:100%}
.fb th,.fb td{padding:8px 10px;text-align:left;vertical-align:top}
.fb thead th{font-size:13px;font-weight:700;color:var(--ink2);vertical-align:bottom;white-space:nowrap}
.fb tbody th{min-width:180px;position:sticky;left:0;background:var(--paper);z-index:1}
.fb tbody th b{display:block}
.fb tbody th span{display:block;font-size:13px;font-weight:400;color:var(--ink2)}
.fb td{min-width:76px}
.fb td b{display:block;font-size:16px;font-weight:800;font-variant-numeric:tabular-nums}
.fb td a{display:block;font-family:var(--mono);font-size:13px;color:inherit;white-space:nowrap}
.fb td s{display:block;font-family:var(--mono);font-size:13px;opacity:.75;white-space:nowrap}
.fb td.hi{background:var(--hi-bg);color:var(--hi-fg)}
.fb td.me{background:var(--me-bg);color:var(--me-fg);box-shadow:inset 0 0 0 1px var(--me-line)}
.fb td.lo{background:var(--lo-bg);color:var(--lo-fg)}
.fb td.done{box-shadow:inset 0 0 0 1px var(--rule);color:var(--ink2)}
.fb td.none{color:var(--ink2);text-align:center;box-shadow:inset 0 0 0 1px var(--rule)}
details.cat{border-bottom:1px solid var(--rule)}
details.cat>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:16px;min-height:56px;padding:8px 0}
details.cat>summary::-webkit-details-marker{display:none}
summary h3{margin:0;font-size:16px;font-weight:700;flex:1}
summary .c{color:var(--ink2);font-size:13px}
summary .tog{font-size:13px;font-weight:700;padding:4px 10px;box-shadow:inset 0 0 0 1px var(--ink2)}
summary:hover .tog{box-shadow:inset 0 0 0 2px var(--ink)}
details[open] .tog::after{content:"Hide"}details:not([open]) .tog::after{content:"Show"}
.case{display:grid;grid-template-columns:112px minmax(0,1fr);gap:4px 16px;padding:16px 0;border-top:1px solid var(--rule)}
.case-risk{display:flex;align-items:center;gap:8px;font-size:13px;font-weight:700;height:24px}
.case-risk .num{font-weight:400;color:var(--ink2)}
.case h4{margin:0 0 6px;font-size:16px;line-height:1.4;font-weight:700}
.case h4 .id{font-weight:400;color:var(--ink2);margin-right:8px}
.case .llm{font-weight:400;color:var(--ink2);font-size:13px}
.gwt{display:grid;grid-template-columns:64px minmax(0,1fr);gap:4px 12px;margin:0;max-width:84ch}
.gwt dt{color:var(--ink2);font-size:13px;font-weight:700;padding-top:2px}
.gwt dd.x{padding-top:4px}
.gwt dd{margin:0}
.case code{background:var(--tint);box-shadow:inset 0 0 0 1px var(--rule);padding:1px 6px;margin:0 4px 4px 0;display:inline-block}
.gwt dd.q{font-weight:700}
.covered li{padding:6px 0}
.share{display:grid;grid-template-columns:minmax(0,7fr) minmax(0,5fr);gap:32px;align-items:start}
.share svg{display:block;width:100%;height:auto;box-shadow:0 0 0 1px var(--rule)}
.share pre{margin:0;padding:12px;background:var(--tint);box-shadow:inset 0 0 0 1px var(--rule);white-space:pre-wrap;overflow-wrap:anywhere}
.share p{margin:0 0 8px;color:var(--ink2)}
.lockup{display:flex;flex-wrap:wrap;gap:4px 16px;align-items:baseline;font-size:13px;
padding-top:48px;padding-bottom:12px;margin-top:64px;border-top:1px solid var(--rule)}
.lockup b{font-size:13px}
.note{font-size:13px;color:var(--ink2);padding-bottom:48px;margin:0}

@media (max-width:900px){
.picture,.share{grid-template-columns:minmax(0,1fr);gap:32px}
.figs{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.figs li,.figs li:first-child{padding:0 0 0 12px;border-left:1px solid rgba(17,17,17,.4)}
}
@media (max-width:640px){
.band-in{grid-template-columns:minmax(0,1fr);padding-top:28px;padding-bottom:28px}
h1{font-size:44px}
.figs b{font-size:44px}
.sign{display:flex;align-items:center;gap:16px;text-align:left}
.sign svg{width:120px}
.rm col.lab{width:72px}.rm tbody th{font-size:13px}
.rm td{height:96px;padding:8px}
.rm td span{display:none}
.case{grid-template-columns:minmax(0,1fr)}
.fb tbody th{min-width:132px}
.gwt{grid-template-columns:60px minmax(0,1fr);gap:2px 8px}
}
@media print{.stripes{print-color-adjust:exact;-webkit-print-color-adjust:exact}.band,.rm td,.pg td,.fb td{print-color-adjust:exact;-webkit-print-color-adjust:exact}}
"""


def _e(text: object) -> str:
    return escape(str(text), quote=True)


def _plural(n: int, one: str, many: str | None = None) -> str:
    return one if n == 1 else (many or one + "s")


# ------------------------------------------------------------------ band


def _sign(n: int) -> str:
    """A caution triangle carrying the high-risk count (the hazard sign)."""
    size = 64 if n < 100 else 46
    return (
        '<svg viewBox="0 0 216 192" aria-hidden="true">'
        '<path d="M108 14 L204 180 L12 180 Z" fill="#ffcc00" stroke="#111" stroke-width="14" stroke-linejoin="round"/>'
        f'<text x="108" y="158" text-anchor="middle" font-size="{size}" font-weight="900" fill="#111" '
        f'style="font-family:var(--sans);font-variant-numeric:tabular-nums;letter-spacing:-2px">{n}</text></svg>'
    )


def _figures(report: Report) -> str:
    s = report.stats
    figs = [
        (s["medium"], "medium risk"),
        (s["decisions"], _plural(s["decisions"], "product decision")),
        (open_cells(report), "role and state cells to decide"),
        (s["covered"], "already covered") if report.feature_file else (s["low"], "low risk"),
    ]
    return "".join(f"<li><b>{n}</b><span>{_e(lab)}</span></li>" for n, lab in figs)


def _band(report: Report) -> str:
    m = report.model
    s = report.stats
    warn = "".join(f"<p class='warn'>Warning: {_e(w)}</p>" for w in report.warnings)
    return f"""<header class="band">
<div class="stripes" aria-hidden="true"></div>
<div class="wrap band-in">
<div>
<p class="meta">Edge-case report for <b>{_e(m.title)}</b></p>
<h1>{_e(headline(report))}</h1>
<p class="lede">{_e(context_sentence(report))}</p>{warn}
<ul class="figs">{_figures(report)}</ul>
</div>
<figure class="sign">{_sign(s["high"])}<figcaption>{s["high"]} high risk</figcaption></figure>
</div>
</header>"""


# ---------------------------------------------------------------- picture


def _dots_svg(n: int, cls: str) -> str:
    pts, r = dot_positions(n, 0, 0, 160, 44, max_pitch=14)
    circles = "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y in pts)
    return f'<svg viewBox="0 0 160 44" preserveAspectRatio="xMinYMax meet" aria-hidden="true" fill="currentColor">{circles}</svg>'


def _risk_matrix(report: Report) -> str:
    grid = risk_grid(report.cases)
    rows = []
    for li in (3, 2, 1):
        tds = []
        for im in (1, 2, 3):
            cases = grid[(li, im)]
            risk = cell_risk(li, im)
            cls = RISK_CLASS[risk]
            ids = ", ".join(c.id for c in cases)
            tip = f"{len(cases)} {_plural(len(cases), 'case')}" + (f": {ids}" if ids else "")
            tds.append(f'<td class="{cls}" title="{_e(tip)}"><b>{len(cases)}</b><span>{RISK_WORDS[risk]} risk</span>{_dots_svg(len(cases), cls)}</td>')
        rows.append(f'<tr><th scope="row">{LIKELIHOOD_WORDS[li]}</th>{"".join(tds)}</tr>')
    foot = "".join(f'<th scope="col">{IMPACT_WORDS[im]}</th>' for im in (1, 2, 3))
    return (
        '<table class="rm"><caption class="sr">Forgotten edge cases by likelihood (rows) and impact (columns)</caption>'
        '<colgroup><col class="lab"><col><col><col></colgroup>'
        '<thead><tr><th colspan="4">Likelihood</th></tr></thead>'
        f"<tbody>{''.join(rows)}</tbody>"
        f'<tfoot><tr><td></td>{foot}</tr><tr><td></td><td colspan="3" class="axis">Impact</td></tr></tfoot></table>'
    )


def _category_bars(report: Report) -> str:
    groups = sorted(by_category(report.cases), key=lambda g: -len(g[1]))
    if not groups:
        return "<p class='sub'>No forgotten edge cases.</p>"
    top = max(len(c) for _, c in groups)
    items = []
    for cat, cases in groups:
        segs = []
        for risk in ("high", "medium", "low"):
            k = sum(1 for c in cases if c.risk_label == risk)
            if k:
                segs.append(f'<i class="{RISK_CLASS[risk]}" style="width:{100 * k / top:.2f}%"></i>')
        high = sum(1 for c in cases if c.risk_label == "high")
        items.append(
            f'<li><span>{_e(label(cat))}</span><span class="num" title="{high} high risk">{len(cases)}</span>'
            f'<span class="bar" aria-hidden="true">{"".join(segs)}</span></li>'
        )
    return f"<ol>{''.join(items)}</ol>"


def _picture(report: Report) -> str:
    legend = "".join(f'<li><i class="sw {RISK_CLASS[r]}"></i>{RISK_WORDS[r]} risk</li>' for r in ("high", "medium", "low"))
    return f"""<section class="wrap picture" aria-label="Risk overview">
<div>
<h2>Where the risk sits</h2>
<p class="sub">One dot per forgotten edge case. Risk is likelihood times impact.</p>
<ul class="legend">{legend}</ul>
{_risk_matrix(report)}
</div>
<div class="cats">
<h2>By category</h2>
<p class="sub">Forgotten cases per category, split by risk.</p>
{_category_bars(report)}
</div>
</section>"""


# ---------------------------------------------------------------- details


def _id_link(case_id: str) -> str:
    return f'<a class="mono" href="#{_e(case_id)}">{_e(case_id)}</a>'


def _decisions(report: Report) -> str:
    seen: dict[str, list[str]] = {}
    for c in report.cases:
        if c.needs_decision and c.question:
            seen.setdefault(c.question, []).append(c.id)
    if not seen:
        return ""
    rows = "".join(f"<tr><td>{_e(q)}</td><td class='n id'>{' '.join(_id_link(i) for i in ids)}</td></tr>" for q, ids in seen.items())
    return f"""<section class="wrap part" id="decisions">
<h2>{len(seen)} product {_plural(len(seen), "decision")} to make</h2>
<p class="sub">Nobody has answered these yet. Answer them before development starts and the matching edge cases become acceptance criteria.</p>
<div class="tw"><table class="t"><thead><tr><th>Question</th><th class="n">Case</th></tr></thead><tbody>{rows}</tbody></table></div>
</section>"""


def _perm_matrix(report: Report) -> str:
    ps = report.matrix["permission_state"]
    head = "".join(f"<th scope='col'>{_e(s)}</th>" for s in ps["states"])
    rows = []
    for role, cells in zip(ps["roles"], ps["cells"], strict=True):
        tds = "".join(f"<td class='{PERM_CLASS.get(v, 'decide')}'>{_e(PERM_WORDS.get(v, v))}</td>" for v in cells)
        n_open = sum(1 for v in cells if v != "deny")
        rows.append(f"<tr><th scope='row'>{_e(role)}</th>{tds}<td class='n'>{n_open}</td></tr>")
    note = " No states were found in the story or code, so three generic ones are shown." if ps["states_inferred"] else ""
    keys = (
        "<ul class='keys'><li><span class='k decide'>Decide</span>nobody has said yet</li>"
        "<li><span class='k allow'>Allow?</span>probably allowed, confirm it</li>"
        "<li><span class='k deny'>Deny</span>expected to be blocked</li></ul>"
    )
    return f"""<section class="wrap part" id="permissions">
<h2>Who can do what, in which state</h2>
<p class="sub">Each cell answers: {_e(ps["question"])} {open_cells(report)} cells still need an answer.{_e(note)}</p>
{keys}
<div class="tw"><table class="pg"><thead><tr><th scope="col">Role</th>{head}<th scope="col" class="n">Open</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
</section>"""


def _field_matrix(report: Report) -> str:
    fb = report.matrix["field_boundary"]
    intro = '<section class="wrap part" id="fields"><h2>Data boundaries per field</h2>'
    if not fb["rows"]:
        return intro + "<p class='sub'>No data fields were detected in the story.</p></section>"
    risk_of = {c.id: c.risk_label for c in report.cases}
    covered = {c.id for c in report.covered}
    order = {"high": 2, "medium": 1, "low": 0}
    cols = [c for c in fb["columns"] if any(r["cells"][c] for r in fb["rows"])]
    head = "".join(f"<th scope='col'>{_e(c)}</th>" for c in cols)
    rows = []
    for r in fb["rows"]:
        lim = limits_text(r["limits"])
        meta = _e(r["type"].replace("_", " ")) + (f", {_e(lim)}" if lim else "")
        tds = []
        for col in cols:
            ids = r["cells"][col]
            if not ids:
                tds.append("<td class='none'><span class='sr'>none</span><span aria-hidden='true'>&#8211;</span></td>")
                continue
            open_ids = [i for i in ids if i in risk_of]
            links = "".join(f"<a href='#{_e(i)}'>{_e(i)}</a>" if i in risk_of else f"<s title='already covered'>{_e(i)}</s>" for i in ids if i in risk_of or i in covered)
            if open_ids:
                worst = max((risk_of[i] for i in open_ids), key=lambda x: order[x])
                tds.append(f"<td class='{RISK_CLASS[worst]}'><b>{len(open_ids)}</b>{links}</td>")
            else:
                tds.append(f"<td class='done'><b>0</b>{links}</td>")
        rows.append(f"<tr><th scope='row'><b>{_e(r['field'])}</b><span>{meta}</span></th>{''.join(tds)}</tr>")
    return (
        intro + "<p class='sub'>Forgotten edge cases per field and boundary class. The number is the count still open; "
        "the shade is the highest risk among them; struck-through IDs are already covered.</p>"
        f"<div class='tw'><table class='fb'><thead><tr><th scope='col'>Field</th>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table></div></section>"
    )


def _case(c: EdgeCase) -> str:
    cls = RISK_CLASS[c.risk_label]
    llm = " <span class='llm'>LLM-suggested</span>" if c.source == "llm" else ""
    parts = [
        f"<article class='case' id='{_e(c.id)}'>",
        f"<div class='case-risk'><i class='sw {cls}'></i>{RISK_WORDS[c.risk_label]}<span class='num'>{c.risk}</span></div>",
        f"<div><h4><span class='id mono'>{_e(c.id)}</span>{_e(c.title)}{llm}</h4>",
        f"<dl class='gwt'><dt>Given</dt><dd>{_e(c.given)}</dd><dt>When</dt><dd>{_e(c.when)}</dd><dt>Then</dt><dd>{_e(c.then)}</dd>",
    ]
    if c.examples:
        parts.append("<dt>Try</dt><dd class='x'>" + "".join(f"<code>{_e(e)}</code>" for e in c.examples) + "</dd>")
    if c.needs_decision and c.question:
        parts.append(f"<dt>Decide</dt><dd class='q'>{_e(c.question)}</dd>")
    if c.evidence:
        parts.append("<dt>Evidence</dt><dd class='x'>" + "".join(f"<code>{_e(e)}</code>" for e in c.evidence) + "</dd>")
    parts.append("</dl></div></article>")
    return "".join(parts)


def _cases(report: Report) -> str:
    groups = []
    for cat, cases in by_category(report.cases):
        high = sum(1 for c in cases if c.risk_label == "high")
        groups.append(
            f"<details class='cat' open><summary><h3>{_e(label(cat))}</h3>"
            f"<span class='c num'>{len(cases)} {_plural(len(cases), 'case')}, {high} high risk</span><span class='tog' aria-hidden='true'></span></summary>"
            f"{''.join(_case(c) for c in cases)}</details>"
        )
    if not groups:
        return ""
    return f"""<section class="wrap part" id="cases">
<h2>All {report.forgotten} forgotten edge cases</h2>
<p class="sub">Grouped by category, highest risk first. Each one is ready to paste as an acceptance criterion.</p>
{"".join(groups)}
</section>"""


def _covered(report: Report) -> str:
    if not report.covered:
        return ""
    rows = "".join(f"<tr><td class='id mono'>{_e(c.id)}</td><td>{_e(c.title)}</td><td class='mono'>{_e(c.covered_by)}</td></tr>" for c in report.covered)
    return f"""<section class="wrap part" id="covered">
<h2>{len(report.covered)} already covered by {_e(report.feature_file)}</h2>
<div class="tw"><table class="t"><thead><tr><th>Case</th><th>Edge case</th><th>Covered by</th></tr></thead><tbody>{rows}</tbody></table></div>
</section>"""


def _model(report: Report) -> str:
    m = report.model
    fields = ", ".join(f"{f.name} ({f.type.replace('_', ' ')})" for f in m.fields) or "none detected"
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
    body = "".join(f"<tr><th scope='row'>{_e(k)}</th><td>{_e(v)}</td></tr>" for k, v in rows)
    return f"""<section class="wrap part" id="model">
<h2>What edge-oracle read in the story</h2>
<p class="sub">The deterministic extractor's model. If something is missing here, name it in the story and run again.</p>
<div class="tw"><table class="t">{body}</table></div>
</section>"""


def _share(report: Report) -> str:
    return f"""<section class="wrap part" id="share">
<h2>Share it</h2>
<div class="share"><div>{to_svg(report, embed_fonts=False)}</div>
<div><p>README badge</p><pre><code>{_e(to_badge(report).strip())}</code></pre></div></div>
</section>"""


@enhance_report
def to_html(report: Report) -> str:
    m = report.model
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta name="color-scheme" content="light dark">
<title>{_e(headline(report))}: {_e(m.title)}</title>
<style>{font_face_css()}{CSS}</style>
</head>
<body>
{_band(report)}
<main>
{_picture(report)}
{_decisions(report)}
{_perm_matrix(report)}
{_field_matrix(report)}
{_cases(report)}
{_covered(report)}
{_model(report)}
{_share(report)}
</main>
<footer class="wrap">
<div class="lockup"><b>edge-oracle</b><span>{FAMILY_LINE}</span><a href="{REPO_URL}">{REPO_SHORT}</a></div>
<p class="note">Generated locally and deterministically by edge-oracle v{_e(__version__)}: same input, same output. No data left your machine.</p>
</footer>
</body>
</html>
"""
