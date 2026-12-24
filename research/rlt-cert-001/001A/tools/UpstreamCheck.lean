import Spec.ExactAccounting
import Spec.HoldersCanRedeem
import Spec.HoldersCanRedeemAux
import Spec.Lemmas.Vault
import Spec.NoAssetsWithoutShares
import Spec.NoDilution
import Spec.VaultInvariants
import Spec.VaultIsSolvent
import LusternaSpec

/-! RLT-CERT-001A, check A03.7: upstream's own check, run unchanged. -/

#eval Lusterna.Spec.check #[`Spec.ExactAccounting, `Spec.HoldersCanRedeem,
  `Spec.HoldersCanRedeemAux, `Spec.Lemmas.Vault, `Spec.NoAssetsWithoutShares, `Spec.NoDilution,
  `Spec.VaultInvariants, `Spec.VaultIsSolvent] (axioms := true)
