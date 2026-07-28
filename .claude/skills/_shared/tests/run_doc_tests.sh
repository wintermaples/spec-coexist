#!/usr/bin/env bash
# run_doc_tests.sh — doc-tooling test suite for the spec-coexist skill suite.
#
# Exercises check_doc_links.py (Markdown + HTML), check_readability.py, and
# subsystem_deps.sh against the fixtures in tests/doc-links/, tests/readability/,
# and tests/subsystem-deps/. The anti-silent-pass regression (D7) is the heart
# of the suite: a checker that scans 0 files and exits 0 must never ship again.
#
# Exit codes: 0 all tests pass, 1 otherwise.

set -uo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
SCRIPTS="${HERE}/../scripts"
PASS=0
FAIL=0
ERRORS=()

pass() { PASS=$((PASS+1)); echo "  ✓ $1"; }
fail() { FAIL=$((FAIL+1)); ERRORS+=("$1"); echo "  ✗ $1"; }

# run_json <name> <expected-exit> <json-assert-python> <cmd...>
# Runs cmd, captures stdout as JSON, checks exit code and the python assertion
# (the parsed report is bound to `r`; the assertion must be an expression).
run_json() {
    local name="$1" expected_exit="$2" assertion="$3"
    shift 3
    local out rc
    out="$("$@" 2>/dev/null)"
    rc=$?
    if [[ "${rc}" -ne "${expected_exit}" ]]; then
        fail "${name}: exit ${rc}, expected ${expected_exit}"
        return
    fi
    if REPORT="${out}" ASSERT="${assertion}" python3 - <<'PY'
import json, os, sys
r = json.loads(os.environ["REPORT"])
sys.exit(0 if eval(os.environ["ASSERT"]) else 1)
PY
    then
        pass "${name}"
    else
        fail "${name}: JSON assertion failed: ${assertion}"
    fi
}

echo "--- Doc link checker: legacy Markdown fixtures ---"

run_json "D1: good md tree passes and scans files" 0 \
    "r['files_scanned'] > 0 and not r['errors']" \
    python3 "${SCRIPTS}/check_doc_links.py" --root "${HERE}/doc-links/good" --json

run_json "D2: broken md tree reports MISSING + BAD_ANCHOR" 1 \
    "{'MISSING','BAD_ANCHOR'} <= {e['kind'] for e in r['errors']}" \
    python3 "${SCRIPTS}/check_doc_links.py" --root "${HERE}/doc-links/broken" --include-fixtures --json

run_json "D3: cycle fixture reports CYCLE" 1 \
    "'CYCLE' in {e['kind'] for e in r['errors']}" \
    python3 "${SCRIPTS}/check_doc_links.py" --root "${HERE}/doc-links/cycle" --include-fixtures --json

echo ""
echo "--- Doc link checker: HTML fixtures ---"

run_json "D4: good html tree passes; template file skipped" 0 \
    "r['files_scanned_html'] >= 2 and not r['errors']" \
    python3 "${SCRIPTS}/check_doc_links.py" --root "${HERE}/doc-links/html-good" --json

run_json "D5: broken html tree reports every error class" 1 \
    "{'MISSING','BAD_ANCHOR','DUPLICATE_ANCHOR','ASSET_MISSING','FRONTMATTER'} <= {e['kind'] for e in r['errors']}" \
    python3 "${SCRIPTS}/check_doc_links.py" --root "${HERE}/doc-links/html-broken" --include-fixtures --json

run_json "D6: mixed md<->html cross-links resolve" 0 \
    "r['files_scanned_md'] >= 1 and r['files_scanned_html'] >= 1 and not r['errors']" \
    python3 "${SCRIPTS}/check_doc_links.py" --root "${HERE}/doc-links/html-mixed" --json

echo ""
echo "--- Anti-silent-pass regression ---"

run_json "D7a: all-HTML tree scans > 0 files (the original hole)" 0 \
    "r['files_scanned'] > 0" \
    python3 "${SCRIPTS}/check_doc_links.py" --root "${HERE}/doc-links/html-good" --json

EMPTY_DIR="$(mktemp -d)"
run_json "D7b: empty tree emits NO_DOCS_SCANNED warning" 0 \
    "'NO_DOCS_SCANNED' in {w['kind'] for w in r['warnings']}" \
    python3 "${SCRIPTS}/check_doc_links.py" --root "${EMPTY_DIR}" --json
rmdir "${EMPTY_DIR}" 2>/dev/null || true

echo ""
echo "--- Readability checker ---"

run_json "D8: good doc passes with no findings" 0 \
    "not r['errors'] and not r['warnings']" \
    python3 "${SCRIPTS}/check_readability.py" --root "${HERE}/readability/good" --json

run_json "D9: bad docs trigger every finding kind" 1 \
    "{'BARE_ID','BANNED_PHRASE','META_VERSION_MISMATCH','PLACEHOLDER'} <= {e['kind'] for e in r['errors']} and {'LONG_SENTENCE','LONG_CELL','DISCOURAGED_PHRASE','NO_REVISION_HISTORY'} <= {w['kind'] for w in r['warnings']}" \
    python3 "${SCRIPTS}/check_readability.py" --root "${HERE}/readability/bad" --include-fixtures --json

run_json "D10: legacy md gets the text-level subset + LEGACY_MD notice" 0 \
    "'LEGACY_MD' in {i['kind'] for i in r['info']}" \
    python3 "${SCRIPTS}/check_readability.py" --root "${HERE}/doc-links/good" --json

echo ""
echo "--- Scan scope: user docs under docs/ are never scanned ---"

run_json "D12a: link checker ignores out-of-scope user docs" 0 \
    "r['files_scanned'] == 1 and not r['errors'] and not r['warnings']" \
    python3 "${SCRIPTS}/check_doc_links.py" --root "${HERE}/doc-links/scope" --json

run_json "D12b: readability checker ignores out-of-scope user docs" 0 \
    "r['files_scanned'] == 1 and not r['errors'] and not r['warnings']" \
    python3 "${SCRIPTS}/check_readability.py" --root "${HERE}/doc-links/scope" --json

echo ""
echo "--- subsystem_deps.sh: HTML design docs ---"

DEPS_OUT="$(ROOT="${HERE}/subsystem-deps" bash "${SCRIPTS}/subsystem_deps.sh" 2>/dev/null | sort -u)"
expect_edge() {
    local name="$1" edge="$2"
    if grep -qF "${edge}" <<<"${DEPS_OUT}"; then
        pass "${name}"
    else
        fail "${name}: edge '${edge}' not found in output: $(tr '\n' ' ' <<<"${DEPS_OUT}")"
    fi
}
expect_edge "D11a: Depends-on line in HTML <p>"        "$(printf '001_alpha\t002_beta')"
expect_edge "D11b: depends_on in spec-meta JSON"       "$(printf '001_alpha\t003_gamma')"
expect_edge "D11c: main-* mention produces MAIN edge"  "$(printf '001_alpha\tMAIN')"

echo ""
echo "═══════════════════════════════════════"
TOTAL=$((PASS + FAIL))
echo "Doc tooling tests: ${PASS}/${TOTAL} passed, ${FAIL} failed"

if [[ ${FAIL} -gt 0 ]]; then
    echo ""
    echo "Failed tests:"
    for err in "${ERRORS[@]}"; do
        echo "  - ${err}"
    done
    exit 1
fi

echo "All doc tooling tests PASSED"
exit 0
