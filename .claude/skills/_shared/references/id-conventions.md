# ID Conventions

Canonical naming rules for identifiers used across spec-coexist documents, tests, and evidence. This file is the single source of truth: every skill and script references it.

Conformance keywords follow [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) / [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

## Requirement IDs

Format: `REQ-<SUBSYSTEM>-<n>`

| Component | Rule | Example |
| --- | --- | --- |
| `REQ-` | Fixed prefix, uppercase | `REQ-` |
| `<SUBSYSTEM>` | Uppercase alphanumeric + underscore, matching the subsystem directory name (without numeric prefix) | `AUTH`, `PAYMENT`, `DASHBOARD_V2` |
| `<n>` | Sequential integer, no zero-padding required (but allowed) | `1`, `02`, `100` |

Examples: `REQ-AUTH-1`, `REQ-PAYMENT-3`, `REQ-INGEST-12`

### Whole-system requirements

For requirements in `docs/main-requirements.html` (not subsystem-scoped), use subsystem = `MAIN`:

`REQ-MAIN-1`, `REQ-MAIN-2`

### Nested subsystem IDs

When subsystems are nested (e.g. `docs/subsystems/001_common-platform/subsystems/001_notification/`), the `<SUBSYSTEM>` component in REQ/DES IDs uses the **leaf subsystem name** in uppercase:

- `docs/subsystems/001_common-platform/subsystems/001_notification/` → `REQ-NOTIFICATION-1`, `DES-NOTIFICATION-1`

When a flat identifier is needed (for changelog filenames, evidence directories, worktree paths), use the `~`-separated **qualified ID**: `001_common-platform~001_notification`. For **git branch names**, replace `~` with `--` because git refs cannot contain `~` (e.g. `parallel/001_common-platform--001_notification`).

Conversion scripts:
- `qualify_subsystem_id.sh <dir-path>` — filesystem path → qualified ID
- `resolve_subsystem_path.sh <qualified-id>` — qualified ID → filesystem path

Recommended maximum nesting depth is **2 levels** (parent + child). Deeper nesting is supported but discouraged.

### Placement

Requirement IDs **MUST** appear as defining headings in requirements documents. In HTML spec documents the heading element carries the ID as its `id` attribute; in legacy Markdown documents it is a `###` heading:

```html
<h4 id="REQ-AUTH-1">REQ-AUTH-1: Password length minimum</h4>
<p>The system SHALL enforce a minimum password length of 12 characters.</p>
```

```markdown
### REQ-AUTH-1: Password length minimum
```

The canonical form is this defining heading. In prose, an ID **MUST NOT** appear bare; use the name-first form defined in [Referencing IDs in prose](#referencing-ids-in-prose-name-first-rule) (e.g., "as specified by the password length minimum (REQ-AUTH-1)").

## Design Element IDs

Format: `DES-<SUBSYSTEM>-<n>`

Same rules as requirement IDs, but with the `DES-` prefix. Used in basic design documents to mark design decisions that trace back to requirements.

Examples: `DES-AUTH-1`, `DES-PAYMENT-5`

### Placement

```html
<h4 id="DES-AUTH-1">DES-AUTH-1: bcrypt hashing strategy</h4>
<p>Implements the password length minimum (<a href="../auth-requirements.html#REQ-AUTH-1">REQ-AUTH-1</a>).</p>
```

Design elements **SHOULD** link back to the requirement(s) they satisfy using body links, phrased in name-first form as shown above.

## Referencing IDs in prose (name-first rule)

This rule applies to every identifier a human meets while reading linearly: REQ-IDs, DES-IDs, module IDs, and screen / table / batch / interface IDs.

- In running prose, figure labels, and non-traceability tables, reference an element by **name-first form**: `<human-readable name> (<ID>)` — in Japanese, 「名称（ID）」. Example: 「パスワード長最小値（REQ-AUTH-1）を満たすため…」.
- A bare ID with no accompanying name **MUST NOT** appear in prose or figure labels.
- Bare IDs **MAY** appear only in:
  1. the ID / primary-key column of a table keyed by that ID,
  2. traceability tables and matrices,
  3. the canonical defining heading and its anchor (`id` attribute),
  4. machine-facing metadata: `spec-meta`, test tags `[REQ-xxx]`, and evidence files.
- After the first name-first mention within a section, later references in the same section **MAY** use the name alone; re-attach the ID at the next section boundary.
- The name **MUST** be the element's canonical name (readability element 5); document-local abbreviations are prohibited.
- **Scanner note:** the name-first form contains the ID verbatim, so the scanner regexes below still match. Traceability coverage is unaffected — nothing about the ID *system* changes, only how IDs surface in human-read prose.

See also `document-readability.md` element 4 (referentiality) and element 10 (machine channels).

## Test IDs

Tests reference requirement IDs using `[REQ-xxx]` tags in test names or descriptions.

### Format by framework

**pytest:**
```python
def test_password_minimum_length():  # [REQ-AUTH-1]
    ...

class TestAuth:
    """[REQ-AUTH-1] [REQ-AUTH-2]"""
    ...
```

**Jest / Vitest:**
```typescript
it("enforces minimum password length [REQ-AUTH-1]", () => {
  ...
});

describe("Auth [REQ-AUTH-1] [REQ-AUTH-2]", () => {
  ...
});
```

**Go testing:**
```go
func TestPasswordMinLength(t *testing.T) { // [REQ-AUTH-1]
    ...
}
```

The `[REQ-xxx]` tag **MUST** appear either in the test function/method name comment or in the test description string. The traceability scanner (`verify_traceability.sh`, `build_traceability_matrix.sh`) greps for the `REQ-<SUBSYSTEM>-<n>` pattern inside test files.

## Bidirectional Link Summary

```
Requirements doc          Design doc              Test file              Evidence
REQ-AUTH-1 ──────────► DES-AUTH-1 ◄──────── [REQ-AUTH-1] ◄──── verification-result
  (defines)         (implements, links       (covers, tags        (proves, references
                     back to REQ)            REQ in name)         REQ in subject)
```

The `build_traceability_matrix.sh` script aggregates all four columns and reports gaps.

## Scanner Regex

All scripts find IDs using these POSIX-extended regexes:

- Requirements: `REQ-[A-Z0-9_]+-[0-9]+`
- Design elements: `DES-[A-Z0-9_]+-[0-9]+`

## See also

- [`doc-reference-syntax.md`](./doc-reference-syntax.md) — body link and frontmatter reference rules
- [`doc-lifecycle.md`](./doc-lifecycle.md) — document state transitions
- `_shared/scripts/verify_traceability.sh` — REQ-ID coverage checker
- `_shared/scripts/build_traceability_matrix.sh` — full traceability matrix builder
