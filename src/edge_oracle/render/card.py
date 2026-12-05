"""Shareable 1200 x 630 SVG card (a hazard sign with the risk matrix) and README badge snippet."""

from __future__ import annotations

from html import escape
from urllib.parse import quote

from edge_oracle.models import Report
from edge_oracle.render.common import REPO_URL, headline
from edge_oracle.render.theme import (
    FAMILY_LINE,
    IMPACT_WORDS,
    INK,
    LIKELIHOOD_WORDS,
    LOW_FILL,
    PAPER,
    REPO_SHORT,
    SANS,
    YELLOW,
    cell_risk,
    dot_positions,
    fit_headline,
    fit_line,
    font_face_css,
    risk_grid,
)

W, H, M = 1200, 630, 64
STRIPE_H = 28
LEFT_W = 480  # left column: x 64..544
PLATE = (592, 100, 544, 432, 24)  # the matrix sign plate: x, y, w, h, padding (x 592..1136)

# Cell fills on the card (light-mode semantics: high = ink, medium = caution yellow, low = pale).
CELL_FILL = {"high": INK, "medium": YELLOW, "low": LOW_FILL}
CELL_INK = {"high": YELLOW, "medium": INK, "low": INK}


def _e(text: object) -> str:
    return escape(str(text), quote=True)


def _figures(report: Report) -> list[tuple[int, str]]:
    s = report.stats
    figs = [(s["high"], "high risk"), (s["decisions"], "decisions")]
    if report.feature_file:
        figs.append((s["covered"], "already covered"))
    else:
        figs.append((s["matrix_decisions"], "access rules open"))
    return figs


def _matrix(report: Report) -> str:
    """The likelihood x impact grid on a white sign plate, one dot per forgotten edge case."""
    grid = risk_grid(report.cases)
    px, py, pw, ph, pad = PLATE
    label_w, gap = 92, 8
    x0 = px + pad + label_w
    cw = (px + pw - pad - x0 - 2 * gap) / 3
    y0, ch = py + 60, 90
    out = [
        f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>',
        f'<text x="{px + pad}" y="{py + pad + 18}" font-size="20" font-weight="700" fill="{INK}">Likelihood</text>',
    ]
    for row, li in enumerate((3, 2, 1)):
        y = y0 + row * (ch + gap)
        out.append(f'<text x="{px + pad}" y="{y + ch / 2 + 7:.0f}" font-size="20" fill="{INK}">{LIKELIHOOD_WORDS[li]}</text>')
        for col, im in enumerate((1, 2, 3)):
            x = x0 + col * (cw + gap)
            risk = cell_risk(li, im)
            cases = grid[(li, im)]
            fill, ink = CELL_FILL[risk], CELL_INK[risk]
            stroke = f' stroke="{INK}" stroke-width="1.5"' if risk == "medium" else ""
            out.append(f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" fill="{fill}"{stroke}/>')
            out.append(f'<text x="{x + 12:.1f}" y="{y + 30}" font-size="24" font-weight="800" fill="{ink}">{len(cases)}</text>')
            pts, r = dot_positions(len(cases), x + 10, y + 40, cw - 20, ch - 48, max_pitch=12)
            out.extend(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{ink}"/>' for cx, cy in pts)
    yb = y0 + 3 * ch + 2 * gap
    for col, im in enumerate((1, 2, 3)):
        cx = x0 + col * (cw + gap) + cw / 2
        out.append(f'<text x="{cx:.1f}" y="{yb + 28}" font-size="20" fill="{INK}" text-anchor="middle">{IMPACT_WORDS[im]}</text>')
    out.append(f'<text x="{px + pw - pad}" y="{py + ph - pad + 4}" font-size="20" font-weight="700" fill="{INK}" text-anchor="end">Impact</text>')
    return "\n".join(out)


def to_svg(report: Report, embed_fonts: bool = True) -> str:
    """The share card. ``embed_fonts=False`` when it is inlined into a page that already has them."""
    title = headline(report)
    size, lines = fit_headline(title, LEFT_W, sizes=(64, 60, 56, 52, 48))
    story = fit_line(report.model.title, LEFT_W, 24, em=0.5)
    y = 126
    parts = [f'<text x="{M}" y="{y}" font-size="24" font-weight="500" fill="{INK}">{_e(story)}</text>']
    y += 18
    for ln in lines:
        y += round(size * 1.02)
        parts.append(f'<text x="{M}" y="{y}" font-size="{size}" font-weight="800" letter-spacing="-1.2" fill="{INK}">{_e(ln)}</text>')

    # Key figures, set inline with fine rules between them.
    fx, fy = M, 468
    for i, (num, lab) in enumerate(_figures(report)):
        if i:
            parts.append(f'<rect x="{fx - 20}" y="{fy - 52}" width="1.5" height="88" fill="{INK}" opacity="0.4"/>')
        num_s = str(num)
        lab_w = len(lab) * 20 * 0.5
        parts.append(f'<text x="{fx}" y="{fy}" font-size="56" font-weight="800" fill="{INK}" letter-spacing="-1">{_e(num_s)}</text>')
        parts.append(f'<text x="{fx}" y="{fy + 30}" font-size="20" fill="{INK}">{_e(lab)}</text>')
        fx += max(len(num_s) * 56 * 0.6, lab_w) + 40

    font = f"<style>{font_face_css(mono=False)}</style>" if embed_fonts else ""
    n = report.forgotten
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" role="img" aria-label="{_e(title)}: {_e(report.model.title)}">
<title>{_e(title)}: {_e(report.model.title)}</title>
<desc>{n} forgotten edge cases plotted on a likelihood by impact risk matrix.</desc>
<defs>{font}
<pattern id="eo-hazard" width="40" height="40" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="20" height="40" fill="{INK}"/></pattern></defs>
<rect width="1200" height="630" fill="{YELLOW}"/>
<rect width="1200" height="{STRIPE_H}" fill="url(#eo-hazard)"/>
<rect y="{STRIPE_H}" width="1200" height="3" fill="{INK}"/>
<g font-family='{SANS}'>
{"".join(parts)}
{_matrix(report)}
<text x="{M}" y="{H - M + 8}" font-size="20" fill="{INK}"><tspan font-weight="700">edge-oracle</tspan>
<tspan dx="16">{FAMILY_LINE}</tspan><tspan dx="16">{REPO_SHORT}</tspan></text>
</g>
</svg>
"""


def badge_url(report: Report) -> str:
    n = report.forgotten
    color = "brightgreen" if n == 0 else "ffcc00"
    msg = f"{n} forgotten"
    return f"https://img.shields.io/badge/{quote('edge cases')}-{quote(msg)}-{color}"


def to_badge(report: Report) -> str:
    url = badge_url(report)
    return f"[![edge cases: {report.forgotten} forgotten]({url})]({REPO_URL})\n"
