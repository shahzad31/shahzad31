import unittest
from datetime import date, timedelta
from xml.etree import ElementTree

import render


class ProfileTest(unittest.TestCase):
    def test_only_completed_utc_weeks(self):
        monday = date(2026, 12, 14)
        start, end = render.window(monday)
        self.assertEqual((start, end), (date(2025, 12, 15), date(2026, 12, 13)))
        self.assertEqual(render.window(monday + timedelta(days=6)), (start, end))
        dates = [start, start + timedelta(days=6), start + timedelta(days=7), end]
        self.assertEqual(render.weekly_counts(start, dates), [2, 1] + [0] * 49 + [1])

    def test_incomplete_search_cannot_replace_the_profile(self):
        page = {"data": {"search": {"issueCount": 2, "nodes": [
            {"number": 10, "mergedAt": "2026-12-10T12:00:00Z"}
        ]}}}
        with self.assertRaises(ValueError):
            render.merge_dates([page, page])

    def test_assets_links_and_text_fallback(self):
        stats = dict(kibana=1234, prs=2300, merged=2000, reviews=456,
                     synthetics=90, elastic=1800, repos=39, followers=20)
        for weeks in ([0] * 52, [2] * 51 + [1]):
            readme, assets = render.render(date(2026, 12, 14), stats, weeks)
            self.assertIn("1,234", readme)
            self.assertIn(f"{sum(weeks)} Kibana PRs", readme)
            self.assertIn("https://www.linkedin.com/in/shahzad31/", readme)
            self.assertIn("https://github.com/elastic/kibana/pull/310704", readme)
            self.assertEqual(readme.count("<img "), len(assets))
            for name, svg in assets.items():
                self.assertIn(f"profile/out/{name}", readme)
                root = ElementTree.fromstring(svg)
                self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
                self.assertIsNone(root.find(".//{*}script"))


if __name__ == "__main__":
    unittest.main()
