import Extraction.Lusterna
import Extraction.TypesExternal
import Extraction.Types
import Extraction.FunsExternal
import Extraction.Funs
import Spec.ExactAccounting
import Spec.HoldersCanRedeem
import Spec.HoldersCanRedeemAux
import Spec.Lemmas.Vault
import Spec.NoAssetsWithoutShares
import Spec.NoDilution
import Spec.VaultInvariants
import Spec.VaultIsSolvent
import LusternaSpec

/-!
RLT-CERT-001A, checks A03.1 to A03.5. Prints one JSON line per theorem and per axiom of the
Extraction and Spec modules. `ownAxioms` is written for this study: it walks every constant that a
declaration mentions, and calls neither `Lean.collectAxioms` nor `Lusterna.Spec.check`.
-/

open Lean Meta

namespace RltCert

/-- Every constant that the declaration `ci` mentions, in its type, value and related data. -/
def mentions (ci : ConstantInfo) : Array Name :=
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

/-- The axioms reachable from `root`, the constants visited, and the names that did not resolve. -/
def ownAxioms (env : Environment) (root : Name) : Array Name × Nat × Array Name := Id.run do
  let mut seen : NameSet := NameSet.empty.insert root
  let mut stack := #[root]
  let mut axioms := #[]
  let mut missing := #[]
  let mut n := 0
  while h : stack.size > 0 do
    let c := stack[stack.size - 1]
    stack := stack.pop
    n := n + 1
    match env.checked.get.find? c with
    | none => missing := missing.push c
    | some ci =>
      if ci matches .axiomInfo _ then axioms := axioms.push c
      for d in mentions ci do
        unless seen.contains d do
          seen := seen.insert d
          stack := stack.push d
  return (axioms.qsort Name.lt, n, missing)

def names (a : Array Name) : Json := toJson (a.map toString)

def audited (m : Name) : Bool := m.getRoot == `Extraction || m.getRoot == `Spec

def main : MetaM Unit := do
  let env ← getEnv
  for h : i in [0:env.header.moduleNames.size] do
    let mod := env.header.moduleNames[i]
    unless audited mod do continue
    IO.println (Json.mkObj [("kind", "module"), ("name", toString mod)]).compress
    for c in env.header.moduleData[i]!.constNames do
      let some ci := env.checked.get.find? c | throwError "unresolved {c}"
      if ci matches .axiomInfo _ then
        IO.println (Json.mkObj [("kind", "axiom"), ("name", toString c), ("module", toString mod),
          ("type", toString (← ppExpr ci.type))]).compress
      unless ci matches .thmInfo _ do continue
      let label := Lusterna.Spec.lusternaAttr.getParam? env c
      let (own, visited, missing) := ownAxioms env c
      let lean ← collectAxioms c
      IO.println (Json.mkObj [
        ("kind", "theorem"), ("name", toString c), ("internal", toJson c.isInternal), ("module", toString mod),
        ("id", toJson (label.map (·.1))), ("title", toJson (label.map (·.2))),
        ("own_axioms", names own), ("lean_axioms", names (lean.qsort Name.lt)),
        ("visited", toJson visited), ("missing", names missing),
        ("type_hash", toString ci.type.hash),
        ("statement", toString (← ppExpr ci.type))]).compress

end RltCert

set_option maxHeartbeats 0 in
#eval RltCert.main
