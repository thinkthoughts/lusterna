# RLT-CERT-001A-R1 — deviations

No registered criterion was changed.

Additions made after registration, informational, without weight in the verdict (`R04.x`):
- an empty export given to each checker;
- `leanchecker` on two modules with `LEAN_NUM_THREADS=1`.

R05.1 describes restoring declarations if the gap disappears during reduction. The gap stayed, so that step was unused.

- R06.4 in the sealed run tested only that `REPLAY.md` exists, and the file was then a placeholder, because the evidence commit it names did not exist yet. The guide was completed afterwards. The clone, manifest and comparison steps were then run from the published evidence commit, with the evaluation repeated on the sealed logs.
