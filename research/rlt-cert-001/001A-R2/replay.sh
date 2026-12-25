#!/usr/bin/env bash
# RLT-CERT-001A-R2 replay. Needs git and python3 only. Calls no model, Lean or checker unless PROBE=1.
#   WORK   new, empty working directory (default ./rlt-cert-001a-r2-work)
#   PROBE=1  also run the supplementary checker probe T1 (needs elan, Lean v4.36.0 and v4.38.0-rc2)
# Exit status: 0 for PASS alone.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; export PYTHONDONTWRITEBYTECODE=1 PATH="${ELAN_HOME:-$HOME/.elan}/bin:$PATH"
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN CLAUDE_CODE_OAUTH_TOKEN OPENAI_API_KEY CERTORAKEY
WORK="${WORK:-$PWD/rlt-cert-001a-r2-work}"; mkdir -p "$WORK"; WORK="$(cd "$WORK" && pwd)"
[ -z "$(ls -A "$WORK")" ] || { echo "WORK is not empty: $WORK" >&2; exit 64; }
OUT="$WORK/results"; mkdir -p "$OUT/logs"
{ date -u +%FT%TZ; uname -srm; python3 --version; git --version; } >"$OUT/environment.txt"
git clone -q https://github.com/thinkthoughts/lusterna "$WORK/baseline" && git -C "$WORK/baseline" checkout -q --detach 35025ba5f00e580cb42335e55ac896d3a58f6d4d || { echo "BLOCKED: baseline unavailable" >&2; exit 2; }
python3 -B -I "$HERE/tools/build_registry.py" | cmp - "$HERE/candidate/registry_001a.json" || { echo "FAIL: registry differs from the sealed 001A record" >&2; exit 1; }
python3 -B -I "$HERE/tools/run_cases.py" "$WORK/baseline" "$WORK/cases" "$OUT" || { echo "FAIL: the case runner stopped" >&2; exit 1; }
if [ "${PROBE:-0}" = 1 ]; then bash "$HERE/tools/probe.sh" "$WORK" "$OUT" "$HERE/../001A-R1/reproduction" || echo "T1 probe stopped" >&2; fi
python3 -B -I "$HERE/tools/evaluate.py" "$WORK/baseline" "$OUT"
