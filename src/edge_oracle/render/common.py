"""Helpers shared by renderers."""

from __future__ import annotations

from edge_oracle.models import CATEGORY_LABELS, CATEGORY_ORDER, EdgeCase, Report

REPO_URL = "https://github.com/yashkkapilesh/edge-oracle"


def headline(report: Report) -> str:
    n = report.forgotten
    noun = "edge case" if n == 1 else "edge cases"
    return f"You forgot {n} {noun}"


def by_category(cases: list[EdgeCase]) -> list[tuple[str, list[EdgeCase]]]:
    groups: dict[str, list[EdgeCase]] = {}
    for c in cases:
        groups.setdefault(c.category, []).append(c)
    return [(k, groups[k]) for k in CATEGORY_ORDER if k in groups]


def label(category: str) -> str:
    return CATEGORY_LABELS.get(category, category)


def subline(report: Report) -> str:
    s = report.stats
    parts = [f"{s['high']} high", f"{s['medium']} medium", f"{s['low']} low risk"]
    text = ", ".join(parts)
    if report.feature_file:
        text += f"; {s['covered']} already covered by {report.feature_file}"
    if s["forgotten_total"] > s["forgotten"]:
        text += f"; top {s['forgotten']} of {s['forgotten_total']} shown"
    return text
