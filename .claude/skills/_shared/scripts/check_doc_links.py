#!/usr/bin/env python3
"""check_doc_links.py — spec-coexist document reference/link integrity checker.

Walks a docs tree containing HTML spec documents and/or legacy Markdown docs,
parses metadata (spec-meta JSON block for HTML, YAML-ish frontmatter for
Markdown) and body links, and reports broken references, bad anchors,
lifecycle violations, extends-cycles, and missing shared assets.

Scan scope: only documents spec-coexist itself generates — `main-*.md/.html`
directly under the root, the `main-detail-design/` tree, and the
`subsystems/` tree. Other files under docs/ are user-owned content and are
never scanned (they may freely coexist with the spec tree).

Format contract: `.claude/skills/_shared/references/doc-reference-syntax.md`.
Uses the Python standard library only. The "YAML" parser is a tiny subset
sufficient for legacy frontmatter — scalars and flat lists of strings.

Usage:
    python check_doc_links.py [--root docs] [--strict] [--json]

Exit codes:
    0  no errors (warnings allowed unless --strict)
    1  errors found (or warnings with --strict)
    2  usage / IO failure
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Iterable

FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
# Markdown link: [text](target)
MD_LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$", re.MULTILINE)
# Fenced code block fence (``` or ~~~), optionally with info string.
FENCE_RE = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})")
SPEC_META_RE = re.compile(
    r"<script[^>]*\bid\s*=\s*[\"']spec-meta[\"'][^>]*>(.*?)</script>",
    re.DOTALL | re.IGNORECASE,
)

LIFECYCLE_ACTIVE = {"active", "draft"}
LIFECYCLE_RETIRED = {"deprecated", "superseded"}
LIFECYCLE_ALL = LIFECYCLE_ACTIVE | LIFECYCLE_RETIRED

DOC_SUFFIXES = (".md", ".html")

REQ_ID_RE = re.compile(r"REQ-[A-Z0-9_]+-[0-9]+")
# Default: warn if a draft doc has not been updated for this many days
STALE_DRAFT_DAYS = 30

EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "data:", "javascript:")


@dataclass
class Finding:
    kind: str  # MISSING | BAD_ANCHOR | LIFECYCLE_INVALID | CYCLE | FRONTMATTER
    #          | DUPLICATE_ANCHOR | ASSET_MISSING | NO_DOCS_SCANNED
    #          | EVIDENCE_MISSING | STALE_DRAFT
    level: str  # error | warning
    file: str
    detail: str
    target: str = ""


@dataclass
class DocMeta:
    path: Path
    is_html: bool = False
    status: str = ""
    extends: list[str] = field(default_factory=list)
    supersedes: list[str] = field(default_factory=list)
    superseded_by: list[str] = field(default_factory=list)
    related: list[str] = field(default_factory=list)
    # Anchor model: GitHub heading slugs for Markdown, explicit `id` attributes
    # for HTML. Link anchors are validated against this set per target file.
    anchors: set[str] = field(default_factory=set)
    links: list[str] = field(default_factory=list)   # HTML only: raw hrefs
    assets: list[str] = field(default_factory=list)  # HTML only: css/js refs
    duplicate_ids: list[str] = field(default_factory=list)


def slugify(text: str) -> str:
    """GitHub-style heading slug (legacy Markdown anchors)."""
    text = text.strip().lower()
    text = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE)
    text = re.sub(r"\s+", "-", text)
    return text.strip("-")


def parse_frontmatter(text: str) -> tuple[dict, str]:
    """Return (frontmatter-dict, body) for a doc. Empty dict if none."""
    m = FRONTMATTER_RE.match(text)
    if not m:
        return {}, text
    raw = m.group(1)
    data: dict = {}
    current_key: str | None = None
    for raw_line in raw.splitlines():
        line = raw_line.rstrip()
        if not line or line.lstrip().startswith("#"):
            continue
        if line.startswith(("  - ", "- ")):
            item = line.split("-", 1)[1].strip().strip("'\"")
            if current_key is None:
                continue
            if item and item.lower() != "null":
                data.setdefault(current_key, []).append(item)
            continue
        if ":" in line:
            key, _, value = line.partition(":")
            key = key.strip()
            value = value.strip().strip("'\"")
            current_key = key
            if value == "":
                data.setdefault(key, [])
            else:
                data[key] = value
    body = text[m.end():]
    return data, body


def extract_headings(body: str) -> set[str]:
    return {slugify(h[1]) for h in HEADING_RE.findall(body)}


def strip_fenced_code_blocks(body: str) -> str:
    """Drop fenced code blocks so example links/headings inside them are ignored.

    Example:

        ```markdown
        See [§4.3 Security](../../main-requirements.md#43-security).
        ```

    The link above is illustrative; treating it as a real ref produces a false
    positive. Recognises both ``` and ~~~ fences (with optional info string)
    and tolerates up to 3 leading spaces, per CommonMark."""
    out: list[str] = []
    fence: str | None = None  # the opening fence character ('`' or '~') when inside
    fence_len = 0
    for raw_line in body.splitlines(keepends=True):
        m = FENCE_RE.match(raw_line)
        if fence is None:
            if m:
                marker = m.group(1)
                fence = marker[0]
                fence_len = len(marker)
            else:
                out.append(raw_line)
        else:
            # Inside a fenced block: closing fence must use the same char and
            # be at least as long as the opening fence.
            if m:
                marker = m.group(1)
                if marker[0] == fence and len(marker) >= fence_len:
                    fence = None
                    fence_len = 0
            # drop content lines and fence lines themselves
    return "".join(out)


def extract_links(body: str) -> list[tuple[str, str]]:
    """Return list of (path, anchor) tuples for local doc links in Markdown.

    Links inside fenced code blocks are ignored — they are documentation
    examples, not real cross-references."""
    body = strip_fenced_code_blocks(body)
    out: list[tuple[str, str]] = []
    for _text, target in MD_LINK_RE.findall(body):
        target = target.strip()
        if not target or target.startswith(EXTERNAL_PREFIXES) or target.startswith("#"):
            continue
        # Strip title: [x](foo.md "title")
        target = target.split(" ", 1)[0]
        path, _, anchor = target.partition("#")
        if not path.endswith(DOC_SUFFIXES):
            continue
        out.append((path, anchor))
    return out


class SpecHTMLParser(HTMLParser):
    """Collects `id` attributes, <a href>, and relative asset refs from an
    HTML spec document. Content of <pre>/<code>/<script>/<style> is not
    link-scanned by construction (links are tags, and tags inside those
    elements' text are escaped); comments are handled separately by the
    base class and therefore ignored."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.duplicate_ids: list[str] = []
        self.links: list[str] = []
        self.assets: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        d = {k: (v or "") for k, v in attrs}
        el_id = d.get("id", "").strip()
        if el_id and el_id != "spec-meta":
            if el_id in self.ids:
                self.duplicate_ids.append(el_id)
            self.ids.add(el_id)
        if tag == "a":
            href = d.get("href", "").strip()
            if href:
                self.links.append(href)
        elif tag == "link":
            href = d.get("href", "").strip()
            if href and not href.startswith(EXTERNAL_PREFIXES):
                self.assets.append(href)
        elif tag == "script":
            src = d.get("src", "").strip()
            if src and not src.startswith(EXTERNAL_PREFIXES):
                self.assets.append(src)


def load_md_doc(path: Path, text: str) -> DocMeta:
    fm, body = parse_frontmatter(text)
    meta = DocMeta(path=path)
    meta.status = str(fm.get("status", "")).strip()
    for key in ("extends", "supersedes", "superseded_by", "related"):
        val = fm.get(key, [])
        if isinstance(val, list):
            meta.__setattr__(key, [str(v) for v in val if v])
        elif isinstance(val, str) and val:
            meta.__setattr__(key, [val])
    meta.anchors = extract_headings(body)
    return meta


def load_html_doc(path: Path, text: str, findings: list[Finding]) -> DocMeta:
    meta = DocMeta(path=path, is_html=True)
    m = SPEC_META_RE.search(text)
    if not m:
        findings.append(
            Finding("FRONTMATTER", "warning", str(path), "no spec-meta block found")
        )
    else:
        try:
            data = json.loads(m.group(1))
            meta.status = str(data.get("status", "")).strip()
            for key in ("extends", "supersedes", "superseded_by", "related"):
                val = data.get(key, [])
                if isinstance(val, list):
                    meta.__setattr__(key, [str(v) for v in val if v])
                elif isinstance(val, str) and val:
                    meta.__setattr__(key, [val])
        except json.JSONDecodeError as e:
            findings.append(
                Finding("FRONTMATTER", "error", str(path), f"spec-meta JSON parse failed: {e}")
            )
    parser = SpecHTMLParser()
    parser.feed(text)
    meta.anchors = parser.ids
    meta.links = parser.links
    meta.assets = parser.assets
    meta.duplicate_ids = parser.duplicate_ids
    return meta


def load_doc(path: Path, findings: list[Finding]) -> DocMeta:
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".html":
        return load_html_doc(path, text, findings)
    return load_md_doc(path, text)


def resolve(src: Path, ref: str, root: Path) -> Path:
    """Resolve ref (with optional #anchor already stripped) relative to src file."""
    target = ref.strip()
    if target.startswith("/"):
        return (root / target.lstrip("/")).resolve()
    return (src.parent / target).resolve()


def is_template_file(p: Path) -> bool:
    """Skeleton/template files are not production specs — they carry
    placeholder links (e.g. `subsystem-A/...`, `{{SUBSYSTEM_NAME}}-…`) that
    intentionally do not resolve. Skip:

    - filenames ending in `-template.md` / `-template.html` /
      `-template-rules.md`, and
    - any file under a directory named `templates` (e.g.
      `_shared/templates/en/subsystem-basic-design.html`)."""
    name = p.name
    if name.endswith(("-template.md", "-template.html", "-template-rules.md")):
        return True
    return any(part == "templates" for part in p.parts)


def is_intentional_fixture(p: Path) -> bool:
    """Test fixtures under `tests/doc-links/{broken,cycle,html-broken}/` and
    `tests/readability/bad/` are deliberate bad-data examples used by the
    checkers' own test suites to prove each error class is detected. Skip
    them when walking the tree — flagging them would defeat their purpose.
    The sibling `good/` fixtures are allowed to be scanned (they must remain
    valid)."""
    parts = p.parts
    for i in range(len(parts) - 2):
        if parts[i] != "tests":
            continue
        if parts[i + 1] == "doc-links" and parts[i + 2] in ("broken", "cycle", "html-broken"):
            return True
        if parts[i + 1] == "readability" and parts[i + 2] == "bad":
            return True
    return False


def is_excluded_dir(p: Path) -> bool:
    """`_generated/` holds build outputs (traceability matrix); `_assets/`
    holds the shared CSS/JS. Neither contains spec documents."""
    return any(part in ("_generated", "_assets") for part in p.parts)


# spec-coexist writes its documents at fixed locations under the docs root:
# main-* files directly at the root (main-requirements, main-basic-design),
# the main-detail-design/ tree, and the subsystems/ tree. Everything else
# under docs/ is user-owned content (guides, notes, ADRs, …) and MUST NOT
# be scanned — the checkers own only what spec-coexist generates.
SPEC_ROOT_FILE_RE = re.compile(r"^main-[a-z0-9][a-z0-9-]*\.(md|html)$")
SPEC_SCOPE_DIRS = ("main-detail-design", "subsystems")


def in_spec_scope(p: Path, root: Path) -> bool:
    try:
        rel = p.relative_to(root)
    except ValueError:
        return False
    if len(rel.parts) == 1:
        return bool(SPEC_ROOT_FILE_RE.match(rel.name))
    return rel.parts[0] in SPEC_SCOPE_DIRS


def collect_docs(root: Path, include_fixtures: bool = False) -> list[Path]:
    files: list[Path] = []
    for suffix in DOC_SUFFIXES:
        files.extend(root.rglob(f"*{suffix}"))
    return sorted(
        p for p in files
        if in_spec_scope(p, root)
        and not is_template_file(p)
        and (include_fixtures or not is_intentional_fixture(p))
        and not is_excluded_dir(p)
    )


def check(root: Path, strict: bool, stale_days: int = STALE_DRAFT_DAYS,
          include_fixtures: bool = False,
          check_evidence: bool = False) -> list[Finding]:
    findings: list[Finding] = []
    doc_files = collect_docs(root, include_fixtures)
    docs: dict[Path, DocMeta] = {}

    if not doc_files:
        findings.append(
            Finding("NO_DOCS_SCANNED", "warning", str(root),
                    "no spec documents found under root (scope: main-*.md/.html "
                    "at the root, main-detail-design/, subsystems/) — "
                    "the checker verified nothing")
        )

    for p in doc_files:
        try:
            docs[p.resolve()] = load_doc(p, findings)
        except Exception as e:
            findings.append(Finding("FRONTMATTER", "error", str(p), f"parse failed: {e}"))

    # Body link + metadata ref checks
    for src, meta in docs.items():

        def check_ref(ref: str, kind_label: str) -> None:
            if not ref:
                return
            path_part, _, anchor = ref.partition("#")
            if not path_part.endswith(DOC_SUFFIXES):
                return
            target = resolve(src, path_part, root)
            if not target.exists():
                findings.append(
                    Finding("MISSING", "error", str(src), f"{kind_label} -> {ref}", str(target))
                )
                return
            if anchor:
                t_meta = docs.get(target)
                if t_meta and anchor not in t_meta.anchors:
                    findings.append(
                        Finding(
                            "BAD_ANCHOR", "error", str(src),
                            f"{kind_label} -> {ref} (anchor '{anchor}' not in target)",
                            str(target),
                        )
                    )

        if meta.is_html:
            for dup in meta.duplicate_ids:
                findings.append(
                    Finding("DUPLICATE_ANCHOR", "error", str(src),
                            f"id '{dup}' appears more than once")
                )
            for asset_ref in meta.assets:
                asset_path = resolve(src, asset_ref.partition("#")[0], root)
                if not asset_path.exists():
                    findings.append(
                        Finding("ASSET_MISSING", "error", str(src),
                                f"stylesheet/script -> {asset_ref}", str(asset_path))
                    )
            for href in meta.links:
                if href.startswith(EXTERNAL_PREFIXES):
                    continue
                if href.startswith("#"):
                    anchor = href[1:]
                    if anchor and anchor not in meta.anchors:
                        findings.append(
                            Finding("BAD_ANCHOR", "error", str(src),
                                    f"in-page link -> {href} (no such id)")
                        )
                    continue
                check_ref(href, "body-link")
        else:
            text = src.read_text(encoding="utf-8")
            _, body = parse_frontmatter(text)
            for path, anchor in extract_links(body):
                check_ref(f"{path}#{anchor}" if anchor else path, "body-link")

        for key in ("extends", "supersedes", "superseded_by", "related"):
            for ref in getattr(meta, key):
                check_ref(ref, f"metadata:{key}")

        # Lifecycle sanity
        if meta.status and meta.status not in LIFECYCLE_ALL:
            findings.append(
                Finding("LIFECYCLE_INVALID", "error", str(src),
                        f"unknown status '{meta.status}' (expected one of {sorted(LIFECYCLE_ALL)})")
            )
        if meta.status in LIFECYCLE_RETIRED and not meta.superseded_by:
            findings.append(
                Finding("LIFECYCLE_INVALID", "error", str(src),
                        f"status '{meta.status}' requires non-empty superseded_by")
            )
        for ref in meta.supersedes:
            path_part = ref.partition("#")[0]
            target = resolve(src, path_part, root)
            t_meta = docs.get(target)
            if t_meta and t_meta.status and t_meta.status not in LIFECYCLE_RETIRED:
                findings.append(
                    Finding("LIFECYCLE_INVALID", "warning", str(src),
                            f"supersedes target still has status '{t_meta.status}' "
                            f"(expected deprecated/superseded)", str(target))
                )

    # ─── Active REQ-ID evidence verification (opt-in via --check-evidence) ───
    # For each doc with status=active, check that every REQ-ID has at least one
    # verification-result evidence in .spec-coexist/evidence/. Evidence is an
    # opt-in feature (_shared/references/evidence-optin.md), so this check only
    # runs when explicitly requested.
    evidence_dir = root.parent / ".spec-coexist" / "evidence"
    evidence_req_ids: set[str] = set()
    if check_evidence and evidence_dir.is_dir():
        for ev_file in evidence_dir.rglob("*.json"):
            try:
                ev_data = json.loads(ev_file.read_text(encoding="utf-8"))
                if ev_data.get("proof_type") == "verification-result" and ev_data.get("result") == "pass":
                    # Collect REQ-IDs referenced in the evidence subject or body
                    ev_text = ev_file.read_text(encoding="utf-8")
                    evidence_req_ids.update(REQ_ID_RE.findall(ev_text))
            except Exception:
                pass

    if check_evidence:
        for src, meta in docs.items():
            if meta.status != "active":
                continue
            text = src.read_text(encoding="utf-8")
            req_ids_in_doc = set(REQ_ID_RE.findall(text))
            for req_id in sorted(req_ids_in_doc):
                if req_id not in evidence_req_ids:
                    findings.append(
                        Finding(
                            "EVIDENCE_MISSING", "warning", str(src),
                            f"active REQ-ID {req_id} has no passing verification-result evidence"
                        )
                    )

    # ─── Stale draft detection ───
    # Warn if a draft document has not been modified for STALE_DRAFT_DAYS.
    for src, meta in docs.items():
        if meta.status != "draft":
            continue
        try:
            # Use git log to find the last modification date
            result = subprocess.run(
                ["git", "log", "-1", "--format=%aI", "--", str(src)],
                capture_output=True, text=True, timeout=10
            )
            if result.returncode == 0 and result.stdout.strip():
                last_modified_str = result.stdout.strip()
                # Parse ISO 8601 date
                last_modified = datetime.fromisoformat(last_modified_str)
                now = datetime.now(timezone.utc)
                age_days = (now - last_modified).days
                if age_days > stale_days:
                    findings.append(
                        Finding(
                            "STALE_DRAFT", "warning", str(src),
                            f"draft document unchanged for {age_days} days "
                            f"(threshold: {stale_days} days)"
                        )
                    )
        except (subprocess.TimeoutExpired, FileNotFoundError, ValueError):
            # git not available or parse error — skip silently
            pass

    # Cycle detection on extends graph
    def extends_targets(m: DocMeta) -> list[Path]:
        out = []
        for ref in m.extends:
            path_part = ref.partition("#")[0]
            out.append(resolve(m.path, path_part, root))
        return out

    WHITE, GRAY, BLACK = 0, 1, 2
    color: dict[Path, int] = {p: WHITE for p in docs}

    def visit(node: Path, stack: list[Path]) -> None:
        color[node] = GRAY
        meta = docs.get(node)
        if meta:
            for nxt in extends_targets(meta):
                if nxt not in docs:
                    continue
                if color[nxt] == GRAY:
                    cycle = " -> ".join(str(p) for p in stack + [nxt])
                    findings.append(
                        Finding("CYCLE", "error", str(node), f"extends cycle: {cycle}")
                    )
                elif color[nxt] == WHITE:
                    visit(nxt, stack + [nxt])
        color[node] = BLACK

    for p in docs:
        if color[p] == WHITE:
            visit(p, [p])

    if strict:
        for f in findings:
            if f.level == "warning":
                f.level = "error"

    return findings


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="spec-coexist doc link checker")
    ap.add_argument("--root", default="docs", help="root directory to scan (default: docs)")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    ap.add_argument("--json", action="store_true", help="emit JSON report")
    ap.add_argument("--stale-days", type=int, default=STALE_DRAFT_DAYS,
                     help=f"days before a draft is considered stale (default: {STALE_DRAFT_DAYS})")
    ap.add_argument("--include-fixtures", action="store_true",
                    help="also scan intentional bad-data test fixtures "
                         "(used by the checker's own test suite)")
    ap.add_argument("--check-evidence", action="store_true",
                    help="also warn about active REQ-IDs lacking passing "
                         "verification-result evidence (evidence is opt-in; "
                         "see _shared/references/evidence-optin.md)")
    args = ap.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.exists():
        print(f"check_doc_links: root not found: {root}", file=sys.stderr)
        return 2
    if not root.is_dir():
        print(f"check_doc_links: root not a directory: {root}", file=sys.stderr)
        return 2

    findings = check(root, args.strict, stale_days=args.stale_days,
                     include_fixtures=args.include_fixtures,
                     check_evidence=args.check_evidence)
    errors = [f for f in findings if f.level == "error"]
    warnings = [f for f in findings if f.level == "warning"]
    scanned = collect_docs(root, args.include_fixtures)
    files_scanned = len(scanned)
    files_scanned_md = sum(1 for p in scanned if p.suffix == ".md")
    files_scanned_html = sum(1 for p in scanned if p.suffix == ".html")

    if args.json:
        print(json.dumps({
            "root": str(root),
            "files_scanned": files_scanned,
            "files_scanned_md": files_scanned_md,
            "files_scanned_html": files_scanned_html,
            "errors": [asdict(f) for f in errors],
            "warnings": [asdict(f) for f in warnings],
        }, indent=2))
    else:
        for f in findings:
            print(f"[{f.level.upper()}] {f.kind}: {f.file}: {f.detail}")
        print(f"scanned {files_scanned} file(s) "
              f"({files_scanned_md} md, {files_scanned_html} html); "
              f"{len(errors)} error(s), {len(warnings)} warning(s)")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
