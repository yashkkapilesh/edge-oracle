"""Command-line interface for edge-oracle."""

from __future__ import annotations

import argparse
import re
import sys
from importlib import resources
from pathlib import Path

from edge_oracle import __version__
from edge_oracle.codescan import enrich, scan_path
from edge_oracle.coverage import Feature, apply_coverage, parse_feature_file, parse_feature_text
from edge_oracle.engine import dedupe, filter_cases, generate, make_report, parse_min_risk, rank
from edge_oracle.extract import extract
from edge_oracle.inputs import InputError, load_stories
from edge_oracle.llm import LLMError, describe_request, detect_provider, suggest
from edge_oracle.models import CATEGORY_ORDER, Report, Story
from edge_oracle.packs import PackError, load_packs
from edge_oracle.render import OUT_FILES, RENDERERS
from edge_oracle.render.data import to_csv

EXIT_OK, EXIT_GATE, EXIT_USAGE = 0, 1, 2

EPILOG = """examples:
  edge-oracle --demo
  edge-oracle "As a shopper I want to apply a coupon code at checkout"
  edge-oracle story.md --feature tests/checkout.feature --code ./src --out edge-report/
  edge-oracle jira-export.csv --format csv > edge-cases.csv
  edge-oracle story.md --format gherkin --min-risk high --max 23 > edge-cases.feature

exit codes: 0 ok, 1 --max-forgotten exceeded, 2 usage or input error.
Nothing is sent over the network unless you pass --llm."""


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="edge-oracle",
        description="The unhappy-path generator: turn a user story into the edge cases you forgot "
        "(state x permission x data-boundary matrix). Deterministic, local, stdlib-only.",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("story", nargs="?", help="story text, a .md/.txt file, a Jira/Linear CSV export, or '-' for stdin")
    p.add_argument("--demo", action="store_true", help="run on the bundled checkout-with-coupon example (no setup, no key)")
    p.add_argument("--feature", metavar="FILE", help="existing Gherkin .feature file: mark cases it already covers")
    p.add_argument("--code", metavar="DIR", help="scan source code (regex only, never executed) for states, roles, enums and limits")
    p.add_argument("-f", "--format", choices=sorted(RENDERERS), default="md", help="stdout format (default: md)")
    p.add_argument("-o", "--out", metavar="DIR", help="write every format (md, feature, json, csv, html, svg, badge) to DIR")
    p.add_argument("--max", type=int, default=0, metavar="N", help="keep only the top N forgotten cases by risk (0 = all)")
    p.add_argument("--categories", metavar="LIST", help=f"comma-separated categories: {','.join(CATEGORY_ORDER)}")
    p.add_argument("--min-risk", metavar="LEVEL", default="low", help="low|medium|high or a score 1-9 (likelihood x impact)")
    p.add_argument("--packs", metavar="DIR", action="append", default=[], help="extra pattern-pack directory or JSON file (repeatable)")
    p.add_argument("--only-packs", metavar="LIST", help="comma-separated pack ids to use (default: all)")
    p.add_argument("--list-packs", action="store_true", help="list available pattern packs and exit")
    p.add_argument("--row", metavar="KEY", help="for CSV exports: analyse only the row with this issue key (or 1-based index)")
    p.add_argument("--max-forgotten", type=int, metavar="N", help="exit 1 if more than N edge cases are forgotten (CI gate)")
    p.add_argument("--llm", action="store_true", help="also ask an LLM (BYOK via env vars) for story-specific cases; off by default")
    p.add_argument("--llm-provider", choices=["anthropic", "openai", "ollama"], help="force an LLM provider (default: auto from env)")
    p.add_argument("-q", "--quiet", action="store_true", help="no summary on stderr")
    p.add_argument("--version", action="version", version=f"edge-oracle {__version__}")
    return p


def _demo_inputs() -> tuple[list[Story], Feature]:
    root = resources.files("edge_oracle") / "demo"
    text = (root / "checkout-coupon.md").read_text(encoding="utf-8")
    feature = parse_feature_text((root / "checkout-coupon.feature").read_text(encoding="utf-8"), "checkout-coupon.feature")
    title = text.strip().splitlines()[0].lstrip("# ").strip()
    return [Story(text=text, title=title, key="checkout-coupon", source="demo")], feature


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "story"


def analyse(story: Story, args: argparse.Namespace, packs, feature: Feature | None, findings, warnings) -> Report:
    model = extract(story)
    if findings:
        enrich(model, findings)
    cases = rank(dedupe(generate(model, packs)))
    total = len(cases)
    if args.llm:
        provider = detect_provider(args.llm_provider)
        print(describe_request(provider, model, cases), file=sys.stderr)
        extra = suggest(model, cases, provider)
        cases = rank(cases + extra)
        total += len(extra)
    categories = [c.strip() for c in args.categories.split(",")] if args.categories else None
    cases = filter_cases(cases, categories, parse_min_risk(args.min_risk))
    forgotten, covered = apply_coverage(cases, feature)
    feature_name = Path(feature.path).name if feature else ""
    return make_report(model, forgotten, covered, total_generated=total, max_cases=args.max, feature_file=feature_name, warnings=warnings)


def _write_outputs(report: Report, out_dir: Path) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for fmt, name in OUT_FILES.items():
        path = out_dir / name
        path.write_text(RENDERERS[fmt](report), encoding="utf-8")
        written.append(path)
    return written


def _stdout(reports: list[Report], fmt: str) -> str:
    if fmt == "json" and len(reports) > 1:
        import json

        from edge_oracle.render.data import report_dict

        return json.dumps([report_dict(r) for r in reports], indent=2, ensure_ascii=False) + "\n"
    if fmt == "csv":
        return "".join(to_csv(r, header=(i == 0)) for i, r in enumerate(reports))
    sep = "\n\n" if fmt not in {"svg", "html"} else "\n"
    return sep.join(RENDERERS[fmt](r) for r in reports)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        packs = load_packs(args.packs, [p.strip() for p in args.only_packs.split(",")] if args.only_packs else None)
    except (PackError, OSError) as exc:
        print(f"edge-oracle: {exc}", file=sys.stderr)
        return EXIT_USAGE
    if args.list_packs:
        for p in packs:
            print(f"{p.id:<16} {p.category:<15} {len(p.cases):>3} cases  {p.name}  [{p.origin}]")
        return EXIT_OK
    if args.categories:
        bad = [c for c in args.categories.split(",") if c.strip() not in CATEGORY_ORDER]
        if bad:
            print(f"edge-oracle: unknown categories: {', '.join(bad)}", file=sys.stderr)
            return EXIT_USAGE
    try:
        parse_min_risk(args.min_risk)
        feature: Feature | None = None
        if args.demo:
            stories, feature = _demo_inputs()
        elif args.story:
            stories = load_stories(args.story)
        else:
            parser.print_usage(sys.stderr)
            print("edge-oracle: give a story (text, file or '-') or use --demo", file=sys.stderr)
            return EXIT_USAGE
        if args.feature:
            feature = parse_feature_file(args.feature)
        if args.row:
            stories = [s for i, s in enumerate(stories, 1) if args.row in (s.key, str(i))]
            if not stories:
                raise InputError(f"no CSV row matches --row {args.row}")
    except (InputError, ValueError, OSError) as exc:
        print(f"edge-oracle: {exc}", file=sys.stderr)
        return EXIT_USAGE

    findings, warnings = ([], [])
    if args.code:
        findings, warnings = scan_path(args.code)
    reports: list[Report] = []
    for story in stories:
        try:
            reports.append(analyse(story, args, packs, feature, findings, warnings))
        except LLMError as exc:
            print(f"edge-oracle: LLM step failed: {exc}", file=sys.stderr)
            return EXIT_USAGE
        except ValueError as exc:
            print(f"edge-oracle: {exc}", file=sys.stderr)
            return EXIT_USAGE

    if args.out:
        base = Path(args.out)
        for r in reports:
            target = base if len(reports) == 1 else base / _slug(r.model.key or r.model.title)
            written = _write_outputs(r, target)
            if not args.quiet:
                print(f"edge-oracle: wrote {len(written)} files to {target}", file=sys.stderr)
    else:
        sys.stdout.write(_stdout(reports, args.format))

    if not args.quiet:
        for r in reports:
            s = r.stats
            cov = f", {s['covered']} already covered" if r.feature_file else ""
            print(f"edge-oracle: {r.model.title[:60]}: you forgot {s['forgotten']} edge cases ({s['high']} high risk{cov})", file=sys.stderr)
    if args.max_forgotten is not None and any(r.stats["forgotten_total"] > args.max_forgotten for r in reports):
        return EXIT_GATE
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
