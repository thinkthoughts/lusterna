"""R04: obligation names, the changed export E4, checker configurations and the axioms in each export."""
import hashlib, json, pathlib, sys
if sys.argv[1] == "names":
    sys.path.insert(0, str(pathlib.Path(sys.argv[2]).resolve().parent / "001A/tools"))
    import record
    print(" ".join(n for n, (_, s) in record.OBLIGATIONS.items() if s == "Proven")); sys.exit()
ex = pathlib.Path(sys.argv[2])
ORD = ["propext", "Classical.choice", "Quot.sound"]
DIS = ["Str.Insts.CoreFmtDisplay.fmt", "error.VaultError.Insts.CoreFmtDisplay.fmt", "alloc.string.ToString.Blanket.to_string"]
def scan(p):
    names, ax, thm, kinds = {0: ""}, [], [], {}
    for n, l in enumerate(p.read_text().splitlines()):
        r = json.loads(l)
        if "in" in r:
            k = "str" if "str" in r else "num"; v = r[k]
            pre = names[v["pre"]]; last = str(v["str"] if k == "str" else v["i"]); names[r["in"]] = f"{pre}.{last}" if pre else last
        for k in ("axiom", "thm", "def", "opaque", "quot", "inductive"):
            if k in r: kinds[k] = kinds.get(k, 0) + 1
        if "axiom" in r: ax.append(names[r["axiom"]["name"]])
        if "thm" in r: thm.append((n, names[r["thm"]["name"]], r["thm"]))
    return sorted(ax), thm, kinds
out = {}
lines = (ex / "E1.ndjson").read_text().splitlines()
_, thm, _ = scan(ex / "E1.ndjson")
donor = next(t for t in thm if t[1].startswith("t") and t[1][1:].isdigit())
victim = [t for t in thm if t[1].startswith("m") and t[1][1:].isdigit() and t[0] > donor[0]][-1]
r = json.loads(lines[victim[0]]); r["thm"]["value"] = donor[2]["value"]
lines[victim[0]] = json.dumps(r, separators=(",", ":")); (ex / "E4.ndjson").write_text("\n".join(lines) + "\n")
out["E4_change"] = f"the proof of {victim[1]} replaced by that of {donor[1]}"
(ex / "E0.ndjson").write_text("")
for e in ("E1", "E2", "E3", "E4", "E0"):
    ax, thm, kinds = scan(ex / f"{e}.ndjson")
    out[e] = {"axioms": ax, "records": kinds, "bytes": (ex / f"{e}.ndjson").stat().st_size, "sha256": hashlib.sha256((ex / f"{e}.ndjson").read_bytes()).hexdigest()}
    (ex / f"{e}.json").write_text(json.dumps({"export_file_path": str(ex / f"{e}.ndjson"), "use_stdin": False,
        "permitted_axioms": ORD + (DIS if e in ("E2", "E3") else []), "unpermitted_axiom_hard_error": True,
        "nat_extension": True, "string_extension": True, "print_success_message": True}))
print(json.dumps(out, indent=1))
