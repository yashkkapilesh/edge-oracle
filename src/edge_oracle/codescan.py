"""Optional static scan of a codebase for real states, roles, enums and limits.

Regex only. Code is never imported, executed or evaluated. Symlinks are not
followed, vendored directories are skipped and file sizes are capped.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

from edge_oracle.extract import ROLE_ALIASES, ROLE_LEXICON, STATE_ALIASES, STATE_LEXICON
from edge_oracle.models import CodeFinding, DataField, StoryModel

SCAN_EXTENSIONS = {".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".go", ".rb", ".cs", ".sql", ".mjs", ".cjs"}
SKIP_DIRS = {
    "node_modules",
    ".git",
    "vendor",
    "dist",
    "build",
    ".venv",
    "venv",
    "__pycache__",
    "target",
    ".next",
    ".tox",
    "coverage",
    "bin",
    "obj",
    ".idea",
    ".mypy_cache",
    ".pytest_cache",
}
MAX_FILE_BYTES = 512 * 1024
MAX_FILES = 2000
MAX_TOTAL_BYTES = 20 * 1024 * 1024
MAX_STATES = 8
MAX_ROLES = 6

_STATE_WORDS = {STATE_ALIASES.get(s, s) for s in STATE_LEXICON}
_ROLE_WORDS = {ROLE_ALIASES.get(r, r) for r in ROLE_LEXICON}

# enum headers in several languages; the body is scanned until the closing brace/end.
_ENUM_HEADERS = [
    re.compile(r"^\s*class\s+(\w+)\s*\([^)]*Enum[^)]*\)\s*:", re.M),  # Python
    re.compile(r"\benum\s+(\w+)\s*(?::\s*\w+\s*)?\{", re.M),  # TS / Java / C#
    re.compile(r"\b(?:const|let|var)\s+(\w+)\s*=\s*(?:Object\.freeze\()?\{", re.M),  # JS object maps
]
_PY_MEMBER = re.compile(r"^\s+([A-Z][A-Z0-9_]*)\s*=\s*['\"]?([\w\- ]+)?['\"]?", re.M)
_BRACE_MEMBER = re.compile(r"([A-Za-z_][\w]*)\s*(?:[:=]\s*['\"]?([\w\- ]+)['\"]?)?\s*(?:,|\}|$)")
_TS_UNION = re.compile(r"\btype\s+(\w+)\s*=\s*((?:\s*\|?\s*['\"][\w\- ]+['\"])+)")
_SQL_CHECK = re.compile(r"(\w+)\s+(?:\w+\s+)*?(?:CHECK\s*\(\s*\w+\s+IN|ENUM)\s*\(([^)]*)\)", re.I)
_SQL_TYPE_ENUM = re.compile(r"CREATE\s+TYPE\s+(\w+)\s+AS\s+ENUM\s*\(([^)]*)\)", re.I)
_RB_ENUM = re.compile(r"\benum\s+:?(\w+)[:,]?\s*(?:\{|\[)([^}\]]*)[}\]]")
_GO_CONST = re.compile(r"^\s*(\w+)\s+(\w+)\s*=\s*\"([\w\- ]+)\"", re.M)

_LIMIT_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("max_length", re.compile(r"\b(?:max_length|maxLength|maxlength|max_len|MaxLength)\s*[=:(]\s*(\d+)")),
    ("max_length", re.compile(r"@Size\s*\([^)]*max\s*=\s*(\d+)")),
    ("max_length", re.compile(r"\b(?:VARCHAR|varchar|CHAR|char)\s*\(\s*(\d+)\s*\)")),
    ("max_length", re.compile(r"\.string\(\)[\w().]*?\.max\(\s*(\d+)")),
    ("min_length", re.compile(r"\b(?:min_length|minLength|minlength|MinLength)\s*[=:(]\s*(\d+)")),
    ("max_value", re.compile(r"\b(?:max_value|maxValue|Max|max)\s*[=:(]\s*(-?\d+(?:\.\d+)?)\b")),
    ("min_value", re.compile(r"\b(?:min_value|minValue|Min|min)\s*[=:(]\s*(-?\d+(?:\.\d+)?)\b")),
    ("max_value", re.compile(r"\.number\(\)[\w().]*?\.max\(\s*(-?\d+(?:\.\d+)?)")),
    ("min_value", re.compile(r"\.number\(\)[\w().]*?\.min\(\s*(-?\d+(?:\.\d+)?)")),
    ("max_size_mb", re.compile(r"\bMAX_\w*(?:SIZE|BYTES)\w*\s*[=:]\s*(\d+)\s*\*\s*1024\s*\*\s*1024")),
]
_LINE_IDENT = re.compile(r"^\s*(?:(?:public|private|protected|readonly|final|static)\s+)*(?:[\w<>\[\]]+\s+)?[\"']?(\w+)[\"']?\s*[:=(]")
_SQL_COL = re.compile(r"^\s*(\w+)\s+(?:VARCHAR|CHAR|varchar|char|TEXT|INTEGER|NUMERIC|INT)\b")


def humanize(identifier: str) -> str:
    """'BILLING_ADMIN' / 'billingAdmin' / 'billing-admin' -> 'billing admin'."""
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", identifier)
    s = re.sub(r"[_\-]+", " ", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def tokens(identifier: str) -> set[str]:
    return {t for t in humanize(identifier).split() if len(t) > 1}


def iter_source_files(root: Path) -> list[Path]:
    files: list[Path] = []
    total = 0
    if root.is_file():
        return [root] if root.suffix.lower() in SCAN_EXTENSIONS else []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(filenames):
            path = Path(dirpath) / name
            if path.suffix.lower() not in SCAN_EXTENSIONS or path.is_symlink():
                continue
            try:
                size = path.stat().st_size
            except OSError:
                continue
            if size > MAX_FILE_BYTES:
                continue
            total += size
            if total > MAX_TOTAL_BYTES or len(files) >= MAX_FILES:
                return files
            files.append(path)
    return files


def _classify(group: str, values: list[str]) -> str:
    g = humanize(group)
    vals = {humanize(v) for v in values}
    if re.search(r"\b(status|state|stage|phase|lifecycle)\b", g) or len(vals & _STATE_WORDS) >= 2:
        return "state"
    if re.search(r"\b(role|roles|permission|permissions|access level)\b", g) or len(vals & _ROLE_WORDS) >= 2:
        return "role"
    return "enum"


def _line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def _brace_body(text: str, start: int) -> str:
    depth, i = 1, start
    while i < len(text) and depth and i - start < 4000:
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
        i += 1
    return text[start : i - 1]


def _quoted(values: str) -> list[str]:
    return re.findall(r"['\"]([\w\- ]+)['\"]", values)


def scan_text(text: str, rel: str) -> list[CodeFinding]:
    """Scan one file's text. Pure function, easy to test."""
    findings: list[CodeFinding] = []
    enums: list[tuple[str, list[str], int]] = []
    suffix = Path(rel).suffix.lower()

    if suffix == ".py":
        for m in _ENUM_HEADERS[0].finditer(text):
            body = text[m.end() : m.end() + 3000]
            body = re.split(r"\n(?=\S)", body, maxsplit=1)[0]
            vals = [(mm.group(2) or mm.group(1)) for mm in _PY_MEMBER.finditer(body)]
            enums.append((m.group(1), vals, _line_of(text, m.start())))
    if suffix in {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".java", ".cs"}:
        for pat in _ENUM_HEADERS[1:]:
            for m in pat.finditer(text):
                body = _brace_body(text, m.end())
                if "(" in body and "=>" in body:
                    continue
                vals = []
                for mm in _BRACE_MEMBER.finditer(body):
                    vals.append(mm.group(2) or mm.group(1))
                enums.append((m.group(1), [v for v in vals if v], _line_of(text, m.start())))
        for m in _TS_UNION.finditer(text):
            enums.append((m.group(1), _quoted(m.group(2)), _line_of(text, m.start())))
    if suffix == ".sql":
        for m in _SQL_TYPE_ENUM.finditer(text):
            enums.append((m.group(1), _quoted(m.group(2)), _line_of(text, m.start())))
        for m in _SQL_CHECK.finditer(text):
            enums.append((m.group(1), _quoted(m.group(2)), _line_of(text, m.start())))
    if suffix == ".rb":
        for m in _RB_ENUM.finditer(text):
            vals = re.findall(r":?(\w+)\s*(?::|=>|,|$)", m.group(2))
            enums.append((m.group(1), [v for v in vals if not v.isdigit()], _line_of(text, m.start())))
    if suffix == ".go":
        groups: dict[str, list[str]] = {}
        first: dict[str, int] = {}
        for m in _GO_CONST.finditer(text):
            groups.setdefault(m.group(2), []).append(m.group(3))
            first.setdefault(m.group(2), _line_of(text, m.start()))
        for g, vals in groups.items():
            enums.append((g, vals, first[g]))

    for group, vals, line in enums:
        clean = [humanize(v) for v in vals if v and len(v) <= 40]
        if len(clean) < 2:
            continue
        kind = _classify(group, clean)
        for v in clean:
            findings.append(CodeFinding(kind=kind, value=v, file=rel, line=line, group=group))

    for lineno, line in enumerate(text.splitlines(), start=1):
        if len(line) > 400:
            continue
        seen: set[tuple[str, float]] = set()
        is_string = bool(re.search(r"\.string\(\)|CharField|String\b|@Size", line))
        for kind, pat in _LIMIT_PATTERNS:
            m = pat.search(line)
            if not m:
                continue
            if is_string and kind in {"max_value", "min_value"}:
                kind = "max_length" if kind == "max_value" else "min_length"
            if (kind, float(m.group(1))) in seen:
                continue
            seen.add((kind, float(m.group(1))))
            ident = _SQL_COL.match(line) or _LINE_IDENT.match(line)
            name = ident.group(1) if ident else ""
            if not name or name in {"const", "let", "var", "return", "max", "min"}:
                continue
            findings.append(
                CodeFinding(
                    kind="limit",
                    value=humanize(name),
                    file=rel,
                    line=lineno,
                    group=name,
                    number=float(m.group(1)),
                    limit_kind=kind,
                )
            )
    return findings


def scan_path(root: str | Path) -> tuple[list[CodeFinding], list[str]]:
    """Scan a directory (or file). Returns findings and warnings."""
    base = Path(root)
    warnings: list[str] = []
    if not base.exists():
        return [], [f"--code path not found: {root}"]
    findings: list[CodeFinding] = []
    files = iter_source_files(base)
    if len(files) >= MAX_FILES:
        warnings.append(f"code scan stopped at {MAX_FILES} files")
    for path in files:
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        rel = str(path.relative_to(base)) if base.is_dir() else path.name
        findings.extend(scan_text(text, rel))
    return findings, warnings


def enrich(model: StoryModel, findings: list[CodeFinding]) -> None:
    """Merge code findings into the story model (states, roles, field limits)."""
    if not findings:
        return
    model.code_findings = findings
    obj_toks = tokens(model.object)
    text_low = model.text.lower()

    def relevance(f: CodeFinding) -> int:
        g = tokens(f.group) - {"status", "state", "role", "type", "enum"}
        if g & obj_toks:
            return 2
        return 1 if any(t in text_low for t in g) else 0

    state_findings = sorted((f for f in findings if f.kind == "state"), key=lambda f: -relevance(f))
    code_states = list(dict.fromkeys(f.value for f in state_findings))
    for s in code_states:
        s = STATE_ALIASES.get(s, s)
        if s not in model.states and len(model.states) < MAX_STATES:
            model.states.append(s)
    added_roles = 0
    for f in findings:
        if f.kind != "role":
            continue
        role = ROLE_ALIASES.get(f.value, f.value)
        if role in model.roles or added_roles >= MAX_ROLES:
            continue
        generic = next((i for i, r in enumerate(model.roles) if " " not in r and r in role.split()), None)
        if generic is not None and model.roles[generic] not in model.actors:
            model.roles[generic] = role  # 'admin' from the story is the code's 'store admin'
        else:
            model.roles.append(role)
        added_roles += 1
    for field in model.fields:
        _apply_limits(field, findings)


def _apply_limits(field: DataField, findings: list[CodeFinding]) -> None:
    ftoks = tokens(field.name)
    best: dict[str, tuple[int, CodeFinding]] = {}
    for f in findings:
        if f.kind != "limit" or f.number is None:
            continue
        ctoks = tokens(f.group)
        overlap = len(ftoks & ctoks)
        if not overlap or not ctoks <= ftoks | {"field", "input", "value"}:
            continue
        cur = best.get(f.limit_kind)
        if cur is None or overlap > cur[0]:
            best[f.limit_kind] = (overlap, f)
    for kind, (_score, f) in sorted(best.items()):
        if kind in field.limits and field.limits[kind] != f.number:
            field.evidence.append(f"conflict: story says {kind}={field.limits[kind]:g}, code {f.file}:{f.line} says {f.number:g}")
            continue
        field.limits[kind] = float(f.number) if f.number is not None else 0.0
        field.evidence.append(f"code: {f.file}:{f.line} {f.group} {kind}={f.number:g}")
        if field.source == "story":
            field.source = "story+code"
