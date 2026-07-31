---
name: systematic-debugging
user-invocable: true
description: Use whenever encountering ANY bug, test failure, crash, or unexpected behavior — before proposing or applying any fix. Trigger on phrases like "this is broken", "test is failing", "なぜか動かない", "バグっぽい", "the output is wrong". MUST be used instead of guessing fixes. Forms hypotheses, runs experiments, finds root cause, then fixes — not the other way around. This skill is self-contained and MUST NOT delegate to any `superpowers:*` skill.
---

# systematic-debugging

Conformance keywords follow [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) / [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

## Independence

This skill **MUST NOT** invoke any `superpowers:*` skill. It **MUST** invoke the project-local `code-review-loop` (see `references/procedure.md` step 9).

## Hard Constraints (RFC 2119)

- Once a hypothesis is formed, evidence **MUST** be collected before any code change (see `references/hypothesis-evidence-loop.md`).
- After applying a fix, the original symptom **MUST** be confirmed non-reproducing with a fresh run — not from memory. When the evidence opt-in is active (`../_shared/references/evidence-optin.md`), this confirmation **MUST** be recorded as evidence.
- Completion reports **MUST NOT** contain hedging like "たぶん", "おそらく", "気がする", "probably", "should be". If a hedge is needed, the session is not done.

## References

- `references/principles.md` — hypothesis → experiment discipline, and why it matters.
- `references/procedure.md` — ten-step procedure with full detail.
- `references/anti-patterns.md` — patterns that **MUST NOT** be followed.
- `references/red-flags.md` — instant halt-thoughts (16 bilingual rows).
- `references/rationalization-table.md` — end-of-session excuses → rebuttals (18 bilingual rows).
- `references/common-failure-patterns.md` — 8 typical session-failure flows.
- `references/hypothesis-evidence-loop.md` — invariants, canonical record format, and termination conditions.

## Scripts

- `scripts/get_review_range.sh [N]` — prints `BASE_SHA` and `HEAD_SHA` for the fix commit range; **MUST** be invoked before calling `code-review-loop`.

## Ordered Steps (see `references/procedure.md` for detail)

1. **Reproduce** — make the bug occur on demand.
2. **Reduce** — strip to the smallest input that still triggers it.
3. **Hypothesize** — one sentence, specific.
4. **Experiment** — cheapest test that confirms or disconfirms.
5. **Observe** — record actual output; compare to prediction.
6. **Iterate** — disproved → new hypothesis; symptom-only → drill deeper.
7. **Fix** — smallest change that addresses root cause.
8. **Verify (MANDATORY)** — `verification-before-completion` (code mode); fresh run required.
9. **Review (MANDATORY)** — `pre-review-self-check` (MUST for T2/T3), then `scripts/get_review_range.sh` and `code-review-loop`.
10. **Report** — root cause, fix, regression test, `Review:` outcome line.

## Flow

```mermaid
flowchart TD
    Start([Bug observed]) --> R[Reproduce → Reduce]
    R --> H[Hypothesize]
    H --> E[Experiment → Observe]
    E --> J{Confirmed root cause?}
    J -- No --> H
    J -- Yes --> Fix[Apply minimal fix]
    Fix --> V[verification-before-completion]
    V --> Rv[code-review-loop]
    Rv --> Crit{Critical/Important<br/>remain?}
    Crit -- Yes --> Fix
    Crit -- No --> End([Done])
```
