# RLT-CERT-001 — reconciled baseline, 2026-12-25 (UTC)

A summary of records that already exist. It changes none of them.

## Standing

| Stage | Developer result | Independent replay on record | Acceptance |
|---|---|---|---|
| 001A | **FAIL** on A03.3; every other mandatory check PASS | Reproduced on the owner's VPS (intake in the R1 registration): same verdicts | Not accepted |
| 001A-R1 | PASS (investigation completed) | None recorded in this repository | Reviewer gate pending |
| 001A-R2 | Registered here | — | — |
| 001B | Proposal only, see [`../001B-proposal`](../001B-proposal/PROPOSAL.md) | — | **Held**: the R1 registration requires explicit reviewer approval |
| 001C, 001D, 001E | Roadmap entries | — | Not authorized |

## Original acceptance criteria (001A)

All mandatory A01 to A06 checks pass; all 16 claimed proofs are independently checked without unapproved axioms; the published refutation has independent evidence within its scope. An unresolved or unsupported check prevents full acceptance. A developer replay is no independent replay. These stand as written.

## Reproduced failures, causes and corrections

| Finding | Class | Cause | Status |
|---|---|---|---|
| A03.3: 15 of 403 axiom sets differ | Verification system (Lean toolchain) | Incomplete axiom sets stored by Lean v4.36.0; Lean issue #15226 | Cause established by R1. The FAIL stands. Fixed upstream for v4.38; the pin stays at v4.36.0 |
| `leanchecker` exit 139 with two or more modules | Verification system (Lean toolchain) | Freed name in a cache; Lean issue #16267 | Worked around by one process per module |
| Checkers accept an empty export with exit 0 | Verification system (`leanchecker`, Nanoda) | An empty file holds nothing to reject | R1 guards on content |
| Empty export E1 in an R1 attempt | Harness | Wrong search path in our script | Corrected before the sealed run |
| R06.4 passed on a placeholder | Harness | The check tested existence only | Recorded as an R1 deviation |
| Crate commit `8e15acf` unresolved | Provenance | Named in the published report, absent from the repository | Open |

**No defect of Certora's software has been established by this programme.** `Lusterna.Spec.check` inherits the Lean limitation; its results for the 17 obligations are right.

## Open technical questions

1. Is an amended A03.3 to be registered as a new experiment?
2. Are the three disclosed string-formatting axioms acceptable (16 of 16), or does the stricter reading apply (2 of 16)?
3. Does the Lean model match the Rust code (001C)?
4. Do the 17 statements express their informal properties (001B, 001C)? 16 of them are partial-correctness statements.
5. How robust is this programme's own harness? (R2)

## Independent acceptance still required

- The reviewer's replay of R1 at `d55e9856635b625cd77d9a325881ec5105d61a67` and a decision on it.
- The reviewer's decision on 001A.
- For R2: its own replay and decision.

## Pins

| Item | Value |
|---|---|
| Lusterna baseline | `35025ba5f00e580cb42335e55ac896d3a58f6d4d`, tree `5b94990fc403ca756d314d1b00141206802b114f` |
| Aeneas, solanalib | `7d2dc3990a5947c7769da8ef5e16c028fc49b592`, `8f3f5c6dcf4de6e175fecaefe6d589bdeb0b047e` |
| Lean | v4.36.0, `611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9` |
| Lake packages | the nine revisions of the parent registration |
| Branch `rlt-cert-001a` | `2818e4f10e051ddeb970aa1ac68dc3224de84cc2`; evidence `284fac59607defc373b792fe1b4715c21fc69324` |
| Branch `rlt-cert-001a-r1` | `d613794c88c56d7527a16d03733f6ce4ee4f2f63`; evidence `d55e9856635b625cd77d9a325881ec5105d61a67` |
| `main` | equal to the baseline |
| Private annex of R1 | SHA-256 `5deca7728af0633495a93a0629832d332a7b9d95884cac9a4c18a7836aba4802`, held by the reviewer |
