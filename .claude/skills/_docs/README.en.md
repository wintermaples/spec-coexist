# spec-coexist Skill Package — Usage Guide

> A Claude Code skill suite that keeps specs and implementation always in sync (coexist).

## Table of Contents

- [Quick Start](#quick-start)
- [Workflow Overview](#workflow-overview)
- [Task Tier System](#task-tier-system)
- [Skills Reference](#skills-reference)
- [Subsystem Development](#subsystem-development)
- [Spec Document Format & Readability](#spec-document-format--readability)
- [Visual Companion](#visual-companion)
- [Tips](#tips)

---

## Quick Start

### 1. Installation

**As a development repository**

Clone this repo. Skills under `.claude/skills/` are recognized automatically.

**As a plugin for another project**

```bash
# Build the package
./scripts/package-spec-coexist.sh

# Extract the generated dist/spec-coexist-<version>.tar.gz
# and place it in Claude Code's plugin directory.
```

### 2. First Steps

Just talk to Claude Code naturally.

```
"I want to draft requirements for a new project"
→ creating-requirements activates

"Requirements are ready, let's write the basic design"
→ creating-basic-design activates

"Implement according to this design"
→ implementing-from-spec activates
```

The **spec-coexist-router** automatically classifies your message by task size and invokes the appropriate skill.

---

## Workflow Overview

spec-coexist covers the following development lifecycle:

```
Problem     →  Requirements →  Basic Design →  (optional) Detail Design →  Implementation →  Review →  Ship
Exploration     Definition
   │                 │               │                  │                       │              │        │
   ▼                 ▼               ▼                  ▼                       ▼              ▼        ▼
exploring        creating        creating           creating                 impl.          code     finishing
-problem         -require        -basic             -detail                  -from          -review  -subsystem
 -space           -ments         -design            -design                  -spec          -loop    -work
```

> Detail design is optional, but recommended whenever module behavior or contracts are complex enough that implementation-time guesswork becomes risky.

### When specs change

```
Spec change → revising (spec mode) → revising (implementation mode)
```

### When bugs appear

```
Bug found → systematic-debugging → (if needed) revising
```

---

## Task Tier System

The **spec-coexist-router** classifies every user message into one of four tiers. Each tier requires a different level of process.

| Tier | Size | Examples | Required Process |
| --- | --- | --- | --- |
| **T0** | trivial | Typo fix, variable rename (≤10 lines) | Direct edit only |
| **T1** | small | Single function addition, simple bug fix | TDD + verification |
| **T2** | medium | Feature addition, multi-file changes | Requirements + design + TDD + review |
| **T3** | large | New subsystem, large-scale refactor | Full spec process + subsystem split |

You can explicitly specify a tier:

```
"tier:T0 fix this typo"
"tier:T1 add this function"
```

---

## Skills Reference

### Problem Exploration Phase

#### exploring-problem-space

Structures unformed ideas and identifies the real problem to solve before requirements work begins.

**Trigger examples:**
- "I'm not sure what we should build"
- "help me figure out the real problem"
- "brainstorm the problem"

**Output:** A problem definition and a handoff point to creating-requirements.

---

### Spec Creation Phase

#### creating-requirements

Creates a new requirements document — whole-system (`docs/main-requirements.html`) or per subsystem.

**Trigger examples:**
- "draft requirements"
- "new requirements doc"
- "I want to define requirements"

**Guardrail:** Halts if a requirements document already exists; redirects to the revising skill.

**Review:** Every new document passes a mandatory document review, including the linear-reading (通読) perspective.

#### creating-basic-design

Creates a new basic design document. Halts if the corresponding requirements document does not exist.

**Trigger examples:**
- "draft a basic design"
- "write the design document"
- "create a basic design for this subsystem"

**Prerequisite:** A corresponding requirements document must exist.

#### creating-detail-design

Creates a new detailed design document. Centered on Mermaid diagrams to pin down module behavior and contracts so implementation does not drift.

**Trigger examples:**
- "draft a detailed design"
- "create detail design"
- "design the module's behavior"

**Prerequisite:** A corresponding basic design document must exist.

**Locations:**
- Whole-system: `docs/main-detail-design/index.html`
- Subsystem: `docs/subsystems/{id}_{name}/detail-design/index.html`

**Guardrail:** Does not overwrite existing detail-design files. Updates go through the `revising` skill.

---

### Implementation Phase

#### implementing-from-spec

Implements code based on requirements + basic design. Internally invokes test-driven-implementation for TDD.

**Trigger examples:**
- "implement from the spec"
- "build it from the basic design"
- "implement this design"

**Iron Law:** No production code is written unless a failing test exists first.

#### fast-path

Dedicated to T0/T1 lightweight tasks. No spec documents required — takes the shortest path to completion.

**Trigger examples:**
- "tier:T0 fix this typo"
- "tier:T1 add this function"
- "quick fix"
- "small change"

---

### Spec Revision Phase

#### revising

Handles revision of requirements/design documents AND implementation updates after spec changes.

**Trigger examples (spec revision):**
- "revise the spec"
- "update the requirements"
- "change the design"

**Trigger examples (implementation update):**
- "update the code to match the new spec"
- "reflect the spec change in the implementation"

**Note:** Legacy Markdown specs from v1.x are converted to HTML the next time revising touches them (recipe: `revising/references/md-to-html-conversion.md`).

---

### Debugging

#### systematic-debugging

Hypothesis-driven debugging. Collects evidence and validates hypotheses before proposing any fix.

**Trigger examples:**
- "this is broken"
- "test is failing"
- "the output is wrong"
- "something's not working"

**Process:** Observe → Generate hypotheses → Experiment → Identify root cause → Fix

---

### Quality Assurance

#### test-driven-implementation

Sub-skill that enforces the TDD iron law (failing test first). It guarantees that no production code is written until a failing test exists.  
*Invoked automatically by `implementing-from-spec` and `revising`.*

#### pre-review-self-check

Pre-review self-check for naming, complexity, boundaries, and error handling.  
*Typically invoked automatically by other skills.*

#### verification-before-completion

A hard gate that requires fresh verification evidence (test runs, build checks) before any completion claim. Recording that evidence to files (dual-write to `docs/evidence/` and `.spec-coexist/evidence/`) is **opt-in and disabled by default** — enable it with the `.spec-coexist/evidence-enabled` marker or `SPEC_COEXIST_EVIDENCE=on`. The verification itself is always required.  
*Typically invoked automatically by other skills.*

#### code-review-loop

Handles the full review cycle: request review, receive feedback, verify fixes. Document diffs get a mandatory linear-reading (通読) perspective: reviews include a `Readability (通読)` section. Most readability findings are Minor and are deferred by default (listed in the final report, not fixed in the loop); only misreading hazards and genuine comprehension blockers are Critical/Important.

To keep cost bounded, the loop runs **at most 3 rounds per invocation**. It stops as soon as a round returns no Critical and no Important findings. If findings remain open at the cap, the skill halts instead of dispatching a 4th reviewer and reports the open items for a user decision — the obligation to fix Critical findings is unchanged.

**Trigger examples:**
- "review this change"
- "here is the review feedback"
- "before I merge"

---

### Completion & Integration

#### finishing-subsystem-work

Integrates verified and reviewed work — commit, push, and merge.

**Trigger examples:**
- "ready to merge"
- "open a pull request"
- "wrap up this branch"

#### delivery-snapshot

Generates a point-in-time project status report: completed requirements, in-progress work, uncovered REQ-IDs, and dependency graphs.

**Trigger examples:**
- "generate a delivery snapshot"
- "project status report"
- "what's the current state of requirements"

---

### Parallel Development

#### parallelizing-subsystem-work

Implements multiple subsystems concurrently using git worktrees.

**Trigger examples:**
- "implement these in parallel worktrees"
- "parallelize these subsystems"
- "work on these subsystems simultaneously"

**Prerequisite:** 2+ subsystems must each have completed requirements + basic design.

---

## Subsystem Development

For larger projects, functionality can be split into subsystems.

### Directory Structure

```
docs/
├── _assets/                       ← Shared assets (spec.css / spec.js)
├── main-requirements.html         ← Whole-system requirements
├── main-basic-design.html         ← Whole-system basic design
├── main-detail-design/            ← (optional) Whole-system detail design
│   └── index.html
└── subsystems/
    ├── 01_auth/
    │   ├── auth-requirements.html
    │   ├── auth-design.html
    │   └── detail-design/         ← (optional) Subsystem detail design
    │       └── index.html
    ├── 02_api/
    │   ├── api-requirements.html
    │   ├── api-design.html
    │   └── detail-design/         ← (optional)
    │       └── index.html
    └── ...
```

### Subsystem Development Flow

1. Identify features in the whole-system requirements
2. Create requirements and basic design per subsystem
3. Use `parallelizing-subsystem-work` for parallel implementation
4. Use `finishing-subsystem-work` to integrate

---

## Spec Document Format & Readability

### HTML spec documents

Requirements, basic design, and detail design documents are generated as `.html` files and read in a local browser. Non-spec documents — questionnaires, evidence, README, generated reports — remain Markdown.

- Metadata (id / title / version / status, ...) lives in a `<script type="application/json" id="spec-meta">` block in the HTML head.
- Each spec references the shared assets `docs/_assets/spec.css` / `docs/_assets/spec.js`, installed by `_shared/scripts/ensure_doc_assets.sh`.
- spec.js renders metadata badges, a table of contents, and Mermaid diagrams with pan/zoom in the browser.
- Legacy Markdown specs in existing projects are converted to HTML the next time `revising` touches them.

### Readability framework (10 elements)

Prose quality is defined by a 10-element readability framework (`_shared/references/document-readability.md`). v2.0.0 adds linear readability (通読性), self-containment, and human/machine channel separation to the original lookup-oriented elements.

Key rules:

- IDs in prose use the name-first form 名称（ID）; bare IDs are allowed only in key columns, traceability tables, anchors, and metadata (`_shared/references/id-conventions.md`).
- Inapplicable template sections below chapter level (H3+) go into a consolidated out-of-scope list (対象外一覧) table in §1 of each spec. A whole inapplicable chapter (H2) keeps its heading plus a one-line "not applicable".
- The machine checker `check_readability.sh --root docs` detects bare IDs, banned boilerplate, over-long sentences, and surviving placeholders. It runs at the verification gate and in CI. Only errors (banned boilerplate, placeholders) block the gate; warnings (sentence length, bare IDs) are advisory. `--changed-only` restricts the scan to changed files.
- Both checkers (`check_doc_links` / `check_readability`) scan only the documents spec-coexist generates (`main-*` at the docs root, `main-detail-design/`, `subsystems/`). Any other file under `docs/` — guides, notes, ADRs — is user-owned, never scanned, and coexists freely with the spec tree.

---

## Visual Companion

A lightweight HTTP server that visually guides requirements and design discussions. It provides real-time Mermaid diagram previews, among other features.

**Starting**

The server launches automatically during skill execution. To start it manually:

```bash
python3 .claude/skills/_shared/scripts/visual_server.py
```

**Requires:** Python 3.8+ (standard library only — no additional packages needed)

---

## CI Workflow

A GitHub Actions workflow is included to verify artifacts produced by the skills — document link integrity, evidence completeness, REQ-ID traceability, and more. The evidence-related jobs are only meaningful in repositories that have activated the evidence opt-in (disabled by default — enable with the `.spec-coexist/evidence-enabled` marker).

### Setup

Copy the workflow file from `.claude/skills/_utils/github-workflows/` into your project's `.github/workflows/`:

```bash
cp .claude/skills/_utils/github-workflows/spec-coexist.yml .github/workflows/
```

| File | What it checks |
| --- | --- |
| `spec-coexist.yml` | Tier detection, evidence schema validation, evidence completeness, REQ-ID traceability, link integrity (`.md` / `.html`), readability check |

> **Note**: This workflow validates artifacts generated by the skills (`docs/`, `.spec-coexist/evidence/`, etc.) — it is NOT a CI for the skills themselves.

---

## Tips

### Let the router choose the skill

In most cases, just describe what you want in natural language. The router will pick the right skill — you don't need to memorize skill names.

### Use tier labels for efficiency

Tag small tasks with `tier:T0` or `tier:T1` to skip unnecessary process and finish quickly.

### Keep specs and implementation in sync

The core principle of spec-coexist is that specs and implementation are always synchronized. Even when you want to change only the code, the recommended flow is: update the spec first, then reflect the change in the implementation.

### Trust the guardrails

Each skill has built-in safety mechanisms:

- Prevents overwriting existing documents
- Prevents creating a design without requirements
- Prevents writing production code without tests
- Prevents claiming completion without verification

These HALTs are intentional. Follow their guidance rather than working around them.
