"""Runs R2's unchanged case runner on the R3 candidate through an adapter. Usage: regress.py BASELINE WORK OUT_DIR"""
import json, pathlib, re, runpy, sys, types
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1] / "candidate"), str(pathlib.Path(__file__).resolve().parent)]
import fixtures as X, rlt_verdict3 as V
R2 = X.P / "001A-R2"; reg = json.loads((X.R3 / "candidate/registry_001a.json").read_text()); S = types.ModuleType("rlt_verdict")
for n in dir(V):
    if n[:2] != "__": setattr(S, n, getattr(V, n))
SEEN = {}
def record(out, prove, _reg, bindings=None):
    out = pathlib.Path(out); rows = [l.split("\t", 3) for l in (out / "commands.tsv").read_text().splitlines()]; lg = lambda s: out / f"logs/{s}.log"
    rc = {"run": "regression", "entries": [{"run": "regression", "step": s, "command": c, "exit": int(x), "log": f"{s}.log", "sha256": (bindings or {}).get(s) or V.sha(lg(s))} for s, x, _, c in rows if lg(s).exists()]}
    # R2's record cases test the record, and its M cases test the manifest, so this seal is made here
    (out / "MANIFEST.json").unlink(missing_ok=True); m = V.seal(out, "R2-CASE", X.BASE)
    d = V.evaluate_record(out, prove, reg, "regression", rc, V.sha(V.dump(rc)), "R2-CASE", X.BASE, m); SEEN[str(out)] = {k: V.verdict(b) for k, b in d.items()}
    return V.overall(d), [p for b in d.values() for p in b]
S.evaluate_record = record
S.check_obligations = lambda rows, sub, _reg: sum(V.check_obligations(rows, sub, reg), [])
def step(argv, log, limit, evidence=None):
    r = V.Run(pathlib.Path(log).with_suffix(".run"), "regression").step("s", argv, limit); text = (pathlib.Path(log).with_suffix(".run") / "logs/s.log").read_text(errors="replace")
    o = r["outcome"]; return {"exit": r["exit"], "outcome": "NO_POSITIVE_EVIDENCE" if o == "OK" and evidence and not re.search(evidence, text) else o, "sha256": r["sha256"]}
S.run_step = step
def big(e):  # the exports of 11 and 26 MB are not in the repository; OxiLean's sealed log names what it checked
    names = re.findall(r"✓\S*\s+(\S+)", (X.R1 / f"developer/logs/r04-oxilean-{e}.out").read_text())
    return {"sha256": X.EX[e]["sha256"], "count": sum(X.EX[e]["records"].values()), "decl": {n: [("thm", None, None)] for n in names if n.startswith("Spec.")}}
def small(t): d, bad = V.export_index(t); assert not bad; return {"sha256": X.sha(t.encode()), "count": X.COUNT, "decl": d}
E = {"E1": small(X.E1), "E2": big("E2"), "E3": big("E3"), "E4": small(X.E4)}; REF = [n for n, o in reg["obligations"].items() if o["status"] == "Refuted"]
T = {"E1": ["m63"], "E4": ["m63"], "E2": [n for n, o in reg["obligations"].items() if o["status"] == "Proven"], "E3": REF}; calls = []
def outcome(tool, rc, output, count, report=None):
    e = f"E{len(calls) % 4 + 1}"; assert ("leanchecker", "nanoda", "oxilean")[len(calls) // 4 % 3] == tool and E[e]["count"] == count; calls.append(tool); got = set()
    for n in T[e]:
        st = E["E1"]["decl"][n][0][1] if e in ("E1", "E4") else None; tw = {"outcome": "ACCEPTED", "export": E["E1"], "executable": "nanoda-0.4.17"} if e == "E4" else None
        got.add(V.checker_outcome(tool, rc, output, {"name": n, "statement": st}, E[e], E[e]["sha256"], report, tw, "nanoda-0.4.17")[0])
    assert len(got) == 1, got; g = got.pop(); return "REJECTED" if g == "POLICY_REJECTED" else g
S.checker_outcome = outcome
def targets(text, required):
    d, bad = V.export_index(text); return bad + [("TARGET_ABSENT", t) for t in required if [x[0] for x in d.get(t, [])] != ["thm"]]
S.export_targets = targets
sys.modules["rlt_verdict"] = S; sys.argv[0] = str(R2 / "tools/run_cases.py"); out = pathlib.Path(sys.argv[3]).resolve(); (out / "logs").mkdir(parents=True, exist_ok=True)
runpy.run_path(sys.argv[0], run_name="__main__")
# the sealed 001A record as it is: without receipt
d = X.A / "developer"; prove = pathlib.Path(sys.argv[1]).resolve() / "examples/toyvault_lusterna/lusterna/submissions/prove.json"
dims = V.evaluate_record(d, prove, reg, "none", None, None, "RLT-CERT-001A", X.BASE, V.sha(d / "MANIFEST.json"))
(out / "sealed-001A.json").write_text(json.dumps({"overall": V.overall(dims), "dimensions": {k: V.verdict(b) for k, b in dims.items()}, "codes": {k: {c: sum(x == c for x, _ in b) for c in sorted({x for x, _ in b})} for k, b in dims.items()}}, indent=1) + "\n")
