from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ProductSiteTests(unittest.TestCase):
    def setUp(self):
        self.page = (ROOT / "site/index.html").read_text()
        self.sitemap = (ROOT / "site/sitemap.xml").read_text()
        self.robots = (ROOT / "site/robots.txt").read_text()

    def test_product_page_has_distinct_failover_positioning(self):
        self.assertIn("<title>Plan Relay | Codex Plan Failover for Codex, Gemini CLI and Antigravity</title>", self.page)
        self.assertIn("Codex Plan failover", self.page)
        self.assertIn("CC Switch subscription-first routing", self.page)

    def test_canonical_and_structured_data_point_to_first_party_origin(self):
        self.assertIn('rel="canonical" href="https://yyfmi-dot.github.io/codex-plan-router/"', self.page)
        self.assertIn('"alternateName":["Codex Plan Router","Codex Plan Failover"]', self.page)
        self.assertIn('"codeRepository":"https://github.com/yyfmi-dot/codex-plan-router"', self.page)

    def test_sitemap_and_robots_are_consistent(self):
        self.assertIn("https://yyfmi-dot.github.io/codex-plan-router/sitemap.xml", self.robots)
        self.assertRegex(self.sitemap, r"<loc>https://yyfmi-dot\.github\.io/codex-plan-router/</loc>")
        self.assertIn("<lastmod>", self.sitemap)


if __name__ == "__main__":
    unittest.main()
