# systematic-debugging — Rationalization Table

Conformance keywords follow [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) / [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

Bilingual table of rationalizations. Where `red-flags.md` covers **momentary dangerous thoughts before verification**, this file covers the **excuses for skipping procedure** that an agent tends to tell itself as a debugging session nears its end. Each row pairs a rationalization (JA/EN) with its rebuttal.

| # | Rationalization (JA) | Rationalization (EN) | Reality / rebuttal |
|---|-------------|----------------------|-----------------|
| 1 | 「ほぼ直ったので完了でいい」 | "It's basically fixed, good enough." | "Basically" is not done. You MUST NOT claim completion until `verification-before-completion` reports a fresh PASS (PASS evidence when the evidence opt-in is active). |
| 2 | 「regression test はあとで追加する」 | "I'll add the regression test later." | "Later" never comes. The fix and its regression test SHOULD land in the same commit. `principles.md` §3. |
| 3 | 「このバグは小さいからそのまま push」 | "The bug is tiny, just push." | Size is not a proxy for correctness (`anti-patterns.md`). The change MUST go through review. |
| 4 | 「verification gate は前回通したからスキップ」 | "Gate passed earlier, skipping this time." | A gate that is not fresh is void (`principles.md` §5). A previous PASS is not the current PASS (MUST re-run). |
| 5 | 「root cause は分かったので fix 前に commit しちゃう」 | "Root cause is clear, commit before the fix." | If you commit before the fix is complete, mark it WIP explicitly; it MUST NOT be used to back a completion claim. |
| 6 | 「hypothesis を書き出すのは時間の無駄」 | "Writing hypotheses down is overhead." | A hypothesis that is not written down cannot be verified. `hypothesis-evidence-loop.md` invariant #1 (MUST write). |
| 7 | 「再現手順は頭にあるから書かなくていい」 | "Repro steps are in my head." | Repro steps in your head cannot be re-run. Write them down (MUST) — in evidence when the evidence opt-in is active, otherwise in the in-session record. |
| 8 | 「ログを読むより grep で十分」 | "grep is enough, no need to read full logs." | grep is sampling, not observation. Step 5 Observe requires verbatim logs (MUST). |
| 9 | 「fix は最小にしたつもり」 | "I think the fix is minimal." | "I think" is not evidence. Read every line of the diff (MUST) — in concert with `pre-review-self-check`. |
| 10 | 「review を自分で兼ねれば早い」 | "I'll self-review and skip the reviewer." | Self-review is not a substitute for third-party review. `procedure.md` step 9 (MUST route). |
| 11 | 「型システムが通ったから OK」 | "Types compile, ship it." | Types only eliminate a subset of hypotheses; they do not eliminate every bug. Produce runtime proof (MUST). |
| 12 | 「テストが 1 回通ったから直ったはず」 | "Test passed once, must be fixed." | Repeat fresh runs to rule out flakiness (SHOULD, N>=3 for intermittent bugs). |
| 13 | 「upstream のバグだから仕方ない」 | "It's upstream's fault, nothing to do." | Decide whether to take a workaround or pin, and record the decision (MUST; in evidence when the evidence opt-in is active). Leaving it unaddressed is forbidden. |
| 14 | 「TODO コメント残しておけば大丈夫」 | "Leaving a TODO is good enough." | Orphan TODOs hide debt. File an issue and link it (MUST link). |
| 15 | 「lint warning は無視していい」 | "These lint warnings don't matter." | Produce evidence that rules out the warnings being related (MUST justify). |
| 16 | 「ユーザの期待が間違っている」 | "The user's expectation is wrong." | Go back to the spec and check. Read `docs/main-requirements.html` / the subsystem requirements (MUST re-check). |
| 17 | 「debugging に飽きたのでここで止める」 | "I'm tired, stopping here." | Fatigue is not a stop condition. Continue until a `hypothesis-evidence-loop.md` termination condition is met, or escalate explicitly (MUST). |
| 18 | 「以前のコミット blame で済む」 | "git blame shows someone else wrote it." | Blame is not debugging (`red-flags.md` #16). |

## Usage

1. Scan every row **immediately before** committing the fix (MUST).
2. Record every rationalization that fires and state which rebuttal was adopted (MUST) — as `proof-type: debug-hypothesis` evidence when the evidence opt-in is active, otherwise as an in-session record.
3. A session with 3 or more hits SHOULD be escalated: report the situation to the user and ask for direction.

See also: `references/red-flags.md`, `references/common-failure-patterns.md`, `references/hypothesis-evidence-loop.md`, `references/principles.md`.
