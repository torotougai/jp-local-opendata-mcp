from __future__ import annotations

import unittest

from _bootstrap import bootstrap

bootstrap()

from jp_local_opendata_mcp.parsers.csv_parser import parse_csv_preview


class CsvParserTest(unittest.TestCase):
    def test_parse_utf8_csv(self) -> None:
        data = "施設名,緯度,経度\nA避難所,38.1,140.1\nB避難所,38.2,140.2\n".encode("utf-8")
        preview = parse_csv_preview(data, max_rows=1)
        self.assertEqual(preview["row_count_sampled"], 1)
        self.assertEqual(preview["rows"][0]["施設名"], "A避難所")
        columns = {column["name"]: column for column in preview["schema"]}
        self.assertEqual(columns["緯度"]["type_guess"], "number")


if __name__ == "__main__":
    unittest.main()
