"""Writes the public fixtures of R02, R03.3 and R05. They use ordinary Lean axioms only."""
import pathlib, sys
out = pathlib.Path(sys.argv[1])
PICK = "noncomputable def pick : Nat := Classical.choice ⟨0⟩\n"
KINDS = ["S{0}", "S{0}.mk", "S{0}.f", "S{0}.rec", "t{0}", "m{0}"]
def struct(i):
    return (f"structure S{i} where\n  f : Fin (pick + 1)\n"
            f"theorem t{i} : ∀ s : S{i}, s = s := fun _ => rfl\n"
            f"theorem m{i} : ∃ s : S{i}, s = s := ⟨S{i}.mk 0, rfl⟩\n")
def w(p, s):
    p = out / p; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(s)
body = PICK + "".join(struct(i) for i in range(64))
query = "".join(f"#print axioms {k.format(i)}\n" for i in range(64) for k in KINDS)
w("plain/Local.lean", body + query); w("plain/Def.lean", body); w("plain/Use.lean", "import Def\n" + query)
w("module/Def.lean", "module\n@[expose] public section\n" + body); w("module/Use.lean", "import Def\n" + query)
w("sim/Def.lean", "import Lean\n" + body)
DEP = PICK + "theorem viaPropext {p q : Prop} (h : p ↔ q) : p = q := propext h\n"
CASES = """theorem c_type (h : pick = pick) : pick = pick := h
theorem c_proof : ∃ n : Nat, n = n := ⟨pick, rfl⟩
noncomputable opaque c_opaque : { n : Nat // n = n } := ⟨pick, rfl⟩
structure C where
  f : Fin (pick + 1)
mutual
inductive MA | leaf | mk (f : Fin (pick + 1)) (b : MB)
inductive MB | mk (a : MA)
end
inductive N | mk (f : Fin (pick + 1)) (l : List N)
theorem c_propext {p q : Prop} (h : p ↔ q) : p = q := viaPropext h
noncomputable def unused : Nat := pick
theorem c_free : 1 + 1 = 2 := rfl
/-- Mentions Classical.choice and pick in a comment. -/
def c_text : String := "Classical.choice pick"
theorem c_quot {α : Type} {r : α → α → Prop} {a b : α} (h : r a b) : Quot.mk r a = Quot.mk r b := Quot.sound h
mutual
inductive U1 | mk
inductive U2 | mk (f : Fin (pick + 1)) (u : U1)
end
"""
w("synth/Dep.lean", DEP); w("synth/Cases.lean", "import Dep\n" + CASES)
