# RLT-CERT-001A run results

Baseline `35025ba5f00e580cb42335e55ac896d3a58f6d4d`. Run verdict: **FAIL**. A01 PASS, A02 PASS, A03 FAIL, A04 PASS, A05 PASS, A06 PASS.

| Check | Status | Mandatory | Detail |
|---|---|---|---|
| A01.1 | PASS | yes | HEAD 35025ba5f00e580cb42335e55ac896d3a58f6d4d, tree 5b94990fc403ca756d314d1b00141206802b114f |
| A01.2 | PASS | yes | both submodules at the registered commits |
| A01.3 | PASS | yes | Lean (version 4.36.0, x86_64-unknown-linux-gnu, commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9, Release) |
| A01.4 | PASS | yes | 9/9 packages at the registered revisions |
| A01.5 | PASS | yes | 41 evidence files hashed; environment.txt, commands.tsv |
| A01.6 | PASS | yes | baseline and submodule files unchanged after all builds |
| A02.0 | PASS | yes | Aeneas, solanalib, lusterna-lib and lusterna-spec built from source (prerequisite) |
| A02.1 | PASS | yes | exit 0 |
| A02.2 | PASS | yes | exit 0 |
| A02.3 | PASS | yes | sorry diagnostics: [('Spec/NoAssetsWithoutShares.lean', 98)] |
| A02.4 | PASS | yes | network probe failed as intended: True; offline Extraction and Spec: ['PASS', 'PASS'] |
| A03.1 | PASS | yes | 17 labelled obligations in 13/13 modules |
| A03.2 | PASS | yes | 386 further theorems listed, 20 of them written in Spec sources |
| A03.3 | FAIL | yes | two collectors compared on 403 theorems; disagreements: ['Spec.HoldersCanRedeemAux.remove_assets.ok_spec._proof_1_9', 'Spec.HoldersCanRedeem.redeem_succeeds._proof_1_16', 'Spec.HoldersCanRedeem.redeem_succeeds._proof_1_2', 'Spec.HoldersCanRedeem.redeem_succeeds._proof_1_17', 'Spec.HoldersCanRedeem.redeem_succeeds._proof_1_1', 'Spec.HoldersCanRedeem.redeem_succeeds._proof_1_18', 'Spec.NoAssetsWithoutShares.redeem_preserves._proof_1_6', 'Spec.NoAssetsWithoutShares.deposit_preserves._proof_1_4', 'Spec.NoAssetsWithoutShares.redeem_preserves._proof_1_4', 'Spec.VaultInvariants.NoAssetsWithoutShares.eq_1', 'Spec.NoAssetsWithoutShares.redeem_preserves._proof_1_5', 'Spec.VaultIsSolvent.add_rewards_preserves._proof_1_4', 'Spec.VaultIsSolvent.deposit_preserves._proof_1_4', 'Spec.VaultInvariants.Solvent.eq_1', 'Spec.VaultIsSolvent.deposit_preserves._proof_1_5'] |
| A03.3x | PASS | no | diagnosis of A03.3, not registered, informational: 87 of 4418 inductive types report fewer axioms than one of their constructors; obligations among the disagreements: []; every disagreement is Lean reporting a subset: True; axioms Lean omits there: ['Classical.choice', 'Quot.sound', 'propext'] |
| A03.4 | PASS | yes | 16/16 within ORDINARY + DISCLOSED; 2/16 within ORDINARY only; disclosed axioms published upstream: True |
| A03.5 | PASS | yes | sorryAx reaches the refuted obligation and no claimed-proven obligation |
| A03.6 | PASS | yes | str_fmt_inhabited: ['Quot.sound', 'propext']; to_string_inhabited: ['Quot.sound', 'propext']; error_fmt_inhabited: ['Quot.sound', 'propext'] |
| A03.7 | PASS | yes | upstream reports an axiom for ['Spec.NoAssetsWithoutShares.add_rewards_preserves']; its filter omits ['Classical.choice', 'Quot.sound', 'Str.Insts.CoreFmtDisplay.fmt', 'alloc.string.ToString.Blanket.to_string', 'error.VaultError.Insts.CoreFmtDisplay.fmt', 'propext']; upstream statement issues: {} |
| A03.8 | PASS | no | kernel replay of Extraction and Spec modules: 13 modules replayed |
| A04 | PASS | yes | Lean evidence: True; Rust evidence: True |
| A04.1 | PASS | no | negation of the compiled type; axioms ['Classical.choice', 'Quot.sound', 'Str.Insts.CoreFmtDisplay.fmt', 'alloc.string.ToString.Blanket.to_string', 'error.VaultError.Insts.CoreFmtDisplay.fmt', 'propext'] |
| A04.2 | PASS | no | Vault.new then add_rewards(1); axioms ['Classical.choice', 'Quot.sound', 'Str.Insts.CoreFmtDisplay.fmt', 'alloc.string.ToString.Blanket.to_string', 'error.VaultError.Insts.CoreFmtDisplay.fmt', 'propext'] |
| A04.3 | PASS | no | witness executed: {'a04-rust-toyvault': True, 'a04-rust-toyvault_lusterna': True, 'a04-rust-toyvault_lusterna-feature': True} |
| A04.x | PASS | no | upstream count_blocked equivalence tests, not registered, informational: test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s |
| A05.1 | PASS | yes | 17 report rows, 17 status rows, 17 formalization rows, 17 compiled; differences: [] |
| A05.2 | PASS | yes | overview {1: ('Proven', 6, 6), 2: ('Proven', 2, 2), 3: ('Refuted', 5, 6), 4: ('Proven', 2, 2), 5: ('Proven', 1, 1)}; summary (4, 0, 0, 1), recomputed (4, 0, 0, 1) |
| A05.3 | PASS | yes | status against axiom audit: consistent |
| A05.4 | INCONCLUSIVE | no | report commits: {'crate': '8e15acf unresolved', 'lusterna': 'd7b4b627b7dc3d6d62e42d3f78e551f7f5454e31', 'aeneas': '7d2dc3990a5947c7769da8ef5e16c028fc49b592'} |
| A06.1 | PASS | yes | sealed copy verifies; the published manifest is verified again after this file is written |
| A06.2 | PASS | yes | untouched record and rebuilt unmodified copy are accepted |
| A06.3 | PASS | yes | NC1 ['MISSING_STATUS']; NC2 ['MISSING_OBLIGATION']; NC3 ['SORRY_IN_PROVEN']; NC4 ['UNAPPROVED_AXIOM']; NC5 ['SORRY_IN_PROVEN']; NC6 ['HASH_MISMATCH']; NC7 ['STALE_BASELINE']; NC8 ['MISSING_EVIDENCE'] |
| A06.4 | PASS | yes | baseline unchanged after the controls |
| A06.5 | PASS | yes | replay.sh is the entry point used for this run |

## Obligations

| Obligation | Property | Upstream claim | Finding | Axioms |
|---|---|---|---|---|
| `Spec.VaultIsSolvent.new_establishes` | 1 | Proven | axiom audit clean | propext, Classical.choice, Quot.sound |
| `Spec.VaultIsSolvent.block_preserves` | 1 | Proven | axiom audit clean | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.VaultIsSolvent.deposit_preserves` | 1 | Proven | axiom audit clean | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.VaultIsSolvent.redeem_preserves` | 1 | Proven | axiom audit clean | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.VaultIsSolvent.add_rewards_preserves` | 1 | Proven | axiom audit clean | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.VaultIsSolvent.slash_preserves` | 1 | Proven | axiom audit clean | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.NoDilution.deposit_no_dilution` | 2 | Proven | axiom audit clean | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.NoDilution.redeem_no_dilution` | 2 | Proven | axiom audit clean | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.NoAssetsWithoutShares.new_establishes` | 3 | Proven | axiom audit clean | propext, Classical.choice, Quot.sound |
| `Spec.NoAssetsWithoutShares.block_preserves` | 3 | Proven | axiom audit clean | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.NoAssetsWithoutShares.deposit_preserves` | 3 | Proven | axiom audit clean | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.NoAssetsWithoutShares.redeem_preserves` | 3 | Proven | axiom audit clean | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.NoAssetsWithoutShares.slash_preserves` | 3 | Proven | axiom audit clean | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.NoAssetsWithoutShares.add_rewards_preserves` | 3 | Refuted | contains sorryAx; negation proved | propext, sorryAx, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.ExactAccounting.deposit_exact_accounting` | 4 | Proven | axiom audit clean | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.ExactAccounting.redeem_exact_accounting` | 4 | Proven | axiom audit clean | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.HoldersCanRedeem.redeem_succeeds` | 5 | Proven | axiom audit clean | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |

## Dependency lemmas written in Spec sources

| Lemma | Axioms |
|---|---|
| `Spec.Lemmas.Vault.ok_or.spec` | propext, Classical.choice, Quot.sound |
| `Spec.Lemmas.Vault.redeem.fspec` | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.Lemmas.Vault.convert_shares_to_assets.fspec` | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.Lemmas.Vault.mul_div_le_self` | propext |
| `Spec.Lemmas.Vault.remove_assets.fspec` | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.Lemmas.Vault.ok_or.ok_spec` | propext, Classical.choice, Quot.sound |
| `Spec.Lemmas.Vault.is_solvent.spec` | propext, Classical.choice, Quot.sound |
| `Spec.Lemmas.Vault.mul_div_floor.fspec` | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.Lemmas.Vault.deposit.fspec` | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.Lemmas.Vault.from_residual.fspec` | propext, Classical.choice, Quot.sound |
| `Spec.Lemmas.Vault.mul_div_floor.map_err.spec` | propext, Classical.choice, Quot.sound |
| `Spec.Lemmas.Vault.try_from_u128.spec` | propext, Classical.choice, Quot.sound |
| `Spec.Lemmas.Vault.branch.cont_spec` | propext, Classical.choice, Quot.sound |
| `Spec.Lemmas.Vault.block.fspec` | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.Lemmas.Vault.convert_assets_to_shares.fspec` | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.Lemmas.Vault.add_rewards.fspec` | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.Lemmas.Vault.redeem_bound` | propext, Classical.choice, Quot.sound |
| `Spec.HoldersCanRedeemAux.mul_div_floor.ok_spec` | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.HoldersCanRedeemAux.remove_assets.ok_spec` | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |
| `Spec.HoldersCanRedeemAux.convert_shares_to_assets.ok_spec` | propext, Classical.choice, Quot.sound, Str.Insts.CoreFmtDisplay.fmt, alloc.string.ToString.Blanket.to_string, error.VaultError.Insts.CoreFmtDisplay.fmt |

The other 366 theorems are generated by Lean or by `#step_skip`; RESULTS.json lists them.

## Controls

| Control | Expected | Observed | Status |
|---|---|---|---|
| NC1 | MISSING_STATUS | MISSING_STATUS | PASS |
| NC2 | MISSING_OBLIGATION | MISSING_OBLIGATION | PASS |
| NC3 | SORRY_IN_PROVEN | SORRY_IN_PROVEN | PASS |
| NC4 | UNAPPROVED_AXIOM | UNAPPROVED_AXIOM | PASS |
| NC5 | SORRY_IN_PROVEN | SORRY_IN_PROVEN | PASS |
| NC6 | HASH_MISMATCH | HASH_MISMATCH | PASS |
| NC7 | STALE_BASELINE | STALE_BASELINE | PASS |
| NC8 | MISSING_EVIDENCE | MISSING_EVIDENCE | PASS |
| PC-record | accepted | accepted | PASS |
| PC-seal | accepted | accepted | PASS |
| PC1 | accepted | accepted | PASS |
