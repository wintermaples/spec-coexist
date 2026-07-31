# Document Readability

Canonical definition and 10-element evaluation framework for spec-coexist documents. This file is the single source of truth: `creating-requirements`, `creating-basic-design`, and `creating-detail-design` link here rather than duplicating the rules. The same elements apply during writing, at the `verification-before-completion` gate, and during document review.

Conformance keywords follow [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) / [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

## Definition

> **Document readability is the degree to which the intended reader can (a) look up a specific fact when they need it (lookup reading) and (b) read the document linearly from beginning to end (通読, linear reading), with the effort they can afford, and understand it correctly.**

Human review happens by linear reading. Elements 1–7 mostly serve lookup reading; elements 8–10 serve linear reading. The two can conflict: what is optimal for a machine or for lookup (short unique symbols, full deduplication, everything normalized into tables) is often worst for a linear reader (forced symbol memorization, no context at the point of reference, prose crammed into cells).

**Tiebreaker (normative):** when a lookup-oriented or machine-oriented rule conflicts with the linear readability of prose, **prose serves the human**. The machine-facing need moves to its dedicated channel: ID-keyed tables, headings and anchors, document metadata, and test tags (see element 10). Throughout this suite, the deciding question is: *does this choice reduce the reviewing human's linear-reading load?*

**Scope:** content only. Visual readability (typography — font, size, line spacing, color, contrast) is **out of scope** for this guide; the shared stylesheet handles it.

## The 10 Elements

### 1. Grammatical readability (易読性)

The text is grammatically correct and uses standard syntax and word order. This is the reader-independent baseline: regardless of audience, does the prose hold together as well-formed sentences?

**Apply when writing:**
- Keep subject and predicate aligned. One main idea per sentence; omit the subject only when context makes it unambiguous.
- Avoid double negatives, chained passive constructions, and demonstratives ("this", "that", "the same") that point at antecedents far away.
- Target sentence length: 40–80 Japanese characters (roughly 25–30 English words). Hard ceiling: a sentence **MUST NOT** exceed **120 Japanese characters (50 English words)**. Split anything longer.
- These limits apply wherever prose appears: body paragraphs, bullet items, and table cells alike. A bullet item **SHOULD** contain at most 2 sentences; beyond that, promote it to a paragraph or split it.

The 120-character ceiling is deliberately generous — about 1.5× the common Japanese style-guide limit — so a legitimately complex sentence never trips it, while a run-on that chains branches, error codes, and locking rules into one sentence fails unambiguously.

### 2. Reader fit (読み手適合性)

Vocabulary, concepts, and assumed prior knowledge match the intended audience's language, expertise, specialty, and purpose. This is the reader-dependent quality: the same prose may be readable to one audience and opaque to another.

**Apply when writing:**
- State the **intended reader** explicitly at the top of the document (e.g., "The intended readers of this document are developers and operators of this system").
- Define non-obvious domain terms on first use, or point to a glossary section.
- Spell out specialist acronyms (API/SLA/RPO/RTO/...) on first occurrence.
- When prerequisite knowledge lives in another document, link to it explicitly ("Read `docs/main-requirements.html` before this document").
- Do not name things the reader will never need again. If a file, function, or internal identifier is mentioned once and never referenced, use a general description instead ("the amount-calculation utility", not its path).

### 3. Clarity & conciseness (明確性・簡潔性)

The text is unambiguous and free of contradictions, with no redundant phrasing or unnecessary repetition. Required information is present in the right amount — neither missing nor padded.

**Apply when writing:**
- Avoid vague qualifiers that push interpretation onto the reader: "appropriately", "as needed", "basically", "etc.", "such as". Replace them with concrete conditions, thresholds, or named targets.
- State each fact **normatively** in exactly one place — the canonical location. At each point of reference, prefer a name-first reference with a link to the canonical location. A one-sentence **informative restatement** (e.g., "per the password length minimum (REQ-AUTH-1), at least 12 characters") **MAY** be added where jumping would genuinely stall the reader — but keep restatements rare: every copy is a place that can drift out of sync. On any conflict, the canonical location wins. A restatement **MUST NOT** introduce details absent from the canonical text.
- Resolve every `TBD` / `TODO` / `???` placeholder before the verification gate, or move it to an explicit open-issues section.

### 4. Referentiality (参照性)

In long documents, internal information is referenced where it is needed. In specifications, designs, and other technical documents, cross-document references are also in place.

**Apply when writing:**
- Give chapters and sections unique headings; use anchor links for in-document references.
- Reference upstream documents (requirements → basic design → detail design) by relative path and section name. See `doc-reference-syntax.md`.
- IDs (REQ-ID / DES-ID / module-ID) are primary keys **for machines**, not names for humans. In prose, figure labels, and non-traceability tables, reference elements in **name-first form** — 名称（ID） — per `id-conventions.md` §Referencing IDs in prose. A bare ID **MUST NOT** be the only handle the reader gets.
- Make important references explicit in prose so the reader can immediately tell where the source of truth lives.

### 5. Consistency (一貫性)

Terminology and notation are uniform throughout the document.

**Apply when writing:**
- Use one canonical term per concept (do not mix "user" / "end-user" / "consumer" for the same actor).
- The canonical term for a concept is its human-readable **name** — never its ID, and never a document-local abbreviation. Do not coin document-local numbered symbols (T1, S1, パターンA); use the name, or a globally unique ID next to the name.
- Pin terminology in a glossary or a "Definitions" section near the top, and reuse it everywhere.
- Keep structural conventions uniform: section anatomy, table column order, bullet style.
- RFC 2119 modal verbs (MUST / SHOULD / MAY ...) are normative **only** when used in all caps. Avoid mixing them with lowercase "must" / "should" used in everyday prose.

### 6. Structure (構造化)

In long documents, the document is organized so that paragraphs and sections are arranged in a logical sequence.

**Apply when writing:**
- Follow the section order specified by the template. Reordering sections breaks the structure readers rely on.
- One idea per paragraph. Split paragraphs that mix multiple points.
- Open each paragraph by making its logical connection to the previous paragraph explicit — consequence ("therefore"), contrast ("however"), elaboration, or the next case. A reader who reads only paragraph-opening sentences **SHOULD** still be able to follow the argument.
- Default ordering: abstract → concrete, overview → detail, why → what → how.
- Limit nesting to three levels by default. Beyond that, split the document.

### 7. Use of diagrams and formal language (図表・形式言語の活用)

Use diagrams where they help reader comprehension. Use formal languages where ambiguity must be eliminated.

**Apply when writing:**
- Structure, relationships, transitions, and flows are usually faster to grasp from a diagram than from long prose. Prefer Mermaid as the first choice; quality rules live in `../beautiful-mermaid-rules/`.
- Tables are for **scanning**, not reading. A cell holds a phrase or one short sentence (≈ 60 Japanese characters); a cell **MUST NOT** contain more than one sentence or exceed 120 Japanese characters. Longer prose moves to the body text; the cell keeps a short label plus a reference.
- Where strictness matters (interface contracts, data schemas, state machines, validation rules), use formal language: type definitions, JSON Schema, state-machine notation, regular expressions.
- Every diagram or table **MUST** be accompanied by a one-line caption (or a sentence immediately above) that states what it shows **and how it is keyed** (e.g., "機能×テーブルの CRUD 対応。行=機能、列=テーブル物理名"). A formula that merely repeats the heading ("〜を以下に示す。") does not satisfy this.

### 8. Linear readability (通読性)

The document can be read start-to-finish without stalling. This element exists because review is linear reading: a document that only works as a lookup database fails its reviewers.

**Apply when writing:**
- **Topic test:** every sentence must tell the reader something about the **subject matter** (the system being specified) — not about the **document** ("this chapter describes...", "next we discuss..."). Document-navigation sentences are permitted only in the document-purpose section (§1.1) and in explicit reader instructions ("Read the main design before this document").
- Zero-information boilerplate from **Appendix A MUST NOT** appear.
- Do not chain long sentences: after a sentence near the length ceiling, follow with a short one. Do not join three or more clauses with 「〜し、」「〜であり、」.
- The first sentence under a heading states that section's **specific** content. A generic formula reused across sections — the same lead-in copied into every chapter — is a FAIL.

### 9. Self-containment (自己完結性)

Any file a reader may open on its own is understandable on its own.

**Apply when writing:**
- Module files and subsystem documents **MUST** open with a 前提と用語 (prerequisites and terms) block listing every externally defined ID, symbol, and term the file uses: name + one-sentence gist + link to the definition. See the module template §0.
- Delta-only sections ("main 側方針に従う") **MUST** carry a one-line gist of the inherited baseline — never the bare pointer alone.
- The acceptance test: a reviewer can read the file top to bottom **without opening the parent document**. If a symbol forces them to, that is a defect.

### 10. Human-first prose, machine channels (人間第一の本文と機械チャネルの分離)

Prose is written for the human reviewer reading linearly. Machine consumers — traceability scanners, matrix builders, link checkers — are served by dedicated channels: ID-keyed tables, headings and anchors, document metadata (`spec-meta`), and test tags.

**Apply when writing:**
- When completeness, traceability, or AI-parseability pressure conflicts with prose readability, prose serves the human and the machine-facing artifact moves to its channel. Never let a grep target dictate how a sentence reads.
- Inapplicable template sections below chapter level are recorded once, in the consolidated **対象外一覧** (out-of-scope list) table, not as dozens of headed "該当なし" stubs. A whole inapplicable chapter (H2) keeps its heading with a one-line "該当なし — 理由：…". See the template rules.
- Traceability stays intact by construction: the scanner regexes match IDs inside name-first form (`名称（REQ-X-1）`) exactly as they match bare IDs.

## Verification Checklist (summary)

After writing, the agent **MUST** confirm each item below as part of the `verification-before-completion` gate (document mode). Items marked ⚙ are machine-checked by `_shared/scripts/check_readability.sh`; the machine-readable thresholds and phrase lists live in `_shared/references/readability-rules.json` and **MUST** stay in sync with this file.

- [ ] **1 Grammatical readability** — Sentences read cleanly; none exceeds 120 Japanese characters / 50 English words (⚙ LONG_SENTENCE). Demonstratives have unambiguous antecedents.
- [ ] **2 Reader fit** — Intended reader is stated up front. Specialist terms and acronyms are defined or expanded on first use.
- [ ] **3 Clarity & conciseness** — No vague qualifiers remain without measurable definitions. Each fact is normative in one place; restatements are one sentence and agree with the canonical text. No placeholders remain (⚙ PLACEHOLDER).
- [ ] **4 Referentiality** — Cross-document links resolve. IDs in prose carry the element's name (⚙ BARE_ID). The source of truth for each major fact is identifiable.
- [ ] **5 Consistency** — Terminology and notation are uniform. No document-local numbered symbols.
- [ ] **6 Structure** — Template section order is preserved. One idea per paragraph; paragraph openings connect. Nesting depth ≤ 3.
- [ ] **7 Diagrams & tables** — Diagrams/tables replace prose where they are clearer. No table cell exceeds one sentence / 120 characters (⚙ LONG_CELL). Every diagram and table has a caption stating content and keys.
- [ ] **8 Linear readability** — Every sentence passes the topic test. No Appendix-A boilerplate (⚙ BANNED_PHRASE). No identical lead-ins across sections.
- [ ] **9 Self-containment** — Files that can be opened alone start with a 前提と用語 block. Delta references carry a one-line gist.
- [ ] **10 Machine channels** — Bare IDs appear only in key columns, traceability tables, anchors, and metadata. Sub-chapter N/A entries live in the 対象外一覧 table.

If any item is FAIL, fix the document and re-check the failed items (plus any item the fix could plausibly have affected). A full top-to-bottom re-run is only needed after large structural edits. Do not report completion to the user until every item is PASS.

## Scope of Application

This guide is normative for the following skills, which **MUST** apply it:

- `creating-requirements` — requirements documents (whole-system / subsystem)
- `creating-basic-design` — basic design documents (whole-system / subsystem)
- `creating-detail-design` — detailed design documents (whole-system / subsystem)

When `revising` updates an existing document, the revised result **SHOULD** also satisfy the ten elements. Document review via `code-review-loop` re-checks the same ten elements from the intended reader's persona (see `code-review-loop/references/document-review-addendum.md`).

## Appendix A — Zero-information phrases (banned)

These phrases state nothing about the system being specified; they only describe the document or decorate the text. They **MUST NOT** appear in spec documents (exception: the document-purpose section §1.1 may describe the document itself). The machine-readable list lives in `readability-rules.json`.

### Japanese

| Category | Banned pattern | Instead |
| --- | --- | --- |
| 文書宣言 | 「本章では〜を説明する／述べる／扱う」「本節では〜」「この章では〜」 | 節の内容そのものを最初の文に書く |
| 節末予告 | 「次章では〜」「続いて〜について述べる」 | 削除する（接続は次節の冒頭が担う） |
| 空虚な評価 | 「重要なのは〜である」「〜が重要である」「〜に留意されたい」「〜に他ならない」「〜と言っても過言ではない」 | 主張をそのまま書く |
| 条件なし形容 | 「多角的」「包括的」「総合的」「網羅的」「柔軟な」「堅牢な」「適切な／適切に」（具体条件を伴わない場合） | 条件・閾値・対象を名指しする |
| 冗長迂言 | 「〜することが可能である」「〜を行うことができる」 | 「〜できる」 |
| 接続詞連打 | 同一段落内で「また」「さらに」「加えて」計 3 回以上 | 並列事実は 1 文に統合するか表にする |
| 見出し反復リード | 「〜を以下に示す。」「次の通りである。」だけの文 | 対象と鍵（行が何で列が何か）を述べる |
| 内容ゼロ参照 | 「前述の通り」「上記のように」を唯一の内容とする文 | 要点 1 文の再掲（informative restatement）に置き換える |

### English

| Category | Banned pattern | Instead |
| --- | --- | --- |
| Document announcement | "This section/chapter describes/covers..." (outside §1.1) | Open with the section's actual content |
| Empty emphasis | "It is important to note that...", "It should be noted that...", "plays a crucial/vital role" | State the claim directly |
| Unconditioned adjectives | "comprehensive", "holistic", "robust", "seamless", "flexible" without a concrete condition | Name the condition or threshold |
| Circumlocution | "in order to" → "to", "is able to" → "can" | Use the short form |
| Connector chains | ≥ 3 of "Additionally / Furthermore / Moreover" per paragraph | Merge parallel facts into one sentence or a table |
| Heading echo | "The following shows..." merely repeating the heading | State content and keys |
| Filler | "delve into", "dive deep", "Last but not least", "In conclusion" | Delete or state the specific action |
