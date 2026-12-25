# Draft for reviewer approval — exports without the requested content

Status: DRAFT, nothing posted. Possible use: a comment on Lean issue [#17326](https://github.com/leanprover/lean4/issues/17326), which already describes the main point for `leanexport`. The behaviour may be intended: a checker checks what it is given.

## Observation

Lean v4.36.0, Linux x86-64. `t15` is the theorem requested in the export.

| Export | `leanchecker --from-export` | Nanoda 0.4.17 |
|---|---|---|
| whole | accepts, exit 0 | exit 0 |
| empty file | accepts, exit 0 | exit 0, "Checked 0 declarations" |
| header line alone | accepts, exit 0 | exit 0, "Checked 0 declarations" |
| first half of the lines, `t15` absent | accepts, exit 0 | exit 0, "Checked 30 declarations" |
| cut in the middle of a line | exit 1 | exit 1 |

`leanchecker` of v4.38.0-rc2 also accepts the empty file and the header alone. It refuses the whole v4.36.0 export, whose format it does not read, so its results on the cut files say nothing.

## Consequence

A pipeline that reads exit codes alone can take a failed or interrupted export for a checked proof. It happened in this study, when a wrong path produced an empty file.

## Possible improvement

Print the number of declarations checked, and offer an option that names the theorems which must be present.

## Uncertainty

One small export, two Lean versions, one platform. No kernel fault is involved.
