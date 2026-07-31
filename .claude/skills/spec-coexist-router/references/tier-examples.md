# Tier Examples — Concrete Classification Examples

10+ examples per tier. Consult these as a baseline when classification is unclear. Japanese task phrasings are kept verbatim as trigger-matching exemplars; each carries an English classification note.

## T0: trivial (direct edit, no process)

1. README.md の typo 修正 — typo fix in a doc file
2. 変数名を camelCase → snake_case にリネーム — mechanical rename
3. 未使用 import の削除 — unused import removal
4. コメントの誤字修正 — comment typo fix
5. `.gitignore` にエントリ追加 — add a gitignore entry
6. 設定ファイルのポート番号変更 — config value tweak
7. ログメッセージの文言修正 — log message wording fix
8. CSS の色コード変更 — CSS color code change
9. package.json の description 更新 — metadata update
10. lint 警告の修正 (ロジック変更なし) — lint fix with no logic change
11. テストの `describe` ブロック名修正 — test description rename
12. 環境変数名のリネーム (1 箇所) — env var rename in one place

## T1: small (TDD + verification only)

1. 既存モジュールに 1 関数追加 (例: `formatDate()`) — add one function to an existing module
2. 単一バグ修正 (off-by-one エラー) — single bug fix
3. 既存関数にバリデーション追加 — add validation to an existing function
4. 既存テストに境界値ケース追加 — add boundary-value test cases
5. API レスポンスにフィールド 1 つ追加 — add one field to an API response
6. エラーメッセージの改善 (ロジック変更あり) — error message improvement involving logic change
7. 既存コンポーネントに props 1 つ追加 — add one prop to an existing component
8. 小さなリファクタ (extract method、1 関数分割) — small refactor (extract method, split one function)
9. 既存 enum に値 1 つ追加 + ハンドラ追加 — add one enum value plus its handler
10. 型定義の修正 (optional → required 等) — type definition fix
11. レート制限の閾値変更 (テスト必要) — rate-limit threshold change that needs a test
12. DB クエリの WHERE 条件修正 — fix a WHERE condition in a DB query

## T2: medium (implementing-from-spec light mode)

1. 新しい API エンドポイント追加 (CRUD の 1 つ) — add a new API endpoint (one CRUD operation)
2. 既存画面にフォーム追加 — add a form to an existing screen
3. 既存サブシステムにキャッシュ層追加 — add a cache layer to an existing subsystem
4. 認証ミドルウェアの既存フローに 2FA ステップ追加 — add a 2FA step to an existing auth flow
5. CSV エクスポート機能追加 — add a CSV export feature
6. 既存テーブルにカラム追加 + マイグレーション + コード修正 — column addition + migration + code changes
7. Webhook 受信エンドポイント追加 — add a webhook receiver endpoint
8. 既存バッチ処理にリトライロジック追加 — add retry logic to an existing batch job
9. 既存コンポーネントのレスポンシブ対応 — make an existing component responsive
10. ロギング基盤の既存サブシステムへの組み込み — integrate the logging infrastructure into an existing subsystem

## T3: large (full pipeline)

1. 新サブシステム (通知サービス) の設計〜実装 — design and implement a new subsystem (notification service)
2. REST API → GraphQL への移行 — REST-to-GraphQL migration
3. モノリス → マイクロサービス分割 — monolith-to-microservices split
4. 認証基盤の全面刷新 (セッション → JWT) — full auth infrastructure overhaul (session → JWT)
5. リアルタイム機能追加 (WebSocket 基盤) — add real-time features (WebSocket infrastructure)
6. マルチテナント対応 — multi-tenancy support
7. 決済システム統合 — payment system integration
8. データパイプライン構築 — build a data pipeline
9. 管理画面の新規構築 — build a new admin console
10. 国際化 (i18n) 基盤導入 — introduce an i18n foundation

## Ambiguous Cases

| Case | Tier | Reason |
|---|---|---|
| User says "typo 修正" but the rename spans 5 files | T1 | Changed file count > 2; should be confirmed by tests |
| Bug fix whose root cause spans 2 subsystems | T2–T3 | Crosses subsystems |
| "リファクタ" but the public API is unchanged | T1–T2 | Judge by line count and blast radius |
| New feature that fits in 10 lines | T1 | Few lines and only a minor behavior change |
| Config change that affects the deploy pipeline | T2 | Behavior change involved |
