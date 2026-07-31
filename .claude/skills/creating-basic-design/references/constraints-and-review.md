# Hard Constraints and Review Protocol

## Conformance Keywords

The key words **MUST**, **MUST NOT**, **REQUIRED**, **SHALL**, **SHALL NOT**, **SHOULD**, **SHOULD NOT**, **RECOMMENDED**, **MAY**, and **OPTIONAL** in this document are to be interpreted as described in [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) and [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174) when, and only when, they appear in all capitals.

## Independence

This skill **MUST NOT** invoke or delegate to any `superpowers:*` skill. It **MUST** invoke the project-local `code-review-loop` skill.

## Hard Constraints

- This skill **MUST NOT** update an existing basic design document. If the target file already exists, the skill **MUST** halt and direct the user to `spec-coexist:revising`.
- If `docs/main-requirements.html` (or legacy `docs/main-requirements.md`) does not exist, the skill **MUST** halt immediately. A basic design without requirements is meaningless.
- For nested subsystems, the parent subsystem's requirements document **MUST** also exist before creating a child subsystem's design.
- Basic design documents **MUST** be written as HTML per `../../_shared/references/doc-reference-syntax.md`; run `../../_shared/scripts/ensure_doc_assets.sh` before writing to prepare `docs/_assets/`.
- The basic design text **MUST** apply the 10 readability elements defined in `../../_shared/references/document-readability.md` (易読性 / 読み手適合性 / 明確性・簡潔性 / 参照性 / 一貫性 / 構造化 / 図表・形式言語の活用 / 通読性 / 自己完結性 / 機械チャネル分離). IDs in prose use name-first form — "name (ID)" — per `../../_shared/references/id-conventions.md`. The verification gate and the reviewer re-check the same 10 elements. Scope is content only; visual typography is out of scope.

## Verification Gate

After the basic design document is written, the agent **MUST** pass through `verification-before-completion` (document mode) before invoking review or reporting completion. This means:

- Re-read the file from disk.
- Run the machine checkers and confirm exit 0: `check_doc_links.sh --root docs` and `check_readability.sh --root docs --changed-only`. Only errors fail the gate; warnings are advisory.
- Confirm every template section appears either as a body heading or as a row in the §1 対象外一覧 table.
- Confirm every requirement is traceable.
- Confirm no `TBD` / `TODO` / `???` placeholders and no surviving `<!-- GUIDE: -->` comments remain.
- Confirm no empty bullet lists remain.
- Confirm the **test strategy tier** is filled with one of `strict` / `pipeline` / `ui` **and** that a 1–3 sentence rationale is present — both are **MUST**. A placeholder, an empty field, or a missing rationale **MUST** fail the gate.
- Re-check each of the **10 readability elements** (`../../_shared/references/document-readability.md`). Beyond the machine-checked threshold items (sentence length, cell length, bare IDs, boilerplate), verify the judgment-based items by linear reading: reader fit (intended-reader statement, acronym expansions), clarity & conciseness (canonical definition stated once; one-sentence restatements agree with it), consistency (no terminology drift, no document-local symbols), structure (section order; paragraph openings connect), linear readability (topic test; non-formulaic section leads), self-containment (a one-sentence gist accompanies each differential reference).

Fix any failures and re-run the gate until it passes cleanly.

## Mandatory Design Review

The deliverable is a document, not executable code, but the same review discipline applies. A fresh reviewer catches problems the author has gone blind to: template deviations, fuzzy requirement traceability, missing sections, internal contradictions.

### Step 1 — Invoke `code-review-loop`

After writing the document (committing first if needed so `BASE_SHA` / `HEAD_SHA` are meaningful), invoke `code-review-loop` with:

| Parameter | Value |
| --- | --- |
| `WHAT_WAS_IMPLEMENTED` | `"Newly created basic design document at <path>"` |
| `PLAN_OR_REQUIREMENTS` | `docs/main-requirements.html` (or the subsystem requirements) **and** a pointer to the template + rules files under `references/` |
| `BASE_SHA` | Commit immediately before the document was added |
| `HEAD_SHA` | Commit containing the new document |
| `DESCRIPTION` | 1–3 sentences on what the design covers |

The dispatch prompt **MUST** append `../../code-review-loop/references/document-review-addendum.md` (the 通読 review) and the severity policy verbatim. A review response without a `Readability (通読)` section is invalid and **MUST** be re-dispatched.

Instruct the reviewer to specifically check:
- Template and rules compliance
- Traceability to all requirements
- Internal consistency
- Unresolved `TBD`s
- Scope beyond the requirements
- **Conformance to the 10 readability elements** — per the addendum: adopt the intended reader's persona and read linearly from the top

### Step 2 — Handle feedback

The agent **MUST** handle the returned feedback through `code-review-loop`.

### Step 3 — Fix policy

| Severity | Required action |
| --- | --- |
| **Critical** (missing sections, substantive contradiction with requirements, links to wrong targets) | **MUST** be fixed before reporting completion |
| **Important** (normative statements with multiple valid readings, missing 前提と用語 block in a standalone-read file) | **MUST** be fixed unless the user explicitly waives them |
| **Minor** (readability findings: bare IDs, over-cap sentences, multi-sentence cells, paragraph connections, boilerplate) | Deferred by default — not fixed in the loop, but **MUST** be listed in the final report |

Readability findings default to Minor. Escalate to Critical/Important only for misreading hazards — cases where a reader could act on wrong information (`../../code-review-loop/references/severity-policy.md` §Document reviews).

### Step 4 — Re-review after fixes

After fixes, the agent **SHOULD** re-dispatch the reviewer on the new `HEAD_SHA`. Review round-trips are capped at 3 rounds per invocation (`../../code-review-loop/references/round-limit.md`). The loop ends as soon as a round returns no Critical and no Important findings. If findings remain open after the 3rd round, the agent **MUST NOT** dispatch a 4th reviewer round — verify what was fixed with tests, halt, and report the remaining findings to the user for a decision.

### Step 5 — Final report

The final report to the user **MUST** include a `Review:` line summarizing the outcome and the round count.
