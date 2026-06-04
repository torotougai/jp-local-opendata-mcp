# Example Queries

## Search Shelter Data

```text
仙台市の避難所データを探して、CSVの列構造を説明して。
```

Suggested flow:

1. `search_datasets` with `portal_ids: ["sendai"]`, `categories: ["shelter"]`
2. `get_dataset_metadata` for the best candidate
3. `preview_resource` for a CSV or GeoJSON resource

## Search AED Data

```text
東京都のAED設置場所データを探して、AIが扱いやすい表形式でサンプルを返して。
```

Suggested flow:

1. `search_datasets` with `portal_ids: ["tokyo"]`, `categories: ["health.aed"]`
2. Choose a CSV/JSON/GeoJSON resource
3. `download_resource_sample` with `output_format: "markdown_table"`

## Compare Public Facilities

```text
宮城県と仙台市の公共施設データセットを比較して、更新日とライセンスの違いを整理して。
```

Suggested flow:

1. `search_datasets` with `regions: ["宮城県"]`, `categories: ["facility.public"]`
2. `get_dataset_metadata` for candidates from different portals
3. Compare `modified`, `license`, `publisher`, and `resources`

## Prepare Policy Trace Keywords

```text
この避難所データセットから、国会会議録検索に使うキーワード候補を作って。
```

Suggested flow:

1. `get_dataset_metadata`
2. `preview_resource`
3. Prompt `prepare_policy_trace_query`
