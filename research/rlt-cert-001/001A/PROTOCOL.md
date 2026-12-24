# RLT-CERT-001A — detailed controls and acceptance criteria

Status at commit: REGISTERED, nothing executed. Parent registration: [`../REGISTRATION.md`](../REGISTRATION.md) at `4bc57de3d0898f7fa90917cad6f1e1d2a8a52f06`. Where this file and the parent disagree, the parent governs.

## State of knowledge at registration

Read before this file was written (static reading only): the Rust sources, the extracted Lean model, the Spec sources, `report.md`, the stage submissions, the Lake manifests, the CI workflow, and `LusternaSpec/Check.lean`. The registering host has Rust, Python and Docker, and no Lean toolchain. Host reachability of the dependency servers was probed. No Lean file has been elaborated, no axiom set has been collected, no crate has been compiled, and no test has been run.

One consequence is declared here because it shaped the axiom policy: static reading shows that extracted functions refer to three axioms that `report.md` discloses, and that upstream's `unprovenAxioms` filter reports only `sorryAx` and axioms declared in the checked modules. The full axiom sets are therefore expected to be larger than upstream's output.

## Fixed inputs

- Baseline: `35025ba5f00e580cb42335e55ac896d3a58f6d4d`, tree `5b94990fc403ca756d314d1b00141206802b114f`
- Gitlinks: `deps/aeneas` `7d2dc3990a5947c7769da8ef5e16c028fc49b592`; `deps/solanalib` `8f3f5c6dcf4de6e175fecaefe6d589bdeb0b047e`
- Toolchain: `leanprover/lean4:v4.36.0`, plus the nine git package revisions in the parent registration
- Evidence root: `examples/toyvault_lusterna/lusterna/`

All work happens in a detached clone outside the evidence branch. Files added by this study live only under `research/rlt-cert-001/`. Audit files are elaborated against the built baseline from outside its source tree.

## Model-free boundary

Claude wrote the audit scripts and this protocol, and runs them as the developer. The verification itself (`lake`, `lean`, `cargo`, `python3`, `git`, `sha256sum`) calls no model, no model API, and no Lusterna agent. The scripts are plain text and can be read and rerun without any model.

## Checks

Every check is mandatory unless marked *supplementary*. A supplementary result is published and cannot raise or lower the verdict; a supplementary failure is listed as a finding.

### A01 — baseline and pins
- A01.1 Detached clone resolves to the baseline commit and tree; `git status --porcelain` is empty before the build.
- A01.2 Both gitlinks, as checked out, equal the fixed inputs.
- A01.3 `lean-toolchain` is `v4.36.0` in the ToyVault project, `lusterna-lib`, `lusterna-spec` and the Aeneas Lean backend, and the running `lean` reports 4.36.0.
- A01.4 The nine manifest revisions equal the registered revisions, and each checked-out package HEAD equals its manifest revision, after the build.
- A01.5 SHA-256 of every tracked file in the evidence root, and of OS, resources and commands with exit status, is recorded.
- A01.6 After all builds, tracked files of the baseline and both submodules are unchanged. A changed manifest is a silent update and is FAIL.

A download or resolution failure is BLOCKED.

### A02 — build
- A02.1 `lake build Extraction` exits 0.
- A02.2 `lake build Spec` exits 0.
- A02.3 The complete set of `declaration uses 'sorry'` diagnostics from Extraction and Spec is exactly one: `Spec/NoAssetsWithoutShares.lean`, `add_rewards_preserves`.
- A02.4 Extraction and Spec are rebuilt from deleted outputs with the network removed (`unshare -n`). If the host refuses the namespace: UNSUPPORTED, published as such.

Dependencies may be fetched with the network on. Mathlib may come from its published build cache; Aeneas, solanalib, lusterna-lib and lusterna-spec are compiled from source. The Mathlib cache is therefore a trusted input to A02.

Limits: 180 minutes for dependencies, 60 minutes each for Extraction and Spec. Exceeding one is TIMEOUT.

### A03 — obligations and axioms
- A03.1 The labelled obligations are enumerated from the compiled environment by the `lusterna` attribute, across all Extraction and Spec modules. The set equals the 17 registered names, with the registered property grouping.
- A03.2 Every other theorem declared in Spec modules is listed as a dependency lemma, with its axiom set.
- A03.3 For each theorem, the full transitive axiom set is collected by a traversal written for this study, which uses neither `Lean.collectAxioms` nor `Lusterna.Spec.check`. It must equal the result of `Lean.collectAxioms`.
- A03.4 For each of the 16 claimed-proven obligations, every axiom is ORDINARY or DISCLOSED as defined below.
- A03.5 `Spec.NoAssetsWithoutShares.add_rewards_preserves` depends on `sorryAx`, and is counted as not proved. No claimed-proven obligation depends on it.
- A03.6 Each DISCLOSED axiom has an inhabited type, proved in Lean from ORDINARY axioms only, so that the axiom adds no inconsistency.
- A03.7 Upstream's own `Lusterna.Spec.check` output is recorded beside the full sets, and the difference is explained.
- A03.8 *Supplementary*: if the pinned toolchain ships `leanchecker`, it replays the Extraction and Spec modules through the kernel. Absent: UNSUPPORTED.

Axiom policy, fixed before any set is collected:

| Class | Members |
|---|---|
| ORDINARY | `propext`, `Classical.choice`, `Quot.sound` |
| DISCLOSED | `Str.Insts.CoreFmtDisplay.fmt`, `error.VaultError.Insts.CoreFmtDisplay.fmt`, `alloc.string.ToString.Blanket.to_string`; each must also appear in the `report.md` axiom table and in `translate.json` `kept_axioms` |
| UNAPPROVED | everything else, including `sorryAx`, `Lean.ofReduceBool`, `Lean.trustCompiler`, axioms generated by `native_decide` or `bv_decide`, `LusternaLib.refMutWriteDropped`, and any Aeneas, solanalib or Mathlib axiom |

DISCLOSED is a judgement of this protocol: these are opaque string-formatting functions on error paths. The number of obligations that are clean under the stricter ORDINARY-only reading is published too, so a reviewer can apply that reading instead.

### A04 — published refutation
Witness: the vault returned by `Vault::new`, then `add_rewards(1)`.
- A04.1 Lean: a proof of the negation of the exact type of `Spec.NoAssetsWithoutShares.add_rewards_preserves`, taken from the compiled declaration and not retyped. Its axioms are ORDINARY or DISCLOSED.
- A04.2 Lean: the witness is reachable. `Vault.new admin` returns a vault with 0 shares and 0 assets, and `add_rewards` with 1 returns `Ok` and a vault with 0 shares and 1 asset.
- A04.3 Rust: the same witness, executed against the original crate `examples/toyvault` and the revised crate with the `lusterna` feature off and on, using dependency versions from the published `Cargo.lock` files.

A04 is PASS if A04.1 and A04.2 pass, or if A04.3 passes; each part is reported separately, and the scope of the evidence is stated as what passed. This is a property of an illustrative fixture. It is no statement about a deployed program.

### A05 — report integrity
- A05.1 `report.md`, `properties.json`, both `lusterna.json` property lists, `formalize.json`, `prove.json` and the compiled inventory agree on property IDs, titles, theorem names, grouping and status, with no missing, duplicate or extra row. The crate-root `lusterna.json` holds the three user-written properties and is compared as a subset.
- A05.2 Summary counts in `report.md` equal counts recomputed from its rows.
- A05.3 The statuses in `prove.json` agree with the axiom audit: Proven has no `sorryAx`, Refuted has it.
- A05.4 The commits named in `report.md` are looked up. A commit that cannot be resolved is recorded as INCONCLUSIVE provenance and does not fail A05, as the parent registration anticipates.

A05 speaks to agreement between records. It says nothing about whether a statement captures its informal property; that is 001B and 001C. Observations on that subject are listed as observations only.

### A06 — sealing and negative controls
- A06.1 A manifest with SHA-256 of every evidence file, the baseline, and the verdicts verifies.
- A06.2 The validator accepts the untouched record (positive control).
- A06.3 Each negative control, run on an isolated copy, is rejected for its intended reason:

| ID | Mutation | Expected rejection |
|---|---|---|
| NC1 | status row removed from `prove.json` | missing status |
| NC2 | a claimed-proven theorem deleted from the compiled project | missing obligation |
| NC3 | a claimed-proven proof replaced by `sorry`, then compiled | `sorryAx` in a Proven obligation |
| NC4 | a claimed-proven proof replaced by an added axiom, then compiled | unapproved axiom |
| NC5 | the refuted theorem relabelled Proven | `sorryAx` in a Proven obligation |
| NC6 | one byte of a sealed evidence file changed | hash mismatch |
| NC7 | manifest naming another baseline commit | stale baseline |
| NC8 | a sealed file removed | missing evidence |

- A06.4 The baseline is unchanged after the controls (A01.6 is evaluated last).
- A06.5 A replay entry point runs from a pinned commit with one terminal command.

## Verdicts

Vocabulary: PASS / FAIL / BLOCKED / UNSUPPORTED / TIMEOUT / INCONCLUSIVE. A group takes the worst status of its mandatory checks, except for the A04 rule above. 001A as a developer run is PASS only if all six groups are PASS.

A developer PASS leaves the acceptance status at **PENDING INDEPENDENT REPLAY**. Only a reviewer's own run on another machine, and the reviewer's decision, can change that.

## Deviations

Criteria are frozen by this commit. Scripts are written afterwards and may be debugged; a failed attempt that changes a script is recorded. Any change to a criterion, or any departure from it, goes in `DEVIATIONS.md` with the time and reason, and the original text here stays as it is.

## Stop

Work stops at the acceptance gate. 001B is untouched, `main` is unchanged, and no upstream pull request is opened.
