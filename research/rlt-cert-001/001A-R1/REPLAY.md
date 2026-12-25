# RLT-CERT-001A-R1 — independent replay

Evidence commit: `d55e9856635b625cd77d9a325881ec5105d61a67`

Unpack the private annex to `~/rlt-cert-001a-r1-annex` first (`ANNEX.md` and `gen.py`; the reviewer has it). Then:

```bash
git clone https://github.com/thinkthoughts/lusterna rlt-cert-001a-r1 && cd rlt-cert-001a-r1 && git checkout --detach d55e9856635b625cd77d9a325881ec5105d61a67 && python3 -B -I research/rlt-cert-001/001A-R1/tools/verify.py research/rlt-cert-001/001A-R1/developer && ANNEX="$HOME/rlt-cert-001a-r1-annex" WORK="$HOME/rlt-cert-001a-r1-work" ./research/rlt-cert-001/001A-R1/replay.sh 2>&1 | tee "$HOME/rlt-cert-001a-r1-console.txt"
```

**To save about 8 GB and 11 minutes**, reuse the finished 001A work directory by adding `BASE_WORK="$HOME/rlt-cert-001a-work"` before `WORK=`. Its commit, tree and clean state are checked. Without the variable, the baseline is built again.

The replay calls no model and unsets model API keys. It writes only under `$WORK` (and `$BASE_WORK`), the clone, and the usual elan, Mathlib and Cargo caches.

## Resources

| | Fresh | Reusing the 001A work directory |
|---|---|---|
| Work directory | 8.3 GB | 0.5 GB |
| Lean v4.36.0 toolchain and Mathlib cache | 3.6 GB | usually present |
| Lean v4.29.1, v4.37.1, v4.38.0-rc2 | 9.5 GB | 9.5 GB |
| Time on two cores, downloads cached | 23 minutes | 12 minutes |

Memory: 8 GB was enough. Needs x86-64 Linux, `git`, `curl`, `python3` 3.10 or later, elan, and Rust 1.89 or later.

The three extra toolchains serve only check R02.4 and can be removed afterwards with `elan toolchain uninstall leanprover/lean4:v4.29.1` and so on.

## What to expect

`R1 verdict: PASS   (001A stays FAIL)`, then `manifest: verifies`, then

```
comparison with the developer record: same verdicts, census, disagreements, checker outcomes and predictions
```

`stage crash ended with a nonzero status` is expected: that stage records the known `leanchecker` crash. Without the annex, R03.4 reads BLOCKED, the verdict is BLOCKED, and the comparison lists the differences.

Results are in `$WORK/results`. Stages can be run by name: `base original fixtures releases synthetic annex checkers crash evaluate`.

For the reproduction alone, see [`reproduction/README.md`](reproduction/README.md): three commands, a few seconds.
