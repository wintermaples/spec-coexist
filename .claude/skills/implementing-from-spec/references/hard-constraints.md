# Hard Constraints

## Input Document Checks

- If `docs/main-requirements.html` or `docs/main-basic-design.html` (or their legacy `.md` counterparts) is missing, the skill **MUST** halt immediately. There is nothing to implement without both.
- For subsystem implementation, both `docs/subsystems/{id}_{name}/{name}-requirements.html` and `{name}-design.html` (or legacy `.md`) **MUST** exist; the skill **MUST** halt if either is absent.

## Plan Approval Gate

The agent **MUST NOT** begin any implementation before the user explicitly approves the plan. "I'll start and show you" is **NOT** a valid substitute for approval.

## Scope Discipline

During implementation, the agent **MUST** make minimal, focused changes — only what the spec dictates. Discovering additional work does not license silent scope expansion: surface it to the user first.

## TDD Iron Law

Every production change **MUST** be driven by a failing test observed in the current session. See `references/tdd-discipline.md`. The *unit* of RED observation is set by the basic design's declared **test strategy tier** (`strict` / `pipeline` / `ui`); see `references/tdd-discipline.md` §Test Strategy Tiers. The only legal bypass is an explicitly user-acknowledged waiver, reserved for residue no tier covers. When the evidence opt-in is active (`../../_shared/references/evidence-optin.md`), the failure **MUST** additionally be recorded via `_shared/scripts/record_test_failure.sh`, the waiver **MUST** take the form of a `docs/evidence/tdd-waiver-*.md` file, and `verification-before-completion` **MUST** HALT if the tier-appropriate evidence (`docs/evidence/red-*.log` plus any tier-required artifacts) or a matching waiver is absent for the claimed work; when it is not, skip the recording — the discipline itself (a failing test observed before production code, or an explicit user-acknowledged waiver) still applies.

## Detail Design Soft Gate

Before reading the test strategy tier (step 5 in SKILL.md), the agent **MUST** check whether a detailed design document exists:

- **Whole-system:** `docs/main-detail-design/index.html`
- **Subsystem:** `docs/subsystems/{id}_{name}/detail-design/index.html`

This is a **soft gate**, not a hard halt:

- **If present:** read all files in the `detail-design/` directory. Use the detailed design as additional implementation input alongside the basic design. The detailed design's sequence diagrams, state transitions, interface contracts, and processing flows **SHOULD** be reflected in the implementation plan.
- **If absent:** display a clear warning to the user:

  > ⚠ No detailed design document (`detail-design/index.html`) found. Implementing without a detailed design risks drifting from the design intent.
  > (a) Continue without a detailed design
  > (b) Create the detailed design first → `spec-coexist:creating-detail-design`

  The user **MAY** choose to proceed without a detailed design. The agent **MUST NOT** halt or refuse to continue if the user chooses (a). If the user chooses (b), redirect to `spec-coexist:creating-detail-design` and halt this skill.

## Test Strategy Tier Declaration

The basic design document **MUST** declare a `test-strategy` tier (one of `strict`, `pipeline`, `ui`) with a 1–3 sentence rationale. Absent declaration = `strict`. `implementing-from-spec` **MUST** HALT before step 5 if the target basic design lacks the declaration **and** the domain is unambiguously UI-heavy (contains §5 画面設計 with non-empty screen definitions, or equivalent `ui/` / `components/` paths in §6 Files Modified) or pipeline-heavy (contains §7 バッチ設計 with non-empty batch definitions, or `etl/` / `pipelines/` paths). HALT message **MUST** route the user to `revising` to add the declaration — it **MUST NOT** be added silently by the implementer.

## Completion Gates (in order)

1. **TDD discipline satisfied** — every acceptance criterion had a failing test observed before its production code, or an explicitly acknowledged waiver. When the evidence opt-in is active (`../../_shared/references/evidence-optin.md`), this additionally requires at least one `docs/evidence/red-*.log` per acceptance criterion or a documented waiver file. No RED, no GREEN.
2. **verification-before-completion (code mode)** — fresh full test / type / lint run, read the full output, confirm it matches the claim. Fix and retry until the gate reports PASS with evidence. No completion claim is permitted until this gate passes.
3. **code-review-loop** — mandatory after the verification gate passes. "Implementation done without review" is **NOT** a valid final state.
