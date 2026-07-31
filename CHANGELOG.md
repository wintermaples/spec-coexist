# Changelog

## 2.2.0 — 2026-07-31

### 変更

- **evidence 記録をオプトイン化（既定は無効）。** どのティアでも evidence ファイルは要求されなくなった。記録するには `.spec-coexist/evidence-enabled` マーカーを置くか `SPEC_COEXIST_EVIDENCE=on` を設定する（`off` はマーカーより優先）。判定は新設 `_shared/scripts/evidence_enabled.sh`、ポリシーは新設 `_shared/references/evidence-optin.md` が規定する。記録スクリプト群（`write_evidence.sh` / `write_evidence_json.sh` / `record_test_failure.sh`）は無効時に no-op し、`verify_evidence.sh` は検査をスキップする。規律そのもの（失敗テストの先行観察・完了前の新規検証・自己レビュー）は無条件のまま。`check_doc_links.py` の `EVIDENCE_MISSING`（active REQ-ID 全件への evidence 要求）は `--check-evidence` 指定時のみ発火する。CI テンプレートの evidence ジョブはマーカー存在時のみ実行される。
- **Minor / Nit / Suggestion は既定で defer。** `code-review-loop` がループ内で修正するのは Critical / Important のみになり、Minor は修正せず最終報告に列挙する（ユーザが明示的に求めた場合のみ修正）。修正しないため Minor 起因の再レビューは発生せず、マージもブロックしない。`sort_feedback_items.sh` が severity ラベルを解析して DEFERRED（report only）グループへ分類する（"Important" が `import` に部分一致して SIMPLE 扱いになる既存バグも修正）。未定義だった Nit / Suggestion の severity 語彙は Minor に統一した。
- **文書レビューの severity を再調整。** 文長超過・裸 ID・セル内複文・段落接続・定型句などの可読性指摘は Minor が既定になった。Critical は誤読ハザード（誤った参照先へのリンク、実質的に食い違う 2 つの記述）、Important は理解阻害（複数の読みが成立する規範文、単独で読まれるファイルの 前提と用語 欠落）に限定。「Minor への格下げ禁止」条項は削除。矛盾指摘の発生源だった「参照点ごとの再掲推奨」は「原則リンク参照・再掲は最小限（MAY）」に反転した。検証チェックリストの再実行も「FAIL した項目のみ再確認」に緩和。
- **機械チェッカを警告非ブロック化。** スキルからの `check_doc_links.sh` / `check_readability.sh` 呼び出しで `--strict` を廃止した。error（壊れたリンク・禁止定型句・placeholder 残存）のみがゲートを止め、warning（文長・セル長・「適切に」等の要注意語・裸 ID）は報告のみになる。`check_readability.py` に `--changed-only` / `--base` を追加し、変更・未追跡ファイルだけを走査できるようにした（既存文書の既往違反が毎回再報告されなくなる）。
- **スキル本文を英語に統一。** 唯一全面日本語だった `creating-basic-design` の SKILL.md と references 2 件、および router の references を英訳した。`fast-path` / `spec-coexist-router` の description に混入していた和文説明を除去（日英トリガー句は維持）。`systematic-debugging` のバイリンガル表は正典形式（JA 列保持・反論と地の文は英語）に統一。日本語のまま残すもの（トリガー句・ja テンプレート見出しリテラル・検出語彙・ユーザ発話例・対訳ペア）は `_meta` ハード制約の新設 §C8「Body language is English」が規定する。

## 2.1.0 — 2026-07-30

### 変更

- **`code-review-loop` のレビュー往復を最大 3 ラウンドに制限。** コストパフォーマンスの都合で、1 回の起動につきレビュアーの dispatch は 3 回までとした。新設 `code-review-loop/references/round-limit.md` がラウンドの定義・上限・打ち切り時の手順を規定する。dispatch 時は `Review round N/3` を明示し、`Review:` 行にはラウンド数を含める。
- **早期終了を明文化。** Critical も Important も出なかったラウンドが出た時点でループは終了する。「念のためもう 1 ラウンド」は禁止（round-limit.md の合理化テーブルに列挙）。
- **上限到達時の扱い。** 3 ラウンド目でも未解決の指摘が残る場合、4 回目の dispatch は行わない。修正可能な分はテストで検証しつつ適用し、停止して未解決の指摘（重大度・`file:line`・押し戻しの有無）をユーザに提示し判断を仰ぐ。上限が制限するのはレビュアー起動の回数だけで、Critical の修正義務と完了報告の禁止は従来どおり。
- **不正レスポンスの再送はラウンドに数えない。** 仕様書 diff で `Readability (通読)` 節を欠くなど、レビュー結果として無効な応答の再 dispatch は失敗したリクエストの再試行であり、ラウンドを消費しない。
- 呼び出し側スキル（`implementing-from-spec` / `revising` / `creating-requirements` / `creating-basic-design` / `creating-detail-design` / `systematic-debugging`）の再レビュー手順に上限への参照を追記。利用者ガイド（ja/en）にも同じ挙動を記載。

## 2.0.1 — 2026-07-29

### 修正

- **チェッカの走査範囲を spec-coexist 生成文書に限定。** `check_doc_links` / `check_readability` が走査するのは、docs ルート直下の `main-*.md` / `main-*.html`、`main-detail-design/` 配下、`subsystems/` 配下だけになった。それ以外に置いたユーザー文書（ガイド・メモ・ADR など）は、リンク切れや禁止句を含んでいても報告されず、仕様書ツリーと自由に共存できる。
- 走査対象ゼロ時の `NO_DOCS_SCANNED` 警告文にスコープの説明を追記。規範（`doc-reference-syntax.md` 新節「Checker scan scope」）・verification ゲート・利用者ガイド（ja/en）にも同じスコープを明文化。
- テスト fixture を spec-coexist の配置規則（`main-*` 直下・`subsystems/`）に改名し、対象外ユーザー文書が無視されることを検証する回帰テスト D12a/D12b と fixture `doc-links/scope/` を追加（doc スイートは 16 テストに拡大）。

## 2.0.0 — 2026-07-28

人がレビューしやすい仕様書を生成させるための破壊的アップデート。既存の利用プロジェクトへの影響と移行方法を含む。

### 破壊的変更

- **仕様書フォーマットを HTML に変更。** 要件定義書・基本設計書・詳細設計書（main / subsystem / module）は `.html` で生成する。YAML frontmatter は `<head>` 内の `spec-meta` JSON ブロックに置き換わり、全見出しが明示 `id`（`sec-4-3` 形式、REQ/DES 定義見出しは ID そのもの）を持つ。仕様書以外（質問票・evidence・README・生成レポート）は Markdown のまま。書式の典拠: `_shared/references/doc-reference-syntax.md`。
- **既存 `.md` 仕様書の移行は revising 経由。** `revising` が次にその文書に触れたとき、`revising/references/md-to-html-conversion.md` のレシピで変換する。一括変換ツールは提供しない。移行期間中、チェッカは両形式を検証する。
- **バージョン表記の統一。** 1.4.0 / 1.4.1 が混在していた 4 つのマニフェストを 2.0.0 に揃えた。

### 可読性フレームワークの拡張（7 要素 → 10 要素）

- `_shared/references/document-readability.md` に通読型の 3 要素を追加: 8 通読性（話題テスト・定型句禁止・長文連結禁止）、9 自己完結性（分冊は冒頭の「前提と用語」だけで通読可能）、10 機械チャネル分離（散文は人間のため、機械向け情報は ID キー表・アンカー・メタデータへ）。
- 文長の上限を規定（1 文 120 字 / 英 50 語。箇条書き・表セルにも適用）。表セルは 1 文・120 字まで。
- 付録 A に情報量ゼロの定型句リスト（ja/en）を新設。
- DRY を緩和: 規範的定義は 1 箇所のまま、参照点での要点 1 文の再掲（informative restatement）を推奨。矛盾時は定義側が正。
- 裸 ID を禁止: 散文・図ラベルでは名称先行形「名称（ID）」で参照する（`id-conventions.md` に名称先行規則を新設）。トレーサビリティのスキャナ正規表現は無変更で動く。
- 文書ローカル略号（`T1`、`パターンA` 等）をテンプレートの見本から排除。CRUD 図の列はテーブル物理名、行は「機能名 (DES-ID)」。
- 「該当なし」節の量産を廃止: 節・項（H3 以下）の対象外は §1 の「対象外一覧」表に 1 行で記録し、本文から見出しを削除する。章（H2）丸ごとの対象外は従来どおり。

### 機械検証の追加

- 新チェッカ `_shared/scripts/check_readability.py`（+ `.sh` ラッパ、設定 `_shared/references/readability-rules.json`、プロジェクト上書きは `docs/_assets/readability-rules.json`）。裸 ID・禁止定型句・文長／セル長超過・プレースホルダ残存・spec-meta と改訂履歴の版不一致を検出する。
- `check_doc_links.py` を `.md` + `.html` 両対応に改修。明示 id によるアンカー検証、ページ内リンク検証、重複 id 検出、共有アセット参照検証、そして「0 件スキャンで合格」を防ぐ NO_DOCS_SCANNED ガードを追加。
- Document Mode（`verification-before-completion`）に両チェッカの exit 0 を必須化。適用スキル一覧から漏れていた `creating-detail-design` を追加（既存バグの修正）。
- CI テンプレート（`_utils/github-workflows/spec-coexist.yml`）で両チェッカを実行。「スクリプトがなければスキップ」の逃げ道を削除。

### レビューの強化

- 新設 `code-review-loop/references/document-review-addendum.md`: 仕様書 diff のレビューは対象読者のペルソナで頭から通読し、`Readability (通読)` 節を必ず出力する。添付義務は dispatch 手順側にあるため、レビュアーテンプレートを差し替えても消えない。
- `severity-policy.md` に仕様書レビューの severity 表を追加。通読阻害欠陥（裸 ID・文長超過・セル内複文など）は Important 固定で、Minor への格下げ禁止。
- `creating-requirements` に文書レビューステップを新設（従来はレビューなし）。

### 共有アセット

- `_shared/assets/spec.css` / `spec.js` を新設し、`ensure_doc_assets.sh` が利用側の `docs/_assets/` に配置する。spec.js はメタバッジ・目次・Mermaid 描画（CDN、オフライン時はソース表示に劣化）とパン・ズーム操作を提供する。

### テスト

- 新スイート `run_doc_tests.sh`（D1–D11）: 従来どのランナーも実行していなかった doc-links fixtures を配線し、HTML fixtures・可読性 fixtures・subsystem_deps スモークを追加。無音パス回帰（スキャン件数 > 0）を常時検証する。
