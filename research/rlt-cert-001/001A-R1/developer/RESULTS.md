# RLT-CERT-001A-R1 run results

R1 verdict: **PASS** (R01 PASS, R02 PASS, R03 PASS, R04 PASS, R05 PASS, R06 PASS). The verdict of 001A stays **FAIL** on A03.3.

| Check | Status | Mandatory | Detail |
|---|---|---|---|
| R01.1 | PASS | yes | Lean (version 4.36.0, x86_64-unknown-linux-gnu, commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9, Release) b39bd22253a76816ee6d24284e69674d0b491be343fd71f9ee9376833d1485f6  /root/.elan/toolchains/leanprover--lean4---v4.36.0/src/lean/Lean/Util/CollectAxioms.lean |
| R01.2 | PASS | yes | 403 theorems, 15 disagreements; identical to the sealed 001A audit: True |
| R01.3 | PASS | yes | classes {'STORED_INCOMPLETE': 15}; 19 missing axioms, gaps at {'toyvault.state.Vault -> toyvault.state.Vault.mk': 19} |
| R01.4 | PASS | yes | 87 of 4418; classes {'STORED_INCOMPLETE': 87} |
| R02.1 | PASS | yes | 384 constants queried; incomplete in the defining file: 0; after import: ['S15', 'S49', 'S54', 't15', 't49', 't54'] |
| R02.2 | PASS | yes | the transcription predicts 1154 of 1154 stored sets; incomplete: ['S15', 'S15.ctorIdx', 'S49', 'S49.ctorIdx', 'S54', 'S54.ctorIdx', 't15', 't49', 't54'] |
| R02.3 | PASS | yes | C1 REFUTED: the two relations give the same set for all but 0 of 365946 constants; C2 REFUTED: the gap appears in an ordinary file (6) and in a module (6); C3 REFUTED: two builds in empty directories give the same .olean and the same gap; C4 REFUTED: 9 sets in the .olean are incomplete, and queries return the stored sets; C5 REFUTED: leanchecker and Nanoda accept the affected declarations (see R04) |
| R02.4 | PASS | yes | constants that lose the axiom, of 384: {'v4.29.1': 0, 'v4.36.0': 6, 'v4.37.1': 6, 'v4.38.0-rc2': 0} |
| R03.1 | PASS | yes | extra edges of the traversal: 111101 of 9249505; constants whose set changes: 0 |
| R03.2 | PASS | yes | 365946 constants; traversal against reverse reachability on 403 theorems: 0 differ, overcount 0, undercount 0, unresolved names 0; stored sets: 1375 of 283736 incomplete, 0 with an excess, missing {'Classical.choice': 636, 'Quot.sound': 1280, 'propext': 1263}, missing although named directly: 0 |
| R03.3 | PASS | yes | 14 constants in two settings; deviations []; overcount of the traversal: [('local', 'U1'), ('imported', 'U1')] |
| R03.4 | PASS | yes | annex hash matches: True; 1024 reports read; constants that use the axiom directly and lack it: 0 |
| R04.1 | PASS | yes | E1: 614449 bytes, 192 theorems; E2: 25800500 bytes, 3155 theorems; E3: 11106241 bytes, 1347 theorems; E4: 614448 bytes, 192 theorems; E4: the proof of m63 replaced by that of t0 |
| R04.2 | PASS | yes | {'lean': {'E1': 'ACCEPTED', 'E2': 'ACCEPTED', 'E3': 'ACCEPTED', 'E4': 'REJECTED', 'E0': 'ACCEPTED'}, 'nanoda': {'E1': 'ACCEPTED', 'E2': 'ACCEPTED', 'E3': 'REJECTED', 'E4': 'REJECTED', 'E0': 'ACCEPTED'}, 'oxilean': {'E1': 'ACCEPTED', 'E2': 'ACCEPTED', 'E3': 'ACCEPTED', 'E4': 'REJECTED', 'E0': 'UNREADABLE INPUT'}}; OxiLean totals: E1 408, E2 5614, E3 2723 verified |
| R04.3 | PASS | yes | axioms found by the exporter's own walk equal the expected sets for E1, E2 and E3: {'E1': 2, 'E2': 6, 'E3': 7} |
| R04.4 | PASS | no | exit codes by number of modules: {1: [0, 0, 0, 0, 0], 2: [139, 139, 139, 139, 139], 13: [139, 139, 139, 139, 139]} |
| R04.x | PASS | no | unregistered probes: empty export {'lean': 'ACCEPTED', 'nanoda': 'ACCEPTED', 'oxilean': 'UNREADABLE INPUT'}; two modules with LEAN_NUM_THREADS=1: exit 139 |
| R05.1 | PASS | yes | two files, three commands; after import {'S15': [], 'S15.mk': ['Classical.choice'], 't15': []}; in one file {'S15': ['Classical.choice'], 'S15.mk': ['Classical.choice'], 't15': ['Classical.choice']} |
| R05.2 | PASS | yes | draft for the reviewer; nothing posted |
| R06.1 | PASS | yes | a sealed copy verifies; the published manifest is verified again after this file is written |
| R06.2 | PASS | yes | untouched: []; changed byte: ['HASH_MISMATCH']; removed file: ['MISSING_EVIDENCE']; other baseline: ['STALE_BASELINE']; complete stored data: 0; planted gap: ['Spec.VaultInvariants.Solvent'] |
| R06.3 | PASS | yes | 001A tree f577607307a0 as at 2818e4f; its manifest verifies; its verdict reads FAIL; baseline sources unchanged |
| R06.4 | PASS | yes | REPLAY.md gives the command and the resource estimate |

## Predictions

| Check | Result | Prediction |
|---|---|---|
| R01.3 | CONFIRMED | all 15 come from incomplete stored data, each through an inductive type |
| R02.1 | CONFIRMED | complete locally; after import only types and their type-only theorems lose the axiom |
| R02.2 | CONFIRMED | type first complete, constructor first incomplete, fresh cache complete, for all 64 structures; stored data as predicted |
| R02.4 | CONFIRMED | complete, incomplete, incomplete, complete |
| R03.3 | CONFIRMED | the traversal overcounts only the first of two mutual types that the second refers to |
| R03.4 | CONFIRMED | a declared axiom and sorryAx can also be left out for a type and for a theorem that only names it, as upstream issue #17128 already reports; direct uses are always reported |
| R04.2 | CONFIRMED | E1 and E2 accepted, E4 rejected by all, E3 rejected by Nanoda for sorryAx |

## The 15 disagreements

| Theorem | Reported by Lean | Under D | Gap |
|---|---|---|---|
| `Spec.HoldersCanRedeemAux.remove_assets.ok_spec._proof_1_9` | propext, Quot.sound | propext, Classical.choice, Quot.sound | `toyvault.state.Vault` → `toyvault.state.Vault.mk` |
| `Spec.HoldersCanRedeem.redeem_succeeds._proof_1_16` | propext, Quot.sound | propext, Classical.choice, Quot.sound | `toyvault.state.Vault` → `toyvault.state.Vault.mk` |
| `Spec.HoldersCanRedeem.redeem_succeeds._proof_1_2` | propext, Quot.sound | propext, Classical.choice, Quot.sound | `toyvault.state.Vault` → `toyvault.state.Vault.mk` |
| `Spec.HoldersCanRedeem.redeem_succeeds._proof_1_17` | propext, Quot.sound | propext, Classical.choice, Quot.sound | `toyvault.state.Vault` → `toyvault.state.Vault.mk` |
| `Spec.HoldersCanRedeem.redeem_succeeds._proof_1_1` | propext, Quot.sound | propext, Classical.choice, Quot.sound | `toyvault.state.Vault` → `toyvault.state.Vault.mk` |
| `Spec.HoldersCanRedeem.redeem_succeeds._proof_1_18` | propext, Quot.sound | propext, Classical.choice, Quot.sound | `toyvault.state.Vault` → `toyvault.state.Vault.mk` |
| `Spec.NoAssetsWithoutShares.redeem_preserves._proof_1_6` | propext, Quot.sound | propext, Classical.choice, Quot.sound | `toyvault.state.Vault` → `toyvault.state.Vault.mk` |
| `Spec.NoAssetsWithoutShares.deposit_preserves._proof_1_4` | propext, Quot.sound | propext, Classical.choice, Quot.sound | `toyvault.state.Vault` → `toyvault.state.Vault.mk` |
| `Spec.NoAssetsWithoutShares.redeem_preserves._proof_1_4` | propext, Quot.sound | propext, Classical.choice, Quot.sound | `toyvault.state.Vault` → `toyvault.state.Vault.mk` |
| `Spec.VaultInvariants.NoAssetsWithoutShares.eq_1` | none | propext, Classical.choice, Quot.sound | `toyvault.state.Vault` → `toyvault.state.Vault.mk` |
| `Spec.NoAssetsWithoutShares.redeem_preserves._proof_1_5` | propext, Quot.sound | propext, Classical.choice, Quot.sound | `toyvault.state.Vault` → `toyvault.state.Vault.mk` |
| `Spec.VaultIsSolvent.add_rewards_preserves._proof_1_4` | propext, Quot.sound | propext, Classical.choice, Quot.sound | `toyvault.state.Vault` → `toyvault.state.Vault.mk` |
| `Spec.VaultIsSolvent.deposit_preserves._proof_1_4` | propext, Quot.sound | propext, Classical.choice, Quot.sound | `toyvault.state.Vault` → `toyvault.state.Vault.mk` |
| `Spec.VaultInvariants.Solvent.eq_1` | none | propext, Classical.choice, Quot.sound | `toyvault.state.Vault` → `toyvault.state.Vault.mk` |
| `Spec.VaultIsSolvent.deposit_preserves._proof_1_5` | propext, Quot.sound | propext, Classical.choice, Quot.sound | `toyvault.state.Vault` → `toyvault.state.Vault.mk` |
