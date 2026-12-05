import unittest

from edge_oracle.codescan import enrich, humanize, scan_path, scan_text
from edge_oracle.coverage import apply_coverage, parse_feature_file, parse_feature_text
from edge_oracle.engine import dedupe, generate, rank
from edge_oracle.extract import extract
from edge_oracle.models import Story
from edge_oracle.packs import load_packs
from helpers import CHECKOUT, EXAMPLES


class CoverageTests(unittest.TestCase):
    def test_parse_feature(self):
        feat = parse_feature_text(
            "Feature: X\n  @tag\n  Scenario Outline: Empty email\n    When I enter <v>\n    Then error\n    Examples:\n      | v |\n      | blank |\n"
        )
        self.assertEqual(feat.name, "X")
        self.assertEqual(len(feat.scenarios), 1)
        self.assertEqual(feat.scenarios[0].tags, ["@tag"])
        self.assertIn("blank", feat.scenarios[0].text)

    def test_existing_feature_marks_cases_covered(self):
        model = extract(Story(text=CHECKOUT))
        cases = rank(dedupe(generate(model, load_packs())))
        feature = parse_feature_file(EXAMPLES / "features" / "checkout-coupon.feature")
        forgotten, covered = apply_coverage(cases, feature)
        keys = {c.key for c in covered}
        self.assertIn("inputs-text:empty:coupon code", keys)
        self.assertIn("concurrency:double-submit", keys)
        self.assertNotIn("security:audit", keys)  # "trailing" must not match "audit trail"
        self.assertEqual(len(forgotten) + len(covered), len(cases))
        self.assertTrue(all(c.covered_by for c in covered))

    def test_no_feature_means_nothing_covered(self):
        model = extract(Story(text=CHECKOUT))
        cases = generate(model, load_packs())
        forgotten, covered = apply_coverage(cases, None)
        self.assertEqual(covered, [])
        self.assertEqual(len(forgotten), len(cases))


class CodeScanTests(unittest.TestCase):
    def test_python_enum_and_django_limit(self):
        src = 'class OrderStatus(Enum):\n    DRAFT = "draft"\n    PAID = "paid"\n\nname = models.CharField(max_length=80)\n'
        found = scan_text(src, "m.py")
        self.assertEqual({f.value for f in found if f.kind == "state"}, {"draft", "paid"})
        limit = next(f for f in found if f.kind == "limit")
        self.assertEqual((limit.group, limit.limit_kind, limit.number), ("name", "max_length", 80.0))

    def test_ts_enum_union_and_zod(self):
        src = 'export enum Role { Admin = "admin", Viewer = "viewer" }\ntype S = "open" | "closed";\n  title: z.string().max(120),\n'
        found = scan_text(src, "a.ts")
        self.assertEqual({f.value for f in found if f.kind == "role"}, {"admin", "viewer"})
        self.assertTrue(any(f.limit_kind == "max_length" and f.number == 120 for f in found))
        self.assertFalse(any(f.limit_kind == "max_value" for f in found))

    def test_sql_check_enum(self):
        found = scan_text("status TEXT CHECK (status IN ('active', 'archived'))", "s.sql")
        self.assertEqual({f.value for f in found if f.kind == "state"}, {"active", "archived"})

    def test_humanize(self):
        self.assertEqual(humanize("BILLING_ADMIN"), "billing admin")
        self.assertEqual(humanize("couponCode"), "coupon code")

    def test_enrich_detects_story_code_conflict(self):
        findings, warnings = scan_path(EXAMPLES / "code")
        self.assertEqual(warnings, [])
        model = extract(Story(text=CHECKOUT))
        enrich(model, findings)
        self.assertIn("draft", model.states)
        self.assertIn("store admin", model.roles)
        coupon = next(f for f in model.fields if f.name == "coupon code")
        self.assertTrue(any(e.startswith("conflict:") for e in coupon.evidence))
        cases = generate(model, load_packs())
        self.assertTrue(any(c.source == "code" and c.risk == 9 for c in cases))

    def test_skips_vendor_dirs_and_missing_path(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as d:
            nm = Path(d, "node_modules")
            nm.mkdir()
            (nm / "x.ts").write_text('enum Status { Draft = "draft", Paid = "paid" }', encoding="utf-8")
            findings, _ = scan_path(d)
        self.assertEqual(findings, [])
        self.assertEqual(scan_path("/nonexistent/path/xyz")[0], [])


if __name__ == "__main__":
    unittest.main()
