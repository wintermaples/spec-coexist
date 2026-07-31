# Evidence Opt-in Policy

Evidence recording (Markdown under `docs/evidence/`, JSON under
`.spec-coexist/evidence/{task_id}/`) is **opt-in**. By default, no skill writes
evidence files and no gate requires them.

## How to opt in

Either of the following activates evidence recording for a project:

- Create the marker file `.spec-coexist/evidence-enabled` at the repo root
  (commit it to keep the opt-in durable and visible to CI).
- Set the environment variable `SPEC_COEXIST_EVIDENCE=on` for the session.

`SPEC_COEXIST_EVIDENCE=off` temporarily disables recording even when the marker
file exists. Scripts consult `_shared/scripts/evidence_enabled.sh` (exit 0 =
enabled); skills apply the same rule.

## What changes with the opt-in state

| Concern | Opt-in **inactive** (default) | Opt-in **active** |
| --- | --- | --- |
| `write_evidence.sh` / `write_evidence_json.sh` | No-op (exit 0 with a note) | Write Markdown + JSON evidence |
| `record_test_failure.sh`, `record_red_phase.sh`, `record_green_phase.sh` | Run the test and enforce the expected result, but persist nothing | Run the test and persist the log/JSON |
| `verify_evidence.sh` | Skips all completeness checks (exit 0) | Tier-based completeness checks apply |
| `verification-before-completion` Step 6 (RECORD) | Skipped | **MUST** run on both pass and fail |
| TDD discipline (failing test before production code) | **Still applies** — only the file trail is skipped | Applies, with recorded RED/GREEN evidence |
| `finishing-subsystem-work` evidence HALT precondition | Not enforced | Enforced |
| `pre-review-self-check` evidence precondition | Not enforced — the self-review itself is still performed | Enforced |
| CI evidence jobs (`validate-evidence`, `verify-evidence`) | Skipped | Run for T1+ |
| `check_doc_links.py` `EVIDENCE_MISSING` findings | Not emitted (requires `--check-evidence`) | Emitted with `--check-evidence` |

## What does NOT change

The verification discipline itself is unaffected: skills still run fresh
proof commands, read the output, and report honestly before claiming
completion. Opting out only removes the **file trail**, not the verification.
