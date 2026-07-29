# Round limit

Cost control for `code-review-loop`. A review loop that keeps re-dispatching burns tokens and wall-clock
without converging, so the number of reviewer dispatches per invocation is capped.

## What counts as a round

One **round** = one reviewer subagent dispatch **plus** the feedback processing that follows it
(Phase 1 → Phase 2). The first dispatch is Round 1.

These do **NOT** consume a round:

- A re-dispatch caused by a **malformed** response — e.g. a spec-document review missing the
  `### Readability (通読)` section, or a reviewer that returned no verdict. That is a retry of a
  failed dispatch, not a review round.
- A dispatch aborted before the reviewer produced feedback (crash, timeout, user interrupt).

## The cap

- The agent **MUST NOT** dispatch more than **3 rounds** in a single `code-review-loop` invocation.
- The agent **MUST** announce the round number when dispatching: `Review round N/3`.
- The agent **MUST** stop early — before Round 3 — as soon as a round returns no Critical and no
  Important findings. "One more round to be safe" is **NOT** a valid reason to dispatch.
- Round 3, when it is reached, **SHOULD** be scoped as a delta review: point the reviewer at the
  fixes applied since the previous `HEAD_SHA` rather than at the whole change again.

## Scope of the cap

The cap limits **reviewer dispatches**, not fixes. Severity rules in `severity-policy.md` are unchanged:
Critical items still **MUST** be fixed before the calling skill reports completion, whether or not a
further review round is available to confirm the fix.

## When the cap is reached with findings still open

If Round 3 finishes and Critical or Important findings remain unresolved, the agent **MUST**:

1. Stop dispatching. No Round 4 without an explicit user instruction.
2. Fix everything that is fixable under the normal severity rules, verifying each fix with tests
   rather than with another review round.
3. Halt and report to the user, listing for each still-open finding: severity, `file:line`, what the
   reviewer claims, and whether the agent agrees or pushes back (`pushback-rules.md`).
4. Ask the user to choose: accept as-is, waive the Important items, authorize additional rounds, or
   take the work back for manual review.

The agent **MUST NOT** report the work as complete while a Critical finding is open, cap or no cap.
The cap ends the *loop*, not the obligation.

## Recording the outcome

The `Review: <verdict>` line **MUST** carry the round count — for example:

- `Review: Ready to merge (2/3 rounds, 0 open findings)`
- `Review: Cap reached (3/3 rounds, 1 Important open — user decision requested)`

## Rationalizations that do NOT justify a 4th round

| Rationalization | Ruling |
| --- | --- |
| "The reviewer found something new each time, so it is still converging." | New findings at Round 3 mean the change is too large to review in a loop — split it or escalate to the user. |
| "Only one more round and it will be clean." | That was also true at Round 2. Stop and report. |
| "The last fix was trivial, so confirming it is cheap." | Verify trivial fixes with tests, not with a reviewer dispatch. |
| "The user wants high quality." | Quality is delivered by the report of open findings, not by a silent extra round. |
