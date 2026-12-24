import Spec.NoAssetsWithoutShares

/-!
RLT-CERT-001A, checks A04.1, A04.2 and A03.6.

`refuted` negates the type of the compiled upstream declaration. `type_of%` takes only the type, so
the `sorry` in the upstream proof is not used, which the printed axioms confirm.
-/

open Aeneas Aeneas.Std Result Lusterna.Spec
open toyvault Spec.VaultInvariants

namespace RltCert

/-- The vault that `Vault::new` returns, up to its key fields. -/
def empty (admin : solana_program.pubkey.Pubkey)
    (blocked : Array solana_program.pubkey.Pubkey 8#usize) : state.Vault :=
  { admin, shares := 0#u64, assets := 0#u64, blocked, num_blocked := 0#u64 }

/-- `add_rewards` with 1 on an empty vault returns `Ok` and one asset. -/
theorem add_one (admin : solana_program.pubkey.Pubkey)
    (blocked : Array solana_program.pubkey.Pubkey 8#usize) :
    ∃ v', operations.Vault.add_rewards (empty admin blocked) 1#u64 = ok (.Ok (), v') ∧
      v'.shares.val = 0 ∧ v'.assets.val = 1 := by
  have hspec := U64.checked_add_bv_spec 0#u64 1#u64
  unfold operations.Vault.add_rewards empty
  cases ho : U64.checked_add 0#u64 1#u64 with
  | none => simp [ho] at hspec; scalar_tac
  | some z =>
    simp [ho] at hspec
    refine ⟨{ admin, shares := 0#u64, assets := z, blocked, num_blocked := 0#u64 }, ?_, ?_, ?_⟩
    · simp [lift, core.option.Option.ok_or, core.result.Result.Insts.CoreOpsTry.branch]
    · simp
    · simp; omega

/-- A04.2: the witness state is reachable from the constructor. -/
theorem reachable (admin : solana_program.pubkey.Pubkey) :
    ∃ v v', operations.Vault.new admin = ok v ∧ v.shares.val = 0 ∧ v.assets.val = 0 ∧
      operations.Vault.add_rewards v 1#u64 = ok (.Ok (), v') ∧
      v'.shares.val = 0 ∧ v'.assets.val = 1 := by
  have hnew : ∃ blocked, operations.Vault.new admin = ok (empty admin blocked) := by
    unfold operations.Vault.new empty
    simp [solana_program.pubkey.Pubkey.Insts.CoreDefaultDefault.default]
  obtain ⟨blocked, hb⟩ := hnew
  obtain ⟨v', h, hs, ha⟩ := add_one admin blocked
  exact ⟨empty admin blocked, v', hb, by simp [empty], by simp [empty], h, hs, ha⟩

/-- A04.1: the published statement is false. -/
theorem refuted (admin : solana_program.pubkey.Pubkey) :
    ¬ (type_of% @Spec.NoAssetsWithoutShares.add_rewards_preserves) := by
  intro h
  obtain ⟨v, v', -, hs, ha, hadd, hs', ha'⟩ := reachable admin
  have := h v 1#u64 (by simp [NoAssetsWithoutShares, ha])
  rw [hadd] at this
  simp [NoAssetsWithoutShares, hs', ha'] at this

/-- A key exists, so the negation holds outright. -/
theorem refuted_closed :
    ¬ (type_of% @Spec.NoAssetsWithoutShares.add_rewards_preserves) := by
  have hk : Nonempty solana_program.pubkey.Pubkey := by
    exact ⟨⟨Solanalib.Runtime.Pubkey.zero⟩⟩
  exact refuted hk.some

/-! A03.6: each disclosed axiom has an inhabited type. -/

theorem str_fmt_inhabited : Nonempty (type_of% @Str.Insts.CoreFmtDisplay.fmt) :=
  ⟨fun _ _ => .div⟩
universe u in
theorem to_string_inhabited : Nonempty (type_of% @alloc.string.ToString.Blanket.to_string.{u}) :=
  ⟨fun _ _ => .div⟩
theorem error_fmt_inhabited : Nonempty (type_of% @error.VaultError.Insts.CoreFmtDisplay.fmt) :=
  ⟨fun _ _ => .div⟩

end RltCert

#print RltCert.refuted_closed
#print axioms RltCert.reachable
#print axioms RltCert.refuted_closed
#print axioms RltCert.str_fmt_inhabited
#print axioms RltCert.to_string_inhabited
#print axioms RltCert.error_fmt_inhabited
