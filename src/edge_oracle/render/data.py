"""JSON and CSV renderers (for test tools, Jira/Linear import, and agents)."""

from __future__ import annotations

import csv
import io
import json
from dataclasses import asdict
from typing import Any

from edge_oracle.models import Report
from edge_oracle.render.common import headline

SCHEMA_VERSION = 1

CSV_COLUMNS = [
    "id",
    "summary",
    "category",
    "risk",
    "risk_score",
    "likelihood",
    "impact",
    "field",
    "field_type",
    "state",
    "role",
    "given",
    "when",
    "then",
    "examples",
    "needs_decision",
    "question",
    "source",
    "covered_by",
    "labels",
    "story",
]


def report_dict(report: Report) -> dict[str, Any]:
    m = report.model
    model = {
        "title": m.title,
        "key": m.key,
        "actors": m.actors,
        "roles": m.roles,
        "verbs": m.verbs,
        "objects": m.objects,
        "action": m.action,
        "object": m.object,
        "fields": [asdict(f) for f in m.fields],
        "states": m.states,
        "code_findings": [asdict(f) for f in m.code_findings],
    }
    return {
        "schema_version": SCHEMA_VERSION,
        "headline": headline(report),
        "stats": report.stats,
        "story": model,
        "matrix": report.matrix,
        "cases": [c.to_dict() for c in report.cases],
        "covered": [c.to_dict() for c in report.covered],
        "feature_file": report.feature_file,
        "warnings": report.warnings,
    }


def to_json(report: Report) -> str:
    return json.dumps(report_dict(report), indent=2, ensure_ascii=False) + "\n"


def csv_safe(value: str) -> str:
    """Prevent CSV/formula injection when the file is opened in a spreadsheet."""
    if value and value[0] in "=+-@\t\r":
        return "'" + value
    return value


def csv_rows(report: Report) -> list[dict[str, str]]:
    rows = []
    for c in [*report.cases, *report.covered]:
        labels = ["edge-case", c.category, f"risk-{c.risk_label}"] + (["llm-suggested"] if c.source == "llm" else [])
        row = {
            "id": c.id,
            "summary": c.title,
            "category": c.category,
            "risk": c.risk_label,
            "risk_score": str(c.risk),
            "likelihood": str(c.likelihood),
            "impact": str(c.impact),
            "field": c.field,
            "field_type": c.field_type,
            "state": c.state,
            "role": c.role,
            "given": c.given,
            "when": c.when,
            "then": c.then,
            "examples": " ; ".join(c.examples),
            "needs_decision": "yes" if c.needs_decision else "no",
            "question": c.question,
            "source": c.source,
            "covered_by": c.covered_by,
            "labels": " ".join(labels),
            "story": report.model.key or report.model.title,
        }
        rows.append({k: csv_safe(v) for k, v in row.items()})
    return rows


def to_csv(report: Report, header: bool = True) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=CSV_COLUMNS, lineterminator="\n")
    if header:
        writer.writeheader()
    writer.writerows(csv_rows(report))
    return buf.getvalue()
