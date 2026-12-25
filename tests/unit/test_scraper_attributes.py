"""find_elements_by_attribute keeps BeautifulSoup's attribute matching."""

import unittest

from bs4 import BeautifulSoup

from src.utils.scraper import PlatformScraper

HTML = '<div class="a b" role="x"></div><p role="x"></p><span></span>'


class TestFindElementsByAttribute(unittest.TestCase):
    def setUp(self):
        self.soup = BeautifulSoup(HTML, "html.parser")
        self.scraper = PlatformScraper.__new__(PlatformScraper)

    def test_attribute_with_value(self):
        found = self.scraper.find_elements_by_attribute(self.soup, "role", "x")
        self.assertEqual([t.name for t in found], ["div", "p"])

    def test_class_matches_a_single_token(self):
        found = self.scraper.find_elements_by_attribute(self.soup, "class", "b")
        self.assertEqual([t.name for t in found], ["div"])

    def test_attribute_without_value(self):
        found = self.scraper.find_elements_by_attribute(self.soup, "role")
        self.assertEqual(len(found), 2)


if __name__ == "__main__":
    unittest.main()
