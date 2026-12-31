from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class ProductSiteTests(unittest.TestCase):
    def setUp(self):
        self.page = (ROOT / "site/index.html").read_text()
        self.why = (ROOT / "site/why-route-fuse.html").read_text()
        self.sitemap = (ROOT / "site/sitemap.xml").read_text()
        self.robots = (ROOT / "site/robots.txt").read_text()

    def test_product_page_has_distinct_failover_positioning(self):
        self.assertIn("<title>RouteFuse | Local AI CLI router and automatic failover for macOS</title>", self.page)
        self.assertIn("automatic provider failover", self.page)
        self.assertIn("CC Switch subscription-first routing", self.page)
        self.assertIn("partial_output_no_retry", self.page)

    def test_canonical_and_structured_data_point_to_first_party_origin(self):
        self.assertIn('rel="canonical" href="https://fregola-rex.github.io/route-fuse/"', self.page)
        self.assertIn('"alternateName":["RouteFuse","Local AI CLI router and automatic failover"]', self.page)
        self.assertIn('"codeRepository":"https://github.com/FREGOLA-REX/route-fuse"', self.page)
        self.assertIn('og:image" content="https://fregola-rex.github.io/route-fuse/og-image.png"', self.page)
        self.assertIn('og:image" content="https://fregola-rex.github.io/route-fuse/og-image.png"', self.why)
        self.assertTrue((ROOT / "site/og-image.png").is_file())

    def test_sitemap_and_robots_are_consistent(self):
        self.assertIn("https://fregola-rex.github.io/route-fuse/sitemap.xml", self.robots)
        self.assertRegex(self.sitemap, r"<loc>https://fregola-rex\.github\.io/route-fuse/</loc>")
        self.assertIn("<lastmod>", self.sitemap)


if __name__ == "__main__":
    unittest.main()
