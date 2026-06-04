# Add A Portal

`jp-local-opendata-mcp` は、コードを触らず `portals/*.yml` を追加するだけで自治体ポータルを増やせる設計です。

## 1. Confirm Scope

追加対象は、公式または公的に運営されているオープンデータポータルに限定します。

望ましい条件:

- CKAN / CKAN互換APIが公開されている
- データセット検索APIがある
- データセット詳細APIがある
- リソース詳細APIがある
- ライセンスや利用規約のページが確認できる

対象外:

- スクレイピング前提のWebページ
- ログイン必須データ
- 更新系API
- リアルタイム防災・医療判断用API

## 2. Create `portals/{id}.yml`

Example:

```yaml
id: sample_city
name: サンプル市
type: ckan
status: community

jurisdiction:
  country: JP
  level: city
  prefecture: サンプル県
  municipality: サンプル市
  municipality_code: "00000"

base_url: "https://data.example.jp"
api_base_url: "https://data.example.jp/api/3/action"

features:
  package_search: true
  package_show: true
  resource_show: true
  datastore_search: partial

resource_hosts:
  allow:
    - "data.example.jp"

default_license_note: "各データセットのライセンスを確認してください。"

rate_limit:
  min_interval_seconds: 1.0
  burst: 2
  cache_ttl_seconds:
    search: 3600
    metadata: 21600
    resource_preview: 86400

category_hints:
  disaster:
    - 防災
    - 避難所
  health:
    - AED
  facility:
    - 公共施設
  population:
    - 人口

source:
  url: "https://data.example.jp/developer"
  retrieved_at: "2026-06-04T00:00:00+09:00"
```

## 3. Required Fields

| field | required | note |
| --- | --- | --- |
| `id` | yes | ASCIIの小文字、数字、`_`、`-`推奨 |
| `name` | yes | 公式名 |
| `type` | yes | `ckan`, `dataeye`, `tokyo_api`, `static_catalog` |
| `status` | yes | `core`, `community`, `experimental` |
| `jurisdiction` | yes | 国、都道府県、市区町村など |
| `base_url` | yes | ポータルトップ |
| `api_base_url` | CKAN系ではyes | action名の直前まで |
| `features` | yes | 使えるAPI |
| `resource_hosts.allow` | yes | 取得を許可するhost |
| `source.url` | yes | API仕様や開発者向けページ |

## 4. Validate

```bash
jp-local-opendata-mcp-cli validate-portal portals/sample_city.yml
```

## 5. Smoke Test

```bash
jp-local-opendata-mcp-cli smoke-test --portal sample_city --query 避難所
```

最低1件、CSV/JSON/GeoJSONのいずれかで `preview_resource` できるリソースがあると理想です。

## 6. Pull Request Checklist

- 公式ポータルURLがある
- API仕様または開発者向けページがある
- `package_search` 相当が動く
- `package_show` 相当が動く
- `resource_show` 相当が動く
- ライセンス・利用規約の所在がわかる
- `resource_hosts.allow` が必要最小限
- サンプル検索語がある
- 可能ならCSV/JSON/GeoJSONのpreview可能リソースがある
- `python -m unittest discover -s tests` が通る

## 7. Status Guidance

`core`:
継続的にCIや手動確認の対象にする主要ポータル。

`community`:
利用者・コントリビュータが追加した参考ポータル。明示指定時に検索します。

`experimental`:
独自APIや不安定な仕様に対する検証中ポータル。
