# Roadmap

## v0.1.0 MVP

目標は「自治体オープンデータを探せる、少し見られる、出典付きで扱える」ことです。

- [x] Python package構成
- [x] `portals/*.yml`
- [x] `taxonomy/*.yml`
- [x] CKAN / CKAN互換adapter
- [x] dataeye adapter
- [x] `list_supported_portals`
- [x] `search_datasets`
- [x] `get_dataset_metadata`
- [x] `preview_resource`
- [x] `download_resource_sample`
- [x] CSV parser
- [x] JSON parser
- [x] GeoJSON parser
- [x] allowlist safety
- [x] README / docs
- [x] unit tests

Release checklist:

- [ ] core portalで `search_datasets` smoke testが通る
- [ ] core portalで `get_dataset_metadata` smoke testが通る
- [ ] CSV / JSON / GeoJSONの実データpreview確認
- [ ] CIでunit testが通る
- [ ] MCPクライアントからTool一覧が見える

## v0.1.1

- XLSX metadata-plus-preview対応
- CSV delimiter and encoding detection improvements
- More robust CKAN format filtering
- Per-portal fixture snapshots
- Package data installation for default `portals/` and `taxonomy/`

## v0.2.0 Policy Trace

自治体データで見えた地域課題と、国会会議録での議論を接続する拡張です。

Candidate tools:

- `search_diet_discussions`
- `suggest_policy_keywords`
- `trace_issue_discussions`
- `get_evidence_pack`

Design stance:

- MCPサーバー内部で政治的結論を断定しない
- LLM依存ではなく辞書・ルールベースを優先
- 国会会議録本文の長文引用は避ける
- URL、会議名、発言者、日付、短い抜粋、要約を返す

## v0.3.0 e-Stat Connection

e-Stat自体の再実装ではなく、自治体データの地域・課題カテゴリからe-Stat統計候補へつなぐ方向を検討します。

理由:

- e-Stat APIはアプリケーションIDが必要
- 既存のe-Stat MCPと単純ラッパーで競合しやすい
- このプロジェクトの価値は「接続レイヤー」にある
