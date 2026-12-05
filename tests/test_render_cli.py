import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from edge_oracle import llm
from edge_oracle.cli import main
from edge_oracle.inputs import InputError, load_stories, parse_csv_export
from edge_oracle.render import to_badge, to_comment, to_csv, to_gherkin, to_html, to_json, to_markdown, to_svg
from edge_oracle.render.data import csv_safe
from helpers import CHECKOUT, EXAMPLES, report_for

EVIL = 'As a <script>alert("x")</script> user, I want to edit the name "<img src=x onerror=alert(1)>".'


def run(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class RenderTests(unittest.TestCase):
    def test_html_is_escaped_and_has_csp(self):
        html = to_html(report_for(EVIL, EVIL))
        self.assertIn("Content-Security-Policy", html)
        self.assertIn("default-src 'none'", html)
        self.assertNotIn("<script>", html)
        self.assertNotIn("<img src=x", html)

    def test_svg_is_escaped_and_well_formed(self):
        import xml.dom.minidom

        svg = to_svg(report_for(EVIL, EVIL))
        xml.dom.minidom.parseString(svg)
        self.assertNotIn("<script", svg)
        self.assertIn("You forgot", svg)

    def test_gherkin_outline_with_examples(self):
        g = to_gherkin(report_for(CHECKOUT, "Checkout"))
        self.assertIn("Feature: Edge cases for Checkout", g)
        self.assertIn("Scenario Outline:", g)
        self.assertIn("Examples:", g)
        self.assertIn("| value |", g)

    def test_json_csv_markdown_badge(self):
        r = report_for(CHECKOUT, "Checkout")
        data = json.loads(to_json(r))
        self.assertEqual(data["stats"]["forgotten"], len(data["cases"]))
        self.assertIn("permission_state", data["matrix"])
        self.assertTrue(to_csv(r).startswith("id,summary,category"))
        self.assertIn("# You forgot", to_markdown(r))
        self.assertIn("img.shields.io/badge/edge%20cases-", to_badge(r))
        self.assertIn("<details>", to_comment(r))

    def test_csv_formula_injection_neutralised(self):
        self.assertEqual(csv_safe("=1+1"), "'=1+1")
        self.assertEqual(csv_safe("ok"), "ok")

    def test_markdown_neutralises_mentions_and_html(self):
        md = to_markdown(report_for("As a user I want to save a note for @octocat <b>now</b>", "@octocat <b>"))
        self.assertNotIn("@octocat", md)
        self.assertNotIn("<b>", md)


class InputTests(unittest.TestCase):
    def test_jira_csv(self):
        stories = parse_csv_export((EXAMPLES / "stories" / "jira-export.csv").read_text(encoding="utf-8"))
        self.assertEqual([s.key for s in stories], ["SHOP-101", "SHOP-102"])
        self.assertIn("Acceptance criteria", stories[0].text)

    def test_linear_csv(self):
        stories = parse_csv_export("ID,Title,Description\nENG-1,Export,As a user I want to export\n")
        self.assertEqual(stories[0].key, "ENG-1")

    def test_feature_as_story_rejected(self):
        with self.assertRaises(InputError):
            load_stories(str(EXAMPLES / "features" / "checkout-coupon.feature"))

    def test_literal_text(self):
        self.assertEqual(load_stories("As a user I want X")[0].source, "text")


class CliTests(unittest.TestCase):
    def test_demo_runs_keyless(self):
        code, out, err = run(["--demo"])
        self.assertEqual(code, 0)
        self.assertIn("You forgot", out)
        self.assertIn("already covered", err)

    def test_out_dir_writes_all_formats(self):
        with tempfile.TemporaryDirectory() as d:
            code, _, _ = run([str(EXAMPLES / "stories" / "checkout-coupon.md"), "--out", d, "-q"])
            self.assertEqual(code, 0)
            names = sorted(p.name for p in Path(d).iterdir())
        self.assertEqual(names, ["badge.md", "card.svg", "edge-cases.csv", "edge-cases.feature", "edge-cases.json", "edge-cases.md", "report.html"])

    def test_gate_exit_code(self):
        code, _, _ = run(["--demo", "-q", "--max-forgotten", "0", "--format", "json"])
        self.assertEqual(code, 1)

    def test_usage_errors(self):
        self.assertEqual(run([])[0], 2)
        self.assertEqual(run(["--demo", "--categories", "bogus"])[0], 2)
        self.assertEqual(run(["missing-file.md"])[0], 2)

    def test_csv_row_selection_and_max(self):
        code, out, _ = run([str(EXAMPLES / "stories" / "jira-export.csv"), "--row", "SHOP-102", "--format", "json", "--max", "5", "-q"])
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["story"]["key"], "SHOP-102")
        self.assertEqual(len(data["cases"]), 5)

    def test_list_packs(self):
        code, out, _ = run(["--list-packs"])
        self.assertEqual(code, 0)
        self.assertIn("payments", out)


class LLMTests(unittest.TestCase):
    def test_llm_requires_key(self):
        with mock.patch.dict(os.environ, {}, clear=True), self.assertRaises(llm.LLMError):
            llm.detect_provider()

    def test_llm_suggestions_are_labelled_and_deduped(self):
        r = report_for(CHECKOUT)
        reply = {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(
                        [
                            {"title": r.cases[0].title, "category": "inputs", "given": "g", "when": "w", "then": "t", "likelihood": 3, "impact": 3},
                            {
                                "title": "Coupon applied to a gift card purchase",
                                "category": "business-rules",
                                "given": "g",
                                "when": "w",
                                "then": "t",
                                "likelihood": 2,
                                "impact": 9,
                            },
                        ]
                    ),
                }
            ]
        }
        sent = {}

        def fake(url, headers, body):
            sent.update(url=url, body=json.loads(body))
            return reply

        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}, clear=True):
            extra = llm.suggest(r.model, r.cases, "anthropic", transport=fake)
        self.assertEqual(len(extra), 1)
        self.assertEqual(extra[0].source, "llm")
        self.assertIn("llm-suggested", extra[0].tags)
        self.assertEqual(extra[0].impact, 3)  # clamped
        self.assertTrue(sent["url"].startswith("https://"))
        self.assertNotIn("test-key", json.dumps(sent["body"]))

    def test_rejects_plain_http_remote(self):
        env = {"OPENAI_API_KEY": "k", "OPENAI_BASE_URL": "http://example.com/v1"}
        with mock.patch.dict(os.environ, env, clear=True), self.assertRaises(llm.LLMError):
            llm.call_llm("openai", "hi", transport=lambda *a: {})


if __name__ == "__main__":
    unittest.main()
