"""Output renderers. Each takes a Report and returns a string."""

from edge_oracle.render.card import to_badge, to_svg
from edge_oracle.render.data import to_csv, to_json
from edge_oracle.render.gherkin import to_gherkin
from edge_oracle.render.html import to_html
from edge_oracle.render.markdown import to_comment, to_markdown

RENDERERS = {
    "md": to_markdown,
    "comment": to_comment,
    "gherkin": to_gherkin,
    "json": to_json,
    "csv": to_csv,
    "html": to_html,
    "svg": to_svg,
    "badge": to_badge,
}

OUT_FILES = {
    "md": "edge-cases.md",
    "gherkin": "edge-cases.feature",
    "json": "edge-cases.json",
    "csv": "edge-cases.csv",
    "html": "report.html",
    "svg": "card.svg",
    "badge": "badge.md",
}

__all__ = ["OUT_FILES", "RENDERERS", "to_badge", "to_comment", "to_csv", "to_gherkin", "to_html", "to_json", "to_markdown", "to_svg"]
