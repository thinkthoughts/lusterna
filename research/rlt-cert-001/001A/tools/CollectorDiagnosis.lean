import Spec.NoAssetsWithoutShares
import Spec.VaultIsSolvent

/-!
RLT-CERT-001A, unregistered diagnosis of the A03.3 disagreement. An inductive type is declared
together with its constructors, and `Lean.collectAxioms` is written to include their axioms. This
lists where the axioms it returns for a type lack one that it returns for a constructor.
-/

open Lean

#eval show CoreM Unit from do
  let env ← getEnv
  for x in [`toyvault.state.Vault, `toyvault.state.Vault.mk, `Spec.VaultInvariants.Solvent,
      `Spec.VaultInvariants.Solvent.eq_1, `Spec.VaultInvariants.NoAssetsWithoutShares.eq_1] do
    IO.println s!"collectAxioms {x} = {← collectAxioms x}"
  let mut bad := 0
  let mut n := 0
  for (c, ci) in env.constants.map₁.toList do
    let .inductInfo v := ci | continue
    n := n + 1
    let a ← collectAxioms c
    for k in v.ctors do
      if (← collectAxioms k).any (!a.contains ·) then
        bad := bad + 1
        break
  IO.println s!"{bad} of {n} inductive types report fewer axioms than one of their constructors"
