# jp-local-opendata-mcp

[English](README.en.md) | 日本語

日本の自治体オープンデータを、AIエージェントから横断検索・プレビュー・出典確認できるMCPサーバーです。

- CKAN / CKAN互換ポータルを `portals/*.yml` だけで追加
- CSV / JSON / GeoJSON の安全なサンプル取得
- データセットの提供元、ライセンス、更新日、リソース一覧を正規化
- 避難所、AED、公共施設、人口、ごみ収集、観光などのカテゴリ検索を支援
- 主要な結果に出典URL、取得日時、ライセンス注記を付与

## このプロジェクトについて

`jp-local-opendata-mcp` は、自治体や公的ポータルにあるオープンデータを「探す」「少し中身を見る」「出典付きで扱う」ための読み取り専用MCPサーバーです。

MVPでは次のcore portalを設定しています。

| portal_id | ポータル | 種別 | 備考 |
| --- | --- | --- | --- |
| `sendai` | 仙台市 / SENDAI Data Dashboard | CKAN | `package_search` / `resource_show` / Data API対応 |
| `miyagi_dataeye` | 宮城県及び市町村共同オープンデータポータルサイト | dataeye | CKAN互換API |
| `tokyo` | 東京都オープンデータカタログ | CKAN | CKANカタログとDataStore系API |

参考用のcommunity portalとして `bodik` と `yokohama` も同梱しています。

## やらないこと

- 自治体サイトを無差別スクレイピングしません。
- 災害・医療のリアルタイム判断には使いません。
- 取得データを再配布するデータレイクにはしません。
- e-Statや国会会議録APIの単純ラッパーにはしません。
- 政策評価や政治的結論をMCPサーバー側で断定しません。

## インストール

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"
```

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

## MCPサーバーとして起動

```bash
jp-local-opendata-mcp
```

MCPクライアント設定例:

```json
{
  "mcpServers": {
    "jp-local-opendata": {
      "command": "jp-local-opendata-mcp",
      "args": []
    }
  }
}
```

詳しい設定例は [examples/mcp_config.json](examples/mcp_config.json) を参照してください。

## Tools

### `list_supported_portals`

対応ポータル一覧を返します。

```json
{
  "region": "宮城県",
  "status": "core",
  "features": ["package_search", "resource_preview"]
}
```

### `search_datasets`

キーワード、地域、カテゴリ、形式でデータセットを検索します。

```json
{
  "query": "避難所",
  "regions": ["仙台市"],
  "categories": ["shelter"],
  "formats": ["CSV", "GeoJSON"],
  "limit": 10,
  "include_resources": true
}
```

`categories` は `taxonomy/categories.yml` を使って検索語を展開します。たとえば `shelter` は「避難所」「指定避難所」「指定緊急避難場所」「避難場所」に展開され、レスポンスの `query_expansion` に明示されます。

### `get_dataset_metadata`

データセットの詳細、リソース、出典、ライセンス注記を返します。

```json
{
  "portal_id": "sendai",
  "dataset_id": "xxxxx"
}
```

### `preview_resource`

CSV / JSON / GeoJSON の先頭サンプル、列名、型推定、件数見込みを返します。

```json
{
  "portal_id": "sendai",
  "resource_id": "xxxxx",
  "max_rows": 20,
  "max_bytes": 1048576,
  "infer_schema": true
}
```

### `download_resource_sample`

フルダウンロードではなく、AIが扱いやすい範囲に制限したサンプルを返します。

```json
{
  "portal_id": "tokyo",
  "resource_id": "xxxxx",
  "max_rows": 1000,
  "max_bytes": 5242880,
  "output_format": "markdown_table"
}
```

## Resources

- `opendata://portals`
- `opendata://categories`
- `opendata://portal/{portal_id}`
- `opendata://dataset/{portal_id}/{dataset_id}`

## Prompts

- `find_local_open_data`
- `explain_dataset_schema`
- `compare_local_datasets`
- `prepare_policy_trace_query`

`prepare_policy_trace_query` はv0.2のpolicy traceに向けた布石です。MCPサーバー内部でLLMを呼ぶのではなく、クライアント側AIに検索語設計の観点を渡します。

## 利用例

- 仙台市の避難所データを探して、CSVの列構造を説明して
- 宮城県の防災・公共施設・人口に関するデータセットを一覧にして
- 東京都のAED設置場所データを探して、AIが扱いやすい表形式でサンプルを返して

詳しいクエリ例は [examples/queries.md](examples/queries.md) を参照してください。

## ポータルを追加する

新しい自治体ポータルは `portals/{id}.yml` を追加して登録します。

```bash
jp-local-opendata-mcp-cli validate-portal portals/sendai.yml
```

手順とレビュー観点は [docs/add-portal.md](docs/add-portal.md) にまとめています。

## 安全設計

このサーバーは読み取り専用です。

- POSTや更新系APIは使いません。
- URLは `portals/*.yml` のallowlist内hostだけ取得します。
- ローカルIP、プライベートIP、メタデータサービスへのアクセスを禁止します。
- `max_rows` と `max_bytes` を強制します。
- PDF、ZIP、未知バイナリは本文プレビューしません。
- 防災・医療系データには公式確認を促すwarningを付けます。

詳細は [docs/safety.md](docs/safety.md) を参照してください。

## 開発

```bash
python -m unittest discover -s tests
jp-local-opendata-mcp-cli list-portals
jp-local-opendata-mcp-cli smoke-test --portal sendai --query 避難所
```

## ドキュメント

- [Tool Reference](docs/tool-reference.md)
- [Add A Portal](docs/add-portal.md)
- [Safety](docs/safety.md)
- [Roadmap](docs/roadmap.md)

## ライセンス

このプロジェクトはMIT Licenseで公開しています。正式なライセンス本文は [LICENSE](LICENSE) を参照してください。

## 出典メモ

初期ポータル設定は、仙台データダッシュボード、宮城県dataeye、東京都オープンデータカタログ、BODIK ODCS、横浜市オープンデータポータルの公式開発者向けページまたはAPIページをもとにしています。公開ポータルの仕様は変わる可能性があるため、リリース前にはsmoke testを実行してください。
