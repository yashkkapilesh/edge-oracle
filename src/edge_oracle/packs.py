"""Pattern packs: community-extensible JSON files of edge-case templates.

A pack is a JSON object::

    {
      "id": "inputs-text",
      "name": "Text input boundaries",
      "category": "inputs",
      "scope": "field",                 # story | field | state | role
      "field_types": ["name", "free_text"],
      "keywords_any": ["csv"],          # optional gate on story text
      "cases": [{"id": "empty", "title": "...", "given": "...", "when": "...",
                 "then": "...", "likelihood": 3, "impact": 2,
                 "signals": ["empty", "blank"], "tags": ["empty"],
                 "examples": ["\\"\\""], "decision": true,
                 "question": "..."}]
    }

Any case key overrides the pack-level default of the same name. Templates use
``{placeholder}`` or ``{placeholder|default}``; substitution is plain string
replacement, never ``eval`` or ``str.format``.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path
from typing import Any

from edge_oracle.models import CATEGORY_ORDER, FIELD_TYPES

VALID_SCOPES = {"story", "field", "state", "role"}
REQUIRED_CASE_KEYS = ("id", "title", "given", "when", "then", "likelihood", "impact")
MAX_PACK_BYTES = 512 * 1024
_PLACEHOLDER = re.compile(r"\{(\w+)(?:\|([^{}]*))?\}")


class PackError(ValueError):
    """Raised for an invalid pattern pack."""


@dataclass
class Pack:
    id: str
    name: str
    category: str
    description: str
    defaults: dict[str, Any]
    cases: list[dict[str, Any]] = field(default_factory=list)
    origin: str = "builtin"


def render_template(template: str, ctx: dict[str, str]) -> str:
    """Replace {name} / {name|default}. Unknown names without default stay visible."""

    def sub(m: re.Match[str]) -> str:
        val = ctx.get(m.group(1))
        if val not in (None, ""):
            return str(val)
        if m.group(2) is not None:
            return m.group(2)
        return m.group(0)

    return _PLACEHOLDER.sub(sub, template)


def validate_pack(data: Any, origin: str) -> Pack:
    if not isinstance(data, dict):
        raise PackError(f"{origin}: pack must be a JSON object")
    for key in ("id", "name", "category", "cases"):
        if key not in data:
            raise PackError(f"{origin}: missing '{key}'")
    category = data["category"]
    if category not in CATEGORY_ORDER:
        raise PackError(f"{origin}: unknown category '{category}' (use one of {', '.join(CATEGORY_ORDER)})")
    defaults = {k: v for k, v in data.items() if k not in {"id", "name", "description", "cases", "version"}}
    cases = data["cases"]
    if not isinstance(cases, list) or not cases:
        raise PackError(f"{origin}: 'cases' must be a non-empty list")
    seen: set[str] = set()
    for case in cases:
        if not isinstance(case, dict):
            raise PackError(f"{origin}: every case must be an object")
        for key in REQUIRED_CASE_KEYS:
            if key not in case:
                raise PackError(f"{origin}: case {case.get('id', '?')} missing '{key}'")
        if case["id"] in seen:
            raise PackError(f"{origin}: duplicate case id '{case['id']}'")
        seen.add(case["id"])
        merged = {**defaults, **case}
        scope = merged.get("scope", "story")
        if scope not in VALID_SCOPES:
            raise PackError(f"{origin}: case {case['id']} has invalid scope '{scope}'")
        if scope == "field":
            ftypes = merged.get("field_types") or []
            bad = [t for t in ftypes if t not in FIELD_TYPES]
            if not ftypes or bad:
                raise PackError(f"{origin}: case {case['id']} needs valid field_types (bad: {bad})")
        for key in ("likelihood", "impact"):
            if not isinstance(case[key], int) or not 1 <= case[key] <= 3:
                raise PackError(f"{origin}: case {case['id']} {key} must be an integer 1-3")
        if merged.get("category", category) not in CATEGORY_ORDER:
            raise PackError(f"{origin}: case {case['id']} has unknown category")
    return Pack(
        id=str(data["id"]),
        name=str(data["name"]),
        category=category,
        description=str(data.get("description", "")),
        defaults=defaults,
        cases=cases,
        origin=origin,
    )


def _load_json(text: str, origin: str) -> Pack:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise PackError(f"{origin}: invalid JSON: {exc}") from exc
    return validate_pack(data, origin)


def load_builtin_packs() -> list[Pack]:
    packs: list[Pack] = []
    root = resources.files("edge_oracle") / "packs"
    for entry in sorted(root.iterdir(), key=lambda e: e.name):
        if entry.name.endswith(".json"):
            packs.append(_load_json(entry.read_text(encoding="utf-8"), f"builtin:{entry.name}"))
    return packs


def load_pack_dir(path: str | Path) -> list[Pack]:
    base = Path(path)
    files = [base] if base.is_file() else sorted(base.glob("*.json"))
    if not files:
        raise PackError(f"no pack JSON files found in {path}")
    packs: list[Pack] = []
    for f in files:
        if f.stat().st_size > MAX_PACK_BYTES:
            raise PackError(f"{f}: pack larger than {MAX_PACK_BYTES} bytes")
        packs.append(_load_json(f.read_text(encoding="utf-8"), str(f)))
    return packs


def load_packs(extra_dirs: list[str] | None = None, only: list[str] | None = None) -> list[Pack]:
    """Built-in packs plus any user/community pack directories. Later ids override earlier ones."""
    by_id: dict[str, Pack] = {p.id: p for p in load_builtin_packs()}
    for d in extra_dirs or []:
        for p in load_pack_dir(d):
            by_id[p.id] = p
    packs = list(by_id.values())
    if only:
        packs = [p for p in packs if p.id in only]
    return packs
