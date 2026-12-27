# RLT-CERT-001A-R2 — acceptance addendum

**Status: ACCEPTED within its registered scope, not as certification of general harness soundness.** Decision of the project owner, consolidated reviewer decision of 2026-12-27, section 1. Written down by the developer; this file adds no verification of its own.

| | |
|---|---|
| Source replayed | `f796d0a622ccceb24353edfbc6b9b7e292bd31a4` |
| Registered candidate cases | 38 of 38 responded as required |
| Mandatory checks | 7 PASS |
| Optional check T1 | **BLOCKED** on the VPS; it passed in the developer run only |
| Developer and VPS compared | same cases, checks, impact and extras |
| Evidence files | 34, each hash-verified by the archive reviewer; none missing, none unexpected |
| VPS archive | `rlt-cert-001a-r2-vps-evidence.tar.gz` |
| Archive SHA-256 | `a74588ee97410a59d0f59411a0abb09eabf111f675d58e56236167865bad7778` |
| VPS manifest SHA-256 | `9e926f0aadc9cffe6238b3deeb4d2644a1a9dff2dd1a0f40cdefefc76ab49ffb` |
| Developer manifest SHA-256, for comparison | `5a1cf5323b8d464910ab30a1dfda33ec09a831f4184c4de89ae437cd592dc713` |

The VPS figures and digests are **as reported by the owner**. The developer has not received the archive and did not check them. The developer manifest lists 50 files, 16 of them from T1; without T1 that gives the 34.

## Accepted

Of 25 planted faults the 001A and R1 harness handled 5 correctly, missed 13, misnamed 4 and crashed on 1; in 2 cases it ended with exit 0 for a verdict other than PASS. The R2 candidate answered its registered cases as required.

## Preserved

- **001A stays FAIL on A03.3.**
- Prediction X6 was refuted and stays recorded as refuted.
- T1's observation on empty and cut exports rests on the developer run alone.

## Outside this acceptance

The reviewer found three weaknesses in the R2 candidate, G01 to G03. R3 reproduced all three. The R2 candidate is superseded for further use and stays frozen as evidence. It is not integrated into RLT-RV or the SDK.
