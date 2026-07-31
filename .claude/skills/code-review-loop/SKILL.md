---
name: code-review-loop
user-invocable: true
description: |
  Use whenever implementation work needs code review, or when review feedback has been received.
  Combines requesting and receiving review into one loop. Trigger on phrases like "コードレビューして",
  "review this change", "実装できたのでレビュー", "before I merge", "レビューが返ってきた",
  "here is the review feedback", "reviewer said...". Dispatches a fresh reviewer subagent, then
  processes feedback with verify-then-fix discipline (verify each item against the codebase before implementing any fix).
  Do NOT trigger on T0/T1 tasks unless the user explicitly requests review or a calling
  skill mandates it (systematic-debugging and revising require review at every tier).
  This skill is self-contained and MUST NOT delegate to any `superpowers:*` skill.
---

# code-review-loop

## Independence

This skill **MUST NOT** invoke or delegate to any `superpowers:*` skill.

## Purpose

Handles the full code-review cycle in one skill: request → receive → verify → fix → re-review.

## Applicability

- **T0/T1**: Do NOT trigger unless the user explicitly requests review **or a calling skill mandates it** (`systematic-debugging` step 9 and `revising` implementation mode require review at every tier).
- **T2/T3**: Always applicable. The caller **MUST** run `spec-coexist:pre-review-self-check` before this skill (RECOMMENDED for T1).

## Procedure

The loop runs at most **3 rounds** per invocation (`references/round-limit.md`). Announce each dispatch as `Review round N/3`.

### Phase 1 — Request review
1. Run `scripts/collect-review-context.sh` to get `BASE_SHA` / `HEAD_SHA`.
2. Prepare `WHAT_WAS_IMPLEMENTED`, `PLAN_OR_REQUIREMENTS`, `DESCRIPTION`.
3. Dispatch a fresh subagent using the template in `code-reviewer.md` (or a project-local replacement). **Regardless of which template is used**, the dispatch prompt **MUST** append `references/severity-policy.md` verbatim; when the diff is primarily spec documents, it **MUST** also append `references/document-review-addendum.md` verbatim.
4. Wait for the reviewer's structured response. For spec-document diffs, a response without a `### Readability (通読)` section is invalid — re-dispatch.

### Phase 2 — Process feedback
5. **Read** the entire feedback without reacting.
6. **Verify** each item against the actual codebase — does the problem exist?
7. **Evaluate** technical correctness for this codebase.
8. **Respond** with a fix or reasoned pushback (see `references/pushback-rules.md`).
9. **Implement** Critical and Important items one at a time in severity order (Critical → Important). Run tests after each fix. Minor items are **deferred by default**: do NOT implement them in this loop — collect them and list them in the final report (see `references/severity-policy.md`). Implement a Minor item only when the user explicitly asks for it.

### Phase 3 — Re-review if needed
10. If the round returned no Critical and no Important findings, **STOP** — do not dispatch another round "to be safe".
11. Otherwise, after Critical/Important fixes, re-dispatch on the new `HEAD_SHA` — but only while the round count is below **3**. Round 3 **SHOULD** be a delta review of the fixes since the previous `HEAD_SHA`, not a full re-review.
12. If Round 3 ends with Critical/Important findings still open, the agent **MUST NOT** dispatch a 4th round. Fix what is fixable, verify with tests, then **halt** and report the open findings to the user for a decision (`references/round-limit.md`).
13. Record the outcome with a `Review: <verdict>` line that includes the round count and any deferred Minor items — e.g. `Review: Ready to merge (2/3 rounds, 0 open findings, 3 Minor deferred)`.

A re-dispatch caused by a malformed reviewer response (step 4) does **NOT** consume a round.

## Forbidden Responses

Do NOT respond with performative agreement ("Great point!", "You're right!", "Thanks for catching!"). Fix the code — that is the acknowledgment.

## Flow

```mermaid
flowchart TD
    Start([Code ready]) --> Collect[collect-review-context.sh]
    Collect --> Dispatch["Dispatch reviewer<br/>(round N/3)"]
    Dispatch --> Read[Read feedback]
    Read --> Verify[Verify each item]
    Verify --> Fix["Fix Critical/Important<br/>(defer Minor)"]
    Fix --> Test[Run tests after each fix]
    Test --> More{"Critical/Important<br/>remain?"}
    More -- Yes --> Fix
    More -- No --> Recheck{"Re-review<br/>needed?"}
    Recheck -- No --> Done(["Review: verdict<br/>+ round count"])
    Recheck -- Yes --> Cap{"Round < 3?"}
    Cap -- Yes --> Dispatch
    Cap -- No --> Escalate["Halt: report<br/>open findings"]
    Escalate --> Done
```

## References

- `code-reviewer.md` — reviewer subagent prompt template (skill root)
- `references/document-review-addendum.md` — 通読 review for spec-document diffs (attach at dispatch)
- `references/why-fresh-subagent.md` — rationale for fresh subagent
- `references/mandatory-triggers.md` — events that trigger review
- `references/round-limit.md` — max 3 rounds per invocation, and what to do when the cap is reached
- `references/severity-policy.md` — severity thresholds
- `references/pushback-rules.md` — when and how to push back
- `references/review-response-protocol.md` — severity-ordering, YAGNI check
- `references/source-handling.md` — trust levels per feedback source

## Scripts

- `scripts/collect-review-context.sh [--base <sha>]` — emits BASE_SHA and HEAD_SHA
- `scripts/sort_feedback_items.sh <feedback-file>` — classifies items into implementation order; Minor/Nit/Suggestion items land in a DEFERRED group (report only)
