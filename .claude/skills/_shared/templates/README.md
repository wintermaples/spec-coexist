# Shared Templates — Locale Resolution

The `spec-coexist` suite's document templates are **locale-aware**. Every skill that writes a requirements or basic-design document **MUST** resolve the locale as its first content step — before reading any template.

Spec templates are **HTML** (see `_shared/references/doc-reference-syntax.md` for the format). Instructional text lives in `<!-- GUIDE: … -->` comments inside each template; a generated document **MUST NOT** contain any surviving `GUIDE:` comment. The companion `*-template-rules.md` files are skill-internal instruction documents and stay Markdown.

## Supported locales

| Locale | Canonical templates | Status |
|---|---|---|
| `ja` | `creating-requirements/references/*-template.html`, `creating-basic-design/references/*-template.html`, `creating-detail-design/references/*-template.html` | Primary, battle-tested. |
| `en` | `_shared/templates/en/*.html` | Secondary, seeded as direct translations of `ja`. Refine during use. |

The physical-location difference is historical: `ja` templates live next to the skills that first used them, while `en` templates are centralized under `_shared/templates/en/` so that new locales can be added without touching each skill. A future consolidation **MAY** move `ja` under `_shared/templates/ja/`; until then, treat the table above as authoritative.

## Resolution procedure

A skill resolving the locale **MUST** follow these steps in order and stop at the first match:

1. **Explicit override.** If the user's message contains `locale: ja`, `locale: en`, "in English", "日本語で", or a similar explicit instruction, honor it.
2. **Existing document language.** If a document already exists at the target path (e.g., `docs/main-requirements.html`, or a legacy `docs/main-requirements.md`), detect its primary language and match it. Never mix locales inside one document.
3. **Conversation language.** Detect the language of the user's most recent non-command message: CJK characters → `ja`, otherwise → `en`.
4. **Default.** `ja`, since the suite's design center is Japanese spec culture.

The resolved locale **MUST** be recorded in the skill's final `Review:` line as `locale=<ja|en>`.

## How a skill loads a template

```
if locale == "ja":
    template = "<skill>/references/{kind}-template.html"     # in place
    rules    = "<skill>/references/{kind}-template-rules.md"
else:
    template = "_shared/templates/en/{kind}.html"
    rules    = "_shared/templates/en/{kind}-rules.md"        # optional for en
```

If the `en` template is missing a section that the `ja` template has, the skill **MUST** fall back to translating the `ja` section on the fly and note the template gap in its completion report so it can be upstreamed. Do **NOT** leave `TODO` markers inside the generated document — the verification gate rejects them.

Before writing a document, the skill **MUST** run `_shared/scripts/ensure_doc_assets.sh` so that `docs/_assets/spec.css` and `docs/_assets/spec.js` exist for the generated document to reference.

## Adding a new locale

1. Create `_shared/templates/{locale}/` with the template files: `main-requirements.html`, `subsystem-requirements.html`, `main-basic-design.html`, `subsystem-basic-design.html`, `main-detail-design.html`, `subsystem-detail-design.html`, and `detail-design-module.html`.
   > **Naming note.** The per-module detail-design template is named `detail-design-module.html` under `_shared/templates/en/`, but its `ja` counterpart inside `creating-detail-design/references/` is named `module-template.html` (alongside the other `*-template.html` files there). This naming drift is historical; new locales **SHOULD** follow the `detail-design-module.html` form used by `_shared/templates/en/`.
2. Add a row to the table above.
3. Add trigger-test cases that exercise a greeting in the new locale, then confirm the resolver picks it.
4. Translate the `GUIDE:` comments together with the section headings — they are part of the template contract.

## Non-goals

- Automatic machine translation inside skills.
- Bi-directional sync between locales — documents are authored once per project, in one locale.
- Locale negotiation mid-document.
