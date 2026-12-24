#!/usr/bin/env bash
# RLT-CERT-001A replay. Calls git, lake, lean, cargo, python3 and sha256sum. Calls no model.
#   ./replay.sh            run every stage in order
#   ./replay.sh deps build run the named stages
# WORK   working directory (default: ./rlt-cert-001a-work). About 11 GB, plus 4 GB for the toolchain and the Mathlib cache.
# OUT    results directory (default: $WORK/results)
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="${WORK:-$PWD/rlt-cert-001a-work}"; mkdir -p "$WORK"; WORK="$(cd "$WORK" && pwd)"
OUT="${OUT:-$WORK/results}"; mkdir -p "$OUT/logs"; OUT="$(cd "$OUT" && pwd)"
BASE="$WORK/baseline"
REPO="${REPO:-https://github.com/thinkthoughts/lusterna}"
COMMIT=35025ba5f00e580cb42335e55ac896d3a58f6d4d
TV="$BASE/examples/toyvault_lusterna"; LEAN="$TV/lusterna/lean"
TOOLS="$HERE/tools"
export PATH="${ELAN_HOME:-$HOME/.elan}/bin:$HOME/.cargo/bin:$PATH"
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN CLAUDE_CODE_OAUTH_TOKEN OPENAI_API_KEY RUST_LOG

# step ID LIMIT_MINUTES DIR COMMAND...: logs output, exit status and duration.
step() {
  local id="$1" lim="$2" dir="$3"; shift 3
  local t0; t0=$(date +%s)
  echo ">> $id: $*"
  (cd "$dir" && timeout "${lim}m" "$@") >"$OUT/logs/$id.log" 2>&1; local rc=$?
  local line; line="$(printf '%s\t%s\t%s\t%s' "$id" "$rc" "$(( $(date +%s) - t0 ))" "$*")"
  { [ -f "$OUT/commands.tsv" ] && grep -v -P "^$id\t" "$OUT/commands.tsv"; echo "$line"; } >"$OUT/commands.tsv.new"
  mv "$OUT/commands.tsv.new" "$OUT/commands.tsv"
  echo "   exit $rc"
  return $rc
}

s_setup() {
  command -v elan >/dev/null || { echo "elan is required: https://github.com/leanprover/elan" >&2; exit 2; }
  { date -u +%FT%TZ; uname -srm; grep PRETTY_NAME /etc/os-release; nproc; grep MemTotal /proc/meminfo
    df -h "$WORK" | tail -1; git --version; python3 --version; elan --version; rustc --version; cargo --version
  } >"$OUT/environment.txt" 2>&1
  if [ ! -d "$BASE/.git" ]; then
    step a01-clone 30 "$WORK" git clone "$REPO" baseline || return 1
  fi
  step a01-checkout 5 "$BASE" git checkout --detach "$COMMIT" || return 1
  step a01-status-before 5 "$BASE" git status --porcelain
  step a01-submodules 30 "$BASE" git submodule update --init || return 1
  step a01-toolchain 15 "$LEAN" lean --version
  python3 -B -I "$TOOLS/pins.py" "$BASE" before >"$OUT/pins-before.json"
}

s_deps() {
  step dep-mathlib-cache 180 "$BASE/deps/aeneas/backends/lean" lake exe cache get || return 1
  # --no-cache: Aeneas prefers a prebuilt release archive; this builds it from source.
  step dep-libraries 180 "$LEAN" lake build --no-cache LusternaLib LusternaSpec
}

s_build() {
  rm -rf "$LEAN/.lake/build"
  step a02-extraction 60 "$LEAN" lake build --no-cache Extraction
  step a02-spec 60 "$LEAN" lake build --no-cache Spec
  if unshare -rn true 2>/dev/null; then
    rm -rf "$LEAN/.lake/build"
    step a02-offline-probe 1 "$LEAN" unshare -rn curl -sS -m 5 https://github.com
    step a02-offline-extraction 60 "$LEAN" unshare -rn lake build --no-cache Extraction
    step a02-offline-spec 60 "$LEAN" unshare -rn lake build --no-cache Spec
  else
    echo "unshare -rn refused" >"$OUT/logs/a02-offline-unsupported.log"
  fi
}

s_audit() {
  step a03-audit 60 "$LEAN" lake env lean "$TOOLS/Audit.lean"
  step a03-upstream-check 30 "$LEAN" lake env lean "$TOOLS/UpstreamCheck.lean"
  step a03-collector-diagnosis 30 "$LEAN" lake env lean "$TOOLS/CollectorDiagnosis.lean"
  if [ -x "$(cd "$LEAN" && lean --print-prefix)/bin/leanchecker" ]; then
    local mods; mods=$(cd "$LEAN" && find Extraction Spec -name '*.lean' ! -name '*_Template.lean' | sort | sed 's/\.lean$//; s,/,.,g')
    # One module per process: given several, leanchecker 4.36.0 replays them concurrently and crashed (ATTEMPTS.md).
    # shellcheck disable=SC2086
    step a03-leanchecker 60 "$LEAN" bash -c 'for m; do lake env leanchecker "$m" || exit; echo "replayed $m"; done' _ $mods
  fi
}

s_refute() {
  step a04-lean 30 "$LEAN" lake env lean "$TOOLS/Refutation.lean"
  local c f
  for c in toyvault toyvault_lusterna; do
    rm -rf "$WORK/rust/$c"; mkdir -p "$WORK/rust"; cp -R "$BASE/examples/$c" "$WORK/rust/$c"
    mkdir -p "$WORK/rust/$c/examples"; cp "$TOOLS/witness/rlt_witness.rs" "$WORK/rust/$c/examples/"
    step "a04-fetch-$c" 30 "$WORK/rust/$c" cargo fetch --locked
    step "a04-rust-$c" 30 "$WORK/rust/$c" cargo run --locked --offline --example rlt_witness
  done
  step a04-rust-toyvault_lusterna-feature 30 "$WORK/rust/toyvault_lusterna" cargo run --locked --offline --features lusterna --example rlt_witness
  step a04-equivalence-tests 30 "$WORK/rust/toyvault_lusterna" cargo test --locked --offline --lib
}

# Compiled negative controls, each in its own copy of the Lean project beside the same dependencies.
s_controls() {
  local id
  for id in PC1 NC2 NC3 NC4; do
    local d="$WORK/controls/$id"; rm -rf "$d"; mkdir -p "$d/examples/toyvault_lusterna/lusterna"
    ln -s "$BASE/deps" "$d/deps"; cp -R "$BASE/lusterna-lib" "$BASE/lusterna-spec" "$d/"
    cp -R "$LEAN" "$d/examples/toyvault_lusterna/lusterna/lean"
    local l="$d/examples/toyvault_lusterna/lusterna/lean"
    python3 -B -I "$TOOLS/mutate.py" "$id" "$l" || return 1
    step "a06-$id-build" 60 "$l" lake build --no-cache Spec
    step "a06-$id-audit" 60 "$l" lake env lean "$TOOLS/Audit.lean"
  done
}

s_evaluate() {
  rm -f "$OUT"/RESULTS.* "$OUT/MANIFEST.json"
  python3 -B -I "$TOOLS/pins.py" "$BASE" after >"$OUT/pins-after.json"
  python3 -B -I "$TOOLS/evaluate.py" "$BASE" "$OUT" "$HERE"
}

stages=("$@"); [ $# -eq 0 ] && stages=(setup deps build audit refute controls evaluate)
for s in "${stages[@]}"; do "s_$s" || echo "stage $s stopped with a failure; see $OUT/logs"; done
