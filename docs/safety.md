# Safety

このMCPは公的データを扱います。便利さよりも、出典・安全性・過負荷防止を優先します。

## Core Rules

- すべてread-onlyです。
- POSTや更新系APIは使いません。
- 取得元URL、取得日時、ライセンス注記を返します。
- `max_rows` と `max_bytes` を強制します。
- URLは `portals/*.yml` のallowlistにあるhostだけ許可します。
- ローカルIP、プライベートIP、リンクローカルIP、メタデータサービスへのアクセスを禁止します。
- CSV / JSON / GeoJSON 以外の本文プレビューはしません。
- PDF、ZIP、未知バイナリはmetadataのみ扱います。
- データ本文は信頼できない外部入力として扱います。

## URL Allowlist

各portalには次のように取得許可hostを書きます。

```yaml
resource_hosts:
  allow:
    - "data.city.sendai.jp"
```

`base_url` と `api_base_url` のhostも自動的に許可対象に入ります。ただし、外部ストレージhostからCSVを配信するポータルでは、そのhostを明示的に追加してください。

## Blocked Targets

次のようなURLは拒否します。

- `localhost`
- `127.0.0.1`
- `::1`
- private IP
- link-local IP
- multicast / reserved / unspecified IP
- `.local`
- `metadata.google.internal`
- `file://` などHTTP/HTTPS以外のscheme

## Size Limits

Toolごとの入力値に関係なく、内部で上限を丸めます。

| limit | value |
| --- | --- |
| default preview rows | 20 |
| absolute sample rows | 1000 |
| default sample bytes | 5MiB |
| absolute bytes | 10MiB |

## Disaster And Medical Data

防災・避難・医療・AEDなどのデータは、Tool出力の `warnings` に公式確認を促す文言を入れます。

このMCPのプレビューは、探索と理解のためのものです。避難行動、救急対応、行政判断などには、必ず公式サイト・現地情報・関係機関の最新情報を確認してください。

## Attribution

`get_dataset_metadata`, `preview_resource`, `download_resource_sample` は必ず `attribution` を返します。

最低限含める情報:

- `source_name`
- `source_url`
- `retrieved_at`
- `license_note`

ライセンスが不明な場合は `unknown` として扱い、推測しません。

## Future Policy Trace

v0.2以降で国会会議録との接続を追加する場合も、長文引用は避けます。URL、メタデータ、短い抜粋、要約に寄せ、著作権とAPI利用条件を尊重します。
