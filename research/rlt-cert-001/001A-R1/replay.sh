#!/usr/bin/env bash
# RLT-CERT-001A-R1 replay. Calls git, lake, lean, cargo, python3 and the checkers. Calls no model.
#   ./replay.sh            every stage in order
#   ./replay.sh NAME...    the named stages: base original fixtures releases synthetic annex checkers crash evaluate
# WORK   working directory (default ./rlt-cert-001a-r1-work)
# OUT    public results (default $WORK/results)
# BASE_WORK  a finished 001A work directory to reuse for its built baseline (default: build a new one in $WORK/001a)
# ANNEX  directory with the private annex (ANNEX.md, gen.py); without it R03.4 is BLOCKED
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; T="$HERE/tools"
WORK="${WORK:-$PWD/rlt-cert-001a-r1-work}"; mkdir -p "$WORK"; WORK="$(cd "$WORK" && pwd)"
OUT="${OUT:-$WORK/results}"; mkdir -p "$OUT/logs"; OUT="$(cd "$OUT" && pwd)"
BASE_WORK="${BASE_WORK:-$WORK/001a}"; BASE="$BASE_WORK/baseline"
LEAN="$BASE/examples/toyvault_lusterna/lusterna/lean"
FX="$WORK/fixtures"; EX="$WORK/exports"
export PATH="${ELAN_HOME:-$HOME/.elan}/bin:$HOME/.cargo/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN CLAUDE_CODE_OAUTH_TOKEN OPENAI_API_KEY LEAN_PATH
L436=leanprover/lean4:v4.36.0
OXI=906967a92fe89636fbf6c03b4baba748c0d30345

# step ID LIMIT_MINUTES DIR COMMAND...: standard output to ID.out, standard error to ID.err.
step() {
  local id="$1" lim="$2" dir="$3"; shift 3
  local t0 rc; t0=$(date +%s); echo ">> $id"
  (cd "$dir" && timeout "${lim}m" "$@") >"$OUT/logs/$id.out" 2>"$OUT/logs/$id.err"; rc=$?
  { [ -f "$OUT/commands.tsv" ] && grep -v -P "^$id\t" "$OUT/commands.tsv"; printf '%s\t%s\t%s\t%s\n' "$id" "$rc" "$(( $(date +%s) - t0 ))" "$*"; } >"$OUT/commands.new"
  mv "$OUT/commands.new" "$OUT/commands.tsv"; echo "   exit $rc"; return $rc
}

s_base() {
  { date -u +%FT%TZ; uname -srm; grep PRETTY_NAME /etc/os-release; nproc; grep MemTotal /proc/meminfo; df -h "$WORK" | tail -1
    python3 --version; elan --version; rustc --version; cargo --version; } >"$OUT/environment.txt" 2>&1
  if [ ! -f "$BASE_WORK/results/commands.tsv" ] || ! grep -q -P '^a02-spec\t0\t' "$BASE_WORK/results/commands.tsv"; then
    WORK="$BASE_WORK" OUT="$BASE_WORK/results" "$HERE/../001A/replay.sh" setup deps build || return 1
  fi
  step r01-toolchain 5 "$LEAN" bash -c 'lean --version; sha256sum "$(lean --print-prefix)/src/lean/Lean/Util/CollectAxioms.lean"' || return 1
  python3 -B -I "$HERE/../001A/tools/pins.py" "$BASE" r1 >"$OUT/pins.json"
}

s_original() {
  step r01-audit 60 "$LEAN" lake env lean "$HERE/../001A/tools/Audit.lean"
  { sed -n '/^import/p' "$HERE/../001A/tools/Audit.lean"; cat "$T/Lib.lean" "$T/Census.main.lean"; } >"$WORK/Census.lean"
  step r01-census 60 "$LEAN" lake env lean "$WORK/Census.lean"
}

# fixture ID TOOLCHAIN DIR: builds DIR/Def.lean and queries it from DIR/Use.lean.
fixture() {
  step "$1-def" 10 "$3" lean "+$2" -o Def.olean Def.lean && step "$1-use" 10 "$3" env LEAN_PATH=. lean "+$2" Use.lean
}
s_fixtures() {
  rm -rf "${WORK:?}/fixtures"; python3 -B -I "$T/fixtures.py" "$FX"; mkdir -p "$FX/again"; cp "$FX"/plain/*.lean "$FX/again/"
  step r02-local 10 "$FX/plain" lean "+$L436" Local.lean
  fixture r02-plain "$L436" "$FX/plain"
  sha256sum <"$FX/plain/Def.olean" >"$OUT/logs/r02-olean1.sha"
  fixture r02-again "$L436" "$FX/again"
  sha256sum <"$FX/again/Def.olean" >"$OUT/logs/r02-olean2.sha"
  fixture r02-module "$L436" "$FX/module"
  cat "$FX/sim/Def.lean" "$T/Lib.lean" "$T/Predict.main.lean" >"$FX/sim/Predict.lean"
  step r02-predict 10 "$FX/sim" lean "+$L436" Predict.lean
  { printf 'import Lean\nimport Def\n'; cat "$T/Lib.lean" "$T/StoredDump.main.lean"; } >"$FX/sim/Dump.lean"
  step r02-sim-def 10 "$FX/sim" lean "+$L436" -o Def.olean Def.lean
  step r02-stored 10 "$FX/sim" env LEAN_PATH=. lean "+$L436" Dump.lean
  python3 -B -I "$T/minimal.py" "$OUT/logs/r02-plain-use.out" "$FX/minimal"
  fixture r05-minimal "$L436" "$FX/minimal"
  step r05-minimal-local 10 "$FX/minimal" lean "+$L436" Local.lean
}

s_releases() {
  local v
  for v in v4.29.1 v4.36.0 v4.37.1 v4.38.0-rc2; do
    mkdir -p "$FX/$v"; cp "$FX/plain/Def.lean" "$FX/plain/Use.lean" "$FX/$v/"
    fixture "r02-release-$v" "leanprover/lean4:$v" "$FX/$v"
    step "r02-release-$v-version" 5 "$FX/$v" lean "+leanprover/lean4:$v" --version
  done
}

s_synthetic() {
  { printf 'import Lean\n'; cat "$FX/synth/Cases.lean" "$T/Lib.lean" "$T/Synth.main.lean"; } >"$FX/synth/Here.lean"
  { printf 'import Lean\nimport Cases\n'; cat "$T/Lib.lean" "$T/Synth.main.lean"; } >"$FX/synth/There.lean"
  step r03-dep 10 "$FX/synth" lean "+$L436" -o Dep.olean Dep.lean
  step r03-cases 10 "$FX/synth" env LEAN_PATH=. lean "+$L436" -o Cases.olean Cases.lean
  step r03-local 10 "$FX/synth" env LEAN_PATH=. lean "+$L436" Here.lean
  step r03-imported 10 "$FX/synth" env LEAN_PATH=. lean "+$L436" There.lean
}

# The annex output stays in $WORK/annex. Only counts reach the public results.
s_annex() {
  rm -f "$OUT/annex.json"
  if [ -z "${ANNEX:-}" ] || [ ! -f "$ANNEX/ANNEX.md" ]; then echo "annex absent: R03.4 is BLOCKED"; return 0; fi
  local k d
  for k in axiom sorry; do
    d="$WORK/annex/$k"; mkdir -p "$d"; python3 -B -I "$ANNEX/gen.py" "$k" "$d"
    (cd "$d" && lean "+$L436" Local.lean >local.out 2>&1; lean "+$L436" -o Def.olean Def.lean >def.out 2>&1; LEAN_PATH=. lean "+$L436" Use.lean >use.out 2>&1)
  done
  python3 -B -I "$T/annex.py" "$ANNEX" "$WORK/annex" >"$OUT/annex.json"
}

s_checkers() {
  mkdir -p "$EX"; local e names
  local M="Spec.ExactAccounting Spec.HoldersCanRedeem Spec.NoAssetsWithoutShares Spec.NoDilution Spec.VaultIsSolvent"
  names="$(python3 -B -I "$T/checks.py" names "$HERE")"
  # shellcheck disable=SC2046
  (cd "$LEAN" && LEAN_PATH="$FX/plain" "$(lean --print-prefix)/bin/leanexport" Def -- $(seq -f 't%g' 0 63) $(seq -f 'm%g' 0 63)) >"$EX/E1.ndjson" 2>"$OUT/logs/r04-export-E1.err"
  # shellcheck disable=SC2086
  (cd "$LEAN" && lake env leanexport $M -- $names) >"$EX/E2.ndjson" 2>"$OUT/logs/r04-export-E2.err"
  # shellcheck disable=SC2086
  (cd "$LEAN" && lake env leanexport $M -- Spec.NoAssetsWithoutShares.add_rewards_preserves) >"$EX/E3.ndjson" 2>"$OUT/logs/r04-export-E3.err"
  python3 -B -I "$T/checks.py" prepare "$EX" >"$OUT/exports.json" || return 1
  if [ ! -d "$WORK/oxilean/.git" ]; then step r04-oxilean-clone 20 "$WORK" git clone https://github.com/cool-japan/oxilean oxilean; fi
  step r04-oxilean-checkout 5 "$WORK/oxilean" git checkout --detach "$OXI"
  cp "$T/oxilean-Cargo.lock" "$WORK/oxilean/Cargo.lock"
  step r04-oxilean-build 60 "$WORK/oxilean" cargo build --locked --release -p oxilean-verify
  # E0 is an empty file: an unregistered probe for vacuous acceptance.
  for e in E1 E2 E3 E4 E0; do
    step "r04-lean-$e" 30 "$LEAN" lake env leanchecker --from-export "$EX/$e.ndjson"
    step "r04-nanoda-$e" 30 "$LEAN" lake env nanoda_bin "$EX/$e.json"
    step "r04-oxilean-$e" 30 "$EX" "$WORK/oxilean/target/release/oxilean-verify" --limits corpus --json "$OUT/logs/r04-oxilean-$e.json" "$EX/$e.ndjson"
  done
}

s_crash() {
  local all i n
  all=$(cd "$LEAN" && find Extraction Spec -name '*.lean' ! -name '*_Template.lean' | sort | sed 's/\.lean$//; s,/,.,g')
  for n in 1 2 13; do for i in 1 2 3 4 5; do
    # shellcheck disable=SC2046
    step "r04-multi-$n-$i" 10 "$LEAN" lake env leanchecker $(echo "$all" | head -n "$n")
  done; done
  # Unregistered probe: the same two modules with one worker thread.
  # shellcheck disable=SC2046
  step r04-multi-2-single-thread 10 "$LEAN" env LEAN_NUM_THREADS=1 lake env leanchecker $(echo "$all" | head -n 2)
}

s_evaluate() {
  rm -f "$OUT"/RESULTS.* "$OUT/MANIFEST.json"; mkdir -p "$OUT/reproduction"
  cp "$FX"/minimal/*.lean "$OUT/reproduction/"
  python3 -B -I "$HERE/../001A/tools/pins.py" "$BASE" after >"$OUT/pins-after.json"
  python3 -B -I "$T/evaluate.py" "$OUT" "$HERE"
}

stages=("$@"); [ $# -eq 0 ] && stages=(base original fixtures releases synthetic annex checkers crash evaluate)
for s in "${stages[@]}"; do "s_$s" || echo "stage $s ended with a nonzero status"; done
