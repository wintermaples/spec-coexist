# spec-coexist trigger tests

This directory holds the trigger-test assets for every skill under `.claude/skills/`.

## Files

- `trigger-cases.jsonl` — one JSON object per line; each entry is a (prompt → expected skill) pair. Schema and authoring rules live in `../../_meta/authoring-references/trigger-tests.md`.
- `run_all_tests.sh` — runs all suites (trigger / evidence / packaging / doc tooling) in sequence. Use this as the default entry point.
- `run_trigger_tests.sh` — static validator for trigger cases: checks JSON validity, required fields, skill-directory existence, and coverage (≥ 3 positive + ≥ 1 negative cases per skill, including at least one ja and one en positive).
- `run_evidence_tests.sh` — Evidence Validation Tests. Exercises the evidence schema and writers against fixtures.
- `run_packaging_tests.sh` — Packaging Tests. Verifies that the packaged plugin layout is well-formed and that `plugin.json` matches the source of truth.
- `run_doc_tests.sh` — Doc Tooling Tests. Exercises `check_doc_links.py` (Markdown + HTML), `check_readability.py`, and `subsystem_deps.sh` against the fixtures below, including the anti-silent-pass regression (a checker must never scan 0 files and exit 0).
- `doc-links/` — link-checker fixtures: `good/`, `broken/`, `cycle/` (legacy Markdown), `html-good/`, `html-broken/`, `html-mixed/` (HTML spec format), and `scope/` (out-of-scope user docs that must never be scanned). Fixture files follow the spec-coexist layout (`main-*` at the root, `subsystems/`) because the checkers scan only those paths.
- `readability/` — `good/` and `bad/` fixtures for `check_readability.py`; `bad/` fires every finding kind once.
- `subsystem-deps/` — HTML design docs exercising `subsystem_deps.sh` edge extraction.
- `fixtures/` — evidence schema fixtures used by `run_evidence_tests.sh`.

## How to run

Run the full battery:

```bash
bash .claude/skills/_shared/tests/run_all_tests.sh
```

Or run a single suite:

```bash
bash .claude/skills/_shared/tests/run_trigger_tests.sh
bash .claude/skills/_shared/tests/run_evidence_tests.sh
bash .claude/skills/_shared/tests/run_packaging_tests.sh
bash .claude/skills/_shared/tests/run_doc_tests.sh
```

Exit code is 0 on success and 1 on any failure. The scripts are safe to wire into CI: they have no side effects and only need `python3`.

## What this is NOT

This is a **static** validator. It does not fire prompts against Claude and does not observe which skill actually triggers at runtime. Live runner support is tracked as follow-up work. Until that lands, this validator is the mechanical half of the regression net; a human reviewer of each new skill is the other half.

## When to update

Whenever a skill is added, renamed, or has its trigger phrases changed, update `trigger-cases.jsonl` in the same commit. The `_meta/authoring-skill` conformance checklist enforces this at skill-creation time, and the validator enforces it mechanically on every CI run.

## Adding cases for a new skill

See the skill-authoring reference at `../../_meta/authoring-references/trigger-tests.md`. In short:

- ≥ 3 positive cases, covering ja + en + at least one implicit phrasing.
- ≥ 1 negative case, ideally a near-miss against an adjacent skill.
- Prompts must read like something a real engineer would type.
