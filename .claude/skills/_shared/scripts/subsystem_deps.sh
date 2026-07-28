#!/usr/bin/env bash
# subsystem_deps.sh — print a dependency edge list for all subsystems under docs/subsystems/,
# including nested subsystems (e.g. docs/subsystems/001_common/subsystems/001_notification/).
#
# Output format (one edge per line, tab-separated):
#   {qualified-from-id}\t{qualified-to-id}
#
# Also prints self-edges of the form:
#   {qualified-from-id}\tMAIN
# whenever a subsystem's design mentions a shared docs/main-* document.
#
# A subsystem's dependencies are read from its design document (*-design.html,
# or legacy *-design.md) via:
#   - lines of the form "Depends-on: {other-id}[, {other-id}...]", and
#   - the "depends_on" list in the spec-meta JSON block (HTML docs).
#
# Exit 0 always if docs/subsystems/ exists, else 2.

set -euo pipefail

ROOT="${ROOT:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
SUBS="${ROOT}/docs/subsystems"
HERE="$(cd "$(dirname "$0")" && pwd)"

if [[ ! -d "${SUBS}" ]]; then
  echo "subsystem_deps.sh: docs/subsystems/ not found under ${ROOT}" >&2
  exit 2
fi

# Recursively find all subsystem directories (directories inside any subsystems/ folder
# that match the {id}_{name} pattern).
find "${ROOT}/docs" -type d -name "subsystems" | while IFS= read -r subs_dir; do
  shopt -s nullglob
  for dir in "${subs_dir}"/*/; do
    [ -d "$dir" ] || continue

    # Compute qualified ID from the directory path
    rel_path="${dir#"${ROOT}"/}"
    rel_path="${rel_path%/}"
    qid="$("${HERE}/qualify_subsystem_id.sh" "${rel_path}")"

    # Prefer the HTML spec doc; fall back to legacy Markdown.
    design="$(ls "${dir}"*-design.html "${dir}"*-design.md 2>/dev/null | head -n1 || true)"
    [[ -z "${design}" ]] && continue

    # Depends-on line(s) — works for Markdown lines and for HTML like
    # "<p>Depends-on: 001_x, 002_y</p>" (the (^|>) anchor skips the open tag).
    while IFS= read -r line; do
      deps="${line#*:}"
      deps="${deps%%<*}"   # drop any trailing HTML close tag
      IFS=',' read -ra parts <<<"${deps}"
      for p in "${parts[@]}"; do
        dep="$(echo "${p}" | tr -d '[:space:]')"
        [[ -z "${dep}" ]] && continue
        printf '%s\t%s\n' "${qid}" "${dep}"
      done
    done < <(grep -E '(^|>)[[:space:]]*Depends-on:' "${design}" || true)

    # depends_on list in the spec-meta JSON block (HTML only)
    if [[ "${design}" == *.html ]]; then
      while IFS= read -r dep; do
        [[ -z "${dep}" ]] && continue
        printf '%s\t%s\n' "${qid}" "${dep}"
      done < <(python3 - "${design}" <<'PY'
import json, re, sys
text = open(sys.argv[1], encoding="utf-8").read()
m = re.search(r"<script[^>]*id=[\"']spec-meta[\"'][^>]*>(.*?)</script>", text, re.S)
if m:
    try:
        for d in json.loads(m.group(1)).get("depends_on", []) or []:
            print(d)
    except (json.JSONDecodeError, AttributeError):
        pass
PY
)
    fi

    # main-* references (either format)
    if grep -Eq '(docs/)?main-[a-z-]+\.(md|html)' "${design}"; then
      printf '%s\tMAIN\n' "${qid}"
    fi
  done
done
