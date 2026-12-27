# RLT-CERT-001A-R3 — report

**Developer result: PASS, 9 of 9 mandatory checks. Awaiting independent acceptance.** The verdict of 001A stays FAIL on A03.3.

The reviewer's three concerns about the R2 candidate are real. All three were reproduced on the frozen code before any replacement was written, and all are faults of our own harness. None concerns Certora, Lusterna or ToyVault.

| | Concern | Frozen R2 candidate | Shown by |
|---|---|---|---|
| G01 | a mandatory step without a log binding | record passes, even with the log edited or with no receipt at all | B04 to B06 |
| G02 | a crash satisfies a step that is expected to fail | passes for a crash, abort, timeout, kill, missing tool and wrong option | E02 to E07 |
| G03 | a crash after rejection-like text | read as a proof rejection, also with a real process that printed the text and then received SIGSEGV | K08 to K11, Q02 |

Of the 80 registered cases, 70 have a prediction for the frozen code. All 70 were confirmed. The frozen code misjudged 48 of the 59 faults among them.

## Candidate

`candidate/rlt_verdict3.py`, standard library only. It gives the required response in 80 of 80 cases, among them all 13 legitimate controls. All 38 R2 cases still meet their R2 criteria, run by R2's unchanged case runner through a disclosed adapter. Each of 15 registered weakenings of the candidate fails at least one case.

What changed:
- **Binding.** Each step has exactly one receipt entry with run, step, command, exit, log name and digest. The receipt's own digest must come from outside the directory. Without it the result cannot be PASS.
- **Expected failure.** The offline probe must end with exit 7 and curl's connection message.
- **Order.** Crash, timeout, kill and missing tool are decided before any message is read.
- **Identity.** A rejection or acceptance names one theorem. Its kind and statement are compared through a content digest of the export.
- **Dimensions.** Evidence integrity, execution provenance, proof validity and specification correspondence are reported apart.

## Two results that need attention

**Nanoda does not name what it rejects.** Its rejection of the changed proof is a Rust panic with exit 101. Alone, it now reads AMBIGUOUS. It counts as a rejection of `m63` only beside an accepted twin export that differs in the proof of `m63` alone. R1 said that Nanoda rejects E4. That stands, and the twin check now supports the attribution.

**The sealed 001A record has no receipt.** On it the candidate reports:

| Dimension | Result |
|---|---|
| Evidence integrity | PASS |
| Execution provenance | INCONCLUSIVE |
| Proof validity | FAIL, the same 15 collector disagreements |
| Specification correspondence | PASS, against the registered formal statements |

This revises nothing. It states a gap that R2 had already reported as open (X7).

## Effect on accepted results

- G02: the sealed offline probe ended with exit 7 and the connection message, so its conclusion holds.
- G03: the sealed rejections of E4 ended with 1, 1 and 101, not with a crash signal. leanchecker and OxiLean name `m63`; for Nanoda see above.
- G01: 001A and R1 bound no log to its step. That stays open in principle. The independent VPS runs are the answer to it.

## Limits

- A process of the same user can forge log and receipt together while the run lasts.
- Message forms are those of leanchecker 4.36.0, Nanoda 0.4.17 and OxiLean 0.1.7. For OxiLean only `TypeMismatch` counts as a rejection, the one reason on file. Other real rejections will read AMBIGUOUS until registered.
- Many fault cases are edited records or messages. Only the five runner cases start real processes.
- The regression adapter supplies receipts, targets and twins that R2's interface lacks. For the two large exports it takes target names from OxiLean's sealed list, without statement digests.
- "Specification correspondence" is agreement with registered formal statements. Whether they express the intended behaviour of the Rust program is the question of 001B.
- Candidate, cases and weakenings have one author. Reviewer-designed cases would test more.
- 80 cases show the response to these faults, and no general soundness.
