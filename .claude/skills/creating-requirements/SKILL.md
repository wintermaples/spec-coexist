---
name: creating-requirements
user-invocable: true
description: Use whenever the user wants to CREATE a new requirements document — whole-system (`docs/main-requirements.html`) or subsystem (`docs/subsystems/{id}_{name}/{name}-requirements.html`, nesting allowed). Trigger on phrases like "要件定義を作る", "要件をまとめたい", "draft requirements", "new requirements doc". Do NOT trigger for updates to existing requirements — use `spec-coexist:revising` instead. This skill is self-contained and MUST NOT delegate to any `superpowers:*` skill.
---

# creating-requirements

Conformance keywords (MUST / MUST NOT / SHOULD / MAY / ...) follow [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) / [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

## Independence

This skill **MUST NOT** invoke or delegate to any `superpowers:*` skill.

## Hard Constraints (summary)

See `references/constraints.md` for full detail.

- **MUST NOT** update an existing document — halt and direct to `spec-coexist:revising`.
- **MUST** read any draft file supplied at invocation before brainstorming.
- **MUST** follow the template that matches the target document type.
- **MUST** apply the 10-element document readability framework defined in `../_shared/references/document-readability.md` while writing and during the verification gate.
- **MUST** write the document as HTML per `../_shared/references/doc-reference-syntax.md`; IDs in prose use name-first form (`../_shared/references/id-conventions.md`).
- **MUST** pass `verification-before-completion` (document mode) before reporting done.
- **SHOULD** — when writing any Mermaid diagram, consult the matching diagram-type rule file under `../_shared/beautiful-mermaid-rules/` so the result is clean and readable.

## Steps

0. **Resolve locale** — apply the procedure in `../_shared/templates/README.md` to pick `ja` or `en`. Record the result; every template load in later steps **MUST** use the resolved locale. `ja` loads templates from this skill's `references/`; `en` loads from `../_shared/templates/en/`.
1. **Bootstrap** — run `check_doc_exists.sh docs/main-requirements.html` (also check the legacy `docs/main-requirements.md`); read it if it exists, otherwise create an empty placeholder.
2. **Read draft** — if the user supplied a draft path, read it now.
3. **Decide scope** — ask one question: whole-system or subsystem?
4. **Resolve target path** — see `references/path-resolution.md`.
5. **Brainstorm** — follow `references/brainstorming-rules.md`. Read the relevant template + rules files so questions align with what the template requires.
6. **Write document** — first run `../_shared/scripts/ensure_doc_assets.sh` so `docs/_assets/` exists. Follow the template strictly (`references/main-requirements-template.html` or `references/subsystem-requirements-template.html` + their `*-rules.md` companions). The drafted text **MUST** apply the 10 readability elements defined in `../_shared/references/document-readability.md`. Metadata (spec-meta) and cross-doc links **MUST** follow `../_shared/references/doc-reference-syntax.md` and `../_shared/references/doc-lifecycle.md`.
7. **Check docs** — run `../_shared/scripts/check_doc_links.sh --root docs` and `../_shared/scripts/check_readability.sh --root docs --changed-only`. All errors **MUST** be fixed before proceeding; warnings (sentence length, discouraged phrases, etc.) are advisory — report them, fix them only where the fix is easy and clearly improves the text.
8. **Verify (MANDATORY)** — pass through `verification-before-completion` (document mode); see `references/verification-checklist.md`. Fix and re-run until PASS.
9. **Review (MANDATORY)** — invoke `code-review-loop` on the finished document, attaching `../code-review-loop/references/document-review-addendum.md` per that skill's dispatch rule. Fix findings per the severity policy; see `references/constraints.md` §6.
10. **Stop** — do not start design or implementation in the same skill invocation.

## Scripts

Invoke from `../_shared/scripts/`:

| Script | Purpose |
| --- | --- |
| `check_doc_exists.sh <path>` | Exit 0 if the file exists (signal to halt) |
| `check_doc_links.sh --root docs` | Validate metadata refs, body links, anchors, and lifecycle |
| `check_readability.sh --root docs --changed-only` | Machine-check prose quality (bare IDs, banned phrases, length caps) on changed docs |
| `ensure_doc_assets.sh` | Install `docs/_assets/spec.css` / `spec.js` for HTML specs |
| `next_subsystem_id.sh [parent-dir]` | Print the next 3-digit subsystem id (default parent: `docs`) |
| `ensure_subsystem_dir.sh <name> [parent-dir]` | Allocate id and create `{parent}/subsystems/{id}_{name}/` (default parent: `docs`) |
| `qualify_subsystem_id.sh <path>` | Convert subsystem dir path to `~`-separated qualified id |
| `resolve_subsystem_path.sh <qualified-id>` | Convert qualified id back to filesystem path |
| `gen_questions_path.sh requirements` | Print the questions-file path and ensure its parent dir |

## References

| File | Contents |
| --- | --- |
| `references/constraints.md` | Full hard constraints with rationale |
| `references/path-resolution.md` | Target path resolution for whole-system vs subsystem |
| `references/brainstorming-rules.md` | Question rules, question-file threshold, Visual Companion gate |
| `references/verification-checklist.md` | Mandatory checks before reporting completion |
| `../_shared/references/document-readability.md` | 10-element readability framework applied during writing, verification, and review |
| `references/main-requirements-template.html` | Whole-system document template |
| `references/main-requirements-template-rules.md` | Whole-system authoring guide |
| `references/subsystem-requirements-template.html` | Subsystem document template |
| `references/subsystem-requirements-template-rules.md` | Subsystem authoring guide |
