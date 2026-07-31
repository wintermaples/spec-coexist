#!/usr/bin/env bash
# check_readability.sh — thin wrapper around check_readability.py
# Usage: check_readability.sh [--root docs] [--strict] [--json] [--config FILE]
#                              [--changed-only] [--base REF]
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
exec python3 "$here/check_readability.py" "$@"
