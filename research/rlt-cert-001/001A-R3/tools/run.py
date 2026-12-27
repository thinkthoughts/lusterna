"""Runs the R3 steps through the candidate's own runner, evaluates the checks, seals. Usage: run.py BASELINE OUT WORK ENVIRONMENT"""
import json, pathlib, shutil, subprocess, sys, tempfile
base, out, work = (pathlib.Path(p).resolve() for p in sys.argv[1:4]); R3 = pathlib.Path(__file__).resolve().parents[1]; P = R3.parent
sys.path[:0] = [str(R3 / "candidate"), str(R3 / "tools")]
import rlt_verdict3 as V, fixtures as X
STUDY = "RLT-CERT-001A-R3"; RUN = "r3-sealed"; PY = [sys.executable, "-B", "-I"]; T = lambda n: str(R3 / "tools" / n); checks = []; put = lambda i, ok, d: checks.append({"id": i, "status": ok if isinstance(ok, str) else "PASS" if ok else "FAIL", "detail": d})
R = V.Run(out, RUN); shutil.copy(sys.argv[4], out / "environment.txt"); cand = R3 / "candidate/rlt_verdict3.py"; inp = [cand, R3 / "cases.json", R3 / "candidate/registry_001a.json", P / "001A-R2/candidate/rlt_verdict.py"]
plan = {"reproduce": [*PY, T("reproduce.py"), work / "h1", out / "reproduction.json"], "cases": [*PY, T("run_cases.py"), cand, work / "h2", out / "cases.json"],
        "regression": [*PY, T("regress.py"), base, work / "h3", out / "regression"], "weakenings": [*PY, T("mutants.py"), work / "h4", out / "weakenings.json"]}
ends = {s: R.step(s, list(map(str, a)), 900, inp) for s, a in plan.items()}; anchor = R.close()  # the digest stays in this process
bad = V.check_steps({s: (e["exit"], e["command"]) for s, e in ends.items()}, {s: {"expect": "OK"} for s in plan}, out / "logs", json.loads((out / "receipt.json").read_text()), RUN, anchor) + [(e["outcome"], s) for s, e in ends.items() if e["outcome"] != "OK"]
own = V.verdict(bad)
J = lambda p: json.loads(p.read_text()) if p.is_file() else {}
reg = J(R3 / "cases.json"); C = {c["id"]: c for c in reg}; rep, first, got, wk = J(out / "reproduction.json"), J(R3 / "reproduction.json"), J(out / "cases.json"), J(out / "weakenings.json"); rg, s1 = J(out / "regression/cases.json"), J(out / "regression/sealed-001A.json")
git = lambda *a: subprocess.run(["git", "-C", str(R3), *a], capture_output=True, text=True).stdout.strip(); rel = "research/rlt-cert-001"
c0 = git("log", "--diff-filter=A", "--format=%H", "--", str(R3 / "reproduction.json")).split("\n")[-1]; before = bool(c0) and "rlt_verdict3.py" not in git("ls-tree", "-r", "--name-only", "--full-tree", c0)
pred = [c["id"] for c in reg if c["predicted_frozen"] != "NOT APPLICABLE"]; k = lambda r: {i: v["frozen"] for i, v in r.get("cases", {}).items()}
put("H1.1", bool(k(rep)) and k(rep) == k(first) and set(k(rep)) == set(pred) and before, f"{len(k(rep))} cases on the frozen code; hypotheses: { {g: h['status'] for g, h in rep.get('hypotheses', {}).items()} }; refuted predictions: {rep.get('refuted_predictions')}; reproduced at {c0[:7]} before the candidate existed: {before}")
no = [i for i in C if not got.get(i, {}).get("ok")]; ctl = [i for i in C if C[i]["kind"] == "control"]
put("H2.1", len(got) == len(C) == 80 and not no, f"required response in {len(C) - len(no)} of {len(C)}; not as required: {no}")
put("H2.2", len(ctl) == 13 and not set(ctl) & set(no), f"{len([i for i in ctl if i not in no])} of {len(ctl)} controls as registered")
iso = {i: [d for d, w in got.get(i, {}).get("detail", {}).get("dimensions", {}).items() if w != "PASS"] for i in ("D02", "D03", "D04", "D05", "D06")}; put("H2.3", all(iso[i] == C[i]["codes"] for i in iso), str(iso))
r2 = {c["id"] for c in J(P / "001A-R2/cases.json")}; bad2 = [i for i in r2 if not rg.get(i, {}).get("candidate_ok")]; put("H3.1", set(i for i in rg if i[0] != "_") == r2 and len(r2) == 38 and not bad2, f"{38 - len(bad2)} of 38 R2 cases meet their R2 criteria; runner unchanged; not met: {bad2}")
put("H3.2", s1.get("overall") == "FAIL" and s1["codes"]["proof_validity"] == {"COLLECTORS_DISAGREE": 15} and s1["dimensions"]["execution_provenance"] == "INCONCLUSIVE", str(s1.get("dimensions")))
nc = [w for w, v in wk.items() if not v["failed_cases"] or v["stopped"]]; put("H4.1", len(wk) == 15 and not nc, f"{len(wk) - len(nc)} of 15 weakenings caught; not caught or stopped: {nc}")
pins = {"001A": "2818e4f10e051ddeb970aa1ac68dc3224de84cc2", "001A-R1": "d613794c88c56d7527a16d03733f6ce4ee4f2f63", "001A-R2": "cd526387032bc2a6fbfbb46420ec371fd5ff3578"}
same = {d: git("rev-parse", f"{h}:{rel}/{d}") == git("rev-parse", f"HEAD:{rel}/{d}") != "" for d, h in pins.items()}; dirty = git("status", "--porcelain", "--ignored", "--", *[str(P / d) for d in pins]); put("S1", all(same.values()) and not dirty, f"as pinned: {same}; stray files: {dirty or 'none'}")
with tempfile.TemporaryDirectory() as t:
    d = pathlib.Path(t) / "x"; shutil.copytree(out, d); an = V.seal(d, STUDY, X.BASE); ok = V.verify_manifest(d, STUDY, X.BASE, an) == []; q = d / "cases.json"; b = bytearray(q.read_bytes()); b[len(b) // 2] ^= 1; q.write_bytes(b); hit = {c for c, _ in V.verify_manifest(d, STUDY, X.BASE, an)}
put("S2", ok and hit == {"HASH_MISMATCH"}, f"copy verifies: {ok}; after one changed byte: {sorted(hit)}")
# unregistered extras: informational
ex = {"this run's own steps, judged by the candidate": own}; L = X.raw("lean-E4"); K = X.checker("K01"); dec, _ = V.export_index(K["export"]); E = {"sha256": K["input_sha"], "count": X.COUNT, "decl": dec}; tg = {"name": "m63", "statement": dec["m63"][0][1]}
ex["genuine rejection, then 'Stack overflow detected', exit 1"] = V.checker_outcome("leanchecker", 1, L + "\nStack overflow detected. Aborting.\n", tg, E, K["input_sha"])[0]
ex["acceptance line, then 'INTERNAL PANIC: out of memory', exit 0"] = V.checker_outcome("leanchecker", 0, "Lean default kernel accepts the solution\nINTERNAL PANIC: out of memory\n", tg, E, K["input_sha"])[0]
prove = base / "examples/toyvault_lusterna/lusterna/submissions/prove.json"
def cli(d, *a): p = subprocess.run([*PY, str(cand), str(d), str(prove), str(R3 / "candidate/registry_001a.json"), *a], capture_output=True, text=True); return f"exit {p.returncode}, {(p.stdout.splitlines() or ['no output'])[-1]}"
ex["command line, sealed 001A record"] = cli(P / "001A/developer", "none", "--manifest-sha256", V.sha(P / "001A/developer/MANIFEST.json"), "--study", "RLT-CERT-001A", "--baseline", X.BASE)
z = X.record("B01", work / "cli"); (z.dir / "receipt.json").write_bytes(V.dump(z.receipt)); m = V.seal(z.dir, "R3-CASE", X.BASE); ex["command line, sound synthetic record"] = cli(z.dir, X.RUN, "--receipt-sha256", z.anchor, "--manifest-sha256", m, "--study", "R3-CASE", "--baseline", X.BASE); ex["the same without outside digests"] = cli(z.dir, X.RUN)

overall = min((c["status"] for c in checks), key=V.ORDER.index); overall = min(overall, own, key=V.ORDER.index)
res = {"study": STUDY, "baseline": X.BASE, "r3_verdict": overall, "parent_001A_verdict": "FAIL (A03.3), unchanged", "hypotheses": rep.get("hypotheses"), "checks": checks, "extras": ex}; (out / "RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
e = lambda s: str(s).replace("|", "\\|"); fz = rep.get("cases", {})
M = [f"# {STUDY} run results", "", f"R3 verdict: **{overall}**. The verdict of 001A stays **FAIL** on A03.3.", "", "| Check | Status | Detail |", "|---|---|---|"] + [f"| {c['id']} | {c['status']} | {e(c['detail'])} |" for c in checks]
M += ["", "## Cases", "", "| Case | Concern | Kind | Change | Frozen R2 code | Candidate | As required |", "|---|---|---|---|---|---|---|"] + [f"| {i} | {c['concern']} | {c['kind']} | {e(c['change'])} | {fz.get(i, {}).get('frozen', '—')} | {got.get(i, {}).get('candidate')} | {'yes' if got.get(i, {}).get('ok') else 'NO'} |" for i, c in C.items()]
M += ["", "## Weakenings", "", "| | Weakening | Cases that fail |", "|---|---|---|"] + [f"| {i} | {v['weakening']} | {', '.join(v['failed_cases'])} |" for i, v in wk.items()] + ["", "## Unregistered extras", "", "| Situation | Result |", "|---|---|"] + [f"| {a} | {b} |" for a, b in ex.items()]
(out / "RESULTS.md").write_text("\n".join(M) + "\n"); an = V.seal(out, STUDY, X.BASE); fin = V.verify_manifest(out, STUDY, X.BASE, an)
print(f"R3 verdict: {overall}   (001A stays FAIL)"); [print(f"  {c['id']} {c['status']}") for c in checks]; print("manifest:", fin or "verifies", "sha256", an)
dv = R3 / "developer"
if (dv / "RESULTS.json").exists():
    q = lambda d: {"checks": [(c["id"], c["status"]) for c in J(d / "RESULTS.json")["checks"]], "cases": {i: (v["candidate"], v["ok"]) for i, v in J(d / "cases.json").items()}, "reproduction": k(J(d / "reproduction.json")), "regression": {i: v["candidate_ok"] for i, v in J(d / "regression/cases.json").items() if i[0] != "_"}, "weakenings": {i: v["failed_cases"] for i, v in J(d / "weakenings.json").items()}, "extras": J(d / "RESULTS.json")["extras"]}
    a, b = q(dv), q(out); df = [n for n in a if a[n] != b[n]]; print("comparison with the developer record:", f"differs in {df}" if df else "same checks, cases, reproduction, regression, weakenings and extras")
sys.exit(V.exit_code("FAIL" if fin else overall))
