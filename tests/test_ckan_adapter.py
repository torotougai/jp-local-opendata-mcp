from __future__ import annotations

import unittest

from _bootstrap import bootstrap

bootstrap()

from jp_local_opendata_mcp.adapters.ckan import CkanAdapter
from jp_local_opendata_mcp.settings import get_portal


class CkanAdapterTest(unittest.TestCase):
    def test_normalize_dataset(self) -> None:
        adapter = CkanAdapter(get_portal("sendai"))
        dataset = adapter._normalize_dataset(  # noqa: SLF001
            {
                "id": "dataset-1",
                "name": "shelters",
                "title": "指定避難所一覧",
                "notes": "説明",
                "license_id": "cc-by",
                "metadata_modified": "2026-03-01T00:00:00",
                "organization": {"title": "危機管理局"},
                "groups": [{"title": "防災"}],
                "tags": [{"name": "避難所"}],
                "resources": [
                    {
                        "id": "resource-1",
                        "name": "CSV",
                        "format": "CSV",
                        "url": "https://data.city.sendai.jp/example.csv",
                        "datastore_active": False,
                    }
                ],
            },
            include_resources=True,
        )
        self.assertEqual(dataset.title, "指定避難所一覧")
        self.assertEqual(dataset.resources[0].preview_capability, "direct_sample")
        self.assertEqual(dataset.license.label, "CC BY")


if __name__ == "__main__":
    unittest.main()
