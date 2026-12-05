"""Core data structures shared by the engine and renderers."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from dataclasses import field as dc_field
from typing import Any

CATEGORY_ORDER: list[str] = [
    "inputs",
    "business-rules",
    "states",
    "permissions",
    "concurrency",
    "network",
    "limits",
    "notifications",
    "security",
    "localization",
]

CATEGORY_LABELS: dict[str, str] = {
    "inputs": "Inputs & data boundaries",
    "business-rules": "Business rules",
    "states": "States & lifecycle",
    "permissions": "Permissions & access",
    "concurrency": "Concurrency",
    "network": "Network & integrations",
    "limits": "Limits & scale",
    "notifications": "Notifications & side effects",
    "security": "Security & privacy",
    "localization": "Localization & accessibility",
}

FIELD_TYPES: list[str] = [
    "email",
    "phone",
    "name",
    "free_text",
    "quantity",
    "number",
    "money",
    "percentage",
    "date",
    "file",
    "url",
    "password",
    "address",
    "country",
    "id",
    "boolean",
    "list",
]


@dataclass
class Story:
    """A raw story as loaded from text, a file, or a CSV export row."""

    text: str
    title: str = ""
    key: str = ""
    source: str = "text"


@dataclass
class DataField:
    """A data field mentioned in the story, with an inferred type."""

    name: str
    type: str
    source: str = "story"
    computed: bool = False
    limits: dict[str, float] = dc_field(default_factory=dict)
    evidence: list[str] = dc_field(default_factory=list)


@dataclass
class CodeFinding:
    """Something discovered by the optional static code scan."""

    kind: str  # "state" | "role" | "enum" | "limit"
    value: str
    file: str
    line: int
    group: str = ""  # enum name or field identifier
    number: float | None = None
    limit_kind: str = ""


@dataclass
class StoryModel:
    """Everything the deterministic extractor understood about a story."""

    title: str
    text: str
    key: str = ""
    actors: list[str] = dc_field(default_factory=list)
    roles: list[str] = dc_field(default_factory=list)
    verbs: list[str] = dc_field(default_factory=list)
    objects: list[str] = dc_field(default_factory=list)
    action: str = "complete"
    object: str = "item"
    fields: list[DataField] = dc_field(default_factory=list)
    states: list[str] = dc_field(default_factory=list)
    states_inferred: bool = False
    code_findings: list[CodeFinding] = dc_field(default_factory=list)

    @property
    def actor(self) -> str:
        return self.actors[0] if self.actors else "user"


@dataclass
class EdgeCase:
    """One generated edge case."""

    key: str
    category: str
    title: str
    given: str
    when: str
    then: str
    likelihood: int
    impact: int
    risk: int = 0
    risk_label: str = "low"
    id: str = ""
    field: str = ""
    field_type: str = ""
    state: str = ""
    role: str = ""
    examples: list[str] = dc_field(default_factory=list)
    tags: list[str] = dc_field(default_factory=list)
    signals: list[str] = dc_field(default_factory=list)
    needs_decision: bool = False
    question: str = ""
    source: str = "pack"
    pack: str = ""
    evidence: list[str] = dc_field(default_factory=list)
    covered_by: str = ""

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data.pop("signals", None)
        return data


@dataclass
class Report:
    """The full analysis result for one story."""

    model: StoryModel
    cases: list[EdgeCase]
    covered: list[EdgeCase]
    matrix: dict[str, Any]
    stats: dict[str, Any]
    feature_file: str = ""
    warnings: list[str] = dc_field(default_factory=list)

    @property
    def forgotten(self) -> int:
        return len(self.cases)
