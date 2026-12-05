"""Load stories from text, Markdown/plain-text files, or Jira/Linear CSV exports."""

from __future__ import annotations

import csv
import io
import re
import sys
from pathlib import Path

from edge_oracle.models import Story

MAX_INPUT_BYTES = 1_000_000  # 1 MB per input file
MAX_CSV_ROWS = 500

TITLE_COLUMNS = ("summary", "title", "name", "issue summary")
DESC_COLUMNS = ("description", "body", "issue description", "details")
KEY_COLUMNS = ("issue key", "key", "id", "identifier", "issue id", "ticket")


class InputError(ValueError):
    """Raised when an input cannot be read or parsed."""


def read_text_file(path: Path, limit: int = MAX_INPUT_BYTES) -> str:
    """Read a UTF-8 text file with a hard size cap (inputs are untrusted)."""
    try:
        size = path.stat().st_size
    except OSError as exc:
        raise InputError(f"cannot read {path}: {exc}") from exc
    if size > limit:
        raise InputError(f"{path} is {size} bytes; the limit is {limit} bytes")
    data = path.read_bytes()
    return data.decode("utf-8-sig", errors="replace")


def _title_from_text(text: str) -> str:
    for line in text.splitlines():
        stripped = line.strip().lstrip("#").strip()
        if stripped:
            return stripped[:120]
    return "Untitled story"


def _find_col(headers: list[str], candidates: tuple[str, ...]) -> str | None:
    lowered = {h.strip().lower(): h for h in headers if h}
    for cand in candidates:
        if cand in lowered:
            return lowered[cand]
    return None


def parse_csv_export(text: str, source: str = "csv") -> list[Story]:
    """Parse a Jira or Linear CSV export; one story per row."""
    reader = csv.DictReader(io.StringIO(text))
    headers = list(reader.fieldnames or [])
    if not headers:
        raise InputError("CSV has no header row")
    title_col = _find_col(headers, TITLE_COLUMNS)
    desc_col = _find_col(headers, DESC_COLUMNS)
    key_col = _find_col(headers, KEY_COLUMNS)
    ac_cols = [h for h in headers if h and "acceptance criteria" in h.lower()]
    if not title_col and not desc_col:
        raise InputError("CSV needs a Summary/Title or Description column (Jira and Linear exports have these)")
    stories: list[Story] = []
    for i, row in enumerate(reader):
        if i >= MAX_CSV_ROWS:
            break
        title = (row.get(title_col) or "").strip() if title_col else ""
        desc = (row.get(desc_col) or "").strip() if desc_col else ""
        parts = [p for p in (title, desc) if p]
        for col in ac_cols:
            ac = (row.get(col) or "").strip()
            if ac:
                parts.append("Acceptance criteria:\n" + ac)
        text_row = "\n\n".join(parts).strip()
        if not text_row:
            continue
        key = (row.get(key_col) or "").strip() if key_col else ""
        stories.append(
            Story(
                text=text_row,
                title=title or _title_from_text(text_row),
                key=key or f"row-{i + 1}",
                source=source,
            )
        )
    if not stories:
        raise InputError("CSV contained no stories")
    return stories


def load_stories(arg: str) -> list[Story]:
    """Resolve a CLI story argument: '-' (stdin), a file path, or literal text."""
    if arg == "-":
        text = sys.stdin.read(MAX_INPUT_BYTES + 1)
        if len(text) > MAX_INPUT_BYTES:
            raise InputError("stdin input exceeds 1 MB")
        return [Story(text=text, title=_title_from_text(text), source="stdin")]
    path = Path(arg)
    looks_like_path = len(arg) < 4096 and "\n" not in arg
    if looks_like_path and path.is_file():
        suffix = path.suffix.lower()
        if suffix == ".feature":
            raise InputError("a .feature file is not a story; pass it with --feature to compute coverage")
        text = read_text_file(path)
        if suffix == ".csv":
            return parse_csv_export(text, source=path.name)
        return [Story(text=text, title=_title_from_text(text), key=path.stem, source=path.name)]
    if looks_like_path and re.search(r"\.(md|txt|csv|markdown)$", arg, re.I):
        raise InputError(f"file not found: {arg}")
    if len(arg) > MAX_INPUT_BYTES:
        raise InputError("story text exceeds 1 MB")
    return [Story(text=arg, title=_title_from_text(arg), source="text")]
