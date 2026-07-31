#!/usr/bin/env bash
# evidence_enabled.sh — report whether evidence recording is opted in.
#
# Evidence recording is OPT-IN (off by default). It is active when either:
#   - the environment variable SPEC_COEXIST_EVIDENCE is set to "on", or
#   - the marker file .spec-coexist/evidence-enabled exists at the repo root.
# SPEC_COEXIST_EVIDENCE=off disables it even when the marker file exists.
#
# Policy: _shared/references/evidence-optin.md
#
# Exit codes:
#   0  evidence recording enabled
#   1  evidence recording disabled
set -euo pipefail

case "${SPEC_COEXIST_EVIDENCE:-}" in
    on)  exit 0 ;;
    off) exit 1 ;;
esac

if REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null)"; then
    :
else
    REPO_ROOT="$(pwd)"
fi

[[ -f "${REPO_ROOT}/.spec-coexist/evidence-enabled" ]]
