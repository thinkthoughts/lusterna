# RLT-CERT-001A-R2 — developer report

Harness integrity audit. Sealed run from instrument commit `174d62b2ebfa228a55037375a63ced747185b13f`, in a fresh clone. An independent RLT study; neither a Certora certification nor a security audit.

**R2 verdict: PASS (developer). 001A stays FAIL on A03.3. Reviewer gate: PENDING.**

PASS means that the registered audit ran and the candidate met its criteria. It also means that weaknesses in our own frozen harness are now demonstrated.

## Answers

**Q1. The frozen harness mishandles 20 of the 25 registered faults.** Six positive controls behave as they should.

| Response of the frozen code | Cases |
|---|---|
| Detected, with the right word (5) | O1, O5, O6, O7, X1 |
| Missed (13) | O2, O3, O4, S1, S2, S3, X7, M1, M2, M3, M4, C1, C2 |
| Noticed under the wrong word (4) | X2, X3, X4, X5 |
| Stopped with an exception, no verdict (1) | X6 |
| Exit 0 for a verdict of FAIL or BLOCKED (2) | V1, V2 |

30 of 31 predictions were confirmed. X6 was refuted: a detection was predicted, and the evaluator stopped instead.

The three that matter most:
- **O4.** A claimed-proven theorem whose statement is replaced by `True` passes, because obligations are matched by name.
- **V1, V2.** `replay.sh` ends with exit 0 whatever the verdict, so an automated pipeline would read FAIL as success.
- **C2.** Any nonzero exit of the Lean checker or Nanoda counts as "rejected", so a configuration error can pass for a successful negative control.

**Q2. The candidate gives the required response in all 38 cases**, seven of them for its own step runner. It accepts every positive control and reports exactly the 15 known disagreements on the sealed 001A record.

**Q3. The sealed 001A and R1 results are unaffected, with one point open.** Statement digests of all 403 theorems agree between the 001A run and the separate R1 build. The open point is X7: neither study bound its logs to the steps that wrote them, so an edit between running and sealing cannot be excluded from the record alone. The reviewer's own replay settles that.

## Findings matrix

| # | Finding | Class | Attributed to | Evidence | Status |
|---|---|---|---|---|---|
| F1 | Obligations identified by name only | HARNESS | 001A tools | O4 | Corrected in candidate |
| F2 | Lost or damaged lemma rows ignored | HARNESS | 001A tools | O2, O3 | Corrected in candidate |
| F3 | Unknown or duplicate status accepted | HARNESS | 001A tools | S1, S2, S3 | Corrected in candidate |
| F4 | Kill, crash, timeout and not-run named FAIL | HARNESS | 001A tools | X2 to X5 | Corrected in candidate |
| F5 | Evaluator stops on an empty log | HARNESS | 001A tools | X6 | Corrected in candidate |
| F6 | Logs not bound to steps | HARNESS | 001A and R1 tools | X7 | Corrected in candidate; open for the sealed runs |
| F7 | A manifest is accepted without external digest, study name or content | HARNESS | 001A tools | M1 to M4 | Corrected in candidate |
| F8 | Checker outcomes inferred from exit codes | HARNESS | R1 tools | C1, C2 | Corrected in candidate |
| F9 | Exit 0 for every verdict | HARNESS | both `replay.sh` | V1, V2 | Corrected in R2 `replay.sh` |
| F10 | Empty, header-only and cut exports accepted with exit 0 | SYSTEM | `leanchecker` and Nanoda, Lean v4.36.0 | T1 | Related Lean issue is public; draft prepared |
| F11 | Incomplete stored axiom sets | SYSTEM | Lean v4.30 to v4.37 | R1 | Known, #15226, fixed for v4.38 |
| F12 | `leanchecker` crash with several modules | SYSTEM | Lean v4.36.0 | R1 | Known, #16267 |
| F13 | Crate commit `8e15acf` unresolved | PROVENANCE | the published example | 001A A05.4 | Open |
| F14 | Nanoda absent from Lean v4.38.0-rc2 | UNSUPPORTED | — | T1 | Recorded |

**Attributed to Certora: nothing.** SPECIFICATION and ENVIRONMENT have no entries: the first belongs to 001B and is held, and no environmental failure occurred in the sealed run.

## Coverage of the owner's request

| Topic | State |
|---|---|
| All registered obligations evaluated | Tested here: O1 to O7, S1 to S3 |
| Result aggregation | Tested here: S, X, C and V cases, P4 |
| Timeout and unsupported operations | Tested here: X1 to X5, N1 to N7 |
| Provenance and reproducibility | Tested here: X7, M1 to M5 |
| Success corresponds to the intended specification | **Held** with 001B. R2 pins the statement and says nothing about its meaning |
| Vacuity, inconsistent assumptions | **Held** with 001B; controls proposed |
| Deliberately defective specifications | **Held** with 001B; controls proposed |

## Trust and external services

Independence from a language model is a narrower claim than independence from external infrastructure.

| Activity | Model needed | External services and credentials | Trusted parts |
|---|---|---|---|
| R2 replay | No | GitHub, for the clone; no credential | Python, Git, this repository's sealed records |
| R2 with `PROBE=1` | No | Lean release server | Lean binaries |
| 001A and R1 replay | No | GitHub, Lean release server, Mathlib cache, crates.io; no credential | Lean v4.36.0 and its kernel, Mathlib cache, Rust compiler, Aeneas as published |
| Producing a new Lusterna proof | **Yes**, Claude Code | Claude subscription or `ANTHROPIC_API_KEY` | Charon and Aeneas for the Rust-to-Lean translation |
| Certora Prover, built locally | No, by its README | Z3 and CVC5 required, other solvers optional | The Prover (GPL-3.0) and the SMT solvers; unexamined here |
| Certora Prover in the cloud | No, by its README | Certora's hosted service and a key | The hosted service |
| AutoProver | **Yes** | `ANTHROPIC_API_KEY`; Certora cloud with `CERTORAKEY` by default, or a local Prover | All of the above |

The last three rows come from the READMEs at the commits pinned in the parent registration. Nothing there was run.

## Parts that could become RLT-RV components

Named only; RLT-RV code is untouched.

| Part of the candidate | Use |
|---|---|
| `make_registry`, `check_obligations` | pinned obligations with statement digests |
| `run_step`, `classify_exit`, `check_steps` | typed outcomes, logs bound to steps |
| `checker_outcome`, `export_targets` | acceptance and rejection only with positive evidence |
| `seal`, `verify_manifest` | manifests with study name and external digest |
| `verdict`, `exit_code` | aggregation that reaches PASS only when nothing is open |
| `cases.json` with `run_cases.py` | a regression corpus of faulty records |

## Limits

- The author of the harness wrote the cases, the candidate and the predictions. Cases designed by the reviewer would test more.
- The registry is generated from the sealed 001A record. It detects later changes and cannot show that the first record was right.
- The candidate covers obligations, statuses, steps, checkers and manifests. Checks A04 and A05 of 001A have no counterpart in it.
- Known false alarm: an ordinary diagnostic line containing `{"` is refused as a damaged record.
- `leanchecker` prints no count, so its acceptance depends on a separate check of the export.

## Decisions for the reviewer

1. Accept or reject R2 after an independent replay: [`REPLAY.md`](REPLAY.md).
2. Approve, amend or decline [001B](../001B-proposal/PROPOSAL.md).
3. Still open: the R1 replay, the amended form of A03.3, and the three disclosed axioms.
4. Whether to use [`UPSTREAM_DRAFT.md`](UPSTREAM_DRAFT.md).

Scripts, analysis and report were produced by Claude, working for the repository owner. No model was called during the replay.
