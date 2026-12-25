/-!
RLT-CERT-001A-R1 library. `replay.sh` puts an import line in front of it and a main part behind it.
-/
open Lean

namespace R1

/-- Relation D: the edges that `Lean.CollectAxioms.collect` follows in v4.36.0. -/
def depsD (ci : ConstantInfo) : Array Name :=
  let ty := ci.type.getUsedConstants
  match ci with
  | .axiomInfo _  => ty
  | .defnInfo v   => ty ++ v.value.getUsedConstants
  | .thmInfo v    => ty ++ v.value.getUsedConstants
  | .opaqueInfo v => ty ++ v.value.getUsedConstants
  | .quotInfo _   => #[]
  | .ctorInfo _   => ty
  | .recInfo _    => ty
  | .inductInfo v => ty ++ v.ctors.toArray

/-- The edges of the 001A traversal (`mentions` in 001A `Audit.lean`). -/
def depsStudy (ci : ConstantInfo) : Array Name :=
  let ty := ci.type.getUsedConstants
  match ci with
  | .axiomInfo _   => ty
  | .quotInfo _    => ty
  | .defnInfo v    => ty ++ v.value.getUsedConstants
  | .thmInfo v     => ty ++ v.value.getUsedConstants
  | .opaqueInfo v  => ty ++ v.value.getUsedConstants
  | .inductInfo v  => ty ++ v.ctors.toArray ++ v.all.toArray
  | .ctorInfo v    => ty.push v.induct
  | .recInfo v     => v.rules.foldl (fun a r => (a.push r.ctor) ++ r.rhs.getUsedConstants) (ty ++ v.all.toArray)

/-- The 001A traversal: a depth-first walk with a visited set and no cache of partial results. -/
def walk (env : Environment) (deps : ConstantInfo → Array Name) (root : Name) : Array Name := Id.run do
  let mut seen : NameSet := NameSet.empty.insert root
  let mut stack := #[root]
  let mut axioms := #[]
  while h : stack.size > 0 do
    let c := stack[stack.size - 1]
    stack := stack.pop
    let some ci := env.checked.get.find? c | continue
    if ci matches .axiomInfo _ then axioms := axioms.push c
    for d in deps ci do
      unless seen.contains d do
        seen := seen.insert d
        stack := stack.push d
  return axioms.qsort Name.lt

/-- The axiom sets that the `.olean` files hold, as loaded by `import`. -/
unsafe def storedImpl (env : Environment) : NameMap (Array Name) × Nat := Id.run do
  let mut m : NameMap (Array Name) := {}
  let mut exts := 0
  for md in env.header.moduleData do
    for (n, es) in md.entries do
      if n matches .str _ "exportedAxiomsExt" then
        exts := exts + 1
        for e in es do
          let (c, axs) := (unsafeCast e : Name × Array Name)
          m := m.insert c axs
  return (m, exts)
@[implemented_by storedImpl]
opaque stored (env : Environment) : NameMap (Array Name) × Nat

/-- Third method: the graph over the whole environment, searched backwards from each axiom. -/
structure Graph where
  names  : Array Name
  index  : Std.HashMap Name Nat
  axioms : Array Nat
  /-- Bit `k` of `mask[i]`: constant `i` reaches axiom `axioms[k]`. -/
  mask   : Array Nat
  edges  : Nat
  unresolved : Array Name

def Graph.sets (g : Graph) (c : Name) : Array Name := Id.run do
  let some i := g.index[c]? | return #[]
  let mut out := #[]
  for h : k in [0:g.axioms.size] do
    if g.mask[i]!.testBit k then out := out.push g.names[g.axioms[k]]!
  return out.qsort Name.lt

def mkGraph (env : Environment) (deps : ConstantInfo → Array Name) : Graph := Id.run do
  let cs := env.checked.get.constants
  let mut names : Array Name := #[]
  let mut infos : Array ConstantInfo := #[]
  let mut index : Std.HashMap Name Nat := {}
  let mut axioms := #[]
  for (c, _) in cs.map₁.toList ++ cs.map₂.toList do
    if index.contains c then continue
    let some ci := cs.find? c | continue
    index := index.insert c names.size
    if ci matches .axiomInfo _ then axioms := axioms.push names.size
    names := names.push c
    infos := infos.push ci
  let mut rev : Array (Array Nat) := Array.replicate names.size #[]
  let mut edges := 0
  let mut unresolved := #[]
  for h : i in [0:infos.size] do
    for d in deps infos[i] do
      match index[d]? with
      | some j => rev := rev.modify j (·.push i); edges := edges + 1
      | none   => unresolved := unresolved.push d
  let mut mask := Array.replicate names.size 0
  for h : k in [0:axioms.size] do
    let mut todo := #[axioms[k]]
    mask := mask.modify axioms[k] (· ||| (1 <<< k))
    while h : todo.size > 0 do
      let j := todo[todo.size - 1]
      todo := todo.pop
      for i in rev[j]! do
        unless mask[i]!.testBit k do
          mask := mask.modify i (· ||| (1 <<< k))
          todo := todo.push i
  return { names, index, axioms, mask, edges, unresolved }

/-- Transcription of `CollectAxioms.collect` from v4.36.0, for constants of the current file. -/
structure St where
  seen   : NameMap (Array Name) := {}
  axioms : NameSet := {}

partial def collectV436 (env : Environment) (ext : Name → Option (Array Name)) (c : Name) : StateM St Unit := do
  let ins (s : NameSet) (a : Array Name) := a.foldl (·.insert ·) s
  if let some axs := ext c then
    modify fun s => { s with axioms := ins s.axioms axs, seen := s.seen.insert c axs }
    return
  let s ← get
  if let some axs := s.seen.find? c then
    modify fun s => { s with axioms := ins s.axioms axs }
    return
  let saved := s.axioms
  modify fun s => { s with axioms := {}, seen := s.seen.insert c #[] }
  let ex (e : Expr) : StateM St Unit := e.getUsedConstants.forM (collectV436 env ext)
  match env.checked.get.find? c with
  | some (.axiomInfo v)  => modify (fun s => { s with axioms := s.axioms.insert c }); ex v.type
  | some (.defnInfo v)   => ex v.type *> ex v.value
  | some (.thmInfo v)    => ex v.type *> ex v.value
  | some (.opaqueInfo v) => ex v.type *> ex v.value
  | some (.quotInfo _)   => pure ()
  | some (.ctorInfo v)   => ex v.type
  | some (.recInfo v)    => ex v.type
  | some (.inductInfo v) => ex v.type *> v.ctors.forM (collectV436 env ext)
  | none                 => pure ()
  let result := (← get).axioms.toArray.qsort Name.lt
  modify fun s => { s with seen := s.seen.insert c result, axioms := ins saved result }

/-- The sets that one pass over `order` with a shared cache returns. -/
def pass (env : Environment) (ext : Name → Option (Array Name)) (order : Array Name) : Array (Name × Array Name) :=
  let act : StateM St (Array (Name × Array Name)) := order.mapM fun c => do
    collectV436 env ext c
    return (c, ((← get).seen.find? c).getD #[])
  (act.run {}).1

def js (a : Array Name) : Json := toJson (a.map toString)
def sub (a b : Array Name) : Bool := a.all b.contains
def line (kind : String) (fs : List (String × Json)) : IO Unit :=
  IO.println (Json.mkObj (("kind", Json.str kind) :: fs)).compress
def kindOf : ConstantInfo → String
  | .axiomInfo _ => "axiom" | .defnInfo _ => "definition" | .thmInfo _ => "theorem" | .opaqueInfo _ => "opaque"
  | .quotInfo _ => "quotient" | .ctorInfo _ => "constructor" | .recInfo _ => "recursor" | .inductInfo _ => "inductive"

end R1
