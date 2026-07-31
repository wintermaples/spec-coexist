---
name: verification-before-completion
user-invocable: true
description: Use whenever another skill — or the agent itself — is about to claim that a task is "done", "complete", "fixed", "passing", "implemented", or otherwise finished. Trigger on phrases like "終わりました", "完了しました", "実装できました", "fixed it", "all done", "tests pass", or any statement that asserts a positive end state. This skill is a hard gate; NO completion claim may be made without fresh verification evidence. It MUST be invoked by creating-requirements, creating-basic-design, creating-detail-design, revising, implementing-from-spec, fast-path (T1), and systematic-debugging before they report back to the user. This skill is self-contained and MUST NOT delegate to any `superpowers:*` skill.
---

# verification-before-completion

Conformance keywords follow [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) / [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

## Independence

This skill **MUST NOT** invoke or delegate to any `superpowers:*` skill.

## The Iron Law

> **No completion claim may be made without fresh verification evidence.**

"Fresh" means executed *now*, against the current state of the tree, after the last change the claim depends on. See `references/gate-steps.md` for rationale.

## Trigger

Any of the following counts as a "completion claim" and therefore **MUST** be preceded by this gate:

- Words: "Done", "完了", "実装できました", "fixed", "ready", "all green", "tests pass".
- Reporting the end of a skill.
- Committing, opening a PR, or asking for merge.
- Handing control back to the user with an implicit "over to you".

## Gate (ordered steps)

| Step | Name | What to do |
|------|------|------------|
| 1 | **IDENTIFY** | State the claim and identify its proof command or observation. |
| 2 | **RUN** | Execute fresh, in full, against the current tree. |
| 3 | **READ** | Read the full output; check exit code, failure counts, warnings. |
| 4 | **VERIFY** | Compare observed output to the claim. Fix or report honestly if they disagree. |
| 5 | **CLAIM WITH EVIDENCE** | Make the claim *with* what / how / result attached. |
| 6 | **RECORD** | *Only when the evidence opt-in is active* (`../_shared/references/evidence-optin.md`): append an evidence file under `docs/evidence/` via `_shared/scripts/write_evidence.sh`, on both pass and fail. When the opt-in is not active, skip this step — steps 1–5 are the gate. |

Full step definitions, examples, rationale, and flow diagram: `references/gate-steps.md`.
Evidence file schema and retention policy: `references/evidence-schema.md`.

What counts as proof differs by artifact type (code vs document): `references/verification-modes.md`.

## Document-mode proof: machine checkers

When the change touches a spec document (`docs/main-*`, `docs/main-detail-design/`, `docs/subsystems/`; `.md` or `.html`), the document-mode proof **MUST** include a fresh run of both (the checkers scan only those paths — other files under `docs/` are user-owned and ignored):

```bash
.claude/skills/_shared/scripts/check_doc_links.sh --root docs
.claude/skills/_shared/scripts/check_readability.sh --root docs --changed-only
```

Exit code 0 is required for both. Capture the commands, output, and exit codes as the RUN / READ evidence for step 3. Checker **errors** (broken links, banned boilerplate, placeholders) block the completion claim just like a failing test. Checker **warnings** (sentence length, discouraged phrases, long cells) are advisory: report them in the completion message, but they do **NOT** block the claim.

Document-mode verification **MUST** also confirm the judgment-only items of the 10-element readability checklist in `../_shared/references/document-readability.md` (§Verification Checklist) — the items the checkers cannot judge: reader fit, paragraph connection, topic test, self-containment. Treat FAIL items there the same way: fix genuine misreading hazards before claiming completion; report the rest as advisory findings.

Anti-patterns and invalid rationalizations: `references/anti-patterns.md`.

## Pre-flight script

Before step 1, optionally run the deterministic pre-flight checker:

```bash
.claude/skills/verification-before-completion/scripts/run_gate_checklist.sh [code|document]
```

It verifies that the necessary tooling is present. It does **NOT** run tests — you still **MUST** execute steps 1–5.

## Failure handling

If VERIFY (step 4) fails, fix the underlying issue OR report actual status honestly — **MUST NOT** claim completion. When the evidence opt-in is active, step 6 (RECORD) **MUST** still run with `result: fail`; only a passing VERIFY may be recorded with `result: pass`.

## Evidence recording (step 6 — opt-in)

Evidence recording is opt-in (`../_shared/references/evidence-optin.md`); the script no-ops when the opt-in is not active. When it is active, invoke:

```bash
.claude/skills/_shared/scripts/write_evidence.sh <code|document> "<subject>" "<proof-command>" <pass|fail> [review-ref]
```

Quote the returned `docs/evidence/verification-*.md` path in the completion report so reviewers can follow it. Schema: `references/evidence-schema.md`.
