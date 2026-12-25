noncomputable def pick : Nat := Classical.choice ⟨0⟩

structure S15 where
  f : Fin (pick + 1)

theorem t15 : ∀ s : S15, s = s := fun _ => rfl

#print axioms S15
#print axioms S15.mk
#print axioms t15
