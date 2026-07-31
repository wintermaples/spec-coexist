# spec-coexist スキルパッケージ 利用ガイド

> 仕様と実装を常に並走させる (coexist) ための Claude Code スキルスイート

## 目次

- [クイックスタート](#クイックスタート)
- [ワークフロー全体像](#ワークフロー全体像)
- [タスクティアシステム](#タスクティアシステム)
- [スキル一覧と使い方](#スキル一覧と使い方)
- [サブシステム開発](#サブシステム開発)
- [仕様書フォーマットと可読性](#仕様書フォーマットと可読性)
- [Visual Companion](#visual-companion)
- [Tips](#tips)

---

## クイックスタート

### 1. インストール

**開発リポジトリとして使う場合**

このリポジトリを clone するだけで、`.claude/skills/` 配下のスキルが自動的に認識されます。

**プラグインとして別プロジェクトに導入する場合**

```bash
# パッケージを生成
./scripts/package-spec-coexist.sh

# 出力された dist/spec-coexist-<version>.tar.gz を展開し、
# Claude Code のプラグインディレクトリに配置する
```

### 2. 最初の一歩

Claude Code のチャットで自然に話しかけるだけです。

```
「新しいプロジェクトの要件をまとめたい」
→ creating-requirements が起動

「要件が固まったので基本設計を書きたい」
→ creating-basic-design が起動

「この設計書のとおり実装して」
→ implementing-from-spec が起動
```

**spec-coexist-router** がメッセージの内容からタスクの規模を自動判定し、適切なスキルを呼び出します。

---

## ワークフロー全体像

spec-coexist は以下の開発ライフサイクルをカバーします。

```
問題探索 → 要件定義 → 基本設計 → (任意) 詳細設計 → 実装 → レビュー → 完了
   │          │          │            │             │       │        │
   ▼          ▼          ▼            ▼             ▼       ▼        ▼
exploring  creating   creating    creating        impl.   code    finishing
-problem   -require   -basic      -detail         -from   -review  -subsystem
 -space     -ments    -design     -design         -spec   -loop    -work
```

> 詳細設計フェーズは任意ですが、複雑な振る舞いやモジュール契約を明確化したい場合に推奨されます。

### 仕様変更が入ったら

```
仕様変更 → revising (spec) → revising (implementation)
```

### バグが発生したら

```
バグ発見 → systematic-debugging → (必要なら) revising
```

---

## タスクティアシステム

すべてのユーザーメッセージは **spec-coexist-router** によって4段階のティアに分類されます。ティアごとに必要なプロセスが異なります。

| ティア | 規模 | 例 | 必要なプロセス |
| --- | --- | --- | --- |
| **T0** | trivial | typo 修正、変数リネーム (10行以下) | fast-path 経由の直接編集のみ |
| **T1** | small | 単一関数の追加、簡単なバグ修正 | fast-path 経由の TDD + verification |
| **T2** | medium | 機能追加、複数ファイルの変更 | 既存 spec との整合確認 + TDD + 自己レビュー + コードレビュー + verification |
| **T3** | large | 新サブシステム、大規模リファクタ | フル仕様プロセス + サブシステム分割 |

明示的にティアを指定することもできます:

```
「tier:T0 この typo を直して」
「tier:T1 この関数を追加して」
```

---

## スキル一覧と使い方

### 問題探索フェーズ

#### exploring-problem-space

まだ要件にまとまっていないアイデアや課題を整理し、解くべき問題を特定します。

**トリガー例:**
- 「何を作るか迷ってる」
- 「まだ要件にできない相談がある」
- 「ざっくり相談したい」
- "help me figure out the real problem"

**出力:** 問題定義と、creating-requirements への接続ポイント

---

### 仕様作成フェーズ

#### creating-requirements

要件定義書を新規作成します。全体要件 (`docs/main-requirements.html`) またはサブシステム単位で作成できます。

**トリガー例:**
- 「要件定義を作る」
- 「draft requirements」
- 「新しい要件をまとめたい」

**ガードレール:** 既存の要件定義書がある場合は停止し、`revising` スキルへ誘導します。

**レビュー:** 作成した文書は、通読観点を含む文書レビューを必ず通過します。

#### creating-basic-design

基本設計書を新規作成します。対応する要件定義書が存在しない場合は停止します。

**トリガー例:**
- 「基本設計を作る」
- 「draft a basic design」
- 「新しい設計書を書きたい」

**前提条件:** 対応する要件定義書が存在すること。

#### creating-detail-design

詳細設計書を新規作成します。Mermaid 図を中心にモジュールの振る舞いと契約を定義し、実装ブレを防ぎます。

**トリガー例:**
- 「詳細設計を作る」
- 「詳細設計書を書きたい」
- 「draft a detailed design」
- 「create detail design」

**前提条件:** 対応する基本設計書が存在すること。

**配置:**
- 全体: `docs/main-detail-design/index.html`
- サブシステム: `docs/subsystems/{id}_{name}/detail-design/index.html`

**ガードレール:** 既存の詳細設計書を上書きしません。更新は `revising` スキル経由で行ってください。

---

### 実装フェーズ

#### implementing-from-spec

要件定義書と基本設計書に基づいてコードを実装します。内部で `test-driven-implementation` を呼び出し、TDD で進めます。

**トリガー例:**
- 「仕様に従って実装して」
- 「implement from the spec」
- 「この設計書のとおり作って」

**鉄則 (Iron Law):** 失敗するテストが先に存在しなければ、プロダクションコードは書かれません。

#### fast-path

T0/T1 の軽量タスク専用。仕様文書を要求せず、最短経路でタスクを完了します。

**トリガー例:**
- 「tier:T0 typo を直して」
- 「tier:T1 この関数を追加して」
- 「ちょっとした修正」
- "quick fix"

---

### 仕様変更・改訂フェーズ

#### revising

要件定義書・基本設計書の改訂と、仕様変更の実装反映を統合的に扱います。

**トリガー例 (仕様改訂):**
- 「要件を変更したい」
- 「設計を直したい」
- "revise the spec"

**トリガー例 (実装反映):**
- 「仕様変更を実装に反映して」
- 「update the code to match the new spec」
- 「実装を直したい」

**補足:** v1 系で作成した Markdown 仕様書は、revising が次に触れた時点で HTML 形式へ変換されます (手順: `revising/references/md-to-html-conversion.md`)。

---

### デバッグ

#### systematic-debugging

仮説駆動のデバッグプロセスです。修正案を出す前に、証拠収集と仮説検証を行います。

**トリガー例:**
- 「テストが落ちた」
- 「なぜか動かない」
- 「バグっぽい」
- "this is broken"

**プロセス:** 観察 → 仮説生成 → 実験による検証 → 根本原因特定 → 修正

---

### 品質保証

#### test-driven-implementation

TDD の鉄則 (失敗するテスト先行) を強制するサブスキル。プロダクションコードが書かれる前に、必ず失敗するテストが存在することを保証します。  
*`implementing-from-spec` および `revising` から自動的に呼び出されます。*

#### pre-review-self-check

コードレビュー前の自己チェック。命名、複雑度、境界値、エラーハンドリングなどを確認します。  
*通常は他スキルから自動的に呼び出されます。*

#### verification-before-completion

タスク完了を宣言する前に、テスト実行やビルド確認などの検証証拠を要求するゲートです。検証結果のファイル記録 (evidence: `docs/evidence/` と `.spec-coexist/evidence/` への dual-write) は**オプトインで、既定では無効**です — `.spec-coexist/evidence-enabled` マーカーまたは `SPEC_COEXIST_EVIDENCE=on` で有効化します。無効時も検証の実施自体は必須です。  
*通常は他スキルから自動的に呼び出されます。*

#### code-review-loop

コードレビューの依頼・フィードバック受領・修正を 1 つのループで処理します。文書差分のレビューには通読観点が必須で、レビュー結果は `Readability (通読)` セクションを含みます。可読性指摘の大半は Minor で、既定では修正せず最終報告に列挙します（誤読ハザードと理解を妨げる欠陥のみ Critical/Important）。

レビューの往復はコスト管理のため **1 回の起動につき最大 3 ラウンド**に制限されます。Critical も Important も出なかった時点でループは即終了し、3 ラウンド目でも指摘が残る場合は 4 回目を回さずに停止して、未解決の指摘一覧をユーザに提示して判断を仰ぎます（Critical の修正義務そのものは免除されません）。

**トリガー例:**
- 「コードレビューして」
- 「レビューが返ってきた」
- "review this change"
- "here is the review feedback"

---

### 完了・統合

#### finishing-subsystem-work

検証済み・レビュー済みの作業をコミット・プッシュ・マージする統合スキルです。

**トリガー例:**
- 「マージしたい」
- 「PR を出して」
- "ready to merge"
- "open a pull request"

#### delivery-snapshot

プロジェクトの現状レポートを生成します。完了した要件、進行中の作業、未カバーの REQ-ID などを一覧化します。

**トリガー例:**
- 「プロジェクトの現状を見たい」
- 「ステークホルダー向けのレポートを作って」
- "generate a delivery snapshot"

---

### 並列開発

#### parallelizing-subsystem-work

複数のサブシステムを git worktree を使って並列に実装します。

**トリガー例:**
- 「サブシステムを並列で実装したい」
- 「複数の基本設計を同時に進めて」
- "implement these in parallel worktrees"

**前提条件:** 2つ以上のサブシステムに要件定義 + 基本設計が揃っていること。

---

## サブシステム開発

大規模プロジェクトでは、機能をサブシステム単位に分割して開発できます。

### ディレクトリ構成

```
docs/
├── _assets/                       ← 共有アセット (spec.css / spec.js)
├── main-requirements.html         ← 全体要件
├── main-basic-design.html         ← 全体基本設計
├── main-detail-design/            ← (任意) 全体詳細設計
│   └── index.html
└── subsystems/
    ├── 01_auth/
    │   ├── auth-requirements.html
    │   ├── auth-design.html
    │   └── detail-design/         ← (任意) サブシステム詳細設計
    │       └── index.html
    ├── 02_api/
    │   ├── api-requirements.html
    │   ├── api-design.html
    │   └── detail-design/         ← (任意)
    │       └── index.html
    └── ...
```

### サブシステム開発フロー

1. 全体要件で機能を洗い出す
2. サブシステム単位で要件定義・基本設計を作成
3. `parallelizing-subsystem-work` で並列実装
4. `finishing-subsystem-work` で統合

---

## 仕様書フォーマットと可読性

### HTML 形式の仕様書

要件定義書・基本設計書・詳細設計書は `.html` ファイルとして生成され、ローカルブラウザで閲覧します。アンケート・エビデンス・README・生成レポートなどの非仕様文書は従来どおり Markdown です。

- メタデータ (id / title / version / status など) は、HTML head 内の `<script type="application/json" id="spec-meta">` ブロックに記録されます。
- 各仕様書は共有アセット `docs/_assets/spec.css` / `docs/_assets/spec.js` を参照します。アセットは `_shared/scripts/ensure_doc_assets.sh` が配置します。
- spec.js はメタデータバッジ・目次・Mermaid 図 (パン/ズーム付き) をブラウザ上で描画します。
- 既存プロジェクトの Markdown 仕様書は、`revising` が次に触れた時点で HTML へ変換されます。

### 可読性フレームワーク (10 要素)

仕様書の文章品質は、10 要素の可読性フレームワーク (`_shared/references/document-readability.md`) で定義されます。従来の易読性・参照性・構造化などに、v2.0.0 で通読性・自己完結性・機械チャネル分離が加わりました。

主なルール:

- 本文中の ID は 名称（ID） の名前先行形で書きます。裸の ID を使えるのはキー列・トレーサビリティ表・アンカー・メタデータだけです (`_shared/references/id-conventions.md`)。
- サブ章 (H3 以下) で該当しないテンプレート節は、見出し付きの「該当なし」ではなく各仕様書 §1 の対象外一覧の表にまとめます。章 (H2) 全体が該当しない場合のみ、見出しと 1 行の「該当なし」を残します。
- 機械チェッカー `check_readability.sh --root docs` が、裸 ID・定型句・120 字超の長文・placeholder の残存などを検出します。verification ゲートと CI で自動実行されます。error（定型句・placeholder など）のみがゲートを止め、warning（文長・裸 ID など）は報告のみです。`--changed-only` で変更ファイルだけに絞れます。
- チェッカー (`check_doc_links` / `check_readability`) の走査対象は spec-coexist が生成する仕様書 (`docs/` 直下の `main-*`、`main-detail-design/`、`subsystems/`) だけです。それ以外に置いたユーザー文書 (ガイド・メモ・ADR など) は走査されず、自由に共存できます。

---

## Visual Companion

要件定義や基本設計の対話を視覚的に進めるための軽量 HTTP サーバーです。Mermaid 図のリアルタイムプレビューなどを提供します。

**起動方法**

スキル実行中に自動で起動します。手動で起動する場合は以下を実行してください。

```bash
python3 .claude/skills/_shared/scripts/visual_server.py
```

**要件:** Python 3.8+ (標準ライブラリのみで動作)

---

## CI ワークフロー

スキルを使った開発成果物 (ドキュメントリンクの整合性、エビデンスの完全性、REQ-ID トレーサビリティなど) を CI で検証するための GitHub Actions ワークフローを同梱しています。エビデンス関連のジョブは、evidence オプトイン (既定では無効 — `.spec-coexist/evidence-enabled` マーカーで有効化) を有効にしたリポジトリでのみ意味を持ちます。

### 導入方法

`.claude/skills/_utils/github-workflows/` にあるワークフローファイルを、利用先リポジトリの `.github/workflows/` にコピーしてください。

```bash
cp .claude/skills/_utils/github-workflows/spec-coexist.yml .github/workflows/
```

| ファイル | 検証内容 |
| --- | --- |
| `spec-coexist.yml` | ティア自動判定、エビデンススキーマ検証、エビデンス完全性、REQ-ID トレーサビリティ、リンク整合性 (`.md` / `.html`)、可読性チェック |

> **注意**: このワークフローはスキルが生成した成果物 (`docs/`、`.spec-coexist/evidence/` 等) を検証するものであり、スキル自体の CI ではありません。

---

## Tips

### スキルの自動選択に任せる

多くの場合、自然な日本語または英語で話しかけるだけで適切なスキルが選択されます。スキル名を覚える必要はありません。

### ティアを明示して効率化する

小さなタスクに `tier:T0` や `tier:T1` を付けると、不要なプロセスをスキップして素早く完了できます。

### 仕様と実装の一貫性を保つ

spec-coexist の核心は「仕様と実装が常に同期している」ことです。コードだけを変更したい場合でも、まず仕様を更新してから実装に反映するフローを推奨します。

### ガードレールを信頼する

各スキルには以下の安全装置が組み込まれています。

- 既存ドキュメントの上書き防止
- 要件定義書なしの基本設計作成防止
- テストなしのプロダクションコード作成防止
- 検証なしの完了宣言防止

これらの HALT は意図的な設計です。迂回せず、指示に従ってください。
