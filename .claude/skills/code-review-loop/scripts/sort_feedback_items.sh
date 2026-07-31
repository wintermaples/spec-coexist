#!/usr/bin/env bash
# Usage: sort_feedback_items.sh <feedback-file>
# Classifies review feedback items by severity heuristics and prints them in
# implementation order: BLOCKING → SIMPLE → READABILITY → COMPLEX → OTHER,
# followed by DEFERRED (Minor/Nit/Suggestion — report only, do not implement).
set -euo pipefail

file="${1:?Usage: sort_feedback_items.sh <feedback-file>}"
[[ -f "$file" ]] || { echo "ERROR: file not found: $file" >&2; exit 1; }

declare -a blocking=() simple=() readability=() complex=() other=() deferred=()

BLOCKING_RE='(bug|security|crash|data.loss|broken|exploit|injection|overflow|null.deref|corrupt)'
DEFERRED_RE='(\[?(minor|nit|suggestion)\]?[[:space:]]*[:)]|\((minor|nit|suggestion)\)|^[[:space:]#*-]*(minor|nit|suggestion)\b)'
SIMPLE_RE='(typo|imports?([^a-z]|$)|whitespace|rename|obvious|formatting|unused.variable|missing.semicolon)'
READABILITY_RE='(readab|通読|可読性|定型句|boilerplate|bare.id|裸.?id|名称先行|long.sentence|文長|セル内|自己完結)'
COMPLEX_RE='(refactor|redesign|abstraction|architecture|logic|restructure|rewrite|decouple|extract)'

while IFS= read -r line || [[ -n "$line" ]]; do
  [[ -z "${line// }" ]] && continue
  lower="${line,,}"
  if   [[ "$lower" =~ $BLOCKING_RE    ]]; then blocking+=("$line")
  elif [[ "$lower" =~ $DEFERRED_RE    ]]; then deferred+=("$line")
  elif [[ "$lower" =~ $SIMPLE_RE      ]]; then simple+=("$line")
  elif [[ "$lower" =~ $READABILITY_RE ]]; then readability+=("$line")
  elif [[ "$lower" =~ $COMPLEX_RE     ]]; then complex+=("$line")
  else other+=("$line")
  fi
done < "$file"

print_group() {
  local label="$1"; shift
  local items=("$@")
  if [[ ${#items[@]} -gt 0 ]]; then
    echo "### $label"
    for item in "${items[@]}"; do echo "  - $item"; done
    echo
  fi
}

print_group "BLOCKING (implement first)"      "${blocking[@]+"${blocking[@]}"}"
print_group "SIMPLE (implement second)"       "${simple[@]+"${simple[@]}"}"
print_group "READABILITY (implement third)"   "${readability[@]+"${readability[@]}"}"
print_group "COMPLEX (implement fourth)"      "${complex[@]+"${complex[@]}"}"
print_group "OTHER (implement last)"          "${other[@]+"${other[@]}"}"
print_group "DEFERRED (report only — do not implement)" "${deferred[@]+"${deferred[@]}"}"
