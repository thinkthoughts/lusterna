# RLT-CERT-001A-R1 — acceptance addendum

**Status: ACCEPTED within its registered scope.** Decision of the project owner, consolidated reviewer decision of 2026-12-27, section 1. Written down by the developer; this file adds no verification of its own.

| | |
|---|---|
| Source replayed | `d613794c88c56d7527a16d03733f6ce4ee4f2f63` |
| Sealed developer evidence | commit `d55e9856635b625cd77d9a325881ec5105d61a67`; the source commit adds only the replay guide and one deviation note |
| Mandatory checks | 21 PASS |
| Optional checks | 2 PASS |
| Registered predictions | 7 of 7 confirmed |
| Evidence files | 152, each hash-verified by the archive reviewer; none missing, none unexpected |
| VPS archive | `rlt-cert-001a-r1-vps-evidence.tar.gz` |
| Archive SHA-256 | `d3917db56947f44c39d0a44d8c66b1683f1ddd7441fe6b770fd76018ad0e1de9` |
| VPS manifest SHA-256 | `ec196415b2f7ac4fd0c68fd4e58f00f31d72e48f017fc6d4f9a540e74089504b` |
| Developer manifest SHA-256, for comparison | `69f1420eded1c0cf0c2679415bda48cc489a50c95a7d06084b858873a6997c69` |

The VPS figures and digests are **as reported by the owner**. The developer has not received the archive and did not check them. The two manifests differ because each run seals its own environment and logs.

## Accepted

The difference behind A03.3 comes from Lean 4.36.0, which can store incomplete axiom sets (Lean #15226, corrected by #17141). In the examined environment 1,375 of 283,736 stored sets were incomplete, and only ordinary axioms were left out. No discovery is claimed.

## Preserved

- **001A stays FAIL on A03.3.** R1 explains the cause and changes no verdict.
- **R06.4** passed in the sealed developer run on a placeholder replay guide. The deviation stands as recorded.
- **The original failed infrastructure attempt** of the VPS run is kept. Its record is in the operator's custody; the developer holds no details of it.
- The private annex stays private. Its digest and the aggregate result are the only public parts.

## Outside this acceptance

Correctness of the Rust program, correspondence of the specification with intended behaviour, soundness of Lean or of the checkers, and the general soundness of our harness. G01 in R3 later showed that R1's logs are not bound to their steps.
