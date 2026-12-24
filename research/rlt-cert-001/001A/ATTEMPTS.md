# RLT-CERT-001A — attempts before the sealed run

These ran on the developer host after the protocol was pushed (`418aa49`) and before the sealed run. The sealed run repeats every stage from a fresh clone.

| # | What happened | Consequence |
|---|---|---|
| 1 | `leanchecker` 4.36.0, given all 13 modules in one call, ended with exit 139. The kernel log shows a segmentation fault in `libleanshared.so`. The program replays its arguments concurrently and frees environment regions unsafely; that this is the cause is a guess. Each module replays cleanly in its own process. | `replay.sh` calls it once per module. Supplementary check A03.8; the criterion is unchanged. |
| 2 | First full evaluation: A03.3 FAIL. This study's traversal and `Lean.collectAxioms` differ on two generated equation lemmas. | The criterion is kept and the FAIL stands. `CollectorDiagnosis.lean` was added to explain it. |
| 3 | The audit skipped theorems with internal names, while A03.2 says every other theorem. | The skip was removed, so 403 theorems are compared under A03.3 in place of 139, and 15 differ in place of 2. |
| 4 | The type of the axiom `to_string` was first shown inhabited in universe 0 only. | It is now shown for every universe (A03.6). |
| 5 | One evaluation stopped on a script error and left an older RESULTS.md in place. | `replay.sh` now deletes earlier results before evaluating. |
| 6 | The Rust witness was tried once by hand in scratch copies of both crates. It gave the same output as the sealed run. | None. |
