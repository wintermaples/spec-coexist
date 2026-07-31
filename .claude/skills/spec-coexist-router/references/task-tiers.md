# Task Tiers — Tier Definitions

The spec-coexist skill suite classifies every task into 4 tiers and applies only the **minimum viable process for that tier**.

## Classification Criteria

| Criterion | T0 | T1 | T2 | T3 |
|---|---|---|---|---|
| Predicted diff lines | ≤10 | ≤50 | ≤300 | >300 or unknown |
| Changed file count | 1–2 | 1–3 | 1–10 | many or unknown |
| Crosses subsystems | No | No | No | Yes |
| Behavior change | No | Minor | Yes (within existing) | Yes (new / cross-cutting) |

Classification rules:

- If 2 or more criteria point to a higher tier, adopt that tier.
- When in doubt, **start one tier lower and escalate mid-task** as needed.

## Tier Definitions

### T0: trivial

**Examples**: typo fixes, variable renames, import cleanup, comment corrections, minor config value tweaks.

**Required skills**: `spec-coexist:fast-path` (T0 procedure — direct edit only, no additional process).
**May skip**: spec, design, problem-space, TDD, verification, code-review.
**Minimum bar**: visual diff check + lint/format passes.

### T1: small

**Examples**: adding or fixing a single function, a single bug fix, adding tests, small refactors.

**Required skills**: `spec-coexist:fast-path` → internally `test-driven-implementation` + `verification-before-completion`.
**May skip**: creating spec documents, creating design documents, problem-space exploration.
**Minimum bar**: test first (TDD), verification passes. Recording evidence to files is opt-in (`../../_shared/references/evidence-optin.md`) — when disabled, perform the checks but no recording is required.

### T2: medium

**Examples**: feature addition within an existing subsystem, new API endpoint, new screen, medium-scale refactor.

**Required skills**: `spec-coexist:implementing-from-spec` (light mode: skim the existing design only).
**May skip**: creating new requirements (when appending to the existing spec is sufficient).
**Minimum bar**: consistency check against existing specs, TDD, verification, pre-review-self-check → code-review.

### T3: large

**Examples**: new subsystem, cross-subsystem feature, architecture change, fundamental behavior change.

**Required skills**: full pipeline (exploring-problem-space → creating-requirements → creating-basic-design → [creating-detail-design recommended] → implementing-from-spec → pre-review-self-check → code-review-loop → verification).
**May skip**: nothing.

## Who Classifies

1. **The router skill (`spec-coexist-router`)** infers the criteria from the user message.
2. The user can explicitly override with a **`tier:T0`–`tier:T3`** prefix. User overrides always win.
3. If scope grows mid-task, the agent **escalates** the tier and applies the additional required skills. Do not demote as a rule.

## Tiers and RFC 2119

- In T0/T1 contexts, default to "SHOULD" / "MAY" — respect developer judgment.
- In T2/T3 contexts, use "MUST" / "SHALL" — skipping process steps requires an explicit reason.
