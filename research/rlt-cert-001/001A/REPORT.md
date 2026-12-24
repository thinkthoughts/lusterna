# RLT-CERT-001A — developer results

Run on 2026-12-24 from instrument commit `dd7a00f095861011def61f87acd04a2df6659ccf`, in a fresh clone, against Lusterna baseline `35025ba5f00e580cb42335e55ac896d3a58f6d4d`. This is an independent RLT study. It is neither a Certora certification nor a security audit.

**Developer verdict: FAIL on one mandatory check, A03.3. Acceptance: PENDING INDEPENDENT REPLAY.**

The published proof evidence itself replayed as claimed: 16 obligations passed the axiom audit under the registered policy, and the refutation has independent evidence in Lean and Rust. What failed is the registered requirement that two axiom collectors agree on every theorem.

| Group | Status | Result |
|---|---|---|
| A01 baseline and pins | PASS | Commit, tree, both gitlinks, four toolchain files and nine package revisions match. Sources unchanged after all builds. |
| A02 build | PASS | Extraction and Spec build with and without a network. Exactly one `sorry`, in the refuted theorem. |
| A03 obligations and axioms | **FAIL** | A03.3 fails; A03.1, A03.2 and A03.4 to A03.7 pass. |
| A04 refutation | PASS | Negation proved in Lean; the witness executes in both Rust crates. |
| A05 report integrity | PASS | Report, submissions and compiled inventory agree on all 17 rows. |
| A06 sealing and controls | PASS | Eight negative controls rejected for the intended reason; three positive controls accepted. |

Every check is in [`developer/RESULTS.md`](developer/RESULTS.md); logs are in [`developer/logs`](developer/logs); hashes are in [`developer/MANIFEST.json`](developer/MANIFEST.json).

## The failure: A03.3

The protocol requires this study's axiom traversal and `Lean.collectAxioms` to return the same set for every theorem. Over 403 theorems they differ on 15. All 15 are helper lemmas that Lean generates (`_proof_…`, `eq_1`). None is one of the 17 obligations or a lemma written in the Spec sources. In all 15, Lean returns fewer axioms, and what it leaves out is `propext`, `Classical.choice` or `Quot.sound`.

The gap is in Lean's data. For the structure `toyvault.state.Vault`, Lean 4.36.0 returns no axioms, and for its constructor `Vault.mk` it returns three, although its collector is written to include constructors. In this environment 87 of 4,418 inductive types show the same inconsistency, including types from Lean and Mathlib. Lean stores these sets when a module is compiled and reads them back on import. The stored sets are incomplete in these cases; why is unresolved.

What follows:
- The 17 obligation results rest on this study's traversal, and the two collectors agree on all 17.
- An imported `#print axioms` or `collectAxioms` result in Lean 4.36.0 can be incomplete. Upstream's check uses `collectAxioms`.
- Only ordinary axioms were seen to be left out here. A small local test with a declared axiom in a structure field did not reproduce the gap. Whether it can leave out `sorryAx` or a project axiom is unresolved.

The criterion was frozen before execution, so it is not relaxed. A reviewer may decide whether to amend it in a new registration, for example to the 17 obligations and the lemmas written in the sources.

## Obligations

| | Count |
|---|---|
| Labelled obligations found in the compiled environment | 17 of 17 |
| Claimed proven, within ordinary and disclosed axioms | 16 of 16 |
| Claimed proven, within ordinary Lean axioms only | 2 of 16 |
| Claimed refuted: contains `sorryAx`, counted as not proved | 1 |

The two `new_establishes` theorems use ordinary axioms only. The other 14 also depend on three opaque string-formatting functions that upstream publishes as axioms: `Str.Insts.CoreFmtDisplay.fmt`, `error.VaultError.Insts.CoreFmtDisplay.fmt` and `alloc.string.ToString.Blanket.to_string`. They enter through error construction in the extracted functions. Each has an inhabited type, proved here, so assuming them adds no inconsistency. Approving them was a judgement of the protocol; a reviewer who applies the stricter reading gets 2 of 16.

Upstream's own check, run unchanged, lists `sorryAx` for the refuted theorem and nothing for the other 16. That is its documented filter: it reports `sorryAx` and axioms declared in the checked modules, so the three functions above appear in `report.md` and not in the check output.

Supplementary: `leanchecker` replayed all 13 Extraction and Spec modules through Lean's kernel.

## Refutation

Witness: `Vault::new`, then `add_rewards(1)`.
- Lean proves the negation of the exact compiled type of `Spec.NoAssetsWithoutShares.add_rewards_preserves`, and proves that the starting vault is what `Vault.new` returns.
- Rust gives `shares=0 assets=1` in the original crate, and in the revised crate with the `lusterna` feature off and on, with dependencies locked to the published `Cargo.lock` files.

The scope is this teaching fixture and its extracted model.

## Unresolved

- **A05.4 INCONCLUSIVE.** `report.md` names crate commit `8e15acf`, which is absent from this repository. The named Lusterna commit (`d7b4b62`) and Aeneas commit (`7d2dc39`) resolve.
- **Original run environment.** After the published run, upstream commit `b17131f` replaced local absolute paths in `extract.sh`, `lakefile.toml` and `lake-manifest.json`. The replay covers the repository snapshot.
- **Extraction was not regenerated**, as registered. That the Lean model matches the Rust code is untested here.
- **Trusted inputs:** the Lean 4.36.0 binaries and kernel, and Mathlib's published build cache. Aeneas, solanalib and the Lusterna libraries were compiled from source. The sealed run used a fresh clone; the Lean toolchain, the Mathlib cache archives and the Cargo downloads were already on the host from the attempts earlier that day.
- **Offline probe.** Extraction and Spec were rebuilt in a network namespace without interfaces. The probe that confirms isolation failed at this host's local proxy, which is the only route out here.

## Observations for 001B and 001C

These carry no verdict.
- 16 of the 17 statements, all but `redeem_succeeds`, use the `⦄fail` triple, which holds when the computation panics or diverges. `report.md` lists them as Proven without mentioning this.
- Where a function returns `Err`, those 16 statements, apart from the two `new_establishes`, claim nothing about the vault afterwards.
- Lean reports the solvency hypothesis as unused in both No dilution theorems, so they hold without it.
- solanalib pins Lean 4.34.0 and Mathlib 4.34.0 in its own files; ToyVault builds it with 4.36.0.

## Independent replay

See [`REPLAY.md`](REPLAY.md). The developer's run and scripts were produced by Claude, working for the repository owner. No model was called during verification. Developer results are not an independent replay, and 001A is not accepted until a reviewer's own run and decision.
