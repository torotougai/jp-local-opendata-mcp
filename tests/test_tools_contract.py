from __future__ import annotations

import unittest

from _bootstrap import bootstrap

bootstrap()

from jp_local_opendata_mcp.tools.list_supported_portals import list_supported_portals


class ToolsContractTest(unittest.TestCase):
    def test_list_supported_portals_contract(self) -> None:
        result = list_supported_portals(status="core", features=["package_search"])
        self.assertIn("portals", result)
        self.assertGreaterEqual(len(result["portals"]), 3)
        first = result["portals"][0]
        self.assertIn("id", first)
        self.assertIn("jurisdiction", first)
        self.assertIn("source", first)


if __name__ == "__main__":
    unittest.main()
