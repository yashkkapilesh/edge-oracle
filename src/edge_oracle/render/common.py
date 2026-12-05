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


def context_sentence(report: Report) -> str:
    """One plain sentence of context under the finding (shared by HTML and Markdown)."""
    s = report.stats
    total = s["forgotten_total"]
    noun = "edge case" if total == 1 else "edge cases"
    if report.feature_file:
        text = f"{total} of the {s['considered']} edge cases checked for this story are not covered by {report.feature_file}."
    else:
        text = f"The story does not mention these {total} {noun} yet. Add a .feature file to see which ones your tests already cover."
    if s["forgotten"] < total:
        text += f" Showing the top {s['forgotten']} by risk."
    return text


def open_cells(report: Report) -> int:
    """Role x state cells nobody has decided yet (``decide`` or ``allow?``)."""
    return int(report.matrix["permission_state"]["decisions"])


LIMIT_FORMATS = {
    "max_length": "up to {v} characters",
    "min_length": "at least {v} characters",
    "max_value": "max {v}",
    "min_value": "min {v}",
    "max_size_mb": "up to {v} MB",
    "max_items": "up to {v} items",
}


def limits_text(limits: dict[str, float]) -> str:
    """Field limits in plain words, e.g. ``up to 20 characters, at least 3 characters``."""
    parts = []
    for k, v in limits.items():
        num = f"{v:,.0f}" if float(v).is_integer() else f"{v:g}"
        parts.append(LIMIT_FORMATS.get(k, k.replace("_", " ") + " {v}").format(v=num))
    return ", ".join(parts)
