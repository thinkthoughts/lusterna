#!/usr/bin/env bash
# RLT-CERT-001A-R3 replay. Needs git and python3 (3.10 or later). Calls no model, Lean or checker.
#   WORK   new, empty working directory (default ./rlt-cert-001a-r3-work)
# Exit status: 0 for PASS alone.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; export PYTHONDONTWRITEBYTECODE=1
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN CLAUDE_CODE_OAUTH_TOKEN OPENAI_API_KEY CERTORAKEY
WORK="${WORK:-$PWD/rlt-cert-001a-r3-work}"; mkdir -p "$WORK"; WORK="$(cd "$WORK" && pwd)"
[ -z "$(ls -A "$WORK")" ] || { echo "WORK is not empty: $WORK" >&2; exit 64; }
git clone -q https://github.com/thinkthoughts/lusterna "$WORK/baseline" && git -C "$WORK/baseline" checkout -q --detach 35025ba5f00e580cb42335e55ac896d3a58f6d4d || { echo "BLOCKED: baseline unavailable" >&2; exit 2; }
python3 -B -I "$HERE/tools/build_registry.py" | cmp - "$HERE/candidate/registry_001a.json" || { echo "FAIL: registry differs from R2's" >&2; exit 1; }
{ date -u +%FT%TZ; uname -srm; python3 --version; git --version; git -C "$HERE" rev-parse HEAD; } >"$WORK/environment.txt"
python3 -B -I "$HERE/tools/run.py" "$WORK/baseline" "$WORK/results" "$WORK/work" "$WORK/environment.txt"
