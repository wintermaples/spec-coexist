# ハード制約とレビュー手順

## 適合キーワード

本書中の **MUST**、**MUST NOT**、**REQUIRED**、**SHALL**、**SHALL NOT**、**SHOULD**、**SHOULD NOT**、**RECOMMENDED**、**MAY**、**OPTIONAL** は、すべて大文字で現れた場合に限り、[RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) および [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174) の定義に従う。

## 独立性

本スキルは `superpowers:*` スキルへの委譲・呼び出しを **MUST NOT** 行わない。プロジェクトローカルの `code-review-loop` スキルを **MUST** 呼び出す。

## ハード制約

- 本スキルは既存の基本設計書を **MUST NOT** 更新しない。対象ファイルが既に存在する場合、本スキルは **MUST** 停止し、ユーザを `spec-coexist:revising` に誘導する。
- `docs/main-requirements.html`（またはレガシーの `docs/main-requirements.md`）が存在しない場合、本スキルは即座に **MUST** 停止する。要件のない基本設計には意味がない。
- ネスト構成のサブシステムでは、子サブシステム設計を作る前に、親サブシステムの要件定義書も **MUST** 存在していなければならない。
- 基本設計書は `../../_shared/references/doc-reference-syntax.md` に従う HTML 文書として **MUST** 書く。執筆前に `../../_shared/scripts/ensure_doc_assets.sh` を実行して `docs/_assets/` を用意する。
- 基本設計書の本文は、`../../_shared/references/document-readability.md` で定義された 10 要素（易読性／読み手適合性／明確性・簡潔性／参照性／一貫性／構造化／図表・形式言語の活用／通読性／自己完結性／機械チャネル分離）を **MUST** 適用して書く。本文中の ID は名称先行形「名称（ID）」で参照する（`../../_shared/references/id-conventions.md`）。検証ゲートおよびレビュアーは同じ 10 要素を再チェックする。スコープは内容面のみで、視覚的タイポグラフィは対象外。

## 検証ゲート

基本設計書を書き終えたら、レビュー実行や完了報告の前に `verification-before-completion`（document mode）を **MUST** 通過する。具体的には：

- ディスクからファイルを再読込する。
- 機械チェッカを実行し exit 0 を確認する：`check_doc_links.sh --root docs` と `check_readability.sh --root docs --changed-only`。エラーのみがゲートを止める。warning は報告のみ。
- テンプレートの全節が「本文の見出し ∪ §1 対象外一覧の行」のいずれかに現れることを確認する。
- すべての要件が追跡可能であることを確認する。
- `TBD` / `TODO` / `???` のプレースホルダおよび `<!-- GUIDE: -->` コメントが残っていないことを確認する。
- 空の箇条書きが残っていないことを確認する。
- **テスト戦略 tier** が `strict` / `pipeline` / `ui` のいずれかで埋められ、**かつ** 1〜3 文の選定理由が **MUST** 記載されていることを確認する。プレースホルダ・空欄・理由欠落はゲートを **MUST** 失敗させる。
- **可読性 10 要素**（`../../_shared/references/document-readability.md`）の各項目を再チェックする。機械チェック済みの閾値系（文長・セル長・裸 ID・定型句）に加え、判断が要る項目を通読で確認する：読み手適合性（想定読者の明示・略語展開）／明確性・簡潔性（規範的定義は 1 箇所、参照点の再掲は 1 文で定義と一致）／一貫性（用語揺れ・文書ローカル記号の不在）／構造化（章順・段落冒頭の接続）／通読性（話題テスト・節リード文の非定型）／自己完結性（差分参照への要点 1 文）。

失敗したら修正のうえ、ゲートが綺麗に通るまで再実行する。

## 必須の設計レビュー

成果物は実行コードではなく文書だが、同じレビュー規律が適用される。新鮮なレビュアーは、テンプレート逸脱、要件トレーサビリティの曖昧さ、欠落セクション、内部矛盾といった、執筆者には見えなくなった問題を捕捉する。

### Step 1 — `code-review-loop` の起動

文書を書き終えた後（未コミットなら `BASE_SHA` / `HEAD_SHA` が意味を持つようコミットしたうえで）、以下のパラメータで `code-review-loop` を起動する：

| パラメータ | 値 |
| --- | --- |
| `WHAT_WAS_IMPLEMENTED` | `"Newly created basic design document at <path>"` |
| `PLAN_OR_REQUIREMENTS` | `docs/main-requirements.html`（またはサブシステム要件）**および** `references/` 配下のテンプレート＋ルールへのポインタ |
| `BASE_SHA` | 文書追加直前のコミット |
| `HEAD_SHA` | 新文書を含むコミット |
| `DESCRIPTION` | 設計が扱う範囲を 1〜3 文で |

起動時、dispatch プロンプトに `../../code-review-loop/references/document-review-addendum.md`（通読レビュー）と severity-policy を **MUST** verbatim 添付する。レビュー出力に `Readability (通読)` 節が欠けている場合、そのレビューは **MUST** 無効として再実行する。

レビュアーには次の観点を明示的に確認させる：
- テンプレートおよびルールへの適合
- 全要件へのトレーサビリティ
- 内部の一貫性
- 未解決の `TBD`
- 要件範囲を越えたスコープ
- **可読性 10 要素への適合** — addendum の手順どおり、想定読者のペルソナで頭から通読する

### Step 2 — フィードバックの処理

返ってきたフィードバックは `code-review-loop` を通じて **MUST** 処理する。

### Step 3 — 修正方針

| 重大度 | 必須対応 |
| --- | --- |
| **Critical**（欠落セクション、要件との実質的矛盾、誤った参照先へのリンク） | 完了報告の前に **MUST** 修正する |
| **Important**（複数の読みが成立する規範文、単独で読まれるファイルの前提と用語ブロック欠落） | ユーザが明示的に免除しない限り **MUST** 修正する |
| **Minor**（裸 ID・文長超過・セル内複文・段落接続・定型句などの可読性指摘） | 既定で後回し（deferred by default）。修正せず、最終報告に **MUST** 列挙する |

可読性指摘は原則 Minor である。Critical/Important への格上げは、読者が誤った情報に基づいて行動しうる場合（誤読ハザード）に限る（`../../code-review-loop/references/severity-policy.md` §Document reviews）。

### Step 4 — 修正後の再レビュー

修正後、新しい `HEAD_SHA` でレビュアーを再起動することを **SHOULD** とする。ただしレビューの往復は 1 回の起動につき最大 3 ラウンドに制限される（`../../code-review-loop/references/round-limit.md`）。Critical も Important も出なかったラウンドが出た時点でループは終了する。3 ラウンド目を終えても未解決の指摘が残る場合、4 回目のレビュアー起動は **MUST NOT** 行わず、修正可能な分をテストで検証したうえで停止し、残った指摘をユーザに報告して判断を仰ぐ。

### Step 5 — 最終報告

ユーザへの最終報告には、結果とラウンド数を要約する `Review:` 行を **MUST** 含める。
