"""Shared test helpers."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

EXAMPLES = ROOT / "examples"

from edge_oracle.engine import dedupe, generate, make_report, rank
from edge_oracle.extract import extract
from edge_oracle.models import Report, Story
from edge_oracle.packs import load_packs

CHECKOUT = (EXAMPLES / "stories" / "checkout-coupon.md").read_text(encoding="utf-8")


def report_for(text: str, title: str = "Story") -> Report:
    model = extract(Story(text=text, title=title))
    cases = rank(dedupe(generate(model, load_packs())))
    return make_report(model, cases, [], total_generated=len(cases))
