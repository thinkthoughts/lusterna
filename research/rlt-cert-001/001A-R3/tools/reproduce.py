"""Runs the registered cases on the frozen R2 code alone. Usage: reproduce.py WORK OUT.json"""
import json, pathlib, signal, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parents[2] / "001A-R2/candidate")]
import fixtures as X, rlt_verdict as V
work, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]); work.mkdir(parents=True, exist_ok=True)
reg = json.loads((X.P / "001A-R2/candidate/registry_001a.json").read_text()); cases = json.loads((X.R3 / "cases.json").read_text())
prove = work / "prove.json"; prove.write_text(X.prove_text()); res = {}
for c in cases:
    i = c["id"]
    if c["predicted_frozen"] == "NOT APPLICABLE": continue
    if i[0] in "BE":
        r = X.record(i, work); bind = {e["step"]: e["sha256"] for e in r.receipt["entries"]} if r.receipt else None
        got, bad = V.evaluate_record(r.dir, prove, reg, bind); detail = [list(b) for b in bad][:6]
    elif i[0] == "K":
        k = X.checker(i); got = V.checker_outcome(k["tool"], k["rc"], k["output"], X.COUNT, k["report"]); detail = f"exit {k['rc']}"
    else:
        log = work / "Q02.log"; s = V.run_step([sys.executable, "-c", f"import os,sys;print({X.raw('lean-E4')!r});sys.stdout.flush();os.kill(os.getpid(),{int(signal.SIGSEGV)})"], log, 20)
        got = V.checker_outcome("leanchecker", s["exit"], log.read_text(), X.COUNT); detail = f"step runner: {s['outcome']}, exit {s['exit']}"
    res[i] = {"concern": c["concern"], "frozen": got, "predicted": c["predicted_frozen"], "prediction": "CONFIRMED" if got == c["predicted_frozen"] else "REFUTED", "misjudged": got != c["required"] and c["kind"] == "fault", "detail": detail}
hyp = {}
for g, pick in (("G01", ("B04", "B05", "B06")), ("G02", ("E02", "E03")), ("G03", ("K08", "K09", "K10", "K11", "Q02"))):
    hit = [i for i in pick if res[i]["frozen"] in ("PASS", "REJECTED")]; hyp[g] = {"status": "REPRODUCED" if hit else "REFUTED", "by": hit}
r = {"subject_sha256": V.sha(X.P / "001A-R2/candidate/rlt_verdict.py"), "hypotheses": hyp, "refuted_predictions": [i for i, v in res.items() if v["prediction"] == "REFUTED"], "cases": res}
out.write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n"); print(json.dumps(hyp)); print(len(res), "cases; refuted predictions:", {i: (res[i]["frozen"], res[i]["detail"]) for i in r["refuted_predictions"]}); print("faults misjudged:", sum(v["misjudged"] for v in res.values()))
