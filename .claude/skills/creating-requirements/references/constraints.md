# Hard Constraints — creating-requirements

## 1. No updates to existing documents

This skill **MUST NOT** update an existing requirements document. If the target file already has non-trivial content, the skill **MUST** halt immediately and tell the user:

> "That document already exists. To revise it, invoke `spec-coexist:revising` instead."

Use `check_doc_exists.sh <path>` to detect existence. A non-trivial file is any file whose content is not empty and is not solely the placeholder created in Step 1.

**Rationale:** creating and revising are different cognitive tasks with different process gates. Mixing them leads to silent overwrites of agreed requirements.

## 2. Read draft before brainstorming

If the user supplies a draft file path at invocation, the skill **MUST** read the draft before asking any questions. The draft may pre-answer many brainstorming questions, so asking them redundantly wastes user time.

## 3. Template compliance

The final document **MUST** follow the template that matches the target scope:

- Whole-system → `references/main-requirements-template.html`
- Subsystem → `references/subsystem-requirements-template.html`

Section completeness is satisfied when every template section appears either as a body heading or as a row in the §1 対象外一覧 (out-of-scope list) table. A whole chapter (H2) that is out of scope keeps its heading with a one-line 「該当なし — 理由：…」; sections below chapter level move to the 対象外一覧 instead of standing as headed stubs. Genuinely unknown information goes to the open-issues section (§8), never as a `TBD` placeholder in place.

## 4. Verification before completion

Before reporting completion to the user, the agent **MUST** pass through `verification-before-completion` (document mode). See `references/verification-checklist.md` for the exact gate. Writing the file is not the same as the file being correct.

## 5. Document readability — 10-element framework

The document **MUST** apply the 10 readability elements defined in `../../_shared/references/document-readability.md`:

1. 易読性 (grammar / sentence structure; hard cap 120 JP chars per sentence)
2. 読み手適合性 (intended-reader fit)
3. 明確性・簡潔性 (clarity & conciseness — canonical once, one-sentence restatements at reference points)
4. 参照性 (references; IDs in prose in name-first form 名称（ID）)
5. 一貫性 (term consistency; the canonical term is the name, never an ID or local symbol)
6. 構造化 (logical ordering; paragraph openings state their connection)
7. 図表・形式言語の活用 (tables for scanning — one sentence / 120 chars per cell)
8. 通読性 (topic test — every sentence is about the system, not the document; no Appendix-A boilerplate)
9. 自己完結性 (standalone-readable files; delta references carry a one-line gist)
10. 機械チャネル分離 (bare IDs only in key columns, traceability tables, anchors, metadata)

The agent **MUST** apply these elements *while writing* (not only at the gate); the verification checklist and the document reviewer re-check them. The mechanical half (bare IDs, banned phrases, length caps) is enforced by `check_readability.sh`. Scope is content only; visual typography is out of scope.

**Rationale:** A requirements document that is technically complete but unreadable forces every downstream skill (basic design, detail design, implementation, review) to re-derive intent from poor source text, multiplying the cost of every misunderstanding.

## 6. Mandatory document review

After the verification gate passes, the agent **MUST** invoke `code-review-loop` on the finished document. The dispatch **MUST** attach `code-review-loop/references/document-review-addendum.md` (the 通読 review) and the severity policy; a review response without a `Readability (通読)` section is invalid and **MUST** be re-dispatched. Findings are handled per `code-review-loop/references/severity-policy.md` §Document reviews — linear-reading blockers are Important and do not pass silently. Review rounds are capped at 3 per invocation (`../../code-review-loop/references/round-limit.md`); if findings remain open at the cap, the agent halts and reports them instead of dispatching another reviewer.

**Rationale:** requirements are the root of the REQ→DES→test chain. Prose defects here multiply downstream, yet the writing agent cannot judge its own text's readability — the symbols are self-evident to their author. A fresh reviewer reading as the intended audience is the only reliable check.
