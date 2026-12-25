# RLT-CERT-001A-R2 — harness integrity audit: registration and protocol

Registered 2026-12-25 (UTC). Status: REGISTERED, no case executed. Baseline summary: [`BASELINE.md`](BASELINE.md).

## Why this stage

The next roadmap stage, 001B, covers specification correspondence, vacuity and coverage. The R1 registration holds it until the reviewer explicitly approves it, and no approval is on record. The owner's instruction of 2026-12-24 asks for the next *eligible* stage and for holds to be preserved.

R2 stays inside 001A: it tests **this programme's own evaluation code** (`001A/tools`, `001A-R1/tools`, both `replay.sh`), which 001A and R1 rely on. It creates no specification, builds no Lean theorem, and evaluates nothing about Lusterna. The controls on defective or vacuous specifications are proposed in [`../001B-proposal`](../001B-proposal/PROPOSAL.md) and are unexecuted.

## Questions

- Q1. Which faults in a verification record does the frozen harness miss or misname?
- Q2. Can a small fail-closed evaluator catch them all and still accept legitimate records?
- Q3. Did any fault found under Q1 affect the sealed 001A or R1 results?

## Classes

Every finding is given one class, with its evidence:

| Class | Meaning here |
|---|---|
| SYSTEM | a defect of a verification system: Lean, a checker, or Lusterna, named individually |
| HARNESS | a defect of this programme's scripts or of their integration |
| SPECIFICATION | a statement that fails to express its property |
| ENVIRONMENT | host, network, memory, or missing software |
| UNSUPPORTED | an operation that a tool does not offer |
| PROVENANCE | a missing or unresolvable origin record |

A fault is attributed to Certora only when it is reproduced in unmodified Certora code with this programme's harness removed.

## Hypotheses, from reading the frozen scripts

- H1. The frozen evaluator identifies obligations by name, so a changed statement passes.
- H2. It drops malformed or missing lemma rows silently.
- H3. `check_record` accepts any status word for a claimed-proven obligation. A later comparison with the report may hide this in the full evaluation.
- H4. Kills and crashes are named FAIL, and some timeouts too.
- H5. A manifest proves only that a directory agrees with itself.
- H6. `replay.sh` ends with exit 0 whatever the verdict.
- H7. The R1 evaluator reads any nonzero exit as a rejection, and any positive count as full acceptance.
- H8. None of these affected the sealed results.

## Method

Each case applies one change to an isolated copy of a sealed developer record, and runs the **unchanged** frozen code and the candidate on it. The machine-readable table is [`cases.json`](cases.json); it is frozen by this commit.

Response of the frozen code:
- SAME: every check status equals that of the untouched record.
- DETECTED: a check leaves PASS with the right status word.
- MISCLASSIFIED: a check leaves PASS with a wrong status word (for example FAIL for a timeout).
- MISSED: SAME, where a rejection is required.

The untouched 001A record already has the verdict FAIL, so detection is judged by check status and never by the overall verdict.

| Case | Target | Change | Required response, with the candidate's code | Predicted, frozen code |
|---|---|---|---|---|
| P1 | 001A evaluator | none | ACCEPT | SAME |
| P2 | 001A evaluator | audit lines and prove.json keys in another order | ACCEPT | SAME |
| P3 | 001A evaluator | an ordinary diagnostic line, not JSON, added to the audit log | ACCEPT | SAME |
| P4 | 001A evaluator | synthetic record: Lean's sets replaced by the traversal's, so that every check can pass | ACCEPT_AND_PASS | PASS |
| O1 | 001A evaluator | one obligation row removed from the audit log | REJECT `MISSING_OBLIGATION` | DETECTED |
| O2 | 001A evaluator | one generated-lemma row removed from the audit log | REJECT `INVENTORY_CHANGED` | MISSED |
| O3 | 001A evaluator | one lemma row cut off in the middle | REJECT `MALFORMED_RECORD` | MISSED |
| O4 | 001A evaluator | the statement and type hash of a claimed-proven obligation replaced by those of True, name kept | REJECT `STATEMENT_CHANGED` | MISSED |
| O5 | 001A evaluator | an obligation listed twice | REJECT `DUPLICATE_OBLIGATION` | DETECTED |
| O6 | 001A evaluator | an obligation moved to another property | REJECT `WRONG_PROPERTY` | DETECTED |
| O7 | 001A evaluator | sorryAx added to a claimed-proven obligation | REJECT `SORRY_IN_PROVEN` | DETECTED |
| S1 | 001A check_record | status of a claimed-proven obligation set to Timeout | REJECT `UNKNOWN_STATUS` | MISSED |
| S2 | 001A check_record | status of a claimed-proven obligation set to Unprovable | REJECT `STATUS_NOT_AS_REGISTERED` | MISSED |
| S3 | 001A evaluator | prove.json lists an obligation twice, first as Open and then as Proven | REJECT `DUPLICATE_KEY` | MISSED |
| X1 | 001A evaluator | Spec build recorded with exit 124 | REJECT `TIMEOUT` | DETECTED |
| X2 | 001A evaluator | Spec build recorded with exit 137, killed | REJECT `RESOURCE` | MISCLASSIFIED |
| X3 | 001A evaluator | Spec build recorded with exit 139, crashed | REJECT `CRASH` | MISCLASSIFIED |
| X4 | 001A evaluator | upstream check recorded with exit 124 | REJECT `TIMEOUT` | MISCLASSIFIED |
| X5 | 001A evaluator | audit step absent from the command record, log present | REJECT `NOT_RUN` | MISCLASSIFIED |
| X6 | 001A evaluator | audit step recorded with exit 0 and an empty log | REJECT `MISSING_OBLIGATION` | DETECTED |
| X7 | 001A evaluator | a log edited after its step ended and before sealing | REJECT `LOG_NOT_BOUND` | MISSED |
| M1 | 001A manifest verify | a manifest that lists no files, in an empty directory | REJECT `EMPTY_MANIFEST` | MISSED |
| M2 | 001A manifest verify | evidence changed and the directory sealed again | REJECT `ANCHOR_MISMATCH` | MISSED |
| M3 | 001A manifest verify | the manifest of another study | REJECT `WRONG_STUDY` | MISSED |
| M4 | 001A manifest verify | a sealed file replaced by a link to an identical file outside the directory | REJECT `LINK` | MISSED |
| M5 | 001A manifest verify | none | ACCEPT | SAME |
| C1 | R1 evaluator | OxiLean reports 1 verified declaration for the export with thousands | REJECT `PARTIAL_CHECK` | MISSED |
| C2 | R1 evaluator | Nanoda ends with a configuration error on the changed proof E4 | REJECT `INPUT_NOT_READ` | MISSED |
| C3 | R1 evaluator | none | ACCEPT | SAME |
| V1 | replay exit status | 001A replay.sh evaluate on a record with verdict FAIL | NONZERO | ZERO |
| V2 | replay exit status | R1 replay.sh evaluate on a record with verdict BLOCKED | NONZERO | ZERO |
| N1 | step runner | a command that succeeds | OK `OK` | NOT APPLICABLE |
| N2 | step runner | a command that ends with 3 | NONZERO_EXIT `NONZERO_EXIT` | NOT APPLICABLE |
| N3 | step runner | a command over its time limit | TIMEOUT `TIMEOUT` | NOT APPLICABLE |
| N4 | step runner | a command that kills itself with SIGKILL | RESOURCE `RESOURCE` | NOT APPLICABLE |
| N5 | step runner | a command that kills itself with SIGSEGV | CRASH `CRASH` | NOT APPLICABLE |
| N6 | step runner | a command that is not installed | UNSUPPORTED `UNSUPPORTED` | NOT APPLICABLE |
| N7 | step runner | a command that succeeds without the output it must produce | NO_POSITIVE_EVIDENCE `NO_POSITIVE_EVIDENCE` | NOT APPLICABLE |

P4 is a synthetic record. It shows that the evaluators can return PASS at all, and says nothing about 001A.

## Candidate

`candidate/rlt_verdict.py`: one Python file, standard library only, no network and no model. It must
- compare obligations with a pinned registry of name, property, claimed status and statement digest;
- refuse malformed lines, duplicate keys, unknown status words and a changed inventory;
- name timeout, kill, crash, unsupported and not-run apart from failure;
- require positive evidence for success, such as the number of declarations checked;
- bind each log to its step by digest when the step ends;
- verify a manifest against a digest supplied from outside;
- end with 0 only for PASS.

The registry is generated from the sealed 001A record. The candidate replaces nothing: the frozen tools stay as they are, and it gives no new verdict on 001A.

## Checks and acceptance

| Check | Criterion |
|---|---|
| Q1.1 | All cases with a frozen target ran and have a recorded response. A refuted prediction is a finding and leaves the check at PASS. |
| Q2.1 | The candidate gives the required response, with the listed code, in every case. |
| Q2.2 | The candidate accepts every positive control: P1 to P3 and C3 with the sealed outcome, P4 with PASS, M5, N1. |
| Q2.3 | On the untouched 001A record the candidate reports exactly the 15 known collector disagreements and stays at FAIL. |
| Q3.1 | For each miss, the sealed 001A and R1 records are examined for the fault, and the result is recorded. |
| S1 | Every file under `001A/` and `001A-R1/`, and all earlier branch heads, are unchanged. |
| S2 | Results are sealed; the seal is checked against its external digest; a changed byte is refused. |
| T1 *(supplementary)* | `leanchecker` and Nanoda from v4.36.0 and v4.38.0-rc2 on an empty export, a header alone, and an export cut in half. Prediction: v4.36.0 accepts the first two. The result decides whether an upstream note is warranted. |

Verdict words: PASS / FAIL / BLOCKED / UNSUPPORTED / TIMEOUT / INCONCLUSIVE. R2 is PASS only if every check other than T1 is PASS.

## Limits set in advance

The cases come from reading the code, by the author of the code. They show the faults listed and give no measure of those left out. Reviewer-designed cases remain desirable.

## Stop

R2 stops at a pinned developer candidate for independent replay. `main` and the earlier branches stay unchanged. Nothing goes upstream. 001B stays closed. RLT-RV code is untouched; reusable parts are only named.
