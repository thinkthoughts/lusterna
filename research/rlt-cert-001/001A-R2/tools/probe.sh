#!/usr/bin/env bash
# T1, supplementary: checker command lines on exports without content. ./probe.sh WORK OUT FIXTURE_DIR
set -uo pipefail
W="$1/probe"; O="$2/probe.tsv"; mkdir -p "$W" "$2/logs"; cp "$3/Def.lean" "$W/"; cd "$W" || exit 1
V1=leanprover/lean4:v4.36.0; : >"$O"
lean "+$V1" -o Def.olean Def.lean && PATH="$(lean "+$V1" --print-prefix)/bin:$PATH" LEAN_PATH=. leanexport Def -- t15 >full.ndjson || exit 1
: >empty.ndjson; head -n 1 full.ndjson >header.ndjson
head -c "$(( $(wc -c <full.ndjson) / 2 ))" full.ndjson >half.ndjson
head -n "$(( $(wc -l <full.ndjson) / 2 ))" full.ndjson >half-lines.ndjson
for v in v4.36.0 v4.38.0-rc2; do
  P="$(lean "+leanprover/lean4:$v" --print-prefix)/bin"
  for f in full empty header half half-lines; do
    PATH="$P:$PATH" timeout 300 "$P/leanchecker" --from-export "$W/$f.ndjson" >"$2/logs/T1-leanchecker-$v-$f.log" 2>&1; printf 'leanchecker\t%s\t%s\t%s\n' "$v" "$f" $? >>"$O"
    if [ -x "$P/nanoda_bin" ]; then
      printf '{"export_file_path":"%s","use_stdin":false,"permitted_axioms":["propext","Classical.choice","Quot.sound"],"unpermitted_axiom_hard_error":true,"nat_extension":true,"string_extension":true,"print_success_message":true}' "$W/$f.ndjson" >"$f.json"
      timeout 300 "$P/nanoda_bin" "$f.json" >"$2/logs/T1-nanoda-$v-$f.log" 2>&1; printf 'nanoda\t%s\t%s\t%s\n' "$v" "$f" $? >>"$O"
    else printf 'nanoda\t%s\t%s\tUNSUPPORTED\n' "$v" "$f" >>"$O"; fi
  done
done
