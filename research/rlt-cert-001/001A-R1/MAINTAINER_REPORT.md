# Draft for reviewer approval — axiom reporting in Lean v4.36.0 as seen from Lusterna

Status: DRAFT. Nothing has been posted. The behaviour is already public and fixed for Lean v4.38, so this is a confirmation with measurements, and no new defect report.

## Observation

Lean v4.36.0 (`611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`), Linux x86-64.

After import, `#print axioms` and `Lean.collectAxioms` can report fewer axioms for an inductive type than for its own constructor. In the reproduction, `S15.mk` reports `Classical.choice`, while `S15` and a theorem that only names `S15` report none. In a single file all three report it.

*Expected:* the same set in the defining file and after import. *Actual:* the set after import depends on the names of the declarations.

Measured in the environment of Lusterna's ToyVault example (Aeneas, solanalib, Mathlib v4.36.0):

| Measure | Count |
|---|---|
| Constants with a stored axiom set | 283,736 |
| Stored sets that are incomplete | 1,375 (121 inductive types, 313 constructors, 721 definitions, 179 theorems, 35 recursors, 6 opaque constants) |
| Stored sets with an axiom too many | 0 |
| Incomplete sets that lack an axiom the declaration names directly | 0 |
| Axioms left out | `propext`, `Classical.choice`, `Quot.sound` only |

The same fixture on other releases, constants of 384 that lose the axiom: v4.29.1: 0; v4.36.0: 6; v4.37.1: 6; v4.38.0-rc2: 0.

## Source-level explanation

`src/Lean/Util/CollectAxioms.lean`, identical in v4.36.0, v4.37.0 and v4.37.1. `exportedAxiomsExt` computes the sets of all constants of a module in one pass with a shared cache. `collect` first caches an empty set for the constant it is working on, to stop at cycles. When the pass enters at a constructor, it reaches the type, asks for the constructor's set, receives the empty placeholder, and caches the type's set without the axioms of the field types. That set is stored in the `.olean`, and importing files read it.

A transcription of the algorithm, run in Lean's own order, predicts all 1,154 stored sets of the fixture, including the 9 incomplete ones. For 64 of 64 structures, entering at the type gives the complete set and entering at the constructor an incomplete one.

## Scope

- **What is affected:** reports about types, and about declarations that reach an axiom only through a type.
- **Kernel:** separate. `leanchecker`, Nanoda and OxiLean accept the affected declarations.
- **Lusterna:** the reported sets of all 17 ToyVault obligations are complete. 15 generated helper lemmas have incomplete sets, all through `toyvault.state.Vault`. `Lusterna.Spec.check` calls `collectAxioms`, so on Lean v4.30 to v4.37 its result has the same limit for axioms that enter only through the type of a structure field.
- **Workaround on v4.36:** walk the declarations with a visited set and no cache of partial results, or list the axioms in a `leanexport` file. Both gave the complete sets here.

## Uncertainty

- The counts belong to one environment and these versions. The start of the affected range, v4.30.0, is taken from the upstream issue; v4.30 to v4.35 were not run here.
- The stable v4.38.0 is unreleased as of 2026-12-24; the test used v4.38.0-rc2.
- That a maintainer regards the missing axioms as a defect rests on the merged fix. In the issue, a maintainer called the inconsistency undesirable while saying that arguably neither answer is wrong.
- No route was found by which a proof of a false statement escapes the report. This is an observation from the cases tested, and no proof.

## Existing upstream records

- [#13117](https://github.com/leanprover/lean4/pull/13117) introduced the stored sets (v4.30.0).
- [#15226](https://github.com/leanprover/lean4/issues/15226) reports this behaviour with its cause and a reproduction. The explanation above is theirs; this study confirms it.
- [#17128](https://github.com/leanprover/lean4/issues/17128) reports a related case for mutual inductive types, with a declared axiom and with `sorry`.
- [#15556](https://github.com/leanprover/lean4/pull/15556) removes the stored sets, and [#17141](https://github.com/leanprover/lean4/pull/17141) fixes the cache. Both are listed in the v4.38.0 release notes.
- `leanchecker` crash with several modules, a separate matter: [#16267](https://github.com/leanprover/lean4/issues/16267), fixed by [#16320](https://github.com/leanprover/lean4/pull/16320).

## Suggested handling

For Lean: nothing needs filing, since the fix is merged. For Lusterna: a short note to the maintainers may help while the project is on v4.36. Either step is the reviewer's decision.
