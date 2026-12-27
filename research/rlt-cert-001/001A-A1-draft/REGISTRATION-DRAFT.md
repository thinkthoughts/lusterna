# RLT-CERT-001A-A1 — draft of a prospective amendment to A03.3

**Status: PREPARED, NOT REGISTERED, NOT RUN.** Preparation authorized on 2026-12-27. Registration and execution need the reviewer's approval.

**The original stays.** A03.3 required our axiom sets to equal those of `Lean.collectAxioms`. They differed for 15 of 403 theorems, so 001A is FAIL. This amendment is a separate experiment with its own verdict. A pass here repairs, replaces or overrides nothing.

**It is written after the result is known.** The 15 differences and their cause come from 001A and R1. On the same data a pass confirms an explanation and predicts nothing. The new information can come only from the controls and from the second environment below.

## Question

Which comparison would have been a sound criterion, given that Lean 4.36.0 can store incomplete axiom sets?

## Proposed criterion A03.3a

For each of the 403 theorems:
1. Our set contains the stored set. An axiom that Lean reports and we do not is a FAIL.
2. Each additional axiom in our set comes with a dependency path from the theorem to the axiom. Every edge of the path is checked in the compiled environment.
3. An additional axiom that is not ordinary is a FAIL, reported by name, whatever its path. Incomplete storage may explain a missing ordinary axiom. It never excuses a hidden `sorryAx`.
4. Our set equals that of a second route that does not use the stored sets: the axioms of the theorem's own export, one export per theorem.

## Controls

| ID | Situation | Required |
|---|---|---|
| L1 | theorem with equal sets | accept |
| L2 | one of the 15, with valid paths | accept, listed as explained |
| F1 | our set lacks an axiom that Lean reports | FAIL |
| F2 | an extra axiom without a path | FAIL |
| F3 | a path with one false edge | FAIL |
| F4 | `sorryAx` reached by a valid path and absent from the stored set | FAIL |
| F5 | an unapproved axiom, as F4 | FAIL |
| F6 | the second route yields another set | FAIL |
| F7 | the second route crashes, or its export lacks the theorem | INCONCLUSIVE |

If a control would show how to hide an unapproved dependency, its construction stays in the private annex, and only the aggregate result is published.

## A test that can fail

Predict, before running, that a Lean version containing #17141 gives equality for all theorems of the plain-Lean fixture `001A-R1/reproduction`, while 4.36.0 does not. ToyVault itself stays at its pin: moving its toolchain would test another artifact.

## Conditions

Runs on the R3 evaluation code only after R3's independent acceptance. Outcomes: PASS, FAIL, INCONCLUSIVE, BLOCKED. Report line: "001A: FAIL on A03.3. A1: *result*, a later and separate criterion."

## Decision requested

Approve, amend or decline A03.3a, the controls and the version test.
