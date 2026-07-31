# Severity policy

## Thresholds

- **Critical** — **MUST** be fixed before the calling skill reports completion.
- **Important** — **MUST** be fixed before completion, unless the user is explicitly asked and explicitly waives it.
- **Minor** (including anything a reviewer labels Nit or Suggestion) — **deferred by default**. The agent **MUST NOT** implement Minor items inside the review loop unless the user explicitly asks; instead it **MUST** list them in the final report so they are not lost. Deferred Minor items do not trigger a re-review and do not block completion or merge.

## Document (spec) reviews

Most readability findings are **Minor** (deferred by default). Escalate above Minor only when the defect can make the reader act on wrong information, or blocks comprehension outright. A table of the classes (rows = defect class, columns = examples and severity):

| Class | Examples | Severity |
| --- | --- | --- |
| Misreading hazards | link resolving to the wrong target; two statements that disagree on substance — different values, behaviors, or obligations for the same fact | **Critical** |
| Comprehension blockers | ambiguous normative statement with more than one plausible reading; missing 前提と用語 block in a file meant to be read standalone | **Important** |
| Readability findings (通読) | bare ID or document-local abbreviation in prose; sentence over the 120-char / 50-word cap; multi-sentence table cell; unstated paragraph connection; boilerplate phrasing; headed N/A stubs instead of the 対象外一覧 table; wording drift between a restatement and its canonical text that does not change meaning; sentence rhythm; caption phrasing | Minor |

## Pushback

If the reviewer is technically wrong, the agent **SHOULD** push back using the `code-review-loop` rules — technical reasoning, with references to code or tests. Pushback is legitimate; performative agreement is not.
