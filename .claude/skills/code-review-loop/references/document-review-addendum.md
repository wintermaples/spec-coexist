# Document Review Addendum (通読レビュー)

Attach this file **verbatim** to the reviewer prompt whenever the diff under review is primarily spec documents (requirements / basic design / detail design). The dispatch procedure in `SKILL.md` mandates the attachment; it applies regardless of which reviewer template the project uses.

The normative framework is the 10-element readability guide (`../../_shared/references/document-readability.md`) and the name-first ID rule (`../../_shared/references/id-conventions.md` §Referencing IDs in prose).

## How to review a spec document

1. **Adopt the intended reader's persona.** The document states its intended reader near the top (§1). Review as that person, with that person's knowledge — not as the author, and not as an agent who already knows what every symbol means.
2. **Read linearly, top to bottom.** Review is 通読, not lookup. Record every point where you stall: where you must jump backward, open another file, or re-read a sentence to parse it.
3. **Read module files standalone.** Do not open the parent document first. If a symbol, ID, or term cannot be resolved from the file itself (its §0 前提と用語 block included), that is a finding — not something to silently compensate for (element 9).

## What to flag

- A bare ID or document-local abbreviation in prose, a figure label, or a non-key table cell (elements 4, 5, 10).
- A sentence over the hard cap: 120 Japanese characters / 50 English words (element 1).
- A table cell holding more than one sentence or over 120 characters (element 7).
- A missing or incomplete 前提と用語 block in a file that can be opened on its own (element 9).
- A paragraph whose connection to the previous paragraph is unstated (element 6).
- Zero-information boilerplate from Appendix A, or identical lead-ins copied across sections (element 8).
- Headed 「該当なし」 stubs below chapter level where the 対象外一覧 table is required (element 10).
- An informative restatement that disagrees with its canonical definition on substance — this is a misreading hazard, not a style issue (element 3). Pure wording drift with unchanged meaning is Minor.

## Mandatory output section

The review **MUST** contain a `### Readability (通読)` section, even when clean. A clean result is stated explicitly: "No linear-reading defects found." A review without this section is non-compliant, and the dispatching skill **MUST** treat it as invalid and re-dispatch.

Each finding states: file and line, the element number (1–10), the quoted text, why it stalls the intended reader, and a suggested rewrite.

## Severity

Severities follow `severity-policy.md` §Document (spec) reviews. Most readability findings — sentence length, bare IDs, cell length, boilerplate, phrasing — are **Minor** and are deferred by default. Reserve Critical/Important for misreading hazards (wrong-target links, statements that disagree on substance) and genuine comprehension blockers (ambiguous normative statements, missing 前提と用語 blocks).
