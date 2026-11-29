#!/usr/bin/env bash
# Run the cheap layers of the Expo test ladder and report each. Read-only except for the export dir.
# Usage: verify.sh [PROJECT_DIR] [--skip-export] [--help]
# Env:   EXPO_CMD  Expo CLI runner (default: npx --yes @expo/agent-cli@latest)
# Exit:  0 all run layers passed, 1 a layer failed, 2 not an Expo project.
set -u
case "${1:-}" in -h|--help) sed -n '2,5p' "$0"; exit 0;; esac
DIR="${1:-.}"; SKIP_EXPORT=0
[ "${2:-}" = "--skip-export" ] && SKIP_EXPORT=1
EXPO_CMD="${EXPO_CMD:-npx --yes @expo/agent-cli@latest}"
cd "$DIR" 2>/dev/null || { echo "error: $DIR not found" >&2; exit 2; }
[ -f package.json ] && grep -q '"expo"' package.json || { echo "error: no expo dependency in package.json" >&2; exit 2; }

fail=0
run() { # name, command...
  local name="$1"; shift
  echo "== $name"
  if "$@"; then echo "PASS $name"; else echo "FAIL $name"; fail=1; fi
}

if [ -f tsconfig.json ]; then run "typecheck" npx tsc --noEmit; else echo "SKIP typecheck (no tsconfig.json)"; fi
run "expo-doctor" npx --yes expo-doctor@latest
if grep -q '"jest-expo"' package.json; then run "jest" npx jest --ci; else echo "SKIP jest (jest-expo not installed)"; fi
if [ "$SKIP_EXPORT" = 0 ]; then
  OUT="$(mktemp -d)"
  # shellcheck disable=SC2086
  run "bundle smoke (ios)" $EXPO_CMD export --platform ios --output-dir "$OUT/ios"
  rm -rf "$OUT"
else
  echo "SKIP bundle smoke (--skip-export)"
fi
if [ -d .maestro ] || [ -d flows ]; then echo "NOTE maestro flows found: run 'maestro test <dir>' on a simulator or device (layer 5)"; fi
[ "$fail" = 0 ] && echo "Summary: all run layers passed" || echo "Summary: at least one layer failed"
exit $fail
