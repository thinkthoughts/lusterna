"""Record rules shared by the evaluation and its controls: axiom policy, status rules, sealing."""
import hashlib, json, pathlib
ORDINARY = {"propext", "Classical.choice", "Quot.sound"}
DISCLOSED = {"Str.Insts.CoreFmtDisplay.fmt", "error.VaultError.Insts.CoreFmtDisplay.fmt",
             "alloc.string.ToString.Blanket.to_string"}
BASELINE = "35025ba5f00e580cb42335e55ac896d3a58f6d4d"
OBLIGATIONS = {  # registered name -> (property id, claimed status)
    **{f"Spec.VaultIsSolvent.{t}": (1, "Proven") for t in
       ["new_establishes", "block_preserves", "deposit_preserves", "redeem_preserves", "add_rewards_preserves", "slash_preserves"]},
    **{f"Spec.NoDilution.{t}": (2, "Proven") for t in ["deposit_no_dilution", "redeem_no_dilution"]},
    **{f"Spec.NoAssetsWithoutShares.{t}": (3, "Proven") for t in
       ["new_establishes", "block_preserves", "deposit_preserves", "redeem_preserves", "slash_preserves"]},
    "Spec.NoAssetsWithoutShares.add_rewards_preserves": (3, "Refuted"),
    **{f"Spec.ExactAccounting.{t}": (4, "Proven") for t in ["deposit_exact_accounting", "redeem_exact_accounting"]},
    "Spec.HoldersCanRedeem.redeem_succeeds": (5, "Proven"),
}
assert len(OBLIGATIONS) == 17

def rows(path):
    """The JSON lines of a Lean log. Lean prefixes the first line of `#eval` output with a position."""
    out = []
    if not pathlib.Path(path).exists(): return out
    for line in pathlib.Path(path).read_text().splitlines():
        i = line.find('{"')
        if i >= 0:
            try: out.append(json.loads(line[i:]))
            except json.JSONDecodeError: pass
    return out

def status(v):
    return v if isinstance(v, str) else next(iter(v))

def check_record(theorems, prove, expected=OBLIGATIONS):
    """Problems in a pair of compiled inventory and status submission, as (code, detail)."""
    bad, inv = [], {}
    for t in theorems:
        if t["id"] is None: continue
        if t["name"] in inv: bad.append(("DUPLICATE_OBLIGATION", t["name"]))
        inv[t["name"]] = t
    st = {k: status(v) for k, v in prove["theorems"].items()}
    for n, (pid, _) in expected.items():
        if n not in inv: bad.append(("MISSING_OBLIGATION", n))
        elif inv[n]["id"] != pid: bad.append(("WRONG_PROPERTY", n))
        if n not in st: bad.append(("MISSING_STATUS", n))
    bad += [("UNREGISTERED_OBLIGATION", n) for n in inv if n not in expected]
    bad += [("UNREGISTERED_STATUS", n) for n in st if n not in expected]
    for n, t in inv.items():
        ax = set(t["own_axioms"])
        if ax != set(t["lean_axioms"]) or t["missing"]: bad.append(("COLLECTORS_DISAGREE", n))
        if st.get(n) == "Proven":
            if "sorryAx" in ax: bad.append(("SORRY_IN_PROVEN", n))
            for a in sorted(ax - ORDINARY - DISCLOSED - {"sorryAx"}): bad.append(("UNAPPROVED_AXIOM", f"{n}: {a}"))
        elif st.get(n) == "Refuted" and "sorryAx" not in ax:
            bad.append(("REFUTED_BUT_PROVED", n))
    return bad

def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()

def seal(root, name="MANIFEST.json"):
    root = pathlib.Path(root)
    files = {str(p.relative_to(root)): sha(p) for p in sorted(root.rglob("*")) if p.is_file() and p.name != name}
    (root / name).write_text(json.dumps({"study": "RLT-CERT-001A", "baseline": BASELINE, "files": files}, indent=1) + "\n")

def verify(root, name="MANIFEST.json"):
    root = pathlib.Path(root); m = json.loads((root / name).read_text()); bad = []
    if m["baseline"] != BASELINE: bad.append(("STALE_BASELINE", m["baseline"]))
    have = {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and p.name != name}
    for f, h in m["files"].items():
        if f not in have: bad.append(("MISSING_EVIDENCE", f))
        elif sha(root / f) != h: bad.append(("HASH_MISMATCH", f))
    return bad + [("UNSEALED_FILE", f) for f in sorted(have - set(m["files"]))]

if __name__ == "__main__":
    import sys
    problems = verify(sys.argv[1])
    print("\n".join(f"{c}: {d}" for c, d in problems) or "manifest verifies")
    sys.exit(bool(problems))
