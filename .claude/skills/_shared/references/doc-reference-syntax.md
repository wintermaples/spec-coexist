# Document Format and Reference Syntax

Canonical rules for the spec document format (HTML), document metadata, anchors, and how spec-coexist documents reference each other. This file is the single source of truth: every `creating-*` skill and `revising` links here rather than duplicating the rules.

Conformance keywords follow [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) / [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

## Scope — which documents are HTML

**Spec documents MUST be HTML** (`.html`): requirements documents, basic design documents, and detail design documents — whole-system, subsystem, and module files alike — plus their templates.

Everything else stays Markdown: questionnaires, README, changelog, evaluation reports, evidence files under `docs/evidence/`, generated reports under `docs/_generated/`, and all skill-internal reference documents.

Legacy `.md` spec documents in existing projects remain valid until `revising` next touches them; at that point `revising` **MUST** convert them per `revising/references/md-to-html-conversion.md`. The checker validates both formats during the transition.

### Checker scan scope

The machine checkers (`check_doc_links` and `check_readability`) scan **only the documents spec-coexist generates**: `main-*.md` / `main-*.html` directly under the docs root, everything under `main-detail-design/`, and everything under `subsystems/`. Any other file under `docs/` — user guides, notes, ADRs, evidence, generated reports — is user-owned content and is never scanned, so it may freely coexist with the spec tree without triggering findings.

## Layer 0 — HTML document skeleton

Every spec document is a standalone HTML5 file:

```html
<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>認証サブシステム要件定義書</title>
<link rel="stylesheet" href="../../_assets/spec.css">
<script defer src="../../_assets/spec.js"></script>
<script type="application/json" id="spec-meta">
{
  "id": "003_auth_requirements",
  "title": "認証サブシステム要件定義書",
  "version": "0.1",
  "status": "draft",
  "extends": ["../../main-requirements.html"],
  "supersedes": [],
  "superseded_by": [],
  "related": ["./auth-design.html"]
}
</script>
</head>
<body>
<header>
  <h1>認証サブシステム要件定義書</h1>
  <table class="doc-meta">…</table>
  <section id="revision-history">
    <h2>改訂履歴</h2>
    <table class="revision-history">…</table>
  </section>
</header>
<nav id="toc"><!-- spec.js が h2/h3 から自動生成 --></nav>
<main>
  <section>
    <h2 id="sec-3">3. 機能要件</h2>
    <h4 id="REQ-AUTH-1">REQ-AUTH-1: パスワード長最小値</h4>
    <p>…</p>
  </section>
</main>
</body>
</html>
```

Rules:

1. The `<link>` / `<script src>` paths point at the shared assets in `docs/_assets/` (see `_shared/scripts/ensure_doc_assets.sh`), with one `../` per directory level below the docs root. The checker validates that these paths resolve.
2. Mermaid diagrams keep their source in `<pre class="mermaid">…</pre>` (escape `<` and `&`). `spec.js` renders them in the browser with pan/zoom; without JS the source stays legible.
3. Template instructional text lives in `<!-- GUIDE: … -->` comments. Generated documents **MUST NOT** contain any surviving `GUIDE:` comment (machine-checked).
4. Decoration is minimal: no inline styles, no per-document CSS. Styling belongs to the shared `spec.css` only.

## Layer 1 — Metadata: the `spec-meta` block

The `<script type="application/json" id="spec-meta">` block in `<head>` is the machine-readable source of truth for document identity and lifecycle. It replaces the legacy YAML frontmatter and is parsed with strict JSON (`json.loads`) — no YAML subset rules apply.

| Field | Type | Required | Meaning |
| --- | --- | --- | --- |
| `id` | string | yes | Stable identifier. For subsystems, use the `{id}_{name}` directory prefix. For nested subsystems, use the `~`-separated qualified form: `subsys-001_common~001_notification`. |
| `title` | string | yes | Human-readable title; matches `<title>` and `<h1>`. |
| `version` | string | yes | Semantic-ish version; bumped by `revising`. **MUST** equal the 版 of the last revision-history row (machine-checked). |
| `status` | enum | yes | One of `draft`, `active`, `deprecated`, `superseded`. |
| `extends` | list of refs | no | Documents this doc inherits / specializes. Cycles are forbidden. |
| `supersedes` | list of refs | no | Older documents this one replaces. Each target **SHOULD** be `deprecated` or `superseded`. |
| `superseded_by` | list of refs | conditional | **MUST** be non-empty when `status` is `deprecated` or `superseded`. |
| `related` | list of refs | no | Non-inheriting cross-references (e.g. the matching basic-design for a requirements doc). |
| `depends_on` | list of strings | no | Qualified subsystem IDs this subsystem depends on. Read by `subsystem_deps.sh` in addition to the textual `Depends-on:` convention. |

All ref values follow the same Layer 2 path rules, so the checker validates body links and metadata refs in a single pass. For nested subsystems, `extends` forms a chain from child to root: child subsystem → parent subsystem → main document.

Human-facing duplication is removed: the `doc-meta` table in `<header>` carries only human-only fields (プロジェクト名・文書番号・作成日・作成者・承認者). Version and status are rendered as badges by `spec.js` from `spec-meta` — do not repeat them in the table.

## Layer 2 — Body links

Documents reference other spec documents through plain `<a>` elements:

```html
<p>詳細は <a href="../../main-requirements.html#sec-4-3">全体要件 §4.3 セキュリティ</a> を参照。</p>
```

Rules:

1. Paths **MUST** be relative to the source file; absolute filesystem paths are forbidden. The checker treats a leading `/` as "relative to the docs root", but prefer `../` style for portability.
2. The path component **MUST** end in `.html`. Exception: during transition, a link **MAY** end in `.md` iff the target is a not-yet-converted legacy spec. The checker accepts both and validates the anchor against the right model per target format.
3. Anchors reference explicit `id` attributes in the target (see Layer 3). No slug derivation.
4. Link text follows the name-first rule (`id-conventions.md`): the visible text names what is referenced; a bare ID as the only link text is prohibited outside key columns and traceability tables.
5. External links (`http://`, `https://`, `mailto:`) are outside the checker's scope. Pure in-page anchors (`#sec-2`) are validated against the same file's `id` set.

## Layer 3 — Anchor scheme

Every `h1`–`h6` **MUST** carry an explicit `id`. Two families:

- **Section ids:** `sec-<n>[-<n>…]` matching the section number — `sec-4`, `sec-4-3`, `sec-6-2-5`. Appendices: `sec-appendix-a`. These stay stable under retitling and are locale-neutral.
- **Definition ids:** the defining heading of a REQ / DES / MOD element uses the ID itself: `<h4 id="REQ-AUTH-1">REQ-AUTH-1: パスワード長最小値</h4>`. Exactly one defining `id` per element per file. Summary-table rows link to it (`<a href="#REQ-AUTH-1">`) rather than carrying the `id`; where no detail heading exists, the `<tr>` **MAY** carry the `id` instead.

`id` values **MUST** be unique within a file (duplicates are a machine-checked error).

## Legacy Markdown documents

Until conversion, `.md` spec documents keep the old contract, and the checker applies it to them:

- Body links: GitHub-flavored Markdown links, paths ending `.md`, GitHub-slug anchors (lowercase, spaces → `-`, punctuation stripped).
- Metadata: YAML frontmatter with the same field semantics as `spec-meta`. The shipped parser supports only flat scalars, flat string lists, and comments — no nested maps, anchors, or flow collections.

## See also

- [`doc-lifecycle.md`](./doc-lifecycle.md) — state transitions and lifecycle rules.
- [`id-conventions.md`](./id-conventions.md) — ID formats and the name-first prose rule.
- `_shared/scripts/check_doc_links.sh` — link / anchor / metadata checker.
- `_shared/scripts/check_readability.sh` — prose-quality checker (`readability-rules.json`).
- `_shared/scripts/ensure_doc_assets.sh` — installs `docs/_assets/spec.css` / `spec.js`.
