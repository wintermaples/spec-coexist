# systematic-debugging — Hypothesis / Evidence Loop / 仮説・証拠ループ

Conformance keywords follow [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) / [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

This file turns `principles.md` §1 into an **executable procedure**. `procedure.md` steps 3–6 MUST always run through this loop.

## Invariants / 不変条件

1. **Written hypothesis (MUST).** A hypothesis MUST be stated explicitly in one sentence. A hypothesis that stays verbal / in your head does not count as a hypothesis.
2. **Prediction before experiment (MUST).** Before running an experiment, write down "the output if it passes" and "the output if it is rejected". An experiment whose predictions cannot be written down is not an experiment.
3. **One hypothesis at a time (MUST).** Multiple hypotheses MUST NOT be tested in parallel. They confound each other (`common-failure-patterns.md` #6 Shotgun).
4. **Cheapest experiment first (SHOULD).** Choose the experiment that can falsify the hypothesis at the lowest cost. print log > unit test > full e2e.
5. **Disproof is a result (MUST record).** Rejected hypotheses MUST be recorded too (in the evidence file when the evidence opt-in is active, otherwise in the in-session debugging notes). The rejection history determines the quality of the next hypothesis.
6. **Keep/Reject is binary (MUST).** "Partially correct" counts as **rejected**. Decompose it and form new hypotheses.
7. **Evidence schema binding (MUST when the opt-in is active).** When the evidence opt-in is active (`../../_shared/references/evidence-optin.md`), the record of each loop MUST be written as `proof-type: debug-hypothesis` via `write_evidence.sh` into `docs/evidence/`. When it is not, no file record is made — maintain the canonical record format below within the session instead.

## Canonical record / 標準記録フォーマット

The record of each loop (the evidence body when the evidence opt-in is active, otherwise the in-session debugging notes) MUST include the following block:

```
### Hypothesis H<N>
- Statement / 仮説: <one sentence>
- Predicted PASS output / 成功時予測: <what we expect to see if true>
- Predicted FAIL output / 棄却時予測: <what we expect if false>
- Experiment / 実験: <command or action>
- Observed / 観察: <actual output, verbatim>
- Verdict / 判定: keep | reject
- Next / 次手: <new hypothesis id, or "proceed to fix">
- Red-flag hits / 危険思考ヒット: <ids from red-flags.md, or "none">
```

## Flow / 流れ

```mermaid
flowchart TD
    Start([Bug reproduced]) --> W[Write hypothesis H_N one sentence]
    W --> P[Write predicted PASS and FAIL outputs]
    P --> Scan{Red flags or rationalizations hit?}
    Scan -- Yes --> Halt[Halt record hit re-enter loop]
    Halt --> W
    Scan -- No --> Exp[Run cheapest experiment]
    Exp --> Obs[Record observed output verbatim]
    Obs --> V{Matches predicted PASS?}
    V -- No matches FAIL --> Rec[Verdict reject]
    Rec --> W
    V -- No matches neither --> Rec2[Verdict reject note surprise]
    Rec2 --> W
    V -- Yes --> Keep[Verdict keep]
    Keep --> Root{Root cause fully identified?}
    Root -- No --> W
    Root -- Yes --> Fix([Proceed to step 7 Fix])
```

## Termination / 終端条件

The loop ends when exactly **one** of the following holds (MUST satisfy one):

- **Root cause identified.** A hypothesis with verdict keep fully explains every variation of the symptom, and the session is ready to proceed to `procedure.md` step 7.
- **Insufficient data, escalate.** After N≥5 consecutive rejects with no new hypothesis available, escalate to the user and declare the investigation halted. A silent stall is forbidden (MUST NOT).
- **Out of scope, file issue.** If the root cause turns out to lie outside the current repo (upstream lib, infra, etc.), file an issue and link it. If taking a workaround, apply the counter-action of `common-failure-patterns.md` #5.

## Anti-patterns cross-reference

- Skipping the loop and jumping to a fix → `anti-patterns.md` "Let me try changing X"
- A loop without a written keep/reject verdict → `common-failure-patterns.md` #4 Hypothesis Drift
- Stopping after one passing run → `common-failure-patterns.md` #3 Premature Celebration

See also: `references/principles.md`, `references/procedure.md`, `references/red-flags.md`, `references/rationalization-table.md`, `references/common-failure-patterns.md`.
