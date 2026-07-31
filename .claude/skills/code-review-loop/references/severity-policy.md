# Severity policy

## Thresholds

- **Critical** — **MUST** be fixed before the calling skill reports completion.
- **Important** — **MUST** be fixed before completion, unless the user is explicitly asked and explicitly waives it.
- **Minor** (including anything a reviewer labels Nit or Suggestion) — **deferred by default**. The agent **MUST NOT** implement Minor items inside the review loop unless the user explicitly asks; instead it **MUST** list them in the final report so they are not lost. Deferred Minor items do not trigger a re-review and do not block completion or merge.

## Document (spec) reviews

Readability findings have assigned severities; they **MUST NOT** default to Minor. A table of the classes (rows = defect class, columns = examples and severity):

| Class | Examples | Severity |
| --- | --- | --- |
| Misreading hazards | contradiction between canonical text and a restatement; link resolving to the wrong target; ambiguous normative statement | **Critical** |
| Linear-reading blockers (通読阻害欠陥) | bare ID or document-local abbreviation in prose; sentence over the 120-char / 50-word cap; multi-sentence table cell; missing 前提と用語 block; unstated paragraph connection; boilerplate-dominated section; headed N/A stubs instead of the 対象外一覧 table | **Important** |
| Flow preferences | sentence rhythm; one isolated boilerplate phrase; caption phrasing | Minor |

## Pushback

If the reviewer is technically wrong, the agent **SHOULD** push back using the `code-review-loop` rules — technical reasoning, with references to code or tests. Pushback is legitimate; performative agreement is not.
