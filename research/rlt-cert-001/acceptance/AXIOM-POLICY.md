# RLT-CERT — trust policy for the string-formatting axioms

Permitted by the consolidated reviewer decision of 2026-12-27, section 3: "only under a narrowly scoped, explicitly disclosed trust policy", with ordinary-axiom results reported separately.

## Permitted

Three axioms, by exact name **and** exact type, as published by upstream in `Extraction.FunsExternal` at baseline `35025ba5f00e580cb42335e55ac896d3a58f6d4d`:

| Axiom | Type |
|---|---|
| `Str.Insts.CoreFmtDisplay.fmt` | `Str → Formatter → Result (Result Unit Error × Formatter)` |
| `error.VaultError.Insts.CoreFmtDisplay.fmt` | `VaultError → Formatter → Result (Result Unit Error × Formatter)` |
| `alloc.string.ToString.Blanket.to_string` | `{T : Type u_1} → Display T → T → Result String` |

Types are shortened here. The full text is in the sealed audit log, `001A/developer/logs/a03-audit.log`.

**Scope:** the 14 claimed-proven ToyVault obligations listed below, at that baseline, in RLT-CERT. The policy does not carry over to another version, project, theorem or tool.

**Why they are tolerable here:** they stand for the result of formatting an error message. Each type was shown to be inhabited with ordinary axioms (A03.6), so assuming the three adds no contradiction.

**What is trusted:** that nothing of interest depends on what these functions really return. The proofs say nothing about formatting behaviour, including whether it can fail or diverge.

## Reporting rule

Every report gives both lines, and never the second alone:

| Axioms allowed | Claimed-proven obligations that qualify |
|---|---|
| ordinary only: `propext`, `Classical.choice`, `Quot.sound` | **2 of 16** |
| ordinary and the three disclosed | 16 of 16 |

The two: `Spec.VaultIsSolvent.new_establishes` and `Spec.NoAssetsWithoutShares.new_establishes`.

The fourteen: `VaultIsSolvent` block, deposit, redeem, add_rewards, slash; `NoDilution` deposit, redeem; `NoAssetsWithoutShares` block, deposit, redeem, slash; `ExactAccounting` deposit, redeem; `HoldersCanRedeem.redeem_succeeds`.

The seventeenth obligation, `NoAssetsWithoutShares.add_rewards_preserves`, is published by upstream as refuted. It depends on `sorryAx` and counts as not proved.

## Everything else is refused

`sorryAx`, `Lean.ofReduceBool`, `Lean.trustCompiler` and any axiom not named above. An axiom with a permitted name and another type is refused as well. **The R3 candidate compares names only**; comparing types is a requirement for its successor and is not implemented. Until then the types rest on the 001A audit.
