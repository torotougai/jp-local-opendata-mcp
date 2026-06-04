from __future__ import annotations

import unittest

from _bootstrap import bootstrap

bootstrap()

from jp_local_opendata_mcp.settings import load_portal_configs


class PortalConfigTest(unittest.TestCase):
    def test_loads_portals(self) -> None:
        portals = load_portal_configs()
        ids = {portal.id for portal in portals}
        self.assertIn("sendai", ids)
        self.assertIn("miyagi_dataeye", ids)
        self.assertIn("tokyo", ids)

    def test_core_portals_have_required_features(self) -> None:
        for portal in load_portal_configs():
            if portal.status != "core":
                continue
            self.assertTrue(portal.features.get("package_search"))
            self.assertTrue(portal.features.get("package_show"))
            self.assertTrue(portal.features.get("resource_show"))
            self.assertTrue(portal.allowed_hosts)


if __name__ == "__main__":
    unittest.main()
