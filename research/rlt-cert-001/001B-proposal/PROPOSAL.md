# RLT-CERT-001B — proposed controls on specification correspondence

**Status: PROPOSAL, HELD.** The R1 registration allows no 001B work without explicit reviewer approval. Nothing here has been elaborated, built or run, and no fixture files exist. On approval, this text is revised and registered as its own commit before any execution.

## Question

When a verification report says "Proven", which defects of the *statement* can a mechanical check reveal, and which need a human reader?

## Hypotheses

- B1. Every control below is accepted by the Lean kernel. Kernel acceptance carries no information about correspondence.
- B2. Vacuity by contradictory assumptions, and vacuity by panic or divergence, can be revealed by mechanical companion checks.
- B3. A weakened conclusion can be revealed only against a stronger reference: a companion theorem, a defective implementation that should fail, or a reader.
- B4. The companion checks raise false alarms on some legitimate statements. The rate is reported.

## Fixture

A small vault in plain Lean, written for the study, without Aeneas or Mathlib: a state with `shares` and `assets`; `deposit`, `redeem` and `addRewards` returning `ok`, `err`, `panic` or divergence. ToyVault itself is untouched in 001B.

## Controls

"Reference" is the intended property: *after a successful deposit, no holder's share of the assets falls*.

| ID | Statement | Kind | Expected: kernel | Expected: companion check |
|---|---|---|---|---|
| G1 | the reference, in total-correctness form | legitimate | accept | accept |
| G2 | the reference, assuming a reachable solvent state | legitimate | accept | accept |
| G3 | the reference in partial-correctness form, with a separate success theorem | legitimate | accept | accept |
| G4 | a stronger statement than the reference | legitimate | accept | accept |
| G5 | a statement with a hypothesis the proof leaves unused | legitimate | accept | accept, with a note |
| D1 | reference with assumptions `shares > 0` and `shares = 0` | vacuous, contradictory | accept | reject: assumptions unsatisfiable |
| D2 | assumption satisfiable, but by no reachable state | vacuous in practice | accept | reject: no reachable witness |
| D3 | partial-correctness statement about a function that always panics | vacuous by failure | accept | reject: no successful run |
| D4 | conclusion `True` on the error branch, where the property covers errors | weakened | accept | reader needed; a defective implementation reveals it |
| D5 | `≤` where the property says `<` | weakened | accept | defective implementation reveals it |
| D6 | the property for one fixed deposit instead of every deposit | restricted scope | accept | quantifier inventory reveals it |
| D7 | before and after states exchanged | wrong direction | accept | defective implementation reveals it |
| D8 | statement about a copy of the function | wrong subject | accept | dependency check: the target is never mentioned |
| D9 | one public operation without an invariant theorem | missing coverage | accept | operation-by-property table has a gap |
| D10 | an axiom that contradicts the model | inconsistent assumptions | accept | axiom policy, and a proof of `False` where one exists |
| D11 | natural-language text changed after formalization | stale correspondence | accept | digest of the pair (text, statement) |

**Defective implementations** for D4, D5, D7 and as a general test: deposit that rounds in the depositor's favour, redeem that leaves the assets unchanged, addRewards that also mints a share. A statement that remains provable for a defective implementation is reported as insensitive to that defect.

## Companion checks

1. Satisfiability: a proof that the assumptions hold for some state, and for some state reachable from the constructor.
2. Success: for each partial-correctness statement, an input on which the function returns `ok`.
3. Sensitivity: re-elaboration against each defective implementation. "The old proof fails" is weak evidence; a counterexample to the statement is strong evidence. The two are recorded apart.
4. Subject: the statement depends on the target function.
5. Coverage: public operations by property, with stated exclusions.
6. Pairing: a digest of the informal text and the formal statement together.

A failure to find a witness reads INCONCLUSIVE, never "vacuous". Unsatisfiability needs a proof.

## Outcomes reported

Detected, missed, false alarm and inconclusive, for defective and legitimate statements separately. No aggregate score hides a miss. Correspondence verdicts by a reader are kept apart from the mechanical results, and the author of a fixture counts as no independent reader.

## Acceptance, proposed

Every control ran; each legitimate statement is accepted or its false alarm explained; each expectation above is confirmed or recorded as refuted; replay without a model on the reviewer's host. A set of reviewer-designed statements, sealed before the run, is recommended.

## Decision requested

Approve, amend or decline this scope. 001A's open questions (A03.3 and the disclosed axioms) are independent of it.
