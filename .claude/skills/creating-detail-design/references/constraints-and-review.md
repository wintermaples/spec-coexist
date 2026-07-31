# Hard Constraints and Review Protocol

## Conformance Keywords

The key words **MUST**, **MUST NOT**, **REQUIRED**, **SHALL**, **SHALL NOT**, **SHOULD**, **SHOULD NOT**, **RECOMMENDED**, **MAY**, and **OPTIONAL** in this document are to be interpreted as described in [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) and [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174) when, and only when, they appear in all capitals.

## Independence

This skill **MUST NOT** invoke or delegate to any `superpowers:*` skill. It **MUST** invoke the project-local `code-review-loop` skill.

## Hard Constraints

- This skill **MUST NOT** update an existing detailed design document. If the target `detail-design/index.html` (or legacy `index.md`) already exists, the skill **MUST** halt and direct the user to `spec-coexist:revising`.
- If the corresponding basic design document does not exist, the skill **MUST** halt immediately. A detailed design without a basic design is meaningless.
  - Whole-system: `docs/main-basic-design.html` (or legacy `.md`) must exist.
  - Subsystem: `docs/subsystems/{id}_{name}/{name}-design.html` (or legacy `.md`) must exist.
- For nested subsystems, the parent subsystem's basic design document **MUST** also exist before creating a child subsystem's detailed design.
- Detail design documents are HTML per `../../_shared/references/doc-reference-syntax.md`; run `../../_shared/scripts/ensure_doc_assets.sh` before writing.
- The detailed design text **MUST** apply the 10 readability elements defined in `../../_shared/references/document-readability.md` — including linear readability (topic test, no boilerplate), self-containment (each module file opens with its 前提と用語 block and reads standalone), and machine-channel separation (IDs in prose in name-first form per `../../_shared/references/id-conventions.md`). The verification gate and the reviewer re-check the same elements. Scope is content only; visual typography is out of scope.

## Notation Constraint — Mermaid First

- **Mermaid diagrams** are the primary notation for specifying behavior, interfaces, data flows, and state transitions.
- **Code snippets** (pseudocode, type definitions, schema fragments) are permitted **ONLY** when a Mermaid diagram cannot prevent implementation drift — for example, complex validation regex, exact serialization formats, or cryptographic parameter configurations.
- When code is used, it **MUST** be annotated with a comment explaining why a Mermaid diagram was insufficient.
- The detailed design **MUST NOT** descend to implementation level. It specifies *behavior and contracts*, not function bodies or class implementations.

## Verification Gate

After all detailed design files are written, the agent **MUST** pass through `verification-before-completion` (document mode) before invoking review or reporting completion. This means:

- Re-read `index.html` and every module file from disk.
- Run the machine checkers and confirm exit 0: `check_doc_links.sh --root docs` and `check_readability.sh --root docs --changed-only`. Only errors fail the gate; warnings are advisory.
- Confirm every module listed in the index has a corresponding file.
- Confirm every basic design function/feature ID is traceable to at least one module.
- Confirm no `TBD` / `TODO` / `???` placeholders and no surviving `<!-- GUIDE: -->` comments remain.
- Confirm section completeness: for index documents, every template section appears as a body heading or as a 対象外一覧 row; module files use inline "N/A — reason: ..." for their optional sections.
- Confirm Mermaid diagrams render without syntax errors.
- Re-check the judgment half of the 10 readability elements (`../../_shared/references/document-readability.md`) by linear reading: reader fit (intended-reader statement, acronym expansions), clarity & conciseness (canonical once; restatements agree), consistency (terminology; no document-local symbols), structure (section order; paragraph openings connect), linear readability (topic test; non-formulaic section leads), self-containment (each module file readable without the parent — its §0 前提と用語 table lists every external symbol).

Fix any failures and re-run the gate until it passes cleanly.

## Mandatory Design Review

### Step 1 — Invoke `code-review-loop`

After writing the documents (and committing so `BASE_SHA` / `HEAD_SHA` are meaningful), invoke `code-review-loop` with:

| Parameter | Value |
| --- | --- |
| `WHAT_WAS_IMPLEMENTED` | `"Newly created detailed design at <path>"` |
| `PLAN_OR_REQUIREMENTS` | Pointer to the basic design document **and** to the template + rules files in `references/` |
| `BASE_SHA` | Commit immediately before the docs were added |
| `HEAD_SHA` | Commit containing the new docs |
| `DESCRIPTION` | 1–3 sentences on what the detailed design covers |

The dispatch prompt **MUST** append `../../code-review-loop/references/document-review-addendum.md` (the 通読 review) and the severity policy verbatim. A review response without a `Readability (通読)` section is invalid and **MUST** be re-dispatched.

Instruct the reviewer to specifically check:
- Template and rules compliance
- Traceability to basic design elements (DES-IDs)
- Mermaid diagram correctness (no syntax errors, accurate flows)
- No implementation-level code without justification
- Internal consistency across module files
- Unresolved `TBD`s
- **Conformance to the 10 readability elements** — per the addendum: adopt the intended reader's persona, read linearly, and read each module file standalone

### Step 2 — Handle feedback

The agent **MUST** handle the returned feedback through `code-review-loop`.

### Step 3 — Fix policy

| Severity | Required action |
| --- | --- |
| **Critical** (missing modules, substantive contradiction with the basic design, restatement disagreeing with a canonical definition on substance) | **MUST** be fixed before reporting completion |
| **Important** (ambiguous normative statements, missing 前提と用語 block in a standalone module file) | **MUST** be fixed unless the user explicitly waives them |
| **Minor** (readability findings: bare IDs, over-cap sentences, multi-sentence cells, paragraph connections, boilerplate) | Deferred by default — not fixed in the loop, but **MUST** be listed in the final report |

Readability findings default to Minor; escalate only for misreading hazards (`../../code-review-loop/references/severity-policy.md` §Document reviews).

### Step 4 — Re-review after fixes

After fixes, the agent **SHOULD** re-dispatch the reviewer on the new `HEAD_SHA`, within the **3-round cap** (`../../code-review-loop/references/round-limit.md`). The loop ends as soon as a round returns no Critical and no Important findings. If the cap is reached with findings still open, the agent **MUST** halt and report them rather than dispatch a 4th round.

### Step 5 — Final report

The final report to the user **MUST** include a `Review:` line summarizing the outcome and the round count.
