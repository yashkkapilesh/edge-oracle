"""Shareable SVG card ("You forgot 23 edge cases") and README badge snippet."""

from __future__ import annotations

from html import escape
from urllib.parse import quote

from edge_oracle.models import Report
from edge_oracle.render.common import REPO_URL, label

FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
BAR_COLORS = ["#f97316", "#fb923c", "#facc15", "#a3e635", "#34d399", "#22d3ee", "#60a5fa", "#a78bfa", "#f472b6", "#94a3b8"]


def _truncate(text: str, n: int) -> str:
    text = " ".join(text.split())
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def to_svg(report: Report) -> str:
    s = report.stats
    n = report.forgotten
    title = escape(_truncate(report.model.title, 70))
    cats = list(s["by_category"].items())[:6]
    max_count = max((v for _, v in cats), default=1)
    bars = []
    y = 330
    for i, (cat, count) in enumerate(cats):
        width = int(280 * count / max_count) if max_count else 0
        bars.append(
            f'<text x="80" y="{y + 22}" font-size="22" fill="#cbd5e1">{escape(label(cat))}</text>'
            f'<rect x="440" y="{y + 4}" width="{max(width, 6)}" height="24" rx="6" fill="{BAR_COLORS[i % len(BAR_COLORS)]}"/>'
            f'<text x="{450 + max(width, 6)}" y="{y + 24}" font-size="22" font-weight="700" fill="#f8fafc">{count}</text>'
        )
        y += 40
    noun = "edge case" if n == 1 else "edge cases"
    covered = f" · {s['covered']} already covered" if report.feature_file else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" role="img" aria-label="You forgot {n} {noun}">
<title>You forgot {n} {noun}: {title}</title>
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f172a"/><stop offset="1" stop-color="#1e1b4b"/></linearGradient></defs>
<rect width="1200" height="630" fill="url(#bg)"/>
<g font-family="{FONT}">
<text x="80" y="110" font-size="30" fill="#f97316" font-weight="700" letter-spacing="2">EDGE-ORACLE</text>
<text x="80" y="200" font-size="76" font-weight="800" fill="#f8fafc">You forgot <tspan fill="#f97316">{n}</tspan> {noun}</text>
<text x="80" y="255" font-size="28" fill="#94a3b8">{title}</text>
<text x="80" y="300" font-size="24" fill="#e2e8f0">{s["high"]} high risk · {s["decisions"]} product decisions{covered}</text>
{"".join(bars)}
<rect x="800" y="330" width="320" height="200" rx="20" fill="#f97316" fill-opacity="0.12" stroke="#f97316" stroke-opacity="0.5"/>
<text x="960" y="420" font-size="96" font-weight="800" fill="#f97316" text-anchor="middle">{s["high"]}</text>
<text x="960" y="470" font-size="24" fill="#fed7aa" text-anchor="middle">high-risk gaps</text>
<text x="80" y="595" font-size="20" fill="#64748b">The unhappy-path generator · github.com/yashkkapilesh/edge-oracle</text>
</g>
</svg>
"""


def badge_url(report: Report) -> str:
    n = report.forgotten
    color = "brightgreen" if n == 0 else ("orange" if report.stats["high"] else "yellow")
    msg = f"{n} forgotten" if report.feature_file or n else "0 forgotten"
    return f"https://img.shields.io/badge/{quote('edge cases')}-{quote(msg)}-{color}"


def to_badge(report: Report) -> str:
    url = badge_url(report)
    return f"[![edge cases: {report.forgotten} forgotten]({url})]({REPO_URL})\n"
