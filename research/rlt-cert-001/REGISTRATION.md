# RLT-CERT-001 — Phase 0 registration

Registered 2026-12-24. Status: REGISTERED; no proof, checker, build, test, or execution results yet. This is an independent RLT study, not Certora certification or a smart-contract security audit.

## Research question

Can a reviewer independently reproduce the published ToyVault formal evidence without a model, distinguish accepted Lean statements from source correspondence and coverage, and preserve that distinction in reciprocal verification records?

## Frozen references

All four forks' default branch heads matched their corresponding Certora upstream at registration (GitHub branch metadata). Only Lusterna is in active scope; the remaining three are reference candidates, not dependencies of 001A.

| Fork | Branch | Commit |
|---|---|---|
| thinkthoughts/lusterna | main | `35025ba5f00e580cb42335e55ac896d3a58f6d4d` |
| thinkthoughts/CertoraProver | master | `86fda496a86b2a1fcf48daaf8bfb828d162d0eee` |
| thinkthoughts/AutoProver | master | `53f233c0206797c0eea7c11491d3e55356429ee0` |
| thinkthoughts/autoprover-skill | main | `39eb9eeff5aa210acd508f13942370dfb4cd4c87` |

Lusterna MIT license. Lusterna tree: `5b94990fc403ca756d314d1b00141206802b114f`. Pinned gitlinks:
- deps/aeneas: `7d2dc3990a5947c7769da8ef5e16c028fc49b592`
- deps/solanalib: `8f3f5c6dcf4de6e175fecaefe6d589bdeb0b047e`

The checked-in ToyVault Lean project requests Lean 4.36.0. Its Lake manifest specifies:
- mathlib: `fc4f59e577feb1a4956671bc04ac18aaaf8cd842`
- plausible: `054b228ce0ac61d767c6e71ba73a24728f191b72`
- LeanSearchClient: `4fb58e749ef3fc0395fe274f6cab70c2ea85f1c9`
- importGraph: `8370c640afcd1cc3fb1cb9bf1560cc66eafee5e0`
- proofwidgets: `2f0f3520daeac2d9310ff25b7a877a0e5cdaa203`
- aesop: `66ff77cf0c4c898799e4b94d14db55f7a02d0c5a`
- Qq: `ff055a2fcc835935e0ae607339b455a5f5896b4b`
- batteries: `b4b25a3886a16daacaf6615c2eea7170a6e8f458`
- Cli: `50810f72af7618bee62fe9800dc26e806c188703`

Baseline source: [ToyVault walkthrough](https://github.com/Certora/lusterna/blob/35025ba5f00e580cb42335e55ac896d3a58f6d4d/examples/toyvault.md). Generated evidence root: `examples/toyvault_lusterna/lusterna/` (including report.md, properties.json, submissions/prove.json, lean/Extraction, lean/Spec). Original crate is examples/toyvault; generated/revised crate is examples/toyvault_lusterna. The upstream report references shortened run commits; the published repository snapshot is the replay target, not a claim that the original run environment has been recovered.

## Registered upstream assertions (not independent findings)

Property 1 solvent 6/6 proven; property 2 no dilution 2/2 proven; property 3 no assets without shares 5/6 proven and one refuted; property 4 exact accounting 2/2 proven; property 5 holders can redeem 1/1 proven. Total: 16 claimed proven, one claimed refuted, 17 labelled obligations. The refuted statement retains a sorry in the checked-in Lean source; a successful build is not evidence of its refutation.

- `Spec.ExactAccounting.deposit_exact_accounting`: Proven
- `Spec.ExactAccounting.redeem_exact_accounting`: Proven
- `Spec.HoldersCanRedeem.redeem_succeeds`: Proven
- `Spec.NoAssetsWithoutShares.add_rewards_preserves`: Refuted (upstream report)
- `Spec.NoAssetsWithoutShares.block_preserves`: Proven
- `Spec.NoAssetsWithoutShares.deposit_preserves`: Proven
- `Spec.NoAssetsWithoutShares.new_establishes`: Proven
- `Spec.NoAssetsWithoutShares.redeem_preserves`: Proven
- `Spec.NoAssetsWithoutShares.slash_preserves`: Proven
- `Spec.NoDilution.deposit_no_dilution`: Proven
- `Spec.NoDilution.redeem_no_dilution`: Proven
- `Spec.VaultIsSolvent.add_rewards_preserves`: Proven
- `Spec.VaultIsSolvent.block_preserves`: Proven
- `Spec.VaultIsSolvent.deposit_preserves`: Proven
- `Spec.VaultIsSolvent.new_establishes`: Proven
- `Spec.VaultIsSolvent.redeem_preserves`: Proven
- `Spec.VaultIsSolvent.slash_preserves`: Proven

## 001A: model-free replay (next, not started)

A01 — Fresh detached clone of the exact baseline; record gitlinks, full dependency pins, toolchain, fresh checkout status, artifact hashes, OS/resources, commands, exit status and logs. No silent dependency updates. Dependency resolution failures are BLOCKED, not proof failures.
A02 — Build the published Lean extraction and explicitly build the Spec target (default target is Extraction only); retain diagnostics including sorry. No Claude, model API, Lusterna agent run, proof repair or regenerated extraction. Obtain dependencies separately before offline replay where feasible; record network boundaries honestly.
A03 — Enumerate every registered theorem plus dependency lemmas and other labelled obligations; independently collect full transitive Lean axiom sets per declaration, then compare to the pinned submission. Record ordinary Lean axioms separately from sorryAx and project-specific axioms. Audit all 16 claimed-proven obligations; confirm the remaining statement is not counted as proved. Do not infer axiom freedom from filtered upstream output.
A04 — Reproduce the already-published refutation within the illustrative ToyVault fixture using a deterministic local witness; record whether Rust and/or Lean-model evidence supports it. If a checked negation or executable Rust result cannot be produced, distinguish the original report from independent evidence. No live blockchain or deployed target.
A05 — Compare report, property IDs, statement inventory, status and evidence membership; identify missing, duplicate, or inconsistent rows; distinguish report integrity from semantic fidelity.
A06 — Seal evidence manifest with SHA-256, pinned baseline, commands, exact logs, and per-check verdict. Include negative controls for missing proof/status evidence, an admitted proof, and a stale/tampered manifest using isolated toy copies; do not modify the baseline. Export a portable replay record for independent VPS review.

Acceptance: all mandatory A01–A06 checks must pass, all 16 claimed proofs must be independently checked without unapproved axioms, and the published refutation must have independent evidence within stated scope. Any unresolved or unsupported check prevents full acceptance. Status vocabulary: PASS / FAIL / BLOCKED / UNSUPPORTED / TIMEOUT / INCONCLUSIVE; do not turn inability to check into a proof or a bug. A successful developer replay is not an independent reviewer replay.

## Follow-on roadmap (proposed, not authorized as acceptance)

001B: preregister synthetic positive and negative controls for incomplete, weakened or vacuous specification correspondence, coverage and verdict reporting. Evaluate valid controls as well as mutants, with scope exclusions and false-positive reporting.
001C: source-to-model correspondence for original/revised Rust, extraction scope, dependency models, induction coverage and the report's explicitly disclosed trust assumptions. Tests are not equivalence proofs. No claim of deployed contract correctness.
001D: evaluate RLT SDK, OxiLean/Nanoda compatibility against the exact Lean version and proof export format; unsupported declarations remain unsupported, and agreement does not establish statement fidelity.
001E: RLT-RV packaging, independent reviewer replay, reconciliation and an upstream-facing report. CertoraProver, AutoProver and autoprover-skill are deferred for a separate scoped comparison, not required to run 001A.

## Publication

Keep default branches unchanged. Publish evidence only with exact scope, attribution, limitations, and status; coordinate any newly discovered sensitive security issues privately before public reproduction details. This registration contains no new vulnerability claims. Stop at Phase 0; do not begin 001A until the next work instruction.
