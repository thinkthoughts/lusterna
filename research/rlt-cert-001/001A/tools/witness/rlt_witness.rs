//! RLT-CERT-001A, check A04.3. Copied into `examples/` of an isolated copy of each crate.
use anchor_lang::prelude::Pubkey;
use toyvault::state::Vault;

fn main() {
    let mut v = Vault::new(Pubkey::default());
    println!("new: shares={} assets={}", v.shares, v.assets);
    assert_eq!((v.shares, v.assets), (0, 0));
    let ok = v.add_rewards(1).is_ok();
    println!("add_rewards(1): ok={} shares={} assets={}", ok, v.shares, v.assets);
    assert!(ok);
    let holds = !(v.shares == 0) || v.assets == 0;
    println!("no_assets_without_shares={holds}");
    assert!(!holds, "the witness did not violate the property");
    println!("REFUTED");
}
