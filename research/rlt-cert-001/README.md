# RLT-CERT-001 — verification research on Lusterna's ToyVault example

Independent research by RLT-FRO on the fork [thinkthoughts/lusterna](https://github.com/thinkthoughts/lusterna). Lusterna is Certora's project. Certora has not reviewed or endorsed this work. Baseline: `35025ba5f00e580cb42335e55ac896d3a58f6d4d`.

*Status of 2026-12-27.*

| Stage | Question | Status |
|---|---|---|
| [001A](001A/REPORT.md) | Do the published ToyVault proofs replay, and with which axioms? | Developer verdict **FAIL** on A03.3, preserved |
| [001A-R1](001A-R1/REPORT.md) | Why do the axiom sets differ? | **Accepted** within registered scope · [addendum](acceptance/R1-ACCEPTANCE.md) |
| [001A-R2](001A-R2/REPORT.md) | Does our own harness catch planted faults? | **Accepted** within registered scope · [addendum](acceptance/R2-ACCEPTANCE.md) |
| [001A-R3](001A-R3/REPORT.md) | Are the reviewer's concerns G01 to G03 real, and can they be closed? | Developer PASS, **awaiting independent acceptance** |
| [001A-A1](001A-A1-draft/REGISTRATION-DRAFT.md) | What would be a sound criterion in place of A03.3? | Draft, not registered |
| [001B](001B-proposal/STATUS.md) | Which defects of a specification can be found mechanically? | Conditionally approved, **held** |

## Findings about ToyVault's proofs

- All 17 registered obligations were found in the compiled environment, and the proofs replay from source.
- 16 are claimed proven. **2 of 16** use ordinary axioms alone. With three disclosed string-formatting axioms it is 16 of 16 ([policy](acceptance/AXIOM-POLICY.md)).
- The seventeenth is published by upstream as refuted. The refutation was proved in Lean and executed in Rust.

## Findings elsewhere

- **Lean toolchain.** 4.36.0 can store incomplete axiom sets. Known upstream (#15226) and corrected (#17141). This caused A03.3.
- **Our harness.** It missed or misnamed most planted faults in R2, and the R2 replacement had the three weaknesses that R3 reproduced.

No defect in Lusterna or in any Certora product was found or is claimed.

## Limits

- One example program at one commit. Nothing here speaks for Certora's Prover or for other Lusterna projects.
- Proofs concern the Lean model that Charon and Aeneas extract from the Rust source. The extraction is trusted.
- Whether the formal statements express the intended behaviour is open. That is 001B.
- `report.md` names a crate commit, `8e15acf`, that is absent from the repository (A05.4, INCONCLUSIVE).
- 001A and R1 did not bind logs to steps.
- Developer, VPS operator and archive reviewer are distinct roles under one owner ([roles](acceptance/ROLES.md)).
