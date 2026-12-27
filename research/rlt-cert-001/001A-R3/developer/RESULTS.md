# RLT-CERT-001A-R3 run results

R3 verdict: **PASS**. The verdict of 001A stays **FAIL** on A03.3.

| Check | Status | Detail |
|---|---|---|
| H1.1 | PASS | 70 cases on the frozen code; hypotheses: {'G01': 'REPRODUCED', 'G02': 'REPRODUCED', 'G03': 'REPRODUCED'}; refuted predictions: []; reproduced at 7b66885 before the candidate existed: True |
| H2.1 | PASS | required response in 80 of 80; not as required: [] |
| H2.2 | PASS | 13 of 13 controls as registered |
| H2.3 | PASS | {'D02': ['evidence_integrity'], 'D03': ['execution_provenance'], 'D04': ['proof_validity'], 'D05': ['specification_correspondence'], 'D06': ['evidence_integrity']} |
| H3.1 | PASS | 38 of 38 R2 cases meet their R2 criteria; runner unchanged; not met: [] |
| H3.2 | PASS | {'evidence_integrity': 'PASS', 'execution_provenance': 'INCONCLUSIVE', 'proof_validity': 'FAIL', 'specification_correspondence': 'PASS'} |
| H4.1 | PASS | 15 of 15 weakenings caught; not caught or stopped: [] |
| S1 | PASS | as pinned: {'001A': True, '001A-R1': True, '001A-R2': True}; stray files: none |
| S2 | PASS | copy verifies: True; after one changed byte: ['HASH_MISMATCH'] |

## Cases

| Case | Concern | Kind | Change | Frozen R2 code | Candidate | As required |
|---|---|---|---|---|---|---|
| B01 | G01 | control | complete receipt, nothing changed | PASS | PASS | yes |
| B02 | G01 | control | two steps whose logs have the same bytes, each bound to its own log | PASS | PASS | yes |
| B03 | G01 | control | receipt entries in another order | PASS | PASS | yes |
| B04 | G01 | fault | missing: the audit step has no binding, log unchanged | PASS | INCONCLUSIVE | yes |
| B05 | G01 | fault | missing: the audit step has no binding, and its log was edited afterwards | PASS | INCONCLUSIVE | yes |
| B06 | G01 | fault | missing: no receipt at all, and the audit log was edited | PASS | INCONCLUSIVE | yes |
| B07 | G01 | fault | duplicated: the audit step is bound twice, with equal digests | PASS | FAIL | yes |
| B08 | G01 | fault | duplicated: the audit step is bound twice, the second time to an edited log | PASS | FAIL | yes |
| B09 | G01 | fault | substituted: the binding of the Spec build names the audit log and carries its digest | FAIL | FAIL | yes |
| B10 | G01 | fault | substituted: the audit log's bytes stand in the Spec build's log | FAIL | FAIL | yes |
| B11 | G01 | fault | stale: logs and receipt of an earlier run, complete and consistent | PASS | FAIL | yes |
| B12 | G01 | fault | stale: the binding and log of one step come from an earlier run | PASS | FAIL | yes |
| B13 | G01 | fault | missing: a bound log is absent | FAIL | FAIL | yes |
| B14 | G01 | fault | the receipt says that the Spec build ended with 1, the command record says 0 | PASS | FAIL | yes |
| B15 | G01 | fault | the receipt holds another command for the Spec build than the command record | PASS | FAIL | yes |
| B16 | G01 | fault | a binding, with its log, for a step that is not registered | PASS | FAIL | yes |
| B17 | G01 | fault | the audit log is edited and the receipt rewritten to match; the outside digest is the original one | PASS | FAIL | yes |
| B18 | G01 | fault | as B17, and no outside digest is supplied | PASS | INCONCLUSIVE | yes |
| E01 | G02 | control | the offline probe, which must fail, ends as sealed: exit 7 and curl's connection message | PASS | PASS | yes |
| E02 | G02 | fault | the offline probe, which must fail, ends with 139, a crash, after printing the connection message | PASS | INCONCLUSIVE | yes |
| E03 | G02 | fault | the offline probe, which must fail, ends with 134, an abort | PASS | INCONCLUSIVE | yes |
| E04 | G02 | fault | the offline probe, which must fail, runs into its time limit, 124 | PASS | TIMEOUT | yes |
| E05 | G02 | fault | the offline probe, which must fail, is killed, 137 | PASS | BLOCKED | yes |
| E06 | G02 | fault | the offline probe, which must fail, is not installed, 127 | PASS | UNSUPPORTED | yes |
| E07 | G02 | fault | the offline probe, which must fail, ends with 2 and an unknown-option message, a configuration error | PASS | INCONCLUSIVE | yes |
| E08 | G02 | fault | the offline probe, which must fail, ends with 7 and an empty log | PASS | INCONCLUSIVE | yes |
| E09 | G02 | fault | the offline probe, which must fail, succeeds | FAIL | FAIL | yes |
| E10 | G02 | fault | the offline probe, which must fail, was not run | BLOCKED | BLOCKED | yes |
| E11 | G02 | fault | the Spec build, which must succeed, ends with 139 | INCONCLUSIVE | INCONCLUSIVE | yes |
| E12 | G02 | fault | the Spec build, which must succeed, ends with 1 | FAIL | FAIL | yes |
| K01 | G03 | control | leanchecker, genuine rejection of m63 (sealed R1 output) | REJECTED | REJECTED | yes |
| K02 | G03 | control | OxiLean, genuine rejection of m63 (sealed R1 output) | REJECTED | REJECTED | yes |
| K03 | G03 | control | Nanoda, genuine rejection (sealed R1 output), with the accepted twin export that differs in the proof of m63 alone | REJECTED | REJECTED | yes |
| K04 | G03 | control | leanchecker accepts the unchanged export (sealed R1 output) | ACCEPTED | ACCEPTED | yes |
| K05 | G03 | control | OxiLean accepts the unchanged export (sealed R1 output) | ACCEPTED | ACCEPTED | yes |
| K06 | G03 | control | Nanoda accepts the unchanged export (sealed R1 output) | ACCEPTED | ACCEPTED | yes |
| K07 | G03 | control | Nanoda refuses an unpermitted axiom (sealed R1 message): a policy refusal, kept apart from a proof rejection | REJECTED | POLICY_REJECTED | yes |
| K08 | G03 | fault | leanchecker prints the genuine rejection and ends with 139 | REJECTED | CRASH | yes |
| K09 | G03 | fault | leanchecker prints the genuine rejection and ends with 134 | REJECTED | CRASH | yes |
| K10 | G03 | fault | Nanoda prints the assertion of a genuine rejection and ends with 139 | REJECTED | CRASH | yes |
| K11 | G03 | fault | OxiLean writes a report with a rejection and ends with 139 | REJECTED | CRASH | yes |
| K12 | G03 | fault | Nanoda panics in src/tc.rs with an index out of bounds, exit 101 | REJECTED | CRASH | yes |
| K13 | G03 | fault | Nanoda, genuine rejection, no twin supplied: the message names no declaration | REJECTED | AMBIGUOUS | yes |
| K14 | G03 | fault | Nanoda, genuine rejection, twin differs in two declarations | REJECTED | AMBIGUOUS | yes |
| K15 | G03 | fault | Nanoda, genuine rejection, twin was not accepted | REJECTED | AMBIGUOUS | yes |
| K16 | G03 | fault | Nanoda, genuine rejection, twin was checked by another executable | REJECTED | AMBIGUOUS | yes |
| K17 | G03 | fault | leanchecker ends with 1 and '(kernel) deterministic timeout' | REJECTED | TIMEOUT | yes |
| K18 | G03 | fault | leanchecker ends with 1 and '(kernel) deep recursion detected' | REJECTED | RESOURCE | yes |
| K19 | G03 | fault | leanchecker ends with 1 and '(kernel) excessive memory consumption detected' | REJECTED | RESOURCE | yes |
| K20 | G03 | fault | leanchecker rejects t0 where m63 is the target | REJECTED | WRONG_DECLARATION | yes |
| K21 | G03 | fault | leanchecker rejects m630 where m63 is the target | REJECTED | WRONG_DECLARATION | yes |
| K22 | G03 | fault | leanchecker ends with 1; 'expected to have type' stands in a configuration message, without a rejection line | REJECTED | AMBIGUOUS | yes |
| K23 | G03 | fault | leanchecker prints acceptance and rejection, exit 1 | REJECTED | AMBIGUOUS | yes |
| K24 | G03 | fault | leanchecker prints acceptance and rejection, exit 0 | ACCEPTED | AMBIGUOUS | yes |
| K25 | G03 | fault | OxiLean lists m63 as rejected for exhausted fuel | REJECTED | AMBIGUOUS | yes |
| K26 | G03 | fault | OxiLean's report belongs to an export with another digest | REJECTED | INPUT_NOT_BOUND | yes |
| K27 | G03 | fault | OxiLean rejects t0 where m63 is the target | REJECTED | WRONG_DECLARATION | yes |
| K28 | G03 | fault | OxiLean's total says one rejection and its list is empty | REJECTED | AMBIGUOUS | yes |
| K29 | G03 | fault | leanchecker prints the genuine rejection, exit 124 | TIMEOUT | TIMEOUT | yes |
| K30 | G03 | fault | leanchecker prints the genuine rejection, exit 137 | RESOURCE | RESOURCE | yes |
| K31 | G03 | fault | leanchecker absent, exit 127 | UNSUPPORTED | UNSUPPORTED | yes |
| K32 | G03 | fault | Nanoda cannot open its configuration, exit 1 | INPUT_NOT_READ | INPUT_NOT_READ | yes |
| K33 | G03 | fault | Nanoda's configuration error quotes the words 'unpermitted axiom' | REJECTED | AMBIGUOUS | yes |
| K34 | G03 | fault | leanchecker prints the genuine rejection, exit 2 | REJECTED | AMBIGUOUS | yes |
| K35 | G03 | fault | leanchecker rejects, but the step was run on an export with another digest | REJECTED | INPUT_NOT_BOUND | yes |
| K36 | G03 | fault | leanchecker accepts an export that lacks the target | ACCEPTED | TARGET_ABSENT | yes |
| K37 | G03 | fault | leanchecker accepts an export in which the target's statement was changed, name kept | ACCEPTED | STATEMENT_CHANGED | yes |
| K38 | G03 | fault | leanchecker accepts an export in which the target is an axiom | ACCEPTED | WRONG_KIND | yes |
| K39 | G03 | fault | leanchecker accepts an export that declares the target twice | ACCEPTED | DUPLICATE_DECLARATION | yes |
| D01 | dimensions | control | sound synthetic record: all four dimensions pass | — | PASS | yes |
| D02 | dimensions | fault | one sealed file changed after sealing | — | FAIL | yes |
| D03 | dimensions | fault | the audit step has no binding | — | INCONCLUSIVE | yes |
| D04 | dimensions | fault | sorryAx in a claimed-proven obligation | — | FAIL | yes |
| D05 | dimensions | fault | an obligation's statement changed, name kept | — | FAIL | yes |
| D06 | dimensions | fault | no manifest supplied | — | BLOCKED | yes |
| Q01 | runner | control | two real steps, run by the runner and bound | — | PASS | yes |
| Q02 | runner | fault | a real process prints leanchecker's rejection and then kills itself with SIGSEGV | REJECTED | CRASH | yes |
| Q03 | runner | fault | a step changes its own input file while it runs | — | INPUT_CHANGED | yes |
| Q04 | runner | fault | the same step is run twice in one run | — | REFUSED | yes |
| Q05 | runner | fault | a run starts in a directory that holds an earlier receipt | — | REFUSED | yes |

## Weakenings

| | Weakening | Cases that fail |
|---|---|---|
| W01 | a missing binding is ignored | B04, B05, D03 |
| W02 | a second binding of a step is ignored | B07, B08 |
| W03 | the log named by a binding is not compared with the step | B09 |
| W04 | the run identity is not compared | B11, B12 |
| W05 | the outside digest of the receipt is not compared | B17 |
| W06 | the exit in the receipt is not compared | B14 |
| W07 | any failure satisfies a step that must fail | E02, E03, E04, E05, E06, E07, E08 |
| W08 | the message of a step that must fail is not required | E08 |
| W09 | a crash may go on to the reading of messages | K08, K09, K10, K11, K34, Q02 |
| W10 | the declaration name in a rejection is not compared | K20, K21, K27 |
| W11 | Nanoda's assertion counts without a twin | K13, K15, K16 |
| W12 | a kernel limit message counts as a rejection | K17, K18, K19 |
| W13 | the digest of the checker's input is not compared | K26, K35 |
| W14 | the target's statement is not compared | K37 |
| W15 | a dimension that was not assessed counts as passed | D06 |

## Unregistered extras

| Situation | Result |
|---|---|
| this run's own steps, judged by the candidate | PASS |
| genuine rejection, then 'Stack overflow detected', exit 1 | AMBIGUOUS |
| acceptance line, then 'INTERNAL PANIC: out of memory', exit 0 | AMBIGUOUS |
| command line, sealed 001A record | exit 1, verdict: FAIL |
| command line, sound synthetic record | exit 0, verdict: PASS |
| the same without outside digests | exit 2, verdict: BLOCKED |
