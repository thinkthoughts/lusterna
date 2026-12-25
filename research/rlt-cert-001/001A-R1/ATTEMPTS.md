# RLT-CERT-001A-R1 — attempts before the sealed run

After the protocol was pushed (`d147403`). The sealed run repeats every stage.

| # | What happened | Consequence |
|---|---|---|
| 1 | The census script failed to compile: a function named `main` has a fixed type in Lean. | Renamed. |
| 2 | The reader of stored data stopped with a panic on extension names that end in a number. | The match is now total. |
| 3 | A synthetic fixture lacked `noncomputable`. | Added; the expected sets are unchanged. |
| 4 | Export E1 was empty because `leanexport` was off the search path. `leanchecker --from-export` still reported acceptance with exit 0. | The path is fixed, R04.1 requires theorems in every export, and an empty export is now a labelled probe (R04.x). |
| 5 | A helper wrote a `__pycache__` folder into the 001A tools directory. R06.3 caught it. | Removed; no tracked file was touched. |
| 6 | `rm -rf` lines in the first draft of `replay.sh` used unguarded variables, and a safety check refused to run them. | The one remaining removal is guarded and stays inside `$WORK`. |
