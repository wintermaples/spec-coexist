# Verification Checklist — creating-requirements

Run this checklist as the `verification-before-completion` gate (document mode) **before** reporting completion to the user. Fix every failure and re-run until the checklist passes clean.

## How to run

1. Re-read the target file from disk — do not rely on what you just wrote.
2. Run the machine checkers first: `../../_shared/scripts/check_doc_links.sh --root docs` and `../../_shared/scripts/check_readability.sh --root docs --changed-only`. Both must exit 0 — errors block; warnings are advisory and are reported, not fixed-until-clean.
3. Work through every judgment item below; mark each PASS or FAIL with a one-line reason.
4. Report the results to the user as part of the completion message.

## Checklist

### Structure
- [ ] The spec-meta JSON block parses and carries id, title, version, status.
- [ ] The doc-meta table is present (プロジェクト名, 文書番号, 作成日, 作成者, 承認者 — version lives in spec-meta only).
- [ ] 改訂履歴 table is present with at least one row; its last row matches the spec-meta version (machine-checked).
- [ ] Every template section appears as a body heading or as a row in the §1 対象外一覧 table.
- [ ] Every heading carries an explicit `id` (sec-N form, or the REQ-ID for defining headings).

### Content completeness
- [ ] No unresolved placeholders remain: `TBD`, `TODO`, `???`, `<fill in>`, `YYYY-MM-DD` (unless intentional future date fields), surviving `<!-- GUIDE: -->` comments, or empty table cells where content is required.
- [ ] No empty bullet points (a bullet with no text, or only whitespace).
- [ ] Section 5.1 (機能一覧) contains MoSCoW priority for every row (subsystem docs only).
- [ ] Non-functional requirements (section 6) contain numeric targets, not vague qualitative descriptions.
- [ ] Section 2.3/2.4 KPI/KGI rows have current value, target value, and measurement method filled in (or are explicitly marked as an open issue in section 8).

### Cross-references
- [ ] Every subsystem listed in section 5.2 (whole-system docs) has a corresponding `*-requirements.html` link (or legacy `.md`), or an explicit note that it is planned.
- [ ] spec-meta `version` is `0.1` for a new document.
- [ ] 作成日 is today's date (not `YYYY-MM-DD`).

### Readability (per `../../_shared/references/document-readability.md`, 10 elements)

Items 1, 3, 4, 7, 8 have machine-checked halves (length caps, bare IDs, banned phrases) — the checkers in step 2 cover those. Judge the rest by re-reading:

- [ ] **1 易読性** — Sentences are grammatically clean; demonstratives ("これ", "それ", "同様") have unambiguous antecedents.
- [ ] **2 読み手適合性** — The intended reader is stated up front (section 1.1 / 1.2). Domain terms and acronyms are defined on first use or via 用語定義.
- [ ] **3 明確性・簡潔性** — No vague qualifiers without a measurable definition. Each fact is normative in one place; restatements are one sentence and agree with the canonical text.
- [ ] **4 参照性** — Cross-document links resolve. IDs in prose carry the element's name (名称（ID）).
- [ ] **5 一貫性** — Terminology is uniform (no "ユーザ"/"ユーザー" mixing); no document-local numbered symbols.
- [ ] **6 構造化** — Template section order preserved. One idea per paragraph; paragraph openings state their connection. Nesting depth ≤ 3.
- [ ] **7 図表・形式言語** — Diagrams/tables replace prose where clearer. Cells hold at most one sentence. Captions state content and keys.
- [ ] **8 通読性** — Every sentence passes the topic test (about the system, not the document). No identical lead-ins across sections.
- [ ] **9 自己完結性** — Delta references ("全体要件定義書に従う") carry a one-line gist of the inherited baseline.
- [ ] **10 機械チャネル分離** — Bare IDs appear only in key columns and traceability tables. Sub-chapter N/A entries live in the 対象外一覧 table, not as headed stubs.

### Gate
If any item above is FAIL, fix the document and re-check the failed items (plus any item the fix could plausibly have affected); a full re-run is only needed after large structural edits. Do not report completion until every item is PASS.
