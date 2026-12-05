"""Terminal summary printed to stderr: one bold finding, aligned figures, the risk matrix and top categories.

Fits 80 columns. Colour only on a TTY and never when NO_COLOR is set.
"""

from __future__ import annotations

import os
from typing import TextIO

from edge_oracle.models import Report
from edge_oracle.render.common import by_category, headline, label, open_cells
from edge_oracle.render.theme import IMPACT_WORDS, LIKELIHOOD_WORDS, cell_risk, ellipsize, risk_grid

WIDTH = 80
BOLD, DIM, YELLOW, RESET = "\033[1m", "\033[2m", "\033[38;5;220m", "\033[0m"


def use_color(stream: TextIO) -> bool:
    if os.environ.get("NO_COLOR") is not None:
        return False
    if os.environ.get("TERM") == "dumb":
        return False
    return bool(getattr(stream, "isatty", lambda: False)())


def supports_unicode(stream: TextIO) -> bool:
    return "utf" in (getattr(stream, "encoding", "") or "").lower()


def summary(report: Report, color: bool = False, unicode: bool = False) -> str:
    def st(text: str, *codes: str) -> str:
        return "".join(codes) + text + RESET if color and codes else text

    s = report.stats
    n = report.forgotten
    head = headline(report)
    num = str(n)
    if color:
        before, _, after = head.partition(num)
        head_c = f"{BOLD}{before}{YELLOW}{num}{RESET}{BOLD}{after}{RESET}"
    else:
        head_c = head
    lines = [st(ellipsize(report.model.title, WIDTH), DIM), head_c]

    figs = [(s["high"], "high"), (s["medium"], "medium"), (s["low"], "low risk"), (s["decisions"], "decisions")]
    if report.feature_file:
        figs.append((s["covered"], "already covered"))
    else:
        figs.append((open_cells(report), "access rules open"))
    lines.append("   ".join(f"{st(str(v), BOLD)} {k}" for v, k in figs))
    if s["forgotten"] < s["forgotten_total"]:
        lines.append(st(f"Top {s['forgotten']} of {s['forgotten_total']} shown.", DIM))
    lines.append("")

    # Left: likelihood x impact grid (38 cols). Right: top categories (40 cols).
    grid = risk_grid(report.cases)
    cats = sorted(by_category(report.cases), key=lambda g: -len(g[1]))[:4]
    top = max((len(c) for _, c in cats), default=1)
    left = ["Likelihood".ljust(10) + "".join(IMPACT_WORDS[i].rjust(9) for i in (1, 2, 3))]
    for li in (3, 2, 1):
        row = LIKELIHOOD_WORDS[li].ljust(10)
        for im in (1, 2, 3):
            k = len(grid[(li, im)])
            cell = (str(k) if k else ".").rjust(9)
            row += st(cell, BOLD) if cell_risk(li, im) == "high" and k else cell
        left.append(row)
    right = []
    for cat, cases in cats:
        bar = ("\u2588" if unicode else "#") * max(1, round(10 * len(cases) / top))
        right.append(f"{ellipsize(label(cat), 24):<24} {len(cases):>3} {bar}")
    for i, lft in enumerate(left):
        rgt = right[i] if i < len(right) else ""
        lines.append(f"  {lft}  {rgt}".rstrip())
    lines.append(f"  {'':10}{'Impact':>27}")
    return "\n".join(lines) + "\n"
