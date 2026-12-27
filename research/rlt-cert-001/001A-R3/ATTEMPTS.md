# RLT-CERT-001A-R3 — attempts

| Step | Result |
|---|---|
| Reproduction on the frozen code, from commit `7b66885`'s parent | first run; kept as `reproduction.json` |
| Candidate on all cases, before commit | 80 of 80 on the first run; regression 38 of 38 |
| Same, after three additions listed in `DEVIATIONS.md` | 80 of 80; 38 of 38; 15 of 15 weakenings caught |
| Sealed run from a fresh clone at `33f4ca4` | PASS, exit 0; kept as `developer/` |

A first run without a failure says little by itself, since the same author wrote cases and candidate. The weakenings (H4.1) are the test of whether the cases can fail.
