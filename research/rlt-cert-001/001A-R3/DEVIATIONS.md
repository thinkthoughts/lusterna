# RLT-CERT-001A-R3 — deviations

1. **Count of controls, corrected before any run.** The registration at `b72629429499069c1c7ee497a1485c5f00e6d288` said 15 legitimate controls. `cases.json` of the same commit holds 13. The text now says 13; no case changed.
2. **Additions to the candidate beyond the registered rules**, made after its first complete run and before the sealed run: output that reports trouble of the process itself (stack overflow, internal panic, out of memory) reads AMBIGUOUS whatever the exit; a step in the command record that is not registered is refused. Both only make it stricter. The first has two unregistered examples under "Unregistered extras", the second has no case of its own.
3. **The command line** was tested by three unregistered extras, because R2's case V1 calls R2's own command line.

No registered case, prediction or criterion was changed.
