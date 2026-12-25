# RLT-CERT-001A-R2 run results

R2 verdict: **PASS**. The verdict of 001A stays **FAIL** on A03.3.

| Check | Status | Mandatory | Detail |
|---|---|---|---|
| Q1.1 | PASS | yes | 31 cases on frozen code; predictions confirmed 30, refuted ['X6']; untouched copies reproduce the sealed 001A and R1 check statuses |
| Q2.1 | PASS | yes | required response in 38 of 38 cases; not as required: [] |
| Q2.2 | PASS | yes | accepted: ['P1', 'P2', 'P3', 'P4', 'C3', 'M5', 'N1'] |
| Q2.3 | PASS | yes | {'verdict': 'FAIL', 'codes': ['COLLECTORS_DISAGREE'], 'disagreements': 15} |
| Q3.1 | PASS | yes | O2, O3 (lost lemma rows): unaffected; O4 (changed statement): unaffected; S1, S2, S3 (status words): unaffected; X2 to X5 (misnamed outcomes): unaffected; X6 (empty audit log): unaffected; X7 (log edited before sealing): open; M1, M3, M4 (manifest form): unaffected; M2 (sealed again): unaffected; C1, C2 (checker outcomes): unaffected; T1 (partial export accepted): unaffected; V1, V2 (exit 0): unaffected |
| S1 | PASS | yes | 001A and R1 trees as committed: True; stray files: none; branch heads moved: none |
| S2 | PASS | yes | sealed copy verifies against its external digest: True; after one changed byte: ['HASH_MISMATCH'] |
| T1 | PASS | no | exit codes: {'leanchecker v4.36.0': {'full': '0', 'empty': '0', 'header': '0', 'half': '1', 'half-lines': '0'}, 'nanoda v4.36.0': {'full': '0', 'empty': '0', 'header': '0', 'half': '1', 'half-lines': '0'}, 'leanchecker v4.38.0-rc2': {'full': '1', 'empty': '0', 'header': '0', 'half': '1', 'half-lines': '1'}, 'nanoda v4.38.0-rc2': {'full': 'UNSUPPORTED', 'empty': 'UNSUPPORTED', 'header': 'UNSUPPORTED', 'half': 'UNSUPPORTED', 'half-lines': 'UNSUPPORTED'}}; prediction (v4.36.0 accepts empty and header alone): CONFIRMED |

## Cases

| Case | Target | Change | Frozen code | Prediction | Candidate as required |
|---|---|---|---|---|---|
| P1 | 001A evaluator | none | SAME | CONFIRMED | yes |
| P2 | 001A evaluator | audit lines and prove.json keys in another order | SAME | CONFIRMED | yes |
| P3 | 001A evaluator | an ordinary diagnostic line, not JSON, added to the audit log | SAME | CONFIRMED | yes |
| P4 | 001A evaluator | synthetic record: Lean's sets replaced by the traversal's, so that every check can pass | PASS | CONFIRMED | yes |
| O1 | 001A evaluator | one obligation row removed from the audit log | DETECTED | CONFIRMED | yes |
| O2 | 001A evaluator | one generated-lemma row removed from the audit log | MISSED | CONFIRMED | yes |
| O3 | 001A evaluator | one lemma row cut off in the middle | MISSED | CONFIRMED | yes |
| O4 | 001A evaluator | the statement and type hash of a claimed-proven obligation replaced by those of True, name kept | MISSED | CONFIRMED | yes |
| O5 | 001A evaluator | an obligation listed twice | DETECTED | CONFIRMED | yes |
| O6 | 001A evaluator | an obligation moved to another property | DETECTED | CONFIRMED | yes |
| O7 | 001A evaluator | sorryAx added to a claimed-proven obligation | DETECTED | CONFIRMED | yes |
| S1 | 001A check_record | status of a claimed-proven obligation set to Timeout | MISSED | CONFIRMED | yes |
| S2 | 001A check_record | status of a claimed-proven obligation set to Unprovable | MISSED | CONFIRMED | yes |
| S3 | 001A evaluator | prove.json lists an obligation twice, first as Open and then as Proven | MISSED | CONFIRMED | yes |
| X1 | 001A evaluator | Spec build recorded with exit 124 | DETECTED | CONFIRMED | yes |
| X2 | 001A evaluator | Spec build recorded with exit 137, killed | MISCLASSIFIED | CONFIRMED | yes |
| X3 | 001A evaluator | Spec build recorded with exit 139, crashed | MISCLASSIFIED | CONFIRMED | yes |
| X4 | 001A evaluator | upstream check recorded with exit 124 | MISCLASSIFIED | CONFIRMED | yes |
| X5 | 001A evaluator | audit step absent from the command record, log present | MISCLASSIFIED | CONFIRMED | yes |
| X6 | 001A evaluator | audit step recorded with exit 0 and an empty log | NO RESULT | REFUTED | yes |
| X7 | 001A evaluator | a log edited after its step ended and before sealing | MISSED | CONFIRMED | yes |
| M1 | 001A manifest verify | a manifest that lists no files, in an empty directory | MISSED | CONFIRMED | yes |
| M2 | 001A manifest verify | evidence changed and the directory sealed again | MISSED | CONFIRMED | yes |
| M3 | 001A manifest verify | the manifest of another study | MISSED | CONFIRMED | yes |
| M4 | 001A manifest verify | a sealed file replaced by a link to an identical file outside the directory | MISSED | CONFIRMED | yes |
| M5 | 001A manifest verify | none | SAME | CONFIRMED | yes |
| C1 | R1 evaluator | OxiLean reports 1 verified declaration for the export with thousands | MISSED | CONFIRMED | yes |
| C2 | R1 evaluator | Nanoda ends with a configuration error on the changed proof E4 | MISSED | CONFIRMED | yes |
| C3 | R1 evaluator | none | SAME | CONFIRMED | yes |
| V1 | replay exit status | 001A replay.sh evaluate on a record with verdict FAIL | ZERO | CONFIRMED | yes |
| V2 | replay exit status | R1 replay.sh evaluate on a record with verdict BLOCKED | ZERO | CONFIRMED | yes |
| N1 | step runner | a command that succeeds | NOT APPLICABLE | NOT APPLICABLE | yes |
| N2 | step runner | a command that ends with 3 | NOT APPLICABLE | NOT APPLICABLE | yes |
| N3 | step runner | a command over its time limit | NOT APPLICABLE | NOT APPLICABLE | yes |
| N4 | step runner | a command that kills itself with SIGKILL | NOT APPLICABLE | NOT APPLICABLE | yes |
| N5 | step runner | a command that kills itself with SIGSEGV | NOT APPLICABLE | NOT APPLICABLE | yes |
| N6 | step runner | a command that is not installed | NOT APPLICABLE | NOT APPLICABLE | yes |
| N7 | step runner | a command that succeeds without the output it must produce | NOT APPLICABLE | NOT APPLICABLE | yes |

## Effect on the sealed results

| Fault | Result | Evidence |
|---|---|---|
| O2, O3 (lost lemma rows) | unaffected | every record line parses; 403 theorems in the log and 403 counted separately from the compiled environment in R1 |
| O4 (changed statement) | unaffected | statement digests of all theorems are equal in 001A and in the separate R1 build |
| S1, S2, S3 (status words) | unaffected | prove.json has no duplicate key, and all 17 statuses equal the registered claims |
| X2 to X5 (misnamed outcomes) | unaffected | 001A: only the probe that must fail ended with a nonzero exit; R1: nonzero exits only in the registered checker and crash runs (16) |
| X6 (empty audit log) | unaffected | both audit logs have content |
| X7 (log edited before sealing) | open | 001A and R1 did not bind logs to steps, so this stays open in principle; the audit log agrees with a separate run, and the reviewer's own replay is the remedy |
| M1, M3, M4 (manifest form) | unaffected | both sealed manifests pass the strict verification |
| M2 (sealed again) | unaffected | the replay guides pin the evidence by Git commit, which serves as the external digest |
| C1, C2 (checker outcomes) | unaffected | with counts and rejection messages required, the outcomes on E1 to E4 are the reported ones |
| T1 (partial export accepted) | unaffected | every one of the 16 claimed-proven obligations, and the refuted theorem, is listed by name as checked in OxiLean's log of the same export, identified by digest |
| V1, V2 (exit 0) | unaffected | the reports and guides quote the printed verdict; no conclusion used the exit status |

## Unregistered extras

| Record | Frozen, overall | Candidate, overall |
|---|---|---|
| X1 on the passing record | TIMEOUT | TIMEOUT |
| X2 on the passing record | FAIL | BLOCKED |
| X3 on the passing record | FAIL | INCONCLUSIVE |
| X4 on the passing record | FAIL | TIMEOUT |
| X5 on the passing record | FAIL | BLOCKED |
| diagnostic text that contains an opening record | PASS | FAIL |
| whole export, theorem required | no such check | PASS |
| export cut at a line boundary, theorem required | no such check | FAIL |
| empty export, theorem required | no such check | FAIL |
