# Tool Reference

この文書は `jp-local-opendata-mcp` v0.1 のTool契約をまとめたものです。すべてのToolは読み取り専用で、可能な限り `attribution` と `warnings` を返します。

## Common Rules

- `portal_id` は `portals/*.yml` の `id` を指定します。
- `max_rows` は最大1000行に丸められます。
- `max_bytes` は最大10MiBに丸められます。
- CSV / JSON / GeoJSON 以外の本文プレビューは原則しません。
- ライセンスが不明な場合は推測せず `unknown` として扱います。

## `list_supported_portals`

対応ポータル一覧を返します。

Input:

```json
{
  "region": "宮城県",
  "status": "core",
  "features": ["package_search", "resource_preview"]
}
```

Output:

```json
{
  "portals": [
    {
      "id": "sendai",
      "name": "仙台市",
      "type": "ckan",
      "jurisdiction": {
        "country": "JP",
        "level": "city",
        "prefecture": "宮城県",
        "municipality": "仙台市",
        "municipality_code": "04100"
      },
      "features": {
        "package_search": true,
        "package_show": true,
        "resource_show": true,
        "datastore_search": "partial"
      },
      "status": "core",
      "source": {
        "url": "https://data.city.sendai.jp/developer",
        "retrieved_at": "2026-06-04T00:00:00+09:00"
      }
    }
  ]
}
```

## `search_datasets`

キーワード・地域・カテゴリ・形式でデータセットを検索します。

Input:

```json
{
  "query": "避難所",
  "regions": ["仙台市", "宮城県"],
  "portal_ids": ["sendai", "miyagi_dataeye"],
  "categories": ["disaster", "shelter"],
  "formats": ["CSV", "GeoJSON"],
  "limit": 10,
  "offset": 0,
  "include_resources": true
}
```

Output fields:

| field | description |
| --- | --- |
| `datasets` | 正規化済みデータセット配列 |
| `count` | ポータルが返した件数の合計。形式フィルタ後の件数と一致しないことがあります |
| `query_expansion` | 検索に使った展開語 |
| `warnings` | ポータル単位の失敗や注意 |
| `attribution` | 検索元に関する基本出典 |

`portal_ids` を指定しない場合は `status: core` のポータルを検索します。community portalは明示指定してください。

## `get_dataset_metadata`

データセット詳細を返します。

Input:

```json
{
  "dataset_id": "xxxxx",
  "portal_id": "sendai"
}
```

Output:

```json
{
  "dataset": {
    "id": "xxxxx",
    "portal_id": "sendai",
    "title": "指定避難所一覧",
    "description": "...",
    "publisher": "仙台市",
    "license": {
      "id": "cc-by",
      "label": "CC BY",
      "url": "https://creativecommons.org/licenses/by/4.0/"
    },
    "modified": "2026-03-01T00:00:00+09:00",
    "landing_page": "...",
    "resources": []
  },
  "attribution": {
    "required": true,
    "source_name": "仙台市",
    "source_url": "...",
    "retrieved_at": "2026-06-04T00:00:00+09:00",
    "license_note": "各データセットのライセンスを確認してください。"
  },
  "warnings": []
}
```

## `preview_resource`

CSV / JSON / GeoJSON のサンプルとスキーマ推定を返します。

Input:

```json
{
  "resource_id": "xxxxx",
  "portal_id": "sendai",
  "max_rows": 20,
  "max_bytes": 1048576,
  "infer_schema": true
}
```

Output:

```json
{
  "resource": {
    "id": "xxxxx",
    "portal_id": "sendai",
    "title": "指定避難所一覧 CSV",
    "format": "CSV",
    "encoding": "utf-8",
    "preview_capability": "direct_sample"
  },
  "schema": {
    "columns": [
      {
        "name": "施設名",
        "type_guess": "string",
        "null_count_in_sample": 0
      }
    ]
  },
  "sample": {
    "rows": [],
    "row_count_sampled": 20,
    "total_count_estimate": null
  },
  "warnings": [],
  "attribution": {}
}
```

CKAN DataStoreが有効なリソースでは `datastore_search` を優先します。失敗した場合は、allowlist内のリソースURLから先頭バイトだけを取得するフォールバックを試みます。

## `download_resource_sample`

名前に `download` が入っていますが、v0.1ではフルダウンロードではなくサンプル取得です。

Input:

```json
{
  "resource_id": "xxxxx",
  "portal_id": "sendai",
  "max_rows": 1000,
  "max_bytes": 5242880,
  "output_format": "records"
}
```

`output_format`:

| value | description |
| --- | --- |
| `records` | JSON records |
| `markdown_table` | Markdown table |
| `csv` | CSV text |

Output always includes `resource`, `schema`, `row_count_sampled`, `warnings`, and `attribution`.
