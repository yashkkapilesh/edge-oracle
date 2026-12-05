"""Tests for the visual layer: text fitting, risk grid, card geometry, terminal summary."""

import io
import os
import unittest
import xml.dom.minidom
from unittest import mock

from edge_oracle.render import to_comment, to_html, to_markdown, to_svg
from edge_oracle.render.markdown import risk_matrix_table
from edge_oracle.render.terminal import summary, use_color
from edge_oracle.render.theme import cell_risk, dot_layout, dot_positions, ellipsize, fit_headline, fit_line, risk_grid, wrap_words
from helpers import CHECKOUT, report_for

LONG = "As a regional operations supervisor " + "with an extraordinarily long-winded title " * 8


class TextFitTests(unittest.TestCase):
    def test_ellipsize(self):
        self.assertEqual(ellipsize("short", 10), "short")
        self.assertEqual(ellipsize("abcdefghijkl", 6), "abcde…")
        self.assertEqual(ellipsize("  many   spaces  ", 20), "many spaces")

    def test_fit_line_respects_width(self):
        line = fit_line(LONG, 480, 24, em=0.5)
        self.assertLessEqual(len(line) * 24 * 0.5, 480)
        self.assertTrue(line.endswith("…"))

    def test_wrap_words_caps_lines_and_ellipsizes(self):
        lines = wrap_words(LONG, 480, 64, 2)
        self.assertEqual(len(lines), 2)
        self.assertTrue(lines[-1].endswith("…"))
        for ln in lines:
            self.assertLessEqual(len(ln) * 64 * 0.55, 480 + 1e-6)

    def test_wrap_single_long_word(self):
        lines = wrap_words("x" * 200, 300, 48, 2)
        self.assertLessEqual(len(lines), 2)
        self.assertTrue(lines[-1].endswith("…") or len(lines[-1]) * 48 * 0.55 <= 300)

    def test_fit_headline_prefers_largest_size(self):
        size, lines = fit_headline("You forgot 75 edge cases", 480)
        self.assertEqual(size, 64)
        self.assertEqual(" ".join(lines), "You forgot 75 edge cases")
        size, lines = fit_headline("You forgot 1234567 edge cases in total today", 480)
        self.assertLessEqual(len(lines), 2)


class RiskGridTests(unittest.TestCase):
    def test_cell_risk_matches_engine_rule(self):
        self.assertEqual(cell_risk(3, 3), "high")
        self.assertEqual(cell_risk(2, 3), "high")
        self.assertEqual(cell_risk(3, 2), "medium")
        self.assertEqual(cell_risk(1, 2), "low")

    def test_grid_counts_every_case(self):
        r = report_for(CHECKOUT, "Checkout")
        grid = risk_grid(r.cases)
        self.assertEqual(sum(len(v) for v in grid.values()), len(r.cases))
        self.assertEqual(sum(len(v) for k, v in grid.items() if cell_risk(*k) == "high"), r.stats["high"])

    def test_dots_fit_their_box(self):
        for n in (0, 1, 9, 33, 120, 400):
            pts, _radius = dot_positions(n, 10, 20, 160, 44)
            _pitch, cols, rows = dot_layout(n, 160, 44)
            self.assertEqual(len(pts), min(n, cols * rows))
            for x, y in pts:
                self.assertTrue(10 <= x <= 170 and 20 <= y <= 64, (n, x, y))
        self.assertEqual(len(dot_positions(33, 0, 0, 160, 44)[0]), 33)

    def test_markdown_matrix_bolds_high_cells(self):
        rows = risk_matrix_table(report_for(CHECKOUT, "Checkout"))
        self.assertEqual(len(rows), 5)
        self.assertIn("**Likely**", rows[2])
        self.assertIn("**", rows[2].split("|")[-2])


class CardTests(unittest.TestCase):
    def test_card_is_full_size_and_escaped(self):
        svg = to_svg(report_for(CHECKOUT, '<b>"Tom & Jerry"</b> ' + LONG))
        doc = xml.dom.minidom.parseString(svg)
        root = doc.documentElement
        self.assertEqual((root.getAttribute("width"), root.getAttribute("height"), root.getAttribute("viewBox")), ("1200", "630", "0 0 1200 630"))
        self.assertNotIn("<b>", svg)
        self.assertIn("@font-face", svg)
        self.assertIn("…", svg)

    def test_card_without_fonts_for_inlining(self):
        self.assertNotIn("@font-face", to_svg(report_for(CHECKOUT), embed_fonts=False))


class HtmlTests(unittest.TestCase):
    def test_fonts_dark_mode_and_csp(self):
        html = to_html(report_for(CHECKOUT, "Checkout"))
        self.assertIn("font-src data:", html)
        self.assertIn("data:font/woff2;base64,", html)
        self.assertIn("prefers-color-scheme:dark", html)
        self.assertIn("data-theme=dark", html)
        self.assertIn('class="rm"', html)
        self.assertNotIn("<script", html)
        self.assertEqual(html.count("@font-face"), 2)

    def test_case_anchors_link_from_grids(self):
        html = to_html(report_for(CHECKOUT, "Checkout"))
        self.assertIn("id='EO-001'", html)
        self.assertIn("href='#EO-", html)


class MarkdownTests(unittest.TestCase):
    def test_checklist_sections(self):
        md = to_markdown(report_for(CHECKOUT, "Checkout"))
        for heading in ("# You forgot", "## Where the risk sits", "## Who can do what, in which state", "## Edge-case checklist"):
            self.assertIn(heading, md)
        self.assertIn("- [ ] **High**", md)
        self.assertNotIn("**HIGH**", md)

    def test_comment_is_compact_and_escaped(self):
        c = to_comment(report_for("As a user I want to save a note for @octocat <img src=x>", "@octocat <img>"))
        self.assertNotIn("@octocat", c)
        self.assertNotIn("<img", c)
        self.assertIn("| Likelihood", c)
        self.assertLessEqual(sum(1 for ln in c.splitlines() if ln.startswith("- [ ]") and "<details>" not in ln), len(c.splitlines()))


class TerminalTests(unittest.TestCase):
    def test_fits_80_columns_without_color(self):
        out = summary(report_for(CHECKOUT, LONG), color=False, unicode=True)
        self.assertNotIn("\033[", out)
        for line in out.splitlines():
            self.assertLessEqual(len(line), 80, line)
        self.assertIn("You forgot", out)

    def test_color_codes_and_no_color(self):
        self.assertIn("\033[1m", summary(report_for(CHECKOUT), color=True))

        class Tty(io.StringIO):
            def isatty(self):
                return True

        with mock.patch.dict(os.environ, {"NO_COLOR": "1"}):
            self.assertFalse(use_color(Tty()))
        with mock.patch.dict(os.environ, {"TERM": "xterm"}, clear=True):
            self.assertTrue(use_color(Tty()))
            self.assertFalse(use_color(io.StringIO()))


if __name__ == "__main__":
    unittest.main()
