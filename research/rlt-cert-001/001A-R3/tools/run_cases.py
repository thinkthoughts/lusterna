"""Runs all registered R3 cases on a candidate. Usage: run_cases.py CANDIDATE.py WORK OUT.json"""
import importlib.util, json, pathlib, shutil, signal, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import fixtures as X
cand, work, out = (pathlib.Path(p).resolve() for p in sys.argv[1:4]); work.mkdir(parents=True, exist_ok=True)
sp = importlib.util.spec_from_file_location("candidate", cand); V = importlib.util.module_from_spec(sp); sp.loader.exec_module(V)
reg = json.loads((X.R3 / "candidate/registry_001a.json").read_text()); cases = json.loads((X.R3 / "cases.json").read_text())
prove = work / "prove.json"; prove.write_text(X.prove_text()); res = {}; cache = {}
def index(text):
    k = X.sha(text.encode())
    if k not in cache: d, bad = V.export_index(text); assert not bad, bad; cache[k] = {"sha256": k, "count": X.COUNT, "decl": d}
    return cache[k]
STATED = {n: d[0][1] for n, d in index(X.E1)["decl"].items()}  # statements registered from the unchanged export
def check(k):
    t = k["twin"]; t = t and {**t, "export": index(t["export"])}
    return V.checker_outcome(k["tool"], k["rc"], k["output"], {"name": k["target"], "statement": STATED.get(k["target"], "")}, index(k["export"]), k["input_sha"], k["report"], t, k["executable"])
def judge(d, r, anchor, man=True):
    m = V.seal(d, "R3-CASE", X.BASE)
    if man == "changed": (d / "environment.txt").write_text("changed\n")
    return V.evaluate_record(d, prove, reg, X.RUN, r, anchor, "R3-CASE", X.BASE, m if man else None)
for c in cases:
    i = c["id"]
    try:
        if i[0] in "BED":
            r = X.record(i, work); dims = judge(r.dir, r.receipt, r.anchor, {"D02": "changed", "D06": False}.get(i, True))
            w = {d: V.verdict(b) for d, b in dims.items()}; got = V.overall(dims); codes = sorted({x for b in dims.values() for x, _ in b}); ok = got == c["required"] and V.exit_code(got) == (0 if got == "PASS" else V.exit_code(got)) and (got == "PASS") == (V.exit_code(got) == 0)
            if i[0] in "BE": ok = ok and set(c["codes"]) <= set(codes) and all(v == "PASS" for d, v in w.items() if d != "execution_provenance")
            else: ok = ok and all((v == c["required"]) if d in c["codes"] else v == "PASS" for d, v in w.items())
            detail = {"dimensions": w, "codes": codes}
        elif i[0] == "K":
            got, detail = check(X.checker(i)); ok = got == c["required"] and (got != "REJECTED" or detail == "m63") and (got != "POLICY_REJECTED" or detail == "sorryAx")
        else:
            d = work / i; py = lambda s: [sys.executable, "-I", "-c", s]
            if i == "Q01":
                R = V.Run(d, X.RUN); a = R.step("one", py("print('a')"), 20); b = R.step("two", py("raise SystemExit(3)"), 20); an = R.close(); rc = json.loads((d / "receipt.json").read_text())
                bad = V.check_steps({e["step"]: (e["exit"], e["command"]) for e in rc["entries"]}, {"one": {"expect": "OK"}, "two": {"expect": "FAILURE", "exit": 3, "message": ""}}, d / "logs", rc, X.RUN, an); got, detail = V.verdict(bad), [a["outcome"], b["outcome"]]
            elif i == "Q02":
                p = work / "Q02.export"; p.write_text(X.E4); R = V.Run(d, X.RUN); s = R.step("check", py(f"import os,sys;print({X.raw('lean-E4')!r});sys.stdout.flush();os.kill(os.getpid(),{int(signal.SIGSEGV)})"), 20, [p])
                k = X.checker("K08"); k.update(rc=s["exit"], output=(d / "logs/check.log").read_text(), input_sha=s["inputs"][str(p)]); got, detail = check(k)
            elif i == "Q03":
                p = work / "Q03.input"; p.write_text("a"); R = V.Run(d, X.RUN); got = R.step("one", py(f"open({str(p)!r},'w').write('b')"), 20, [p])["outcome"]; detail = ""
            else:
                R = V.Run(d, X.RUN); R.step("one", py("pass"), 20); R.close()
                try: R.step("one", py("pass"), 20) if i == "Q04" else V.Run(d, "r3-run-2"); got, detail = "ACCEPTED", ""
                except ValueError as e: got, detail = str(e).split(":")[0], str(e).split(":")[1].strip()
            ok = got == c["required"]
    except Exception as e:  # a candidate that stops has not given the required response
        got, detail, ok = "STOPPED", f"{type(e).__name__}: {e}", False
    res[i] = {"candidate": got, "detail": detail, "ok": bool(ok)}
out.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
print(len(res), "cases; not as required:", {i: (v["candidate"], v["detail"]) for i, v in res.items() if not v["ok"]})
