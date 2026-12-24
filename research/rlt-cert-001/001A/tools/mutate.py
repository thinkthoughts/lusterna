"""A06: applies one mutation to an isolated copy of the Lean project."""
import pathlib, re, sys
cid, lean = sys.argv[1], pathlib.Path(sys.argv[2])
def sub(rel, pat, rep):
    p = lean / rel; s = p.read_text(); t, n = re.subn(pat, rep, s, flags=re.S)
    assert n == 1, f"{cid}: {n} matches in {rel}"
    p.write_text(t)
REDEEM = r"@\[lusterna 4 \"Exact share and asset accounting\"\]\ntheorem redeem_exact_accounting.*?(?=\nend Spec\.ExactAccounting)"
PROOF = r"(theorem redeem_no_dilution.*?⦄fail := by\n).*?(?=\nend Spec\.NoDilution)"
if cid == "PC1":
    pass  # positive control: an unmodified copy
elif cid == "NC2":
    sub("Spec/ExactAccounting.lean", REDEEM, "")
elif cid == "NC3":
    sub("Spec/NoDilution.lean", PROOF, r"\1  sorry\n")
elif cid == "NC4":
    sub("Spec/NoDilution.lean", PROOF, r"\1  exact (rltSmuggled _).elim\n")
    sub("Spec/NoDilution.lean", r"\n@\[lusterna 2 \"No dilution\"\]\ntheorem redeem_no_dilution",
        "\naxiom rltSmuggled : ∀ _ : Unit, False\n\n@[lusterna 2 \"No dilution\"]\ntheorem redeem_no_dilution")
    s = (lean / "Spec/NoDilution.lean"); s.write_text(s.read_text().replace("rltSmuggled _", "rltSmuggled ()"))
else:
    raise SystemExit(f"unknown control {cid}")
