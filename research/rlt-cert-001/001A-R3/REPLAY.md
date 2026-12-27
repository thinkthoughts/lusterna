# RLT-CERT-001A-R3 — independent replay

Evidence commit: `d541c6feefbfeec89bca3c071fbe1278338a3ce4`
SHA-256 of `developer/MANIFEST.json`: `24d9d8c853a62fadbdcfcd3a3f3a358eef130420a31139f514347a32616939b7` (43 files)

```bash
git clone https://github.com/thinkthoughts/lusterna rlt-cert-001a-r3 && cd rlt-cert-001a-r3 && git checkout --detach d541c6feefbfeec89bca3c071fbe1278338a3ce4 && echo "24d9d8c853a62fadbdcfcd3a3f3a358eef130420a31139f514347a32616939b7  research/rlt-cert-001/001A-R3/developer/MANIFEST.json" | sha256sum -c && WORK="$HOME/rlt-cert-001a-r3-work" ./research/rlt-cert-001/001A-R3/replay.sh > "$HOME/rlt-cert-001a-r3-console.txt" 2>&1; echo "exit $?"; cat "$HOME/rlt-cert-001a-r3-console.txt"
```

Needs Linux, `git` and `python3` 3.10 or later. About 850 MB of disk, most of it temporary case copies in `WORK/work`, and about half a minute to two minutes. No Lean, no checker, no credential, no model. An ordinary user account is enough. `WORK` must be new or empty.

**Expected:** `exit 0`, `R3 verdict: PASS   (001A stays FAIL)`, nine checks PASS, and

```
comparison with the developer record: same checks, cases, reproduction, regression, weakenings and extras
```

The manifest digest of your run differs from the developer's, because environment, paths and logs differ.

## Archive for review

```bash
cd "$HOME" && tar czf rlt-cert-001a-r3-vps-evidence.tar.gz rlt-cert-001a-r3-console.txt -C rlt-cert-001a-r3-work environment.txt results && sha256sum rlt-cert-001a-r3-vps-evidence.tar.gz rlt-cert-001a-r3-work/results/MANIFEST.json
```

## What a replay shows, and what it does not

It shows that the published code gives the published result on your machine. Cases and candidate have one author, so cases of your own test more. Useful places to attack: a receipt that is wrong in a way the 18 binding cases leave out, a rejection message in an unregistered form, an export whose target differs only in what it depends on.

```bash
python3 -B -I research/rlt-cert-001/001A-R3/candidate/rlt_verdict3.py RESULTS_DIR PROVE_JSON research/rlt-cert-001/001A-R3/candidate/registry_001a.json RUN_ID --receipt-sha256 … --manifest-sha256 … --study … --baseline …
```

A missing digest gives BLOCKED or INCONCLUSIVE, never PASS.
