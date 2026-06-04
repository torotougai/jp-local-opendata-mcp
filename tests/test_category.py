from __future__ import annotations

import unittest

from _bootstrap import bootstrap

bootstrap()

from jp_local_opendata_mcp.normalize.category import expand_terms
from jp_local_opendata_mcp.settings import load_categories


class CategoryTest(unittest.TestCase):
    def test_expand_shelter_terms(self) -> None:
        terms = expand_terms("避難", ["shelter"], load_categories())
        self.assertIn("避難", terms)
        self.assertIn("指定避難所", terms)
        self.assertIn("指定緊急避難場所", terms)

    def test_expand_aed_terms(self) -> None:
        terms = expand_terms(None, ["health.aed"], load_categories())
        self.assertIn("AED", terms)
        self.assertIn("自動体外式除細動器", terms)


if __name__ == "__main__":
    unittest.main()
