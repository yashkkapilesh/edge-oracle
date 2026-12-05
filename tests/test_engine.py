import json
import tempfile
import unittest
from pathlib import Path

from edge_oracle.engine import dedupe, filter_cases, parse_min_risk, risk_label, similar
from edge_oracle.models import EdgeCase
from edge_oracle.packs import PackError, load_builtin_packs, load_pack_dir, render_template, validate_pack
from helpers import CHECKOUT, report_for


class PackTests(unittest.TestCase):
    def test_builtin_packs_are_valid(self):
        packs = load_builtin_packs()
        self.assertGreaterEqual(len(packs), 15)
        self.assertGreaterEqual(sum(len(p.cases) for p in packs), 100)

    def test_invalid_pack_rejected(self):
        with self.assertRaises(PackError):
            validate_pack({"id": "x", "name": "x", "category": "nope", "cases": []}, "test")
        with self.assertRaises(PackError):
            validate_pack(
                {
                    "id": "x",
                    "name": "x",
                    "category": "inputs",
                    "scope": "field",
                    "cases": [{"id": "a", "title": "t", "given": "g", "when": "w", "then": "t", "likelihood": 2, "impact": 2}],
                },
                "test",
            )

    def test_render_template_defaults_and_no_eval(self):
        self.assertEqual(render_template("{field} max {max_length|255}", {"field": "name"}), "name max 255")
        self.assertEqual(render_template("{__class__}", {}), "{__class__}")

    def test_community_pack_dir(self):
        pack = {
            "id": "custom",
            "name": "Custom",
            "category": "business-rules",
            "scope": "story",
            "cases": [{"id": "gdpr", "title": "Custom rule for {object}", "given": "g", "when": "w", "then": "t", "likelihood": 3, "impact": 3, "signals": ["custom"]}],
        }
        with tempfile.TemporaryDirectory() as d:
            Path(d, "custom.json").write_text(json.dumps(pack), encoding="utf-8")
            packs = load_pack_dir(d)
        self.assertEqual(packs[0].id, "custom")


class EngineTests(unittest.TestCase):
    def test_checkout_generates_matrix_cases(self):
        r = report_for(CHECKOUT, "Checkout")
        titles = [c.title for c in r.cases]
        self.assertTrue(any("archived" in t for t in titles))  # state x action
        self.assertTrue(any(t.startswith("Admin tries") for t in titles))  # role x action
        self.assertTrue(any("Coupon code at and beyond" in t for t in titles))  # data boundary
        self.assertTrue(any("Multiple coupons" in t for t in titles))  # domain pack

    def test_story_limit_flows_into_examples(self):
        r = report_for(CHECKOUT)
        case = next(c for c in r.cases if c.key == "inputs-text:max-length:coupon code")
        self.assertIn("21 characters", case.examples)

    def test_ids_ranked_by_risk(self):
        r = report_for(CHECKOUT)
        self.assertEqual(r.cases[0].id, "EO-001")
        order = ["high", "medium", "low"]
        ranks = [order.index(c.risk_label) for c in r.cases]
        self.assertEqual(ranks, sorted(ranks))

    def test_same_input_same_output(self):
        a = [c.to_dict() for c in report_for(CHECKOUT).cases]
        b = [c.to_dict() for c in report_for(CHECKOUT).cases]
        self.assertEqual(a, b)

    def test_keyword_gated_packs(self):
        r = report_for("As a user I want to change my display name.")
        self.assertFalse(any(c.pack == "payments" for c in r.cases))
        self.assertFalse(any(c.pack == "imports" for c in r.cases))

    def test_risk_labels(self):
        self.assertEqual(risk_label(9, 3), "high")
        self.assertEqual(risk_label(6, 3), "high")
        self.assertEqual(risk_label(6, 2), "medium")
        self.assertEqual(risk_label(2, 1), "low")

    def test_filters(self):
        r = report_for(CHECKOUT)
        high = filter_cases(r.cases, None, parse_min_risk("high"))
        self.assertTrue(high and all(c.risk_label == "high" for c in high))
        perms = filter_cases(r.cases, ["permissions"], parse_min_risk("low"))
        self.assertTrue(perms and all(c.category == "permissions" for c in perms))
        with self.assertRaises(ValueError):
            parse_min_risk("extreme")

    def test_dedupe_and_similarity(self):
        a = EdgeCase(key="a", category="inputs", title="Email is empty", given="", when="", then="", likelihood=1, impact=1, risk=1)
        b = EdgeCase(key="b", category="inputs", title="Email is empty!", given="", when="", then="", likelihood=3, impact=3, risk=9)
        out = dedupe([a, b])
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0].risk, 9)
        self.assertTrue(similar("Coupon applied twice by two users", "Two users apply the coupon twice"))
        self.assertFalse(similar("Coupon expired", "Screen reader support"))

    def test_max_limits_headline(self):
        from edge_oracle.engine import make_report

        r = report_for(CHECKOUT)
        r2 = make_report(r.model, r.cases, [], total_generated=len(r.cases), max_cases=23)
        self.assertEqual(r2.forgotten, 23)
        self.assertEqual(r2.stats["forgotten_total"], len(r.cases))


if __name__ == "__main__":
    unittest.main()
