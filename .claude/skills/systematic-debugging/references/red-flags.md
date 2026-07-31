# systematic-debugging — Red Flags

Conformance keywords follow [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) / [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

Bilingual table of thought patterns that require you to **stop** the moment they cross your mind while debugging. When any of them fires, return to `references/principles.md` §1 and `references/hypothesis-evidence-loop.md` before touching any code.

A debugging session **MUST** halt and re-enter the hypothesis loop whenever any of the following thoughts occurs — these are **not** hypotheses, they are excuses disguised as intuition.

| # | Red-flag thought (JA) | Red-flag thought (EN) | Reality / rebuttal |
|---|---------------|---------------|----------------|
| 1 | 「たぶんこれが原因」 | "This is probably it." | A hypothesis stays a hypothesis until verified. Confirm with logs, reproduction, and measurement before writing code (MUST). |
| 2 | 「とりあえず再起動したら直った」 | "Restarting fixed it, moving on." | You MUST NOT say "fixed" until the reproduction conditions are identified. Intermittent = unfixed. |
| 3 | 「このログは無関係そう」 | "This log is probably unrelated." | Declaring something "unrelated" requires grounds. Irrelevance is a claim requiring evidence. |
| 4 | 「前にも同じ症状を見た」 | "I have seen this symptom before." | Same symptom != same root cause. Verify independently. |
| 5 | 「たぶん環境依存」 | "Must be an environment issue." | Produce the evidence showing the environment delta, or drop the hypothesis. |
| 6 | 「一箇所だけ try/except 入れれば済む」 | "Just wrap it in try/except." | That hides the symptom and loses the root cause (MUST NOT). |
| 7 | 「このテストは flaky だから無視」 | "That test is flaky, ignore it." | Flakiness is a measurement, not an opinion. Run N>=20 first. |
| 8 | 「動いたからヨシ」 | "It runs, ship it." | Running != correct. Not done until verification-before-completion passes (MUST). |
| 9 | 「後でちゃんと直す」 | "I'll properly fix it later." | Later never comes. Fix now or file and link an issue. |
| 10 | 「再現しないから無かったことにする」 | "Cannot reproduce, closing." | Failure to reproduce means insufficient information. Try 3 levels of reduction before giving up. |
| 11 | 「コードを読めば分かるはず」 | "I can see it just from the code." | Static reading generates hypotheses; it does not verify them. Reading forms hypotheses, not proofs. |
| 12 | 「ユーザの使い方が悪い」 | "User held it wrong." | Walk the reproduction steps yourself, right now. If you can reproduce the misuse, it is a bug. |
| 13 | 「テストを書く時間がない」 | "No time to add a regression test." | A fix without a regression test reproduces the same bug (SHOULD add). |
| 14 | 「AI にサジェストされたから多分正しい」 | "The AI suggested it, so it's likely right." | A suggestion is a hypothesis. Not a reason to skip verification. |
| 15 | 「related file を全部読むのは面倒」 | "Reading all related files is overkill." | The root cause hides in the file you did not read. |
| 16 | 「git blame で書いた人が悪い」 | "Blame the author and move on." | Blame is not debugging. |

## Usage

1. This list MUST be re-read immediately before `procedure.md` step 3 (Hypothesize) and step 7 (Fix).
2. Record every red flag that fires and which rebuttal dismissed it (MUST) — in evidence (`proof-type: debug-hypothesis`) when the evidence opt-in is active, otherwise in the in-session debugging notes.
3. If 2 or more fire, pause the session and return to `hypothesis-evidence-loop.md` (MUST).

See also: `references/rationalization-table.md`, `references/common-failure-patterns.md`, `references/hypothesis-evidence-loop.md`.
