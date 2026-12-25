# RLT-CERT-001A-R1 — developer results

Run on 2026-12-24 from instrument commit `d9820a08a914190f9a7cf68e440c8b89032d7c9a`, in fresh clones, against Lusterna baseline `35025ba5f00e580cb42335e55ac896d3a58f6d4d`. This is an independent RLT study. It is neither a Certora certification nor a security audit.

**R1 verdict: PASS. Every mandatory investigative check completed. The verdict of RLT-CERT-001A stays FAIL on A03.3, and 001A is not accepted.** Reviewer gate: PENDING.

| Group | Status | Result |
|---|---|---|
| R01 original disagreement | PASS | Reproduced exactly; all 15 cases traced to one incomplete stored set |
| R02 imported and local reporting | PASS | Cause confirmed on a small fixture; five competing explanations refuted |
| R03 traversal validation | PASS | No undercount found; one kind of overcount, absent from the ToyVault environment |
| R04 checkers | PASS | Lean, Nanoda and OxiLean read all exports and reject the changed proof |
| R05 reproduction and report | PASS | Two files, three commands; draft report for the reviewer |
| R06 sealing and controls | PASS | Manifest verifies; all controls behave as registered |

Full checks: [`developer/RESULTS.md`](developer/RESULTS.md). Hashes: [`developer/MANIFEST.json`](developer/MANIFEST.json). Draft for maintainers: [`MAINTAINER_REPORT.md`](MAINTAINER_REPORT.md).

## What caused the 001A failure

Lean v4.36.0 stores a precomputed axiom set for each constant when it writes a module. For the structure `toyvault.state.Vault`, the stored set is empty, while the set stored for its constructor has three axioms. All 15 theorems reach the missing axioms through `Vault`. Lean's report about them was incomplete, and this study's traversal was right.

The cause is a shared cache that keeps unfinished results, and it was already known: Lean issue [#15226](https://github.com/leanprover/lean4/issues/15226), fixed for v4.38 by [#17141](https://github.com/leanprover/lean4/pull/17141). **R1 confirms that explanation and claims no discovery.** 001A described the gap as unexplained, because it had not looked for upstream records.

## Measurements

- Of 283,736 stored sets in the ToyVault environment, 1,375 are incomplete. None has an axiom too many, and none lacks an axiom that the declaration names directly. Only `propext`, `Classical.choice` and `Quot.sound` are left out.
- All 87 inductive types counted in 001A are of the same kind.
- A transcription of Lean's algorithm predicts all 1,154 stored sets of the fixture.
- Fixture constants, of 384, that lose the axiom after import: v4.29.1: 0; v4.36.0: 6; v4.37.1: 6; v4.38.0-rc2: 0.

## The independent traversal

It was compared with a third method, a backward search from each axiom over 365,946 constants and 9.1 million dependencies. On all 403 theorems the two agree, with no unresolved names.

It overcounts in one situation: for two types declared together, it gives the first the axioms of the second even if the first never refers to it. The synthetic control shows this. It changes nothing in the ToyVault environment.

## Declared axioms and `sorry`

Tested in a private annex, whose hash the protocol fixed beforehand. The aggregate result: a declared axiom and `sorry` can be left out in the same way, for a type and for a theorem that only names the type. Every declaration that uses the axiom directly reports it. This stays within what upstream has published in [#17128](https://github.com/leanprover/lean4/issues/17128).

## Checkers

| Export | Lean checker | Nanoda 0.4.17 | OxiLean 0.1.7 |
|---|---|---|---|
| E1 fixture | accepted | accepted | accepted (408) |
| E2 16 claimed-proven obligations | accepted | accepted | accepted (5,614) |
| E3 refuted theorem, contains `sorryAx` | accepted | rejected: axiom not permitted | accepted (2,723) |
| E4 one proof changed | rejected | rejected | rejected |

- These are statements about kernel validity. Acceptance of E3 shows why that is separate from axiom reporting: a proof by `sorry` is valid relative to the axiom `sorryAx`. Nanoda refuses it because its configuration lists the permitted axioms. OxiLean was run without its comparison mode, which restricts axioms.
- OxiLean reported nothing unsupported. Its reader targets Lean v4.37.0-rc1; it read the v4.36.0 exports, which use the same format version.
- **Empty input.** Given an empty file, the Lean checker and Nanoda end with exit 0, and OxiLean refuses it. A pipeline that trusts the exit code alone would accept an export that failed. This was an unregistered probe.
- **Exit 139.** `leanchecker` crashed in 10 of 10 runs with 2 or 13 modules, also with one worker thread, and in 0 of 5 runs with one module. Known upstream: [#16267](https://github.com/leanprover/lean4/issues/16267), fixed by [#16320](https://github.com/leanprover/lean4/pull/16320). The 13 individual replays of 001A are unaffected.

## Limits

- One environment, one platform, and the releases listed. v4.30 to v4.35 were not run.
- The traversal, the backward search and the transcription share one author and Lean's own `getUsedConstants`. The exporter's separate walk agrees on the axioms of E1 to E3.
- The sealed run used fresh clones; toolchains, the Mathlib cache and Cargo downloads were already on the host.
- Still open from 001A: crate commit `8e15acf` is unresolved, and the match between the Rust code and the Lean model is untested. The three disclosed formatting axioms remain a conditional classification.

## For the reviewer

1. Does the replay reproduce this record? See [`REPLAY.md`](REPLAY.md).
2. Is an amended form of A03.3 to be registered for a new experiment? R1 proposes none as accepted. A possible starting point: compare the traversal with reverse reachability, and require every shortfall in Lean's report to be traced to a stored set.
3. Should anything be sent upstream? Lean has the fix. A note to Lusterna's maintainers is the only open option, and nothing has been sent.

The scripts, analysis and report were produced by Claude, working for the repository owner. No model was called during checking or replay.
