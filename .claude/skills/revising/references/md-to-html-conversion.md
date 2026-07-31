# Converting a Legacy Markdown Spec to HTML

`revising` converts a legacy `.md` spec document to HTML the first time it touches it (spec-mode step 5). The conversion happens *before* the revision edits, in the same commit, so history shows one clean transition. The target format is defined by `../../_shared/references/doc-reference-syntax.md`.

Conformance keywords follow [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) / [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174).

## Recipe

Run through these steps in order for each `.md` document in scope.

1. **Install assets.** Run `../../_shared/scripts/ensure_doc_assets.sh` so `docs/_assets/spec.css` and `spec.js` exist.
2. **Create the HTML skeleton** at the same path with `.html` extension: DOCTYPE, `<html lang>` matching the document language, charset/viewport metas, `<title>` from the H1, and `<link>`/`<script defer>` pointing at `docs/_assets/` with one `../` pair per directory level below the docs root.
3. **Frontmatter → spec-meta.** Map the YAML fields one-to-one into the `<script type="application/json" id="spec-meta">` block: `id`, `title`, `version`, `status`, `extends`, `supersedes`, `superseded_by`, `related`. Rewrite ref paths inside those lists from `.md` to `.html` **only when the referenced document is also converted** (now or already); otherwise keep `.md` so the link stays valid.
4. **Metadata table → doc-meta.** Convert the opening 項目/内容 table to `<table class="doc-meta">`, dropping the バージョン row (version lives in spec-meta; `spec.js` renders the badge).
5. **改訂履歴 → revision-history.** Convert to `<table class="revision-history">` inside `<section id="revision-history">`, then append one row recording the conversion (same version bump the revision itself will use — spec-meta `version` **MUST** equal the last row).
6. **Headings → `hN` with explicit ids.** Numbered sections get `id="sec-<n>[-<n>]"`; appendices `sec-appendix-x`; REQ/DES/MOD defining headings get the ID itself (`<h4 id="REQ-AUTH-1">`). Ids **MUST** be unique in the file.
7. **Body content.** Paragraphs → `<p>`, lists → `<ul>/<ol>`, tables → `<table>` with `<thead>/<tbody>`, fenced code → `<pre><code>` (escape `<` and `&`), Mermaid fences → `<pre class="mermaid">` (escape `<` and `&`).
8. **Links.** Markdown links become `<a href>`. Targets already converted to HTML: rewrite path to `.html` and the anchor from the GitHub slug to the target's explicit id. Targets still `.md`: keep path and slug anchor unchanged.
9. **Inbound links.** Grep the docs tree for links to the old `.md` filename and rewrite them to the new `.html` path (with id anchors where the linked heading now has one). Do the same for `extends`/`related` entries in other documents' metadata.
10. **Remove the old file.** `git rm` the `.md` in the same commit that adds the `.html`.
11. **Verify.** Run `../../_shared/scripts/check_doc_links.sh --root docs` and `../../_shared/scripts/check_readability.sh --root docs --changed-only`. Both **MUST** exit 0 before the revision proceeds; warnings are advisory.

## Boundaries

- Convert only spec documents (requirements / basic design / detail design). Questionnaires, evidence files, and generated reports stay Markdown.
- Conversion is format translation, not rewriting: content changes belong to the revision step that follows. Exception: prose the readability checker rejects as an **error** (banned phrases, placeholders) **MUST** be fixed to pass step 11 — record such fixes in the 改訂履歴 row. Warning-level findings (over-cap sentences, bare IDs) carry over as advisory.
- A document out of the revision's scope is not converted just because it is old. One document per touch keeps diffs reviewable.
