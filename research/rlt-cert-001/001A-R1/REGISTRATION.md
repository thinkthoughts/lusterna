# RLT-CERT-001A-R1 — axiom reporting investigation registration

Date: 2026-12-24. Status: REGISTERED, no R1 experiments performed. Parent study RLT-CERT-001A remains FAIL on mandatory A03.3; independent reproduction PASS (matching failed verdict), not acceptance. No 001B authorization.

## Frozen inputs and adjudication

- Lusterna baseline: 35025ba5f00e580cb42335e55ac896d3a58f6d4d.
- Original 001A evidence: 284fac59607defc373b792fe1b4715c21fc69324.
- Branch parent (replay guide): 2818e4f10e051ddeb970aa1ac68dc3224de84cc2.
- Developer RESULTS.json Git blob: f5f4314535fe3b731739bcb6915b67a0157fea77.
- Independent non-root VPS archive (provided by user): rlt-cert-001a-vps-evidence.tar.gz; SHA-256 51aba80f6483aa941de950880385295739b6e0ea8e620ee01ef1c9e743ba30d8.
- VPS RESULTS.json SHA-256 e2e92fda9652e421aab43f1d23b2b70b750dd6adbc5f6c50e93b6bf3cb45784e.

Reviewer intake verified outer digest, internal manifest file membership and all 37 hashes, then directly compared the uploaded results with the developer results at the pinned GitHub commit. Exact agreement: overall verdict, group verdicts, all ordered check IDs/statuses, all 17 obligation names/claimed status/axiom sets/findings, 386 lemma entries, control records, A03.3 detail. This verifies archive integrity and record correspondence, not an additional execution. The archive remains in the reviewer's custody; its digest is not a substitute for replay.

Observed on both reported runs: 15 of 403 theorem axiom sets disagree, all generated helper declarations; 87 of 4,418 inductive types report fewer axioms than at least one constructor in the diagnostic. All 17 registered obligations agree between collectors, 16 are reported within ORDINARY+DISCLOSED, only 2 within ORDINARY alone. All 13 modules pass individual leanchecker replay; all 8 registered negative controls pass. A05.4 remains INCONCLUSIVE (crate commit 8e15acf unresolved); Rust/Lean semantic correspondence untested.

Keep original acceptance criterion and failure immutable. Do not equate a collector discrepancy with a kernel soundness failure. The independent traversal may overapproximate, and the reporting contract for generated declarations may differ from the registration's assumptions. The three disclosed formatting axioms are retained for conditional classification only; their inhabitation is not evidence of implementation correspondence.

## R1 research questions and required work

R01 — Pin the original Lean 4.36.0 toolchain and source commit, and pre-register detailed methods, exact inputs, expected observations and criteria before executing. Reproduce original collector disagreement with a clean model-free command and identify the exact declaration and dependency paths accounting for each reported difference. Distinguish missing data from differences in dependency-walking semantics.

R02 — Compare local vs imported reporting across a minimal, benign multi-module fixture; distinguish declaration types, bodies, generated helpers and inductive metadata. Inspect relevant Lean source, document intended semantics and test the hypothesis that stored imported axiom data is incomplete. Report negative results and plausible competing explanations. Pin any additional Lean releases used; no silent upgrades.

R03 — Validate the independent traversal against the documented dependency relation with positive and negative synthetic controls. Report both under- and overapproximation and unresolved edges. Test ordinary and additional axiom reporting conservatively using isolated synthetic examples. If a security-relevant reporting defect may hide unapproved dependencies, preserve relevant details privately for coordinated disclosure; publish only safe aggregate findings until further review.

R04 — Evaluate Lean checker, OxiLean and Nanoda where supported on the pinned exports/benign fixtures. Record supported inputs, exact versions, errors, timeouts and unsupported cases. Keep kernel validity separate from axiom reporting, and do not claim completeness based on agreement of checkers. Document the earlier multi-module leanchecker exit 139 separately from successful individual replays.

R05 — Produce a minimal model-free reproduction and factual maintainer report, separating observed evidence, hypothesis, source-level explanation, scope, and uncertainty. Do not post an issue or PR; stop for reviewer approval and use coordinated private disclosure if indicated. Include exact version and expected/actual behavior if appropriate to share.

R06 — Seal logs, scripts, fixtures, results, controls, provenance and SHA-256 manifest; give a fresh VPS command and resource estimate. The R1 verdict concerns whether its registered investigative checks completed successfully, not whether the original A03.3 is now PASS. A finding of no defect is permissible if demonstrated. Any proposed amended acceptance criterion must be a distinct, prospectively registered experiment after reviewer adjudication.

All R1 additions under research/rlt-cert-001/001A-R1/. Keep main, the original evidence and original branch unchanged. No model calls during checking/replay. No upstream PR/issue, 001B, or change in original verdict without explicit reviewer approval.
