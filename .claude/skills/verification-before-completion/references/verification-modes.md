# Verification Modes — verification-before-completion

The five gate steps are the same for every artifact — only the *proof* differs.

## Code Mode

Applies to: `implementing-from-spec`, `revising`, `systematic-debugging`.

At minimum, the agent **MUST** run:

1. The project's test suite (or a documented relevant subset).
2. Type checks, if the project uses them.
3. Linters / formatters, if the project uses them.
4. For `systematic-debugging` only: the original reproduction case **MUST** no longer trigger the bug, and a regression test **MUST** exist and pass.

If any of these are absent, the agent **MUST** say so explicitly rather than silently skipping them.

### Tier-aware TDD evidence

When the claim is driven by `implementing-from-spec` or `revising`, the gate **MUST** read the declared `test-strategy` tier from the target basic design. When the evidence opt-in is active (`../../_shared/references/evidence-optin.md`), the gate **MUST** confirm the *tier-appropriate* evidence shape below; absent or wrong-shape evidence → HALT. When it is not active, no evidence files are required and the table does not apply: it is sufficient that the tier-appropriate failing runs were observed in the current session and that the gate runs the tests freshly and reads the output — the discipline itself still applies.

| Tier | Required artifacts for PASS (opt-in active) |
|---|---|
| `strict` *(default)* | One `docs/evidence/red-*.log` per acceptance criterion bullet, or a documented `docs/evidence/tdd-waiver-*.md`. |
| `pipeline` | One `docs/evidence/red-*.log` per transform stage **and** the committed sample fixture(s) referenced by that stage under `docs/fixtures/{stage}/` (input + expected output). Missing fixture = HALT even if a RED log exists. |
| `ui` | One `docs/evidence/red-*.log` per user interaction (behavior / contract test) **and** a dated `docs/evidence/ui-manual-*.md` covering every pure-visual / layout criterion. A `ui` claim with no `ui-manual-*.md` = HALT. |

Tiers narrow the *unit* of observation; they never remove the loop. The per-instance `tdd-waiver-*.md` path remains available for residue no tier covers. See `../implementing-from-spec/references/tdd-discipline.md` §Test Strategy Tiers.

## Document Mode

Applies to: `creating-requirements`, `creating-basic-design`, `creating-detail-design`, `revising`.

The agent **MUST** verify:

1. The target file exists at the expected path (use `../_shared/scripts/check_doc_exists.sh`).
2. The document conforms to the bundled template: every template section appears either as a body heading or as a row in the document's 対象外一覧 (out-of-scope list) table; section order matches; the metadata (spec-meta block, or legacy frontmatter) carries the required fields.
3. No unresolved placeholders remain — no `TBD`, `TODO`, `???`, `<fill in>`, empty bullet lists, or surviving `<!-- GUIDE: -->` comments (machine-enforced by item 7).
4. For `revising`: lockstep consistency between requirements and basic design when both were updated.
5. For `creating-basic-design` and `revising`: every requirement in scope is traceable to at least one design element.
6. `../_shared/scripts/check_doc_links.sh --root docs` exits 0 — links, anchors, metadata refs, lifecycle, and shared-asset references all resolve.
7. `../_shared/scripts/check_readability.sh --root docs --changed-only` exits 0 — no banned boilerplate, no placeholder residue, and the spec-meta version matches the last revision-history row. Warnings (over-cap sentences, long cells, discouraged phrases, bare IDs in Markdown) are advisory.

Both checkers scan only spec-coexist documents (`main-*` at the docs root, `main-detail-design/`, `subsystems/`); user-owned files elsewhere under `docs/` never affect the result.
8. For HTML specs: the `spec-meta` JSON block parses and carries the required fields (subsumed by items 6–7; stated for clarity).

Items 6 and 7 are hard gates on **errors** only: a non-zero exit blocks the completion claim exactly like a failing test, while warnings are reported in the completion message without blocking it. The judgment-only readability items (reader fit, paragraph connection, topic test, self-containment) are confirmed against the checklist in `../_shared/references/document-readability.md` §Verification Checklist.
