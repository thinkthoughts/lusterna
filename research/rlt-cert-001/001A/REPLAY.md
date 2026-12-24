# RLT-CERT-001A — independent replay

Evidence commit: `284fac59607defc373b792fe1b4715c21fc69324`

```bash
git clone https://github.com/thinkthoughts/lusterna rlt-cert-001a && cd rlt-cert-001a && git checkout --detach 284fac59607defc373b792fe1b4715c21fc69324 && python3 -B -I research/rlt-cert-001/001A/tools/record.py research/rlt-cert-001/001A/developer && WORK="$HOME/rlt-cert-001a-work" ./research/rlt-cert-001/001A/replay.sh 2>&1 | tee "$HOME/rlt-cert-001a-console.txt"
```

The command verifies the developer manifest, then runs A01 to A06 from a new clone of the baseline. It calls no model and unsets model API keys. It writes only under `$WORK`, the clone, and the usual elan, Mathlib and Cargo caches.

**Needs:** x86-64 Linux, `git`, `curl`, `python3` 3.10 or later, [elan](https://github.com/leanprover/elan), and Rust with `cargo`. Free disk: about 15 GB. Memory: 8 GB was enough. The developer run took about 15 minutes on two cores with downloads already cached.

**Network isolation:** A02.4 uses `unshare -rn`. Some hosts, Ubuntu 24.04 among them, refuse it to ordinary users; the check then reads UNSUPPORTED. Running as root avoids that.

## What to expect

A faithful replay ends with run verdict **FAIL**, because A03.3 fails, and with this line:

```
comparison with the developer record: same verdicts, obligations and axiom sets
```

Results are in `$WORK/results`: `RESULTS.md`, `RESULTS.json`, `logs/` and a sealed `MANIFEST.json`. The reviewer's checks are evaluated before the comparison is made.

If a stage stops, rerun it by name, for example `WORK="$HOME/rlt-cert-001a-work" ./research/rlt-cert-001/001A/replay.sh deps build`. Stages in order: `setup deps build audit refute controls evaluate`.

## The reviewer's decision

1. Does the replay reproduce the record?
2. Is the axiom policy acceptable? 16 of 16 claimed proofs are clean with the three disclosed string-formatting axioms allowed, and 2 of 16 with ordinary Lean axioms only.
3. Does A03.3 stand as a FAIL, or is an amended criterion registered for a new run?

Reading `tools/Audit.lean` and `tools/Refutation.lean` first is worthwhile: the obligation and refutation results rest on them. Until the reviewer decides, 001A is not accepted and 001B stays closed.
