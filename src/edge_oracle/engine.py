"""The deterministic engine: matrix expansion, risk ranking, dedupe and filtering."""

from __future__ import annotations

import re
from typing import Any

from edge_oracle import __version__
from edge_oracle.extract import HAPPY_STATES
from edge_oracle.models import CATEGORY_ORDER, DataField, EdgeCase, Report, StoryModel
from edge_oracle.packs import Pack, render_template

RISK_LABELS = ("low", "medium", "high")
DEFAULT_MATRIX_STATES = ["new", "existing", "deleted"]
BOUNDARY_COLUMNS = ["empty", "length", "format", "unicode", "injection", "duplicate", "range", "precision", "time", "file"]
MONEY_WORDS = re.compile(r"\b(pay|payment|charge|refund|billing|checkout|price|invoice)\w*", re.I)


def risk_label(score: int, impact: int = 3) -> str:
    """Impact-weighted label: 9, or 6 with high impact, is high; 3-6 medium; <=2 low."""
    if score >= 9 or (score >= 6 and impact >= 3):
        return "high"
    if score >= 3:
        return "medium"
    return "low"


def parse_min_risk(value: str | None) -> tuple[str, int]:
    """Return ("label", rank) for low|medium|high or ("score", n) for a number 1-9."""
    if not value:
        return ("label", 0)
    v = value.strip().lower()
    mapping = {"low": 0, "medium": 1, "med": 1, "high": 2}
    if v in mapping:
        return ("label", mapping[v])
    try:
        n = int(v)
    except ValueError as exc:
        raise ValueError(f"--min-risk must be low|medium|high or 1-9, got {value!r}") from exc
    if not 1 <= n <= 9:
        raise ValueError("--min-risk number must be between 1 and 9")
    return ("score", n)


def _kw_match(text_low: str, keyword: str) -> bool:
    return re.search(rf"(?<![a-z]){re.escape(keyword.lower())}", text_low) is not None


def _fmt(n: float) -> str:
    return f"{n:,.0f}" if float(n).is_integer() else f"{n:g}"


def _field_ctx(f: DataField) -> dict[str, str]:
    ctx = {"field": f.name, "field_type": f.type}
    lim = f.limits
    if "max_length" in lim:
        ctx["max_length"] = _fmt(lim["max_length"])
        ctx["max_length_plus"] = _fmt(lim["max_length"] + 1)
    if "min_value" in lim:
        ctx["min_value"] = _fmt(lim["min_value"])
        ctx["min_value_minus"] = _fmt(lim["min_value"] - 1)
    if "max_value" in lim:
        ctx["max_value"] = _fmt(lim["max_value"])
        ctx["max_value_plus"] = _fmt(lim["max_value"] + 1)
    if "max_size_mb" in lim:
        ctx["max_size_mb"] = _fmt(lim["max_size_mb"])
    if "max_items" in lim:
        ctx["max_items"] = _fmt(lim["max_items"])
    return ctx


def _transitions(states: list[str]) -> list[str]:
    """Suspicious transitions: from terminal-looking states back to earlier ones."""
    terminal = [s for s in states if s in {"deleted", "archived", "cancelled", "expired", "refunded", "revoked", "rejected", "closed", "completed", "redeemed"}]
    early = [s for s in states if s not in terminal]
    pairs = [f"{t} → {e}" for t in terminal for e in early]
    if not pairs and len(states) >= 2:
        pairs = [f"{states[-1]} → {states[0]}"]
    return pairs[:5]


_A_AN = re.compile(r"\b([Aa]) (?=[aeioAEIO])")


def _articles(text: str) -> str:
    """'a admin' -> 'an admin' after placeholder substitution."""
    return _A_AN.sub(lambda m: m.group(1) + "n ", text)


_ACRONYMS = re.compile(r"\b(csv|url|sku|pdf|api|id)\b", re.I)


def _acronyms(text: str) -> str:
    return _ACRONYMS.sub(lambda m: m.group(1).upper(), text)


def _contexts(spec: dict[str, Any], model: StoryModel) -> list[dict[str, Any]]:
    scope = spec.get("scope", "story")
    if scope == "field":
        types = set(spec.get("field_types") or [])
        skip_computed = bool(spec.get("skip_computed"))
        contains = [s.lower() for s in spec.get("field_name_contains", [])]
        excludes = [s.lower() for s in spec.get("field_name_excludes", [])]
        return [
            {"_field": f, **_field_ctx(f)}
            for f in model.fields
            if f.type in types and not (skip_computed and f.computed) and (not contains or any(s in f.name for s in contains)) and not any(s in f.name for s in excludes)
        ]
    if scope == "state":
        allowed = spec.get("states_any")
        states = [s for s in model.states if s not in HAPPY_STATES or (allowed and s in allowed)]
        if allowed:
            states = [s for s in states if s in allowed]
        return [{"state": s} for s in states]
    if scope == "role":
        if len(model.roles) < int(spec.get("min_roles", 1)):
            return []
        return [{"role": r} for r in model.roles]
    return [{}]


def generate(model: StoryModel, packs: list[Pack]) -> list[EdgeCase]:
    """Expand every applicable pack case over the story's matrix."""
    text_low = model.text.lower()
    money_story = bool(MONEY_WORDS.search(model.text))
    base_ctx: dict[str, Any] = {
        "actor": model.actor,
        "action": model.action,
        "object": model.object,
        "story_title": model.title,
        "states": ", ".join(model.states),
    }
    story_limits = {k: v for f in model.fields for k, v in f.limits.items() if k == "max_items"}
    if story_limits:
        base_ctx["max_items"] = _fmt(story_limits["max_items"])
    out: list[EdgeCase] = []
    for pack in packs:
        for case in pack.cases:
            spec = {**pack.defaults, **case}
            kws = spec.get("keywords_any")
            if kws and not any(_kw_match(text_low, k) for k in kws):
                continue
            if len(model.states) < int(spec.get("min_states", 0)):
                continue
            for extra in _contexts(spec, model):
                field: DataField | None = extra.pop("_field", None)
                ctx = {**base_ctx, **extra}
                ec = _build_case(pack, spec, ctx, field, model)
                _score(ec, field, money_story)
                out.append(ec)
    out.extend(conflict_cases(model))
    return out


def conflict_cases(model: StoryModel) -> list[EdgeCase]:
    """Story and code disagree about a limit: a near-certain bug, ranked at the top."""
    cases = []
    for f in model.fields:
        for ev in f.evidence:
            if not ev.startswith("conflict:"):
                continue
            detail = ev.split(":", 1)[1].strip()
            cases.append(
                EdgeCase(
                    key=f"code-conflict:{f.name}:{len(cases)}",
                    category="inputs",
                    title=f"Story and code disagree on the {f.name} limit",
                    given=f"the story and the code define different limits ({detail})",
                    when=f"the {model.actor} enters a {f.name} between the two limits",
                    then="one source of truth is agreed and UI, API, database and acceptance criteria all match it",
                    likelihood=3,
                    impact=3,
                    risk=9,
                    risk_label="high",
                    field=f.name,
                    field_type=f.type,
                    tags=["length", "range", "code-evidence"],
                    signals=["limit", "maximum", "max length", "characters"],
                    needs_decision=True,
                    question=f"Which limit for the {f.name} is correct? ({detail})",
                    source="code",
                    pack="code-scan",
                    evidence=[ev],
                )
            )
    return cases


def _build_case(pack: Pack, spec: dict[str, Any], ctx: dict[str, Any], field: DataField | None, model: StoryModel) -> EdgeCase:
    def r(template: object) -> str:
        return _articles(render_template(str(template), ctx))

    examples = [r(e) for e in spec.get("examples", [])]
    if spec.get("examples_from") == "transitions":
        examples = _transitions(model.states)
    title = _acronyms(r(spec["title"]))
    title = title[0].upper() + title[1:] if title else title
    key_parts = [pack.id, str(spec["id"])]
    for k in ("field", "state", "role"):
        if ctx.get(k) and (k != "field" or field is not None):
            key_parts.append(str(ctx[k]))
    return EdgeCase(
        key=":".join(key_parts),
        category=spec.get("category", pack.category),
        title=title,
        given=r(spec["given"]),
        when=r(spec["when"]),
        then=r(spec["then"]),
        likelihood=int(spec["likelihood"]),
        impact=int(spec["impact"]),
        field=field.name if field else "",
        field_type=field.type if field else "",
        state=str(ctx.get("state", "")),
        role=str(ctx.get("role", "")),
        examples=examples,
        tags=list(spec.get("tags", [])),
        signals=[r(s).lower() for s in spec.get("signals", [])],
        needs_decision=bool(spec.get("decision", False)),
        question=_acronyms(r(spec.get("question", ""))),
        source="pack",
        pack=pack.id,
        evidence=list(field.evidence) if field else [],
    )


def _score(ec: EdgeCase, field: DataField | None, money_story: bool) -> None:
    likelihood, impact = ec.likelihood, ec.impact
    if money_story and "money" in ec.tags:
        impact = min(3, impact + 1)
    if field is not None and any(e.startswith("code:") for e in field.evidence) and set(ec.tags) & {"length", "range"}:
        likelihood = min(3, likelihood + 1)  # the code has a real limit: boundary bugs are likely
    ec.likelihood, ec.impact = likelihood, impact
    ec.risk = likelihood * impact
    ec.risk_label = risk_label(ec.risk, impact)


_NORM = re.compile(r"[^a-z0-9 ]+")


def norm_title(title: str) -> str:
    return re.sub(r"\s+", " ", _NORM.sub(" ", title.lower())).strip()


_STOP = {"the", "and", "for", "with", "while", "when", "that", "this", "are", "has", "its", "from", "into", "than"}


def _stem(word: str) -> str:
    for suffix, repl in (("ies", "y"), ("ied", "y"), ("ing", ""), ("ed", ""), ("es", ""), ("s", "")):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)] + repl
    return word


def title_tokens(title: str) -> set[str]:
    return {_stem(t) for t in norm_title(title).split() if len(t) > 2 and t not in _STOP}


def similar(a: str, b: str, threshold: float = 0.6) -> bool:
    ta, tb = title_tokens(a), title_tokens(b)
    if not ta or not tb:
        return norm_title(a) == norm_title(b)
    return len(ta & tb) / len(ta | tb) >= threshold


def dedupe(cases: list[EdgeCase]) -> list[EdgeCase]:
    """Remove exact key and normalized-title duplicates, keeping the riskier one."""
    best: dict[str, EdgeCase] = {}
    order: list[str] = []
    seen_keys: set[str] = set()
    for c in cases:
        k = norm_title(c.title)
        if c.key in seen_keys:
            continue
        seen_keys.add(c.key)
        if k in best:
            if c.risk > best[k].risk:
                best[k] = c
            continue
        best[k] = c
        order.append(k)
    return [best[k] for k in order]


def rank(cases: list[EdgeCase]) -> list[EdgeCase]:
    cat = {c: i for i, c in enumerate(CATEGORY_ORDER)}
    label_rank = {label: i for i, label in enumerate(RISK_LABELS)}
    return sorted(cases, key=lambda c: (-label_rank.get(c.risk_label, 0), -c.risk, -c.impact, c.source != "code", cat.get(c.category, 99), c.source != "pack", c.title))


def assign_ids(cases: list[EdgeCase]) -> None:
    for i, c in enumerate(cases, start=1):
        c.id = f"EO-{i:03d}"


def build_matrix(model: StoryModel, cases: list[EdgeCase]) -> dict[str, Any]:
    """State x permission decision grid plus field x boundary coverage grid."""
    states = list(model.states) or list(DEFAULT_MATRIX_STATES)
    roles = [*model.roles, "anonymous"]
    privileged = {"owner", "admin", "super admin", "workspace admin"}
    terminal = {"deleted", "revoked", "cancelled", "refunded"}
    cells: list[list[str]] = []
    decisions = 0
    for role in roles:
        row = []
        for state in states:
            if role == "anonymous" or state in terminal:
                row.append("deny")
            elif role in privileged:
                row.append("allow?")
                decisions += 1
            else:
                row.append("decide")
                decisions += 1
        cells.append(row)
    fields_grid = []
    for f in model.fields:
        row = {}
        for col in BOUNDARY_COLUMNS:
            ids = [c.id for c in cases if c.field == f.name and col in c.tags]
            row[col] = ids
        fields_grid.append({"field": f.name, "type": f.type, "limits": f.limits, "cells": row})
    return {
        "permission_state": {
            "roles": roles,
            "states": states,
            "states_inferred": not model.states,
            "cells": cells,
            "decisions": decisions,
            "question": f"Can <role> {model.action} the {model.object} in the <state> state?",
        },
        "field_boundary": {"columns": BOUNDARY_COLUMNS, "rows": fields_grid},
    }


def filter_cases(cases: list[EdgeCase], categories: list[str] | None, min_risk: tuple[str, int] = ("label", 0)) -> list[EdgeCase]:
    kind, threshold = min_risk
    if kind == "label":
        out = [c for c in cases if RISK_LABELS.index(c.risk_label) >= threshold]
    else:
        out = [c for c in cases if c.risk >= threshold]
    if categories:
        wanted = set(categories)
        out = [c for c in out if c.category in wanted]
    return out


def make_report(
    model: StoryModel,
    cases: list[EdgeCase],
    covered: list[EdgeCase],
    *,
    total_generated: int,
    max_cases: int = 0,
    feature_file: str = "",
    warnings: list[str] | None = None,
) -> Report:
    forgotten_total = len(cases)
    shown = cases[:max_cases] if max_cases and max_cases > 0 else cases
    assign_ids(shown + covered)
    by_cat: dict[str, int] = {}
    for c in shown:
        by_cat[c.category] = by_cat.get(c.category, 0) + 1
    stats = {
        "version": __version__,
        "generated": total_generated,
        "considered": forgotten_total + len(covered),
        "covered": len(covered),
        "forgotten_total": forgotten_total,
        "forgotten": len(shown),
        "high": sum(1 for c in shown if c.risk_label == "high"),
        "medium": sum(1 for c in shown if c.risk_label == "medium"),
        "low": sum(1 for c in shown if c.risk_label == "low"),
        "decisions": sum(1 for c in shown if c.needs_decision),
        "llm": sum(1 for c in shown if c.source == "llm"),
        "by_category": {k: by_cat[k] for k in CATEGORY_ORDER if k in by_cat},
    }
    matrix = build_matrix(model, shown + covered)
    stats["matrix_decisions"] = matrix["permission_state"]["decisions"]
    return Report(
        model=model,
        cases=shown,
        covered=covered,
        matrix=matrix,
        stats=stats,
        feature_file=feature_file,
        warnings=list(warnings or []),
    )
