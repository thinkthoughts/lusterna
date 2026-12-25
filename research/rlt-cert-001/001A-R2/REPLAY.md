# RLT-CERT-001A-R2 — independent replay

Evidence commit: `f796d0a622ccceb24353edfbc6b9b7e292bd31a4`
SHA-256 of `developer/MANIFEST.json`: `5a1cf5323b8d464910ab30a1dfda33ec09a831f4184c4de89ae437cd592dc713`

```bash
git clone https://github.com/thinkthoughts/lusterna rlt-cert-001a-r2 && cd rlt-cert-001a-r2 && git checkout --detach f796d0a622ccceb24353edfbc6b9b7e292bd31a4 && echo "5a1cf5323b8d464910ab30a1dfda33ec09a831f4184c4de89ae437cd592dc713  research/rlt-cert-001/001A-R2/developer/MANIFEST.json" | sha256sum -c && WORK="$HOME/rlt-cert-001a-r2-work" ./research/rlt-cert-001/001A-R2/replay.sh > "$HOME/rlt-cert-001a-r2-console.txt" 2>&1; echo "exit $?"; cat "$HOME/rlt-cert-001a-r2-console.txt"
```

Needs Linux, `git` and `python3` 3.10 or later. About 60 MB of disk and under a minute. No Lean, no credential, no model. An ordinary user account is enough. `WORK` must be new or empty.

**Expected:** `exit 0`, `R2 verdict: PASS   (001A stays FAIL)`, and

```
comparison with the developer record: same cases, checks, impact and extras
```

T1 reads BLOCKED without the probe; it is supplementary. To include it, put `PROBE=1` before `WORK=`. That needs elan with Lean v4.36.0 and v4.38.0-rc2, about 7 GB.

Check S1 compares the heads of `main`, `rlt-cert-001`, `rlt-cert-001a` and `rlt-cert-001a-r1` with their values on 2026-12-25. If you have committed to one of them since, S1 reads FAIL and names the branch.

**For a stronger test**, add cases of your own: copy `001A/developer`, change it, and run

```bash
python3 -B -I research/rlt-cert-001/001A-R2/candidate/rlt_verdict.py RESULTS_DIR PROVE_JSON research/rlt-cert-001/001A-R2/candidate/registry_001a.json
```

where `PROVE_JSON` is `examples/toyvault_lusterna/lusterna/submissions/prove.json`. The untouched record gives 15 lines `COLLECTORS_DISAGREE`, `verdict: FAIL` and exit 1.
