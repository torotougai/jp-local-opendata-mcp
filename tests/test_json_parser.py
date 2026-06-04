from __future__ import annotations

import unittest

from _bootstrap import bootstrap

bootstrap()

from jp_local_opendata_mcp.parsers.json_parser import parse_json_preview


class JsonParserTest(unittest.TestCase):
    def test_parse_records_list(self) -> None:
        data = b'[{"name":"AED A","count":2},{"name":"AED B","count":3}]'
        preview = parse_json_preview(data, max_rows=2)
        self.assertEqual(preview["total_count_estimate"], 2)
        columns = {column["name"]: column for column in preview["schema"]}
        self.assertEqual(columns["count"]["type_guess"], "integer")


if __name__ == "__main__":
    unittest.main()
