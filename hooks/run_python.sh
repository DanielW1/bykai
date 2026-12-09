#!/bin/sh
# bykai hook launcher: runs a Python 3.9+ script with whichever interpreter exists.
# Tries `python3`, then `python`, then the Windows launcher `py -3`; each candidate
# must really be Python 3.9+ (this also skips the Microsoft Store `python3` alias).
# Usage: sh run_python.sh <script.py> [args...]   — stdin and the exit code pass through.
#
# No interpreter found: the hook cannot judge the call. To avoid locking up every
# session it allows the call (exit 0) — except for the isolated test agents while
# test isolation is active, which are refused (exit 2): isolation fails closed.

PROBE='import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)'

for candidate in python3 python "py -3"; do
    # shellcheck disable=SC2086  # "py -3" must split into command + argument
    if $candidate -c "$PROBE" >/dev/null 2>&1; then
        exec $candidate "$@"
    fi
done

input=$(cat)

marker_found=""
dir=${CLAUDE_PROJECT_DIR:-$(pwd)}
while :; do
    if [ -f "$dir/.bykai/test-isolation.json" ]; then marker_found=1; break; fi
    parent=$(dirname "$dir")
    [ "$parent" = "$dir" ] && break
    dir=$parent
done

if [ -n "$marker_found" ] && printf '%s' "$input" | grep -Eq '"agent_type"[[:space:]]*:[[:space:]]*"[^"]*(contract-test-writer|e2e-test-writer)"'; then
    echo "bykai: test isolation is active but no Python 3.9+ interpreter was found (tried python3, python, py -3), so the isolation hook cannot check this call and refuses it. Install Python 3 and make one of these commands available." >&2
    exit 2
fi

echo "bykai: no Python 3.9+ interpreter found (tried python3, python, py -3); hook skipped." >&2
exit 0
