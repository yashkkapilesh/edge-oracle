"""Shared visual foundations: fonts, palette, the risk grid and text fitting.

Everything here is deterministic and stdlib-only. Fonts are bundled (OFL, see
``assets/fonts/``) and embedded as base64 data URIs so reports and cards stay
self-contained.
"""

from __future__ import annotations

import base64
from functools import lru_cache
from importlib import resources

from edge_oracle.engine import risk_label
from edge_oracle.models import EdgeCase

# Palette (PM tools family neutrals + edge-oracle's caution yellow).
YELLOW = "#FFCC00"
INK = "#111111"
INK_2 = "#555555"
RULE = "#E4E4E4"
PAPER = "#FFFFFF"
LOW_FILL = "#F1F1F1"

SANS = '"Schibsted Grotesk", ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif'
MONO = '"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace'

FAMILY_LINE = "Part of the PM tools family"
REPO_SHORT = "github.com/yashkkapilesh/edge-oracle"

# Likelihood and impact are 1-3 in the engine. Words, not numbers, on every surface.
LIKELIHOOD_WORDS = {3: "Likely", 2: "Possible", 1: "Unlikely"}
IMPACT_WORDS = {1: "Minor", 2: "Moderate", 3: "Severe"}
RISK_WORDS = {"high": "High", "medium": "Medium", "low": "Low"}


@lru_cache(maxsize=4)
def font_b64(name: str) -> str:
    data = (resources.files("edge_oracle") / "assets" / "fonts" / name).read_bytes()
    return base64.b64encode(data).decode("ascii")


def font_face_css(mono: bool = True) -> str:
    """@font-face rules with embedded WOFF2 data URIs (needs ``font-src data:`` in the CSP)."""
    css = (
        "@font-face{font-family:'Schibsted Grotesk';font-style:normal;font-weight:400 900;font-display:swap;"
        f"src:url(data:font/woff2;base64,{font_b64('schibsted-grotesk.woff2')}) format('woff2')}}"
    )
    if mono:
        css += (
            "@font-face{font-family:'JetBrains Mono';font-style:normal;font-weight:400 700;font-display:swap;"
            f"src:url(data:font/woff2;base64,{font_b64('jetbrains-mono.woff2')}) format('woff2')}}"
        )
    return css


# ---------------------------------------------------------------- risk grid


def cell_risk(likelihood: int, impact: int) -> str:
    """Risk label of a likelihood x impact cell, using the engine's own rule."""
    return risk_label(likelihood * impact, impact)


def risk_grid(cases: list[EdgeCase]) -> dict[tuple[int, int], list[EdgeCase]]:
    """Group cases into the 3 x 3 likelihood x impact grid (keys are (likelihood, impact))."""
    grid: dict[tuple[int, int], list[EdgeCase]] = {(li, im): [] for li in (1, 2, 3) for im in (1, 2, 3)}
    for c in cases:
        key = (min(3, max(1, c.likelihood)), min(3, max(1, c.impact)))
        grid[key].append(c)
    return grid


def dot_layout(n: int, width: float, height: float, max_pitch: float = 14.0, min_pitch: float = 3.0) -> tuple[float, int, int]:
    """Largest dot pitch (and its columns, rows) that fits ``n`` dots in a width x height box."""
    if n <= 0:
        return max_pitch, 0, 0
    pitch = max_pitch
    while pitch > min_pitch:
        cols, rows = int(width // pitch), int(height // pitch)
        if cols * rows >= n:
            return pitch, cols, rows
        pitch -= 0.5
    pitch = min_pitch
    return pitch, max(1, int(width // pitch)), max(1, int(height // pitch))


def dot_positions(n: int, x: float, y: float, width: float, height: float, max_pitch: float = 14.0) -> tuple[list[tuple[float, float]], float]:
    """Centres for ``n`` dots packed row by row from the bottom-left of the box, plus the dot radius."""
    pitch, cols, rows = dot_layout(n, width, height, max_pitch)
    if not cols:
        return [], 0.0
    pts = []
    for i in range(min(n, cols * rows)):
        r, c = divmod(i, cols)
        pts.append((round(x + pitch * (c + 0.5), 2), round(y + height - pitch * (r + 0.5), 2)))
    return pts, round(pitch * 0.34, 2)


# ------------------------------------------------------------- text fitting


def text_width(text: str, size: float, em: float = 0.55) -> float:
    """Estimated rendered width: ``em`` x size per character (0.55 suits Schibsted 800)."""
    return len(text) * size * em


def ellipsize(text: str, max_chars: int) -> str:
    text = " ".join(str(text).split())
    if max_chars < 1:
        return ""
    if len(text) <= max_chars:
        return text
    return text[: max(0, max_chars - 1)].rstrip() + "…"


def fit_line(text: str, width: float, size: float, em: float = 0.55) -> str:
    """One line, truncated with an ellipsis so it fits ``width``."""
    return ellipsize(text, int(width // (size * em)))


def wrap_words(text: str, width: float, size: float, max_lines: int, em: float = 0.55) -> list[str]:
    """Greedy word wrap into at most ``max_lines`` lines; the last line is ellipsized if needed."""
    max_chars = max(1, int(width // (size * em)))
    words = " ".join(str(text).split()).split(" ")
    lines: list[str] = []
    cur = ""
    i = 0
    while i < len(words):
        w = words[i]
        cand = f"{cur} {w}" if cur else w
        if len(cand) <= max_chars:
            cur = cand
            i += 1
            continue
        if not cur:  # a single word longer than the line
            cur = w
            i += 1
        if len(lines) == max_lines - 1:
            break
        lines.append(ellipsize(cur, max_chars))
        cur = ""
    rest = " ".join([cur, *words[i:]]).strip()
    if rest:
        lines.append(ellipsize(rest, max_chars))
    return [ln for ln in lines if ln][:max_lines]


def fit_headline(text: str, width: float, sizes: tuple[int, ...] = (64, 60, 56, 52, 48), max_lines: int = 2, em: float = 0.55) -> tuple[int, list[str]]:
    """Pick the largest size at which ``text`` wraps into ``max_lines`` without truncation."""
    for size in sizes:
        lines = wrap_words(text, width, size, max_lines, em)
        if " ".join(lines) == " ".join(text.split()):
            return size, lines
    size = sizes[-1]
    return size, wrap_words(text, width, size, max_lines, em)
