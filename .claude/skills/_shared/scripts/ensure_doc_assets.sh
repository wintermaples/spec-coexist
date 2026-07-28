#!/usr/bin/env bash
# Usage: ensure_doc_assets.sh [--docs-root <dir>]
#
# Installs the shared spec assets (spec.css / spec.js) into <docs-root>/_assets/
# so that HTML spec documents can reference them relatively.
#
# - Missing file          -> copied from _shared/assets/  ("copied")
# - Present, older banner -> overwritten                  ("updated")
# - Present, same banner  -> left untouched               ("unchanged")
#
# Never touches any other file under _assets/. Exit 0 on success, 2 on IO error.
set -euo pipefail

DOCS_ROOT="docs"
if [[ "${1:-}" == "--docs-root" ]]; then
  DOCS_ROOT="${2:?--docs-root requires a directory}"
fi

SRC_DIR="$(cd "$(dirname "$0")/../assets" && pwd)"
DEST_DIR="${DOCS_ROOT}/_assets"

mkdir -p "${DEST_DIR}" || { echo "error: cannot create ${DEST_DIR}" >&2; exit 2; }

banner() {
  # First line carries the version banner, e.g. "/* spec-coexist assets v2.0.0 */"
  head -n 1 "$1" 2>/dev/null || true
}

for name in spec.css spec.js; do
  src="${SRC_DIR}/${name}"
  dest="${DEST_DIR}/${name}"
  [[ -f "${src}" ]] || { echo "error: missing source asset ${src}" >&2; exit 2; }

  if [[ ! -f "${dest}" ]]; then
    cp "${src}" "${dest}" || { echo "error: copy failed for ${name}" >&2; exit 2; }
    echo "copied ${dest}"
  elif [[ "$(banner "${src}")" != "$(banner "${dest}")" ]]; then
    cp "${src}" "${dest}" || { echo "error: update failed for ${name}" >&2; exit 2; }
    echo "updated ${dest}"
  else
    echo "unchanged ${dest}"
  fi
done
