#!/usr/bin/env bash
# scripts/check_doc_consistency.sh — documentation drift detector.
#
# Three checks, each independent of the others:
#   1. Documented theorem/lemma counts match source (via generate_inventory.py --check).
#   2. Known-wrong counts corrected by the 2026-11-29 documentation remediation
#      have not regressed back into any live (non-historical) document.
#   3. Relative Markdown links inside this repository's own tracked .md files
#      resolve to a file that actually exists.
#
# Exit code is nonzero if any check fails. Intended for a pre-commit hook or a
# future CI workflow (not added by this pass — see
# audit/documentation/ENGINEERING_FOLLOWUP.md); safe to run manually at any time.
set -uo pipefail
cd "$(dirname "$0")/.."
fail=0

echo "== Check 1: generated theorem/axiom inventory is current =="
if ! python3 scripts/generate_inventory.py --check; then
  fail=1
fi
echo

echo "== Check 2: known-corrected counts have not regressed =="
# audit/documentation/ and docs/laps/ historical reports correctly discuss the
# old "40"/"31"/"21" figures as *findings about the past* — excluded here.
# Live/current documents should never reassert them.
regressions=0
check_absent() {
  local pattern="$1" label="$2"
  local hits
  hits=$(grep -rln -E "$pattern" --include="*.md" . \
    | grep -v '^\./\.lake' \
    | grep -v '^\./audit/documentation/' \
    | grep -v '^\./docs/laps/' \
    | grep -v '^\./audit/ADVERSARIAL_LEAN_AUDIT\.md$' \
    || true)
  if [ -n "$hits" ]; then
    echo "REGRESSION: $label found in:" >&2
    echo "$hits" | sed 's/^/  /' >&2
    regressions=1
  fi
}
check_absent "40 mutation|40 explicit mutation|[Ff]orty mutation" "the corrected '40 mutation-test theorems' miscount"
check_absent "21 public theorem" "the corrected 'openlensio_semantics 21 theorems' miscount"
if [ "$regressions" != "0" ]; then
  fail=1
else
  echo "OK: no regressions of previously-corrected counts."
fi
echo

echo "== Check 3: relative Markdown links resolve =="
broken=0
while IFS= read -r -d '' mdfile; do
  dir=$(dirname "$mdfile")
  # Extract (link) targets from [text](link) syntax; skip http(s)/mailto/anchors-only.
  while IFS= read -r link; do
    [ -z "$link" ] && continue
    case "$link" in
      http://*|https://*|mailto:*|\#*) continue ;;
    esac
    target="${link%%#*}"
    [ -z "$target" ] && continue
    resolved="$dir/$target"
    if [ ! -e "$resolved" ]; then
      echo "BROKEN LINK: $mdfile -> $link" >&2
      broken=1
    fi
  done < <(grep -oE '\]\([^)]+\)' "$mdfile" | sed -E 's/^\]\((.*)\)$/\1/')
done < <(find . -name "*.md" -not -path "./.lake/*" -print0)
if [ "$broken" != "0" ]; then
  fail=1
else
  echo "OK: all relative Markdown links resolve."
fi

exit $fail
