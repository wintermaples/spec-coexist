---
name: test-driven-implementation
user-invocable: false
description: Use whenever code is about to be written or modified as part of a spec-driven implementation — whole-system or subsystem. Trigger on phrases like "実装する", "コードを書く", "TDD で進めて", "テスト先に書く", "implement this", "write the code", "let's TDD this". This skill is a REQUIRED SUB-SKILL of `spec-coexist:implementing-from-spec`, `spec-coexist:revising`, and `spec-coexist:fast-path` (T1) and MUST halt if a failing test does not exist before production code is written. Carves out legacy/spike/notebook/config/docs via `references/negative-triggers.md`. This skill is self-contained and MUST NOT delegate to any `superpowers:*` skill.
---

# test-driven-implementation

Conformance keywords follow [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) / [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

## Independence

This skill **MUST NOT** invoke or delegate to any `superpowers:*` skill, including `superpowers:test-driven-development`. It is a self-contained project-local TDD discipline skill and **MUST** be used from within the spec-coexist suite only.

## Purpose

Enforce the spec-coexist Iron Law: within a spec-driven implementation, production code **MUST NOT** be added or modified unless a failing test already exists and its failure has been observed in the current session (and, when the evidence opt-in is active per `../_shared/references/evidence-optin.md`, recorded as evidence). This skill translates the superpowers TDD discipline into spec-coexist's bilingual, evidence-anchored, RFC 2119 style — it is not imported.

## Hard Constraints (RFC 2119)

- A failing test **MUST** exist before any in-scope production code change (see `references/iron-law.md`).
- The RED failure **MUST** be observed via `scripts/record_red_phase.sh`. When the evidence opt-in is active (`../_shared/references/evidence-optin.md`), the script **MUST** persist the failure by delegating to `../_shared/scripts/write_evidence.sh` with `proof-type: tdd-red`; when it is not, the script still enforces the failure but persists nothing.
- The GREEN pass **MUST** be observed via `scripts/record_green_phase.sh`; when the opt-in is active it **MUST** be persisted with `proof-type: tdd-green`.
- If production code is discovered without a prior observed RED failure (or, when the opt-in is active, without a RED record), the change **MUST** be reverted and re-done test-first, OR an explicit waiver **MUST** be issued per `references/iron-law.md` §Waivers.
- Scope exclusions in `references/negative-triggers.md` **MAY** skip RED; the exclusion reason **MUST** be stated, and **MUST** be recorded as evidence when the opt-in is active.
- The agent **MUST NOT** rationalize a skip. See `references/rationalization-table.md`.

## References

- `references/iron-law.md` — scoped Iron Law, application boundary, waiver procedure.
- `references/red-green-refactor.md` — the three phases in spec-coexist vocabulary.
- `references/rationalization-table.md` — 20+ bilingual excuse → rebuttal rows.
- `references/tdd-evidence-protocol.md` — exact evidence format and `write_evidence.sh` invocation.
- `references/negative-triggers.md` — what is out of scope for the Iron Law.
- `references/failure-patterns.md` — 7+ common TDD failure modes.

## Scripts

- `scripts/record_red_phase.sh <slug> -- <test-cmd>` — runs the test, asserts failure, writes a `tdd-red` evidence record.
- `scripts/record_green_phase.sh <slug> -- <test-cmd>` — runs the test, asserts pass, writes a `tdd-green` record correlated by slug.
- `scripts/verify_test_first.sh <base-ref>` — walks `git log <base-ref>..HEAD` and flags production-code commits not preceded by a test-adding commit.

## Procedure

1. Confirm the caller is `implementing-from-spec`, `revising`, or `fast-path` (T1). If not, HALT — this is a sub-skill.
2. Check `references/negative-triggers.md`. If fully excluded, state the waiver (recording it as evidence when the opt-in is active) and exit.
3. Write the smallest failing test for the next acceptance bullet.
4. Run `scripts/record_red_phase.sh` — HALT on unexpected pass.
5. Write the minimal production code that turns the test green.
6. Run `scripts/record_green_phase.sh` — HALT on failure.
7. Refactor under the safety net, then re-run the suite.
8. Run `scripts/verify_test_first.sh` before returning — HALT on violation.
9. Report the RED and GREEN outcomes to the caller, citing the evidence paths when they were recorded (evidence opt-in active).

## Flow

```mermaid
flowchart TD
    Start([Caller invokes]) --> Scope{Spec-driven<br/>change?}
    Scope -- No --> Halt([HALT])
    Scope -- Yes --> Neg{Matches<br/>negative-triggers?}
    Neg -- Yes --> Waiver[Record waiver] --> Done([Return])
    Neg -- No --> Red[Write failing test]
    Red --> RedRec[record_red_phase.sh]
    RedRec --> Impl[Minimal production code]
    Impl --> GreenRec[record_green_phase.sh]
    GreenRec --> Ref[Refactor]
    Ref --> Verify[verify_test_first.sh]
    Verify --> Done
```
