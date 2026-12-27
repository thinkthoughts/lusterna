# RLT-CERT-001A-R3 — registration

**Hardening of our own evaluation harness: log bindings, expected failures, checker rejections.**

Authorized by the consolidated reviewer decision of 2026-12-27, section 2. Registered before any of the cases below was run. Parent: `cd526387032bc2a6fbfbb46420ec371fd5ff3578` (R2, accepted within its registered scope). Subject under test: `001A-R2/candidate/rlt_verdict.py`, frozen. Every concern here is about our harness. None is about Certora or Lusterna.

## Hypotheses

Reviewer-identified, and treated as open until reproduced:

- **G01** A mandatory evidence step can lack a log binding, and the record still passes.
- **G02** A crash can satisfy a control that expects a rejection, because any failure counts.
- **G03** A checker that crashes after printing rejection-like text is read as a genuine proof rejection.

Reading the frozen code suggests that all three hold. That reading is the source of the predictions; only a run decides.

## Order of work

1. This registration, `cases.json` and `mutants.json` are committed and pushed.
2. `tools/reproduce.py` runs the cases on the frozen R2 code alone. The result is committed and pushed.
3. Only then is the hardened candidate written.
4. A sealed developer run from a fresh clone, a replay guide, and a stop at the reviewer gate.

## Cases

`cases.json` holds 80 cases: 18 on log bindings, 12 on expected failures, 39 on checker outcomes, 6 on the separation of dimensions, 5 on the step runner. 15 are legitimate controls. 70 have a prediction for the frozen code. Record cases start from the sealed 001A developer record, made passing as in case P4 of R2, so that one planted fault decides the result. Checker cases start from sealed R1 outputs and the R1 export E1; E4 is E1 with one proof exchanged, checked by digest.

## Rules that the candidate must implement

| Rule | Content |
|---|---|
| Binding | Each registered step has exactly one receipt entry with run identity, step, command, exit, log name and log digest. The receipt's own digest comes from outside the directory |
| Expected failure | A step that must fail has a registered exit and a registered message. Any other end is reported by its own class |
| Order | Crash, timeout, kill and missing tool are decided before any message is read |
| Rejection | Needs the tool's rejection form, its registered exit, a proof-failure reason, the input's digest, and the exact name of the target |
| Nanoda | Its rejection is a Rust panic without a declaration name. It counts only beside a twin: the same executable accepts an export that differs in the target's proof alone |
| Acceptance | Needs positive output, the input's digest, and the target present once, as a theorem, with the registered statement |
| Ambiguity | Conflicting or unrecognized diagnostics read AMBIGUOUS, which is INCONCLUSIVE |
| Dimensions | Evidence integrity, execution provenance, proof validity and specification correspondence are reported apart. A dimension that was not assessed prevents PASS |

"Specification correspondence" here means agreement with the registered formal statement and property. Whether that statement expresses the intended behaviour of the Rust program belongs to 001B.

## Checks

| Check | Passes when |
|---|---|
| H1.1 | every case with a prediction ran on the frozen code before the candidate existed, with the same results in the sealed run; each hypothesis is reported as reproduced or refuted |
| H2.1 | the candidate gives the required response in all 80 cases |
| H2.2 | all 15 legitimate controls are accepted as registered |
| H2.3 | cases D02 to D06 change the named dimension and leave the other three at PASS |
| H3.1 | all 38 registered R2 cases meet their R2 criteria on the candidate, run by the unchanged R2 case runner |
| H3.2 | on the sealed 001A record the candidate still reports FAIL with the same 15 collector disagreements, and reports its provenance as INCONCLUSIVE, because 001A wrote no receipt |
| H4.1 | each of the 15 weakenings in `mutants.json`, applied to a copy of the candidate, fails at least one case |
| S1 | the directories 001A, 001A-R1 and 001A-R2 are unchanged |
| S2 | the sealed results verify against an outside digest, and one changed byte is found |

All are mandatory. A refuted prediction is reported and does not fail H1.1. The verdict is the worst status.

**Regression adapter.** R2's runner calls R2's interface, which knows no receipt, target or twin. An adapter supplies them: receipts are built from each case's record as the runner found it, POLICY_REJECTED is passed back as REJECTED, and targets for the two large exports come from OxiLean's sealed list of checked names, without statement digests. The adapter adds information and never removes a problem.

## Limits known in advance

- A receipt shows that a log was not changed after its step. A process of the same user can forge both while the run lasts.
- The outside digest is as good as its keeper: the calling script during a run, the Git commit afterwards.
- Message forms are those of the pinned tools: leanchecker of Lean 4.36.0, Nanoda 0.4.17, OxiLean 0.1.7. Other versions read AMBIGUOUS or INPUT_NOT_READ until registered.
- Passing registered cases shows the response to these faults. It certifies no general soundness.

## Boundaries

001A stays FAIL on A03.3. Earlier registrations, verdicts and seals stay as they are. The candidate is not integrated into RLT-RV or the SDK. 001B stays held. Nothing is submitted upstream. The run calls no model.
