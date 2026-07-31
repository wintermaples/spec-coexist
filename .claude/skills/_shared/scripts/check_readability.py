#!/usr/bin/env python3
"""check_readability.py — spec-coexist prose-quality (通読性) checker.

Machine-checks the mechanical half of the 10-element readability framework
(`_shared/references/document-readability.md`): bare IDs in prose, banned
zero-information phrases, sentence/cell length caps, surviving placeholders,
and metadata/revision-history consistency.

Rule data (phrase lists, ID patterns, thresholds) lives in
`_shared/references/readability-rules.json`; a consuming project may override
it with `<root>/_assets/readability-rules.json` or `--config`.

HTML spec documents get the full check set. Legacy Markdown documents get the
text-level subset (BARE_ID downgraded to warning — context detection there is
heuristic).

Scan scope (shared with check_doc_links): only documents spec-coexist itself
generates — `main-*.md/.html` directly under the root, `main-detail-design/`,
and `subsystems/`. Other files under docs/ are user-owned and never scanned.

Usage:
    python check_readability.py [--root docs] [--strict] [--json]
                                [--config FILE] [--check-symbols]
                                [--include-fixtures]
                                [--changed-only] [--base REF]

Exit codes:
    0  no errors (warnings allowed unless --strict)
    1  errors found (or warnings with --strict)
    2  usage / IO failure
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass, asdict
from html.parser import HTMLParser
from pathlib import Path

# Reuse the file-collection and Markdown helpers from the link checker.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_doc_links import (  # noqa: E402
    SPEC_META_RE,
    collect_docs,
    strip_fenced_code_blocks,
)

DEFAULT_CONFIG = (
    Path(__file__).resolve().parent.parent / "references" / "readability-rules.json"
)

CJK_RE = re.compile(r"[぀-ヿ一-鿿！-｠]")
PLACEHOLDER_RE = re.compile(r"\bTBD\b|\bTODO\b|\?\?\?|<fill in>")
ADDITIVE_CONNECTOR_RE = re.compile(r"また|さらに|加えて")
PURPOSE_HEADING_RE = re.compile(r"目的|Purpose", re.IGNORECASE)

BLOCK_CONTEXTS = {"p", "li", "td", "th", "caption", "dd", "dt",
                  "h1", "h2", "h3", "h4", "h5", "h6"}
SKIP_CONTENT = {"pre", "code", "script", "style"}


@dataclass
class Finding:
    kind: str   # BARE_ID | BANNED_PHRASE | DISCOURAGED_PHRASE | LONG_SENTENCE
    #           | LONG_CELL | PLACEHOLDER | META_VERSION_MISMATCH
    #           | NO_REVISION_HISTORY | UNDEFINED_SYMBOL | LEGACY_MD
    level: str  # error | warning | info
    file: str
    line: int
    detail: str


@dataclass
class TextNode:
    text: str
    context: str      # tag name of the enclosing block element
    line: int
    cell_index: int   # 1-based column for td/th, else 0
    table_class: str  # class attr of the enclosing table, else ""
    section: str      # id/text of the nearest preceding heading


def load_config(root: Path, override: str | None) -> dict:
    candidates = []
    if override:
        candidates.append(Path(override))
    candidates.append(root / "_assets" / "readability-rules.json")
    candidates.append(DEFAULT_CONFIG)
    for c in candidates:
        if c.is_file():
            return json.loads(c.read_text(encoding="utf-8"))
    raise FileNotFoundError(f"no readability-rules.json found (tried {candidates})")


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=。)|(?<=[.!?])\s+", text)
    return [s.strip() for s in parts if s.strip()]


def is_purpose_section(section: str) -> bool:
    return section == "sec-1-1" or bool(PURPOSE_HEADING_RE.search(section))


class ProseHTMLParser(HTMLParser):
    """Extracts text nodes with block context, plus tables and comments."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.nodes: list[TextNode] = []
        self.comments: list[tuple[str, int]] = []
        self.revision_rows: list[list[str]] = []
        self.has_revision_table = False
        self._stack: list[str] = []
        self._skip_depth = 0
        self._buffers: list[dict] = []
        self._table_class: list[str] = []
        self._cell_index = 0
        self._section = ""
        self._pending_heading_id = ""
        self._in_revision_table = False
        self._current_row: list[str] | None = None

    def handle_starttag(self, tag, attrs):
        d = {k: (v or "") for k, v in attrs}
        self._stack.append(tag)
        if tag in SKIP_CONTENT:
            self._skip_depth += 1
            return
        if tag == "table":
            cls = d.get("class", "")
            self._table_class.append(cls)
            if "revision-history" in cls:
                self._in_revision_table = True
                self.has_revision_table = True
        elif tag == "tr":
            self._cell_index = 0
            if self._in_revision_table:
                self._current_row = []
        elif tag in BLOCK_CONTEXTS:
            if tag in ("td", "th"):
                self._cell_index += 1
            if tag.startswith("h"):
                self._pending_heading_id = d.get("id", "")
            self._buffers.append({
                "tag": tag,
                "line": self.getpos()[0],
                "text": [],
                "cell_index": self._cell_index if tag in ("td", "th") else 0,
                "table_class": self._table_class[-1] if self._table_class else "",
            })

    def handle_endtag(self, tag):
        if tag in SKIP_CONTENT:
            self._skip_depth = max(0, self._skip_depth - 1)
        while tag in self._stack:
            popped = self._stack.pop()
            if popped == tag:
                break
        if tag == "table" and self._table_class:
            cls = self._table_class.pop()
            if "revision-history" in cls:
                self._in_revision_table = False
        if tag == "tr" and self._current_row is not None:
            self.revision_rows.append(self._current_row)
            self._current_row = None
        if self._buffers and self._buffers[-1]["tag"] == tag:
            buf = self._buffers.pop()
            text = re.sub(r"\s+", " ", "".join(buf["text"])).strip()
            if tag.startswith("h"):
                self._section = self._pending_heading_id or text
                self._pending_heading_id = ""
            if not text:
                return
            if self._current_row is not None and tag in ("td", "th"):
                self._current_row.append(text)
            self.nodes.append(TextNode(
                text=text,
                context=tag,
                line=buf["line"],
                cell_index=buf["cell_index"],
                table_class=buf["table_class"],
                section=self._section,
            ))

    def handle_data(self, data):
        if self._skip_depth or not self._buffers:
            return
        self._buffers[-1]["text"].append(data)

    def handle_comment(self, data):
        self.comments.append((data, self.getpos()[0]))


def compile_id_patterns(config: dict) -> re.Pattern:
    return re.compile("|".join(f"(?:{p})" for p in config["id_patterns"]))


def id_is_accompanied(text: str, start: int, end: int) -> bool:
    """True when the ID occurrence at text[start:end] is in an allowed form:
    name-first `名称（ID）` (preceded by an opening parenthesis) or a defining
    heading `ID: name` (followed by a colon)."""
    before = text[:start].rstrip()
    after = text[end:].lstrip()
    if before.endswith(("（", "(")):
        return True
    if after.startswith((":", "：")):
        return True
    return False


def check_prose_text(node: TextNode, config: dict, findings: list[Finding],
                     path: Path, id_re: re.Pattern, is_html: bool) -> None:
    th = config["thresholds"]
    text = node.text
    in_purpose = is_purpose_section(node.section)

    # BARE_ID — skip key columns, ID-only cells, and traceability tables
    if "traceability" not in node.table_class:
        for m in id_re.finditer(text):
            if node.context in ("td", "th"):
                if text.strip() == m.group(0):
                    continue  # key cell: the ID is the whole cell
                if node.cell_index == 1:
                    continue  # first column is the key column
            if node.context.startswith("h") and text.strip() == m.group(0):
                # heading that is only an ID — still bare
                pass
            if id_is_accompanied(text, m.start(), m.end()):
                continue
            findings.append(Finding(
                "BARE_ID", "error" if is_html else "warning", str(path), node.line,
                f"bare ID '{m.group(0)}' in {node.context} — use name-first form "
                f"名称（{m.group(0)}）: …{text[max(0, m.start()-20):m.end()+10]}…"))

    # Sentence-level checks
    sentences = split_sentences(text)
    for s in sentences:
        is_cjk = bool(CJK_RE.search(s))
        if is_cjk:
            if len(s) > th["sentence_max_chars_ja"]:
                findings.append(Finding(
                    "LONG_SENTENCE", "warning", str(path), node.line,
                    f"sentence of {len(s)} chars exceeds "
                    f"{th['sentence_max_chars_ja']}: {s[:60]}…"))
        else:
            words = len(s.split())
            if words > th["sentence_max_words_en"]:
                findings.append(Finding(
                    "LONG_SENTENCE", "warning", str(path), node.line,
                    f"sentence of {words} words exceeds "
                    f"{th['sentence_max_words_en']}: {s[:80]}…"))

        if not in_purpose:
            for lang in ("ja", "en"):
                for pat in config["banned_phrases"][lang]:
                    if re.search(pat, s):
                        findings.append(Finding(
                            "BANNED_PHRASE", "error", str(path), node.line,
                            f"banned phrase /{pat}/ in: {s[:80]}"))
                for pat in config.get("discouraged_phrases", {}).get(lang, []):
                    if re.search(pat, s):
                        findings.append(Finding(
                            "DISCOURAGED_PHRASE", "warning", str(path), node.line,
                            f"vague qualifier /{pat}/ needs a concrete condition: {s[:80]}"))

    # Connector chain (Appendix A: ≥3 また/さらに/加えて per paragraph)
    if node.context in ("p", "li"):
        n = len(ADDITIVE_CONNECTOR_RE.findall(text))
        if n > th["max_additive_connectors_per_paragraph"]:
            findings.append(Finding(
                "BANNED_PHRASE", "error", str(path), node.line,
                f"{n} additive connectors (また/さらに/加えて) in one paragraph "
                f"(max {th['max_additive_connectors_per_paragraph']})"))

    # Cell length / sentence count
    if node.context == "td":
        if len(text) > th["table_cell_max_chars"]:
            findings.append(Finding(
                "LONG_CELL", "warning", str(path), node.line,
                f"cell of {len(text)} chars exceeds {th['table_cell_max_chars']} "
                f"— move prose to body text: {text[:60]}…"))
        elif len(sentences) > th["table_cell_max_sentences"] and CJK_RE.search(text):
            findings.append(Finding(
                "LONG_CELL", "warning", str(path), node.line,
                f"cell holds {len(sentences)} sentences "
                f"(max {th['table_cell_max_sentences']}): {text[:60]}…"))

    # Placeholders in visible text
    if PLACEHOLDER_RE.search(text):
        findings.append(Finding(
            "PLACEHOLDER", "error", str(path), node.line,
            f"unresolved placeholder in: {text[:80]}"))


def check_html(path: Path, text: str, config: dict,
               findings: list[Finding], id_re: re.Pattern) -> set[str]:
    parser = ProseHTMLParser()
    parser.feed(text)

    for node in parser.nodes:
        check_prose_text(node, config, findings, path, id_re, is_html=True)

    for comment, line in parser.comments:
        if "GUIDE:" in comment:
            findings.append(Finding(
                "PLACEHOLDER", "error", str(path), line,
                f"surviving template GUIDE comment: {comment.strip()[:80]}"))

    # spec-meta version vs revision-history last row
    m = SPEC_META_RE.search(text)
    meta_version = ""
    if m:
        try:
            meta_version = str(json.loads(m.group(1)).get("version", "")).strip()
        except json.JSONDecodeError:
            pass  # reported by check_doc_links
    if parser.has_revision_table:
        data_rows = [r for r in parser.revision_rows if r]
        if data_rows and meta_version:
            last_version = data_rows[-1][0].strip()
            if last_version != meta_version:
                findings.append(Finding(
                    "META_VERSION_MISMATCH", "error", str(path), 1,
                    f"spec-meta version '{meta_version}' != last revision-history "
                    f"row '{last_version}'"))
    elif config["thresholds"].get("revision_history_required", True):
        findings.append(Finding(
            "NO_REVISION_HISTORY", "warning", str(path), 1,
            "no <table class=\"revision-history\"> found"))

    # Return the set of defined anchors for --check-symbols
    reparse = re.findall(r'\bid\s*=\s*["\']([^"\']+)["\']', text)
    return set(reparse)


def check_md(path: Path, text: str, config: dict,
             findings: list[Finding], id_re: re.Pattern) -> None:
    findings.append(Finding(
        "LEGACY_MD", "info", str(path), 1,
        "legacy Markdown spec — will be converted to HTML on next revising touch"))
    body = strip_fenced_code_blocks(text)
    for lineno, line in enumerate(body.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("|"):
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            for i, cell in enumerate(cells, start=1):
                node = TextNode(text=cell, context="td", line=lineno,
                                cell_index=i, table_class="", section="")
                if cell:
                    check_prose_text(node, config, findings, path, id_re,
                                     is_html=False)
            continue
        context = "h2" if stripped.startswith("#") else "p"
        node = TextNode(text=stripped.lstrip("#-* ").strip(), context=context,
                        line=lineno, cell_index=0, table_class="", section="")
        if node.text:
            check_prose_text(node, config, findings, path, id_re, is_html=False)


def git_changed_files(root: Path, base: str | None) -> set[Path] | None:
    """Absolute paths of files changed vs. `base` (default HEAD), plus
    untracked files. Returns None when `root` is not inside a git work tree."""
    def run(cwd: Path, *cmd: str) -> list[str]:
        out = subprocess.run(["git", "-C", str(cwd), *cmd],
                             capture_output=True, text=True, check=True)
        return [ln for ln in out.stdout.splitlines() if ln]
    try:
        toplevel = Path(run(root, "rev-parse", "--show-toplevel")[0])
        # Both commands run from the toplevel so every path is toplevel-relative.
        changed = run(toplevel, "diff", "--name-only", base or "HEAD", "--")
        untracked = run(toplevel, "ls-files", "--others", "--exclude-standard")
    except (subprocess.CalledProcessError, FileNotFoundError, IndexError):
        return None
    return {(toplevel / p).resolve() for p in set(changed) | set(untracked)}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="spec-coexist readability checker")
    ap.add_argument("--root", default="docs", help="root directory to scan (default: docs)")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    ap.add_argument("--json", action="store_true", help="emit JSON report")
    ap.add_argument("--config", default=None, help="override readability-rules.json path")
    ap.add_argument("--check-symbols", action="store_true",
                    help="also report IDs referenced with no defining anchor "
                         "(enable after full HTML migration)")
    ap.add_argument("--include-fixtures", action="store_true",
                    help="also scan intentional bad-data test fixtures")
    ap.add_argument("--changed-only", action="store_true",
                    help="scan only documents changed vs. --base (default HEAD) "
                         "plus untracked files, instead of the whole tree")
    ap.add_argument("--base", default=None,
                    help="git ref to diff against for --changed-only "
                         "(default: HEAD, i.e. uncommitted changes)")
    args = ap.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"check_readability: root not a directory: {root}", file=sys.stderr)
        return 2

    try:
        config = load_config(root, args.config)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"check_readability: config error: {e}", file=sys.stderr)
        return 2

    id_re = compile_id_patterns(config)
    findings: list[Finding] = []
    doc_files = collect_docs(root, args.include_fixtures)

    if not doc_files:
        findings.append(Finding(
            "NO_DOCS_SCANNED", "warning", str(root), 0,
            "no spec documents (*.md / *.html) found under root — "
            "the checker verified nothing"))

    if args.changed_only:
        changed = git_changed_files(root, args.base)
        if changed is None:
            print("check_readability: --changed-only requires a git work tree; "
                  "scanning the whole tree instead", file=sys.stderr)
        else:
            doc_files = [p for p in doc_files if Path(p).resolve() in changed]

    defined_anchors: set[str] = set()
    referenced_ids: set[str] = set()
    for p in doc_files:
        try:
            text = p.read_text(encoding="utf-8")
        except OSError as e:
            print(f"check_readability: cannot read {p}: {e}", file=sys.stderr)
            return 2
        referenced_ids.update(id_re.findall(text))
        if p.suffix == ".html":
            defined_anchors |= check_html(p, text, config, findings, id_re)
        else:
            check_md(p, text, config, findings, id_re)

    if args.check_symbols:
        for missing in sorted(referenced_ids - defined_anchors):
            findings.append(Finding(
                "UNDEFINED_SYMBOL", "warning", str(root), 0,
                f"ID '{missing}' is referenced but has no defining anchor"))

    if args.strict:
        for f in findings:
            if f.level == "warning":
                f.level = "error"

    errors = [f for f in findings if f.level == "error"]
    warnings = [f for f in findings if f.level == "warning"]
    infos = [f for f in findings if f.level == "info"]

    if args.json:
        print(json.dumps({
            "root": str(root),
            "files_scanned": len(doc_files),
            "errors": [asdict(f) for f in errors],
            "warnings": [asdict(f) for f in warnings],
            "info": [asdict(f) for f in infos],
        }, indent=2, ensure_ascii=False))
    else:
        for f in findings:
            print(f"[{f.level.upper()}] {f.kind}: {f.file}:{f.line}: {f.detail}")
        print(f"scanned {len(doc_files)} file(s); "
              f"{len(errors)} error(s), {len(warnings)} warning(s)")

    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
