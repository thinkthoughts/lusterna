"""R05.1: the smallest fixture. Takes the lowest-numbered affected structure and removes the rest."""
import pathlib, re, sys
use, out = pathlib.Path(sys.argv[1]).read_text(), pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
hit = sorted(int(n) for n in re.findall(r"'S(\d+)' does not depend on any axioms", use))
i = hit[0] if hit else 0
body = ("noncomputable def pick : Nat := Classical.choice ⟨0⟩\n\n"
        f"structure S{i} where\n  f : Fin (pick + 1)\n\ntheorem t{i} : ∀ s : S{i}, s = s := fun _ => rfl\n")
q = f"\n#print axioms S{i}\n#print axioms S{i}.mk\n#print axioms t{i}\n"
(out / "Def.lean").write_text(body); (out / "Use.lean").write_text("import Def\n" + q); (out / "Local.lean").write_text(body + q)
