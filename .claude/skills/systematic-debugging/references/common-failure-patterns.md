# systematic-debugging — Common Failure Patterns / 典型失敗パターン

Conformance keywords follow [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) / [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

Where `anti-patterns.md` enumerates *actions that must not be taken*, this file covers the **typical flows by which an entire debugging session ends in failure**. Each pattern is described as a 3-point set:

1. **Definition / 定義** — what the pattern is.
2. **Detection signal / 検出シグナル** — the cues that tell you that you have fallen into it.
3. **Counter-action / 対抗アクション** — the action to take to get out of it.

---

## 1. Fix Masks Symptom / 症状隠蔽型修正

**Definition.** A fix that suppresses only the symptom without understanding the root cause. Examples: `try/except: pass`, deleting error logs, disabling assertions, papering over NaN with a default value, etc.

**Detection signal.**
- A new `except`, `ignore`, `silent`, `// eslint-disable`, or `# type: ignore` appears in the diff.
- After the fix, you cannot explain in one sentence *why* it fixed the problem.
- You have not considered whether another caller of the same file could exhibit the same symptom.

**Counter-action (MUST).** Rebuild the hypothesis and revert the fix until the root cause is identified. Return to the loop in `hypothesis-evidence-loop.md`.

---

## 2. No Regression Test / 再発テスト欠落

**Definition.** The root cause is understood, but completion is declared without adding a test that would catch the same bug recurring.

**Detection signal.**
- The fix commit contains no test file changes.
- "I'll write it later" or "this one is urgent" came up (→ `rationalization-table.md` #2).

**Counter-action (MUST).** Per `principles.md` §3, include the reproducing test in the same commit. If it cannot reasonably be added, record the reason (in evidence when the evidence opt-in is active, otherwise in the final report).

---

## 3. Premature Celebration / 早期完了宣言

**Definition.** Declaring "fixed" the moment it works once locally, without a fresh run of `verification-before-completion`.

**Detection signal.**
- Saying "works now", "fixed it", "should be good" without fresh proof.
- (When the evidence opt-in is active) No evidence file / no `proof_hash`.

**Counter-action (MUST NOT).** Do not claim "done" until `verification-before-completion` has passed.

---

## 4. Hypothesis Drift / 仮説漂流

**Definition.** Trying one new hypothesis after another without verifying any of them, until it is no longer clear what was actually confirmed.

**Detection signal.**
- Within the session, 3 or more hypotheses in a row are abandoned while only partially verified.
- "Wait, what was I trying to confirm again?" happens.

**Counter-action (MUST).** Write down the 4-point set: hypothesis / experiment / observation / verdict (`hypothesis-evidence-loop.md`). A hypothesis that cannot be written down gets discarded.

---

## 5. Fix-in-the-Wrong-Layer / レイヤ違いの修正

**Definition.** The root cause is in a lower layer (DB schema, config, upstream lib), but the patch is applied in an upper layer (UI, handler).

**Detection signal.**
- You cannot rule out the same bug recurring through a different entry point.
- You are aware that the fix is "working around" a lower-layer bug.

**Counter-action (SHOULD).** Move the fix one layer down. If fixing only in the upper layer, file an issue for the lower layer and link it (MUST link).

---

## 6. Shotgun Debugging / 散弾デバッグ

**Definition.** Changing multiple places at once, so it becomes unclear which change had the effect.

**Detection signal.**
- The diff of a single debugging session spans multiple unrelated files.
- The commit message contains "and also fixed".

**Counter-action (MUST).** The fix is the **minimal change**. Split unrelated fixes into separate commits / separate PRs. Connects to `anti-patterns.md` "This looks suspicious, let me clean it up too."

---

## 7. Survivor-Bias Reasoning / 生存者バイアス推論

**Definition.** Relying on past success patterns — "this fixed it last time, so it must be this again" — and neglecting the search for a new root cause.

**Detection signal.**
- "I've seen this before" or "it's the usual one" comes up (→ `red-flags.md` #4).
- The fix turns into a cherry-pick / copy-paste of a past commit.

**Counter-action (MUST).** A matching symptom is only one hypothesis among others. Verify it independently.

---

## 8. Silent Retry Loop / 無音リトライ

**Definition.** After `verification-before-completion` returns FAIL, retrying repeatedly without recording or reporting the FAIL.

**Detection signal.**
- When the evidence opt-in is active: no `fail` record for the subject under `docs/evidence/`. When it is not: the FAIL never appears in the session report.
- The session history shows a FAIL → retry → PASS path.

**Counter-action (MUST).** A FAIL **MUST** appear in the report. When the evidence opt-in is active (`../../_shared/references/evidence-optin.md`), it MUST also be recorded in evidence as `result: fail` — a silent retry breaks the invariants of `evidence-schema.md`.

---

## Usage

- Before Step 7 (Fix), **scan all 8 patterns** (MUST).
- On a hit, record the pattern ID (1-8) and the outcome of the counter-action (MUST) — as `proof-type: debug-hypothesis` evidence when the evidence opt-in is active, otherwise as in-session debugging notes / the final report.

See also: `references/red-flags.md`, `references/rationalization-table.md`, `references/hypothesis-evidence-loop.md`, `references/anti-patterns.md`.
