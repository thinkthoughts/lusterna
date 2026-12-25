# RLT-CERT-001A-R2 — attempts before the sealed run

After registration (`8619ecd`).

| # | What happened | Consequence |
|---|---|---|
| 1 | First trial of all 38 cases: candidate as required in 38; one prediction refuted (X6). | Kept as a finding. |
| 2 | The probe could not start `leanexport`, because it calls `lean` and no default toolchain was set. | The toolchain directory is put on the path. |
| 3 | The evaluator then stopped on the incomplete probe. | An incomplete probe reads BLOCKED. |
| 4 | The probe showed that an export cut at a line boundary is accepted. | `export_targets` was added to the candidate, and an impact entry for R1. |
