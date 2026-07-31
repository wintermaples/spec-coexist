---
name: creating-basic-design
user-invocable: true
description: Use whenever the user wants to CREATE a new basic design document — whole-system (`docs/main-basic-design.html`) or subsystem (`docs/subsystems/{id}_{name}/{name}-design.html`, nesting allowed). Trigger on phrases like "基本設計を作る", "新しい設計書", "draft a basic design". Do NOT trigger for updates to existing designs — use `spec-coexist:revising` instead. MUST halt if the corresponding requirements document does not exist. This skill is self-contained and MUST NOT delegate to any `superpowers:*` skill.
---

# creating-basic-design

Conformance keywords follow [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) / [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

## When to Trigger

Create a brand-new basic design document (whole-system or subsystem). Do NOT trigger for updates to existing documents — use `spec-coexist:revising` instead.

## Steps

0. **Resolve locale** — apply `../_shared/templates/README.md`. `ja` loads templates from this skill's `references/`; `en` loads from `../_shared/templates/en/`. Record the resolved locale and use it consistently for all subsequent template loads.
1. **Guard** — run `check_doc_exists.sh docs/main-requirements.html`. If absent, HALT. See `references/constraints-and-review.md`.
2. **Read requirements** — read `docs/main-requirements.html` (legacy `.md` also accepted; include the relevant subsystem requirements) so the design is grounded.
3. **Resolve target** — ask exactly one question: whole-system or subsystem? For a subsystem, also confirm whether it is top-level or nested under an existing subsystem. For new subsystems use `next_subsystem_id.sh [parent-dir]` and `ensure_subsystem_dir.sh <name> [parent-dir]`. Resolve `{{EXTENDS_DESIGN_PATH}}` in the template to `../../main-basic-design.html` for top-level, or the relative path to the parent design for nested. If the target file already exists, HALT. See `references/constraints-and-review.md`.
4. **Load template + rules** — read the matching pair from `references/`.
   - Whole-system: `main-basic-design-template.html` + `main-basic-design-template-rules.md`
   - Subsystem: `subsystem-basic-design-template.html` + `subsystem-basic-design-template-rules.md`
5. **Brainstorm** — follow `references/brainstorming-rules.md`, iterating until the design is solidified.
6. **Write** — first run `../_shared/scripts/ensure_doc_assets.sh` to prepare `docs/_assets/`. Follow the template's section structure exactly. The drafted text **MUST** apply the 10-element readability framework defined in `../_shared/references/document-readability.md`. IDs in prose use name-first form — "name (ID)" — per `../_shared/references/id-conventions.md`. A **test strategy tier** (`strict` / `pipeline` / `ui`) with a 1–3 sentence rationale is **MUST** (required); see `../implementing-from-spec/references/tdd-discipline.md` §Test Strategy Tiers. Metadata (spec-meta) and cross-document links **MUST** follow `../_shared/references/doc-reference-syntax.md` and `../_shared/references/doc-lifecycle.md`.
7. **Check docs** — run `../_shared/scripts/check_doc_links.sh --root docs` and `../_shared/scripts/check_readability.sh --root docs --changed-only`. Fix all errors before the verification gate. Warnings (sentence length, boilerplate, etc.) are advisory — report, do not block.
8. **Verify** — invoke `verification-before-completion` (document mode). Re-run until it passes. See `references/constraints-and-review.md` §Verification Gate.
9. **Review** — invoke `code-review-loop`. Parameters and fix policy: `references/constraints-and-review.md` §Mandatory Design Review.
10. **Report** — state the document path, verification evidence, and a `Review:` outcome line.

## Flow

```mermaid
flowchart TD
    Start([Skill invoked]) --> Q1{docs/main-requirements.html<br/>exists?}
    Q1 -- No --> Stop([HALT skill])
    Q1 -- Yes --> R1[Read requirements]
    R1 --> Q2{Whole-system or<br/>subsystem?}
    Q2 -- Whole-system --> Q3A{docs/main-basic-design.html<br/>exists?}
    Q2 -- Subsystem --> S1[Select subsystem<br/>top-level or nested<br/>allocate via next_subsystem_id.sh]
    S1 --> Q3B{"Target<br/>&#123;name&#125;-design.html exists?"}
    Q3A -- Yes --> Stop
    Q3A -- No --> BS[Begin brainstorming]
    Q3B -- Yes --> Stop
    Q3B -- No --> BS
    BS --> Write[Write per template]
    Write --> Verify[verification-before-completion]
    Verify --> Review[code-review-loop]
    Review --> End([Done])
```

## Mermaid Quality (SHOULD)

When writing Mermaid diagrams in a basic design document, the agent **SHOULD** consult the rule file for the matching diagram type in `../_shared/beautiful-mermaid-rules/` to keep diagrams organized and readable.

## References

- `../_shared/references/document-readability.md` — 10-element readability framework applied during writing, verification, and review
- `references/constraints-and-review.md` — hard constraints, verification gate, mandatory review parameters
- `references/brainstorming-rules.md` — one-question-per-message rule, Visual Companion consent, question-file workflow
- `references/main-basic-design-template.html` — whole-system template
- `references/main-basic-design-template-rules.md` — whole-system authoring rules
- `references/subsystem-basic-design-template.html` — subsystem template
- `references/subsystem-basic-design-template-rules.md` — subsystem authoring rules

## Scripts (invoke, do not reimplement)

All under `../_shared/scripts/`:
- `check_doc_exists.sh <path>`
- `check_doc_links.sh --root docs`
- `check_readability.sh --root docs --changed-only`
- `ensure_doc_assets.sh`
- `next_subsystem_id.sh [parent-dir]`
- `ensure_subsystem_dir.sh <name> [parent-dir]`
- `qualify_subsystem_id.sh <path>`
- `resolve_subsystem_path.sh <qualified-id>`
- `gen_questions_path.sh basic-design`
