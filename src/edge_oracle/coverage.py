"""Parse existing Gherkin .feature files and mark which edge cases they already cover.

Matching is deterministic: a scenario covers a case when the scenario text
mentions the case's field/state/role (if any) AND at least one of the case's
coverage signals (e.g. "empty", "blank", "required" for an empty-value case).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from edge_oracle.engine import similar
from edge_oracle.inputs import read_text_file
from edge_oracle.models import EdgeCase

_STEP = re.compile(r"^\s*(Given|When|Then|And|But|\*)\s+(.*)$")
_SCENARIO = re.compile(r"^\s*(Scenario Outline|Scenario Template|Scenario|Example)\s*:\s*(.*)$")
_TABLE_ROW = re.compile(r"^\s*\|(.*)\|\s*$")
_TAGS = re.compile(r"^\s*(@\S+(?:\s+@\S+)*)\s*$")


@dataclass
class Scenario:
    name: str
    line: int
    steps: list[str] = field(default_factory=list)
    examples: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)

    @property
    def text(self) -> str:
        return " ".join([self.name, *self.steps, *self.examples, *self.tags]).lower()


@dataclass
class Feature:
    name: str
    path: str
    scenarios: list[Scenario] = field(default_factory=list)


def parse_feature_text(text: str, path: str = "<text>") -> Feature:
    feature = Feature(name="", path=path)
    current: Scenario | None = None
    pending_tags: list[str] = []
    for lineno, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.lower().startswith("feature:"):
            feature.name = line.split(":", 1)[1].strip()
            continue
        if m := _TAGS.match(line):
            pending_tags.extend(m.group(1).split())
            continue
        if m := _SCENARIO.match(line):
            current = Scenario(name=m.group(2).strip(), line=lineno, tags=pending_tags)
            pending_tags = []
            feature.scenarios.append(current)
            continue
        if current is None:
            continue
        if m := _STEP.match(line):
            current.steps.append(m.group(2).strip())
        elif m := _TABLE_ROW.match(line):
            current.examples.append(" ".join(c.strip() for c in m.group(1).split("|")))
    return feature


def parse_feature_file(path: str | Path) -> Feature:
    p = Path(path)
    return parse_feature_text(read_text_file(p), str(p))


def _tokens(s: str) -> list[str]:
    return [t for t in re.split(r"[^a-z0-9]+", s.lower()) if len(t) > 2]


def _mentions(text: str, phrase: str) -> bool:
    """True if every significant token of phrase appears (as a word prefix) in text."""
    toks = _tokens(phrase) or [phrase.lower()]
    return all(re.search(rf"\b{re.escape(t)}", text) for t in toks)


def scenario_covers(sc: Scenario, case: EdgeCase) -> bool:
    if case.source == "llm":
        return similar(sc.name, case.title, 0.5)
    text = sc.text
    if case.field and not _mentions(text, case.field):
        return False
    if case.state and not _mentions(text, case.state):
        return False
    if case.role and not _mentions(text, case.role):
        return False
    signals = [s for s in case.signals if s and s not in {case.state.lower(), case.role.lower()}]
    if not signals:
        return bool(case.state or case.role)
    return any(re.search(r"(?<![a-z0-9])" + re.escape(s), text) for s in signals)


def apply_coverage(cases: list[EdgeCase], feature: Feature | None) -> tuple[list[EdgeCase], list[EdgeCase]]:
    """Split cases into (forgotten, covered). Covered cases record the scenario."""
    if feature is None:
        return list(cases), []
    forgotten: list[EdgeCase] = []
    covered: list[EdgeCase] = []
    name = Path(feature.path).name
    for case in cases:
        hit = next((sc for sc in feature.scenarios if scenario_covers(sc, case)), None)
        if hit:
            case.covered_by = f"{name}:{hit.line} {hit.name}"
            covered.append(case)
        else:
            forgotten.append(case)
    return forgotten, covered
