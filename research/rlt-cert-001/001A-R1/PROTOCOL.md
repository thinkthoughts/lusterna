# RLT-CERT-001A-R1 — detailed controls and criteria

Status at commit: REGISTERED, no R1 experiment performed. Parent: [`REGISTRATION.md`](REGISTRATION.md) at `17431401dff283cf63d61aa7b3cc92a382817fbb`, which governs where the two differ.

The 001A verdict stays **FAIL** on A03.3, whatever R1 finds. An R1 PASS means the registered investigation was completed.

## State of knowledge at registration

Known from 001A: 15 of 403 theorem sets differ; 87 of 4,418 inductive types report fewer axioms than a constructor; two small local tests (1 and 12 structures) did not reproduce the gap; `leanchecker` ended with exit 139 when given several modules.

Read before this file was written, without running any experiment:
- `Lean/Util/CollectAxioms.lean` at v4.36.0, v4.37.0, v4.37.1 and v4.38.0-rc2. The first three are byte-identical (SHA-256 starts `b39bd22253a76816`), and the v4.36.0 file is the one shipped in the toolchain.
- Public upstream records: issue [#15226](https://github.com/leanprover/lean4/issues/15226), PRs [#13117](https://github.com/leanprover/lean4/pull/13117), [#15385](https://github.com/leanprover/lean4/pull/15385), [#15556](https://github.com/leanprover/lean4/pull/15556), [#17141](https://github.com/leanprover/lean4/pull/17141), issue [#17128](https://github.com/leanprover/lean4/issues/17128), and the v4.38.0 release notes.
- The sources or documentation of `leanexport`, `leanchecker`, Nanoda and OxiLean.

Issue #15226 describes this gap, its cause and a reproduction, and predates this study. **R1 therefore claims no discovery.** It tests whether that explanation accounts for the 001A observations.

## Hypothesis

H1 (from #15226): when Lean writes a module, it computes the axiom sets of all its constants in one pass with a shared cache. While a constant is being processed, the cache holds an empty placeholder for it. If the pass enters an inductive type through its constructor, the type's set is computed while the constructor's placeholder is empty, and is stored without the axioms of the field types. Importing files read the stored set.

Competing explanations, each with the observation that would support it:

| ID | Explanation | Would be supported by |
|---|---|---|
| C1 | This study's traversal follows edges outside Lean's own relation and overcounts | the missing axioms are unreachable under relation D below |
| C2 | Bodies hidden by the module system | the gap needs a `module` file |
| C3 | Stale build products | the gap goes away after a clean rebuild |
| C4 | The fault is in the query, with correct stored data | stored sets read from the `.olean` are complete |
| C5 | A kernel fault | a checker rejects an affected declaration |

## Relation D

The dependency relation that `CollectAxioms.collect` states in v4.36.0: axiom → type; definition, theorem, opaque → type and value; constructor → type; recursor → type; inductive → type and constructors; quotient primitives → nothing. "Complete" means equal to the axioms reachable under D. The 001A traversal follows D and in addition: quotient type; constructor → its inductive; recursor → rule bodies and the types in its block; inductive → all types of its block.

## Inputs

- Lean `v4.36.0`, commit `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9`; its bundled `leanexport` (lean4export 3.1.0), `leanchecker`, and `nanoda_bin` 0.4.17.
- Lusterna baseline `35025ba5f00e580cb42335e55ac896d3a58f6d4d`, built by the unchanged 001A `replay.sh` stages `setup deps build`.
- 001A `tools/Audit.lean`, unchanged.
- Additional releases, for fixtures only: `v4.29.1`, `v4.37.1`, `v4.38.0-rc2`.
- OxiLean `906967a92fe89636fbf6c03b4baba748c0d30345` (0.1.7). Upstream publishes no `Cargo.lock`; the one generated here is sealed with the evidence.

No model is called by any script.

## Checks

A check is **complete** when it ran and its result is recorded, including a refuted prediction. Predictions are marked CONFIRMED, REFUTED or INCONCLUSIVE, separately from the status of the check. Status vocabulary: PASS / FAIL / BLOCKED / UNSUPPORTED / TIMEOUT / INCONCLUSIVE. All checks are mandatory unless marked *supplementary*.

### R01 — the original disagreement
- R01.1 Pins: Lean commit, collector source hash, baseline commit and tree, clean sources.
- R01.2 The unchanged 001A audit on the rebuilt baseline gives 403 theorems and the same 15 disagreements with the same sets as the sealed 001A record.
- R01.3 For each of the 15 and each missing axiom: a dependency path under D from the declaration to the axiom, and the first constant on it whose stored set is complete although the constant before it is incomplete. Stored sets are read from the `.olean` files. Class STORED_INCOMPLETE if the stored set is smaller than the D set, WALK_DIFFERENCE if the two agree and only this study's relation differs. PASS when all 15 are classified. Prediction: all STORED_INCOMPLETE, each through an inductive type.
- R01.4 The same classification for the 87 inductive types.

### R02 — imported and local reporting
- R02.1 Fixture: a file with 64 structures `S0` to `S63`, each with a field of type `Fin (pick + 1)`, where `pick` is a definition that uses `Classical.choice` (the construction of #15226). For each: the type, constructor, projection, recursor, a theorem that names only the type, and a theorem that uses the constructor. Axiom sets are printed in the defining file and in an importing file. Prediction: complete in the defining file; after import, at least one type and its type-only theorem are incomplete, and every constructor is complete.
- R02.2 Mechanism: a transcription of the v4.36.0 algorithm, with the order of entry as a parameter. Prediction: type first gives a complete set, constructor first an incomplete one, a fresh cache per constant always a complete one. The fixture's stored data must be consistent with this.
- R02.3 C1 to C5 are each tested and reported. For C2 the fixture is built as an ordinary file and as a `module`.
- R02.4 Releases: the fixture on `v4.29.1`, `v4.36.0`, `v4.37.1`, `v4.38.0-rc2`. Prediction: complete, incomplete, incomplete, complete.

### R03 — validating the traversal
- R03.1 The differences between the traversal and D are listed, with their effect measured.
- R03.2 A third method, reverse reachability from each axiom over the whole imported environment, computed for D and for the traversal's relation. The traversal's sets on all 403 theorems must equal the second. Reported: theorems where the two relations differ (overcount against D), theorems where the traversal misses a D axiom (undercount), unresolved names, and, for every constant with stored data, whether that data is complete under D.
- R03.3 Synthetic cases with expected sets fixed here, using ordinary axioms. `pick` stands for a definition using `Classical.choice`:

| Case | Expected |
|---|---|
| theorem with an axiom in its type only | Classical.choice |
| theorem with an axiom in its proof only | Classical.choice |
| opaque constant with an axiom in its value | Classical.choice |
| structure with an axiom in a field type | Classical.choice |
| recursor of that structure | Classical.choice |
| mutual inductives, axiom in the constructor of one, the other refers to it | Classical.choice for both |
| nested inductive through `List` with an axiom in a field type | Classical.choice |
| theorem that uses `propext` through a lemma in another module | propext |
| axiom-free theorem beside an unused definition that uses an axiom | none |
| axiom named only in a string and a comment | none |
| theorem that uses `Quot.sound` | Quot.sound |
| mutual inductives where only the second refers to the first, axiom in the second: the first | none under D |

The last case is expected to show an overcount by the traversal, which follows `all`.
- R03.4 Declared axiom and `sorry`: run from a private annex, SHA-256 of `ANNEX.md` followed by `gen.py`: `5deca7728af0633495a93a0629832d332a7b9d95884cac9a4c18a7836aba4802`. See Disclosure.

### R04 — checkers
Kernel validity only. Acceptance by a checker is no evidence about axiom reporting, and agreement between checkers is no proof of completeness.

- R04.1 Exports with `leanexport`: E1 the fixture theorems of R02; E2 the 16 claimed-proven obligations; E3 the refuted theorem; E4 E1 with one proof changed so that it no longer proves its statement.
- R04.2 Runs: `leanchecker --from-export`, `nanoda_bin`, `oxilean-verify` on E1 to E4. Limits: 30 minutes each, and host memory; a kill by the kernel is recorded as a resource failure. Nanoda permits the three ordinary axioms, plus the three axioms disclosed by Lusterna for E2 and E3. Prediction: E1 and E2 accepted, E4 rejected by all, E3 rejected by Nanoda for `sorryAx`. OxiLean's `unsupported` is reported as such and never as accepted.
- R04.3 The axioms present in each export, which `leanexport` finds by its own walk, are compared with the D sets.
- R04.4 *Supplementary*: `leanchecker` given 1, 2 and 13 modules, five runs each; exit codes are recorded. This is separate from the 13 individual replays of 001A.

R04 passes when every run has a recorded outcome and E4 is rejected by every checker that reads it.

### R05 — reproduction and report
- R05.1 The smallest fixture found by a fixed procedure: take the lowest-numbered affected structure of R02.1, remove everything else, and restore declarations only if the gap disappears. It must show the gap with two files and three commands on v4.36.0.
- R05.2 A maintainer report with observation, source-level explanation, scope, uncertainty and existing upstream records kept apart. It is a draft for the reviewer; nothing is posted.

### R06 — sealing
- R06.1 SHA-256 manifest of logs, results and generated fixtures; it verifies.
- R06.2 Negative controls on copies: a changed byte, a removed file and another baseline commit are rejected; a classification run with the stored sets replaced by complete ones reports no STORED_INCOMPLETE, and one with a planted incomplete set reports it.
- R06.3 The 001A evidence directory and both earlier branches are unchanged.
- R06.4 A replay from a fresh clone, with a resource estimate.

## Disclosure

Public evidence uses ordinary axioms only, and describes nothing beyond what the upstream records above already publish. The declared-axiom and `sorry` tests go to the reviewer in the annex. The public record states the aggregate result. If the annex finds more than upstream has published, work stops there and the public record says only that a private finding exists.

## Verdict

R1 is PASS if every mandatory check is PASS, otherwise the worst status. Refuted predictions are findings and leave the verdict alone. The result is a developer result until the reviewer's replay and decision.

## Deviations

Criteria are frozen by this commit. Changes go to `DEVIATIONS.md` with time and reason. Failed attempts go to `ATTEMPTS.md`.
