from __future__ import annotations

import json
import unittest

from _bootstrap import bootstrap

bootstrap()

from jp_local_opendata_mcp.parsers.geojson_parser import parse_geojson_preview


class GeoJsonParserTest(unittest.TestCase):
    def test_parse_feature_collection(self) -> None:
        payload = {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {"name": "公園", "open": True},
                    "geometry": {"type": "Point", "coordinates": [140.0, 38.0]},
                }
            ],
        }
        preview = parse_geojson_preview(json.dumps(payload).encode("utf-8"), max_rows=10)
        self.assertEqual(preview["total_count_estimate"], 1)
        self.assertEqual(preview["rows"][0]["_geometry_type"], "Point")


if __name__ == "__main__":
    unittest.main()
