"""Runs the registered cases on copies of the sealed records: frozen code first, then the candidate."""
import copy, json, os, pathlib, shutil, subprocess, sys, time
base, work, out = (pathlib.Path(p).resolve() for p in sys.argv[1:4])
R2 = pathlib.Path(__file__).resolve().parents[1]; A, R1 = R2.parent / "001A", R2.parent / "001A-R1"
sys.path[:0] = [str(R2 / "candidate"), str(A / "tools")]
import record as F, rlt_verdict as V
PY = [sys.executable, "-B", "-I"]; EV = "examples/toyvault_lusterna/lusterna"; PROVE = "submissions/prove.json"
reg = json.loads((R2 / "candidate/registry_001a.json").read_text())
cases = {c["id"]: c for c in json.loads((R2 / "cases.json").read_text())}
VICTIM = "Spec.NoDilution.deposit_no_dilution"; res = {}
logs = out / "logs"; logs.mkdir(parents=True, exist_ok=True); work.mkdir(parents=True, exist_ok=True)

def fresh(cid, src):
    d = work / cid / "results"; assert not d.exists(), f"{d} exists; use a new WORK"
    shutil.copytree(src, d); return d
def statuses(d): return {c["id"]: c["status"] for c in json.loads((d / "RESULTS.json").read_text())["checks"]}
def frozen_001a(cid, d, b=base):
    for f in ("RESULTS.json", "RESULTS.md", "MANIFEST.json"): (d / f).unlink(missing_ok=True)
    p = subprocess.run([*PY, str(A / "tools/evaluate.py"), str(b), str(d), str(A)], capture_output=True, text=True)
    (logs / f"{cid}-frozen.log").write_text(p.stdout + p.stderr + f"\nexit {p.returncode}\n")
    return statuses(d) if (d / "RESULTS.json").exists() else None
def frozen_r1(cid, d):
    for f in ("RESULTS.json", "RESULTS.md", "MANIFEST.json"): (d / f).unlink(missing_ok=True)
    p = subprocess.run([*PY, str(R1 / "tools/evaluate.py"), str(d), str(R1)], capture_output=True, text=True)
    (logs / f"{cid}-frozen.log").write_text(p.stdout + p.stderr + f"\nexit {p.returncode}\n")
    return statuses(d) if (d / "RESULTS.json").exists() else None
RIGHT = {"X1": {"TIMEOUT"}, "X4": {"TIMEOUT"}, "X2": {"BLOCKED", "INCONCLUSIVE"}, "X3": {"BLOCKED", "INCONCLUSIVE"}, "X5": {"BLOCKED"}}
def compare(cid, got, ref):
    if got is None: return "NO RESULT", {}
    ch = {k: [ref.get(k), got.get(k)] for k in sorted(set(ref) | set(got)) if ref.get(k) != got.get(k)}
    if not ch: return ("MISSED" if cases[cid]["required"] == "REJECT" else "SAME"), ch
    worse = [v[1] for v in ch.values() if v[1] != "PASS"]
    if not worse: return "SAME" if cases[cid]["required"] == "ACCEPT" else "CHANGED", ch
    return ("DETECTED" if RIGHT.get(cid, {"FAIL"}) & set(worse) else "MISCLASSIFIED"), ch
def note(cid, frozen, detail, cand, ok):
    c = cases[cid]; pred = c["predicted_frozen"]
    res[cid] = {"frozen": frozen, "prediction": "NOT APPLICABLE" if pred == "NOT APPLICABLE" else "CONFIRMED" if pred == frozen else "REFUTED",
                "frozen_detail": detail, "candidate": cand, "candidate_ok": bool(ok)}
def codes(bad): return sorted({c for c, _ in bad})
def need(cid, bad): return set(cases[cid]["candidate_codes"]) <= {c for c, _ in bad}

# --- the 001A evaluator ---
def edit_audit(d, fn):
    p = d / "logs/a03-audit.log"; p.write_text("\n".join(fn(p.read_text().splitlines())) + "\n")
def on_row(name, fn):
    def go(ls):
        o = []
        for l in ls:
            if f'"name":"{name}"' in l:
                r = json.loads(l); fn(r); l = json.dumps(r, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
            o.append(l)
        return o
    return go
def rc(d, step, val):
    p = d / "commands.tsv"; ls = []
    for l in p.read_text().splitlines():
        f = l.split("\t", 3)
        if f[0] == step:
            if val is None: continue
            f[1] = str(val)
        ls.append("\t".join(f))
    p.write_text("\n".join(ls) + "\n")
def lemma(ls): return next(i for i, l in enumerate(ls) if '"id":null' in l and '"kind":"theorem"' in l and '"internal":true' in l)
def cut(ls): i = lemma(ls); return ls[:i] + [ls[i][:len(ls[i]) // 2]] + ls[i + 1:]
def weaken(r): r["statement"] = "True"; r["type_hash"] = "1"
def allgood(ls):
    o = []
    for l in ls:
        r = json.loads(l)
        if r["kind"] == "theorem": r["lean_axioms"] = r["own_axioms"]
        o.append(json.dumps(r, ensure_ascii=False, separators=(",", ":")))
    return o
CH = {
 "P1": lambda d: None, "P2": lambda d: edit_audit(d, lambda l: l[::-1]), "P3": lambda d: edit_audit(d, lambda l: l[:5] + ["Audit.lean:1:0: information: an ordinary message"] + l[5:]),
 "P4": lambda d: edit_audit(d, allgood),
 "O1": lambda d: edit_audit(d, lambda l: [x for x in l if f'"name":"{VICTIM}"' not in x]),
 "O2": lambda d: edit_audit(d, lambda l: l[:lemma(l)] + l[lemma(l) + 1:]), "O3": lambda d: edit_audit(d, cut),
 "O4": lambda d: edit_audit(d, on_row(VICTIM, weaken)), "O5": lambda d: edit_audit(d, lambda l: l + [x for x in l if f'"name":"{VICTIM}"' in x]),
 "O6": lambda d: edit_audit(d, on_row(VICTIM, lambda r: r.update(id=4))),
 "O7": lambda d: edit_audit(d, on_row(VICTIM, lambda r: r.update(own_axioms=r["own_axioms"] + ["sorryAx"], lean_axioms=r["lean_axioms"] + ["sorryAx"]))),
 "S3": lambda d: None, "X1": lambda d: rc(d, "a02-spec", 124), "X2": lambda d: rc(d, "a02-spec", 137), "X3": lambda d: rc(d, "a02-spec", 139),
 "X4": lambda d: rc(d, "a03-upstream-check", 124), "X5": lambda d: rc(d, "a03-audit", None),
 "X6": lambda d: (d / "logs/a03-audit.log").write_text(""), "X7": lambda d: edit_audit(d, on_row(VICTIM, lambda r: r.update(visited=1)))}
sealed = statuses(A / "developer"); ref = None
for cid, change in CH.items():
    d = fresh(cid, A / "developer"); bind = {p.stem: V.sha(p) for p in (d / "logs").glob("*.log")}; b = base
    change(d)
    if cid in ("P2", "S3"):  # these also change the status file, in a copy of the baseline's working files
        b = work / cid / "baseline"; shutil.copytree(base, b, symlinks=True); p = b / EV / PROVE; s = json.loads(p.read_text())
        if cid == "P2": s = {k: s[k] for k in reversed(s)}; s["theorems"] = {k: s["theorems"][k] for k in reversed(s["theorems"])}; p.write_text(json.dumps(s))
        else: t = json.dumps(s); k = '"theorems": {'; assert t.count(k) == 1; p.write_text(t.replace(k, k + f'"{VICTIM}": "Open", '))
    got = frozen_001a(cid, d, b)
    if cid == "P1": ref = got; res["_same_as_sealed_001A"] = got == sealed
    word, bad = V.evaluate_record(d, b / EV / PROVE, reg, bind if cid == "X7" else None)
    r, ch = compare(cid, got, ref); fv = json.loads((d / "RESULTS.json").read_text())["run_verdict"] if got else None
    if cid == "P4": r = "PASS" if fv == "PASS" else str(fv)
    known = [x for x in bad if x[0] == "COLLECTORS_DISAGREE"]
    if cases[cid]["required"] == "ACCEPT": ok = codes(bad) == ["COLLECTORS_DISAGREE"] and len(known) == 15 and word == "FAIL"
    elif cid == "P4": ok = not bad and word == "PASS"
    else: ok = need(cid, bad)
    if cid == "P1": res["_candidate_on_sealed_001A"] = {"verdict": word, "codes": codes(bad), "disagreements": len(known)}
    note(cid, r, ch if cid != "P4" else {"run_verdict": fv}, {"verdict": word, "codes": codes(bad)}, ok)

# --- check_record alone ---
rows = [r for r in F.rows(A / "developer/logs/a03-audit.log") if r["kind"] == "theorem"]; good = json.loads((base / EV / PROVE).read_text()); clean = F.check_record(rows, good)
for cid, st in (("S1", "Timeout"), ("S2", "Unprovable")):
    m = copy.deepcopy(good); m["theorems"][VICTIM] = st; fb = F.check_record(rows, m)
    bad = V.check_obligations(rows, V.submitted_statuses(json.dumps(m), []), reg)
    note(cid, "MISSED" if fb == clean else "DETECTED", {"frozen_problems": codes(fb)}, {"codes": codes(bad)}, need(cid, bad))

# --- manifests ---
def mcase(cid, d, study="RLT-CERT-001A", anchor=None):
    fb = F.verify(d); bad = V.verify_manifest(d, study, F.BASELINE, anchor); acc = cases[cid]["required"] == "ACCEPT"
    note(cid, "SAME" if acc and not fb else "MISSED" if not fb else "DETECTED", {"frozen_problems": codes(fb)}, {"codes": codes(bad)}, (not bad) if acc else need(cid, bad))
anchor = V.sha(A / "developer/MANIFEST.json")
d = work / "M1/results"; d.mkdir(parents=True); (d / "MANIFEST.json").write_text(json.dumps({"study": "RLT-CERT-001A", "baseline": F.BASELINE, "files": {}})); mcase("M1", d)
d = fresh("M2", A / "developer"); p = d / "RESULTS.md"; p.write_text(p.read_text().replace("**FAIL**", "**PASS**")); F.seal(d); mcase("M2", d, anchor=anchor)
d = fresh("M3", R1 / "developer"); mcase("M3", d)
d = fresh("M4", A / "developer"); o = work / "M4/outside.txt"; shutil.move(d / "environment.txt", o); (d / "environment.txt").symlink_to(o); mcase("M4", d, anchor=anchor)
d = fresh("M5", A / "developer"); mcase("M5", d, anchor=anchor)

# --- the R1 evaluator ---
def cand_r1(d):
    exits = {l.split("\t")[0]: int(l.split("\t")[1]) for l in (d / "commands.tsv").read_text().splitlines()}
    ex = json.loads((d / "exports.json").read_text()); t = {}
    for k, tool in (("lean", "leanchecker"), ("nanoda", "nanoda"), ("oxilean", "oxilean")):
        for e in ("E1", "E2", "E3", "E4"):
            i = f"r04-{k}-{e}"; j = d / f"logs/{i}.json"; text = "".join((d / f"logs/{i}.{x}").read_text() for x in ("out", "err"))
            t[f"{k} {e}"] = V.checker_outcome(tool, exits.get(i), text, sum(ex[e]["records"].values()), json.loads(j.read_text()) if j.exists() else None)
    return t
WANT = {f"{k} {e}": "REJECTED" if e == "E4" or (k, e) == ("nanoda", "E3") else "ACCEPTED" for k in ("lean", "nanoda", "oxilean") for e in ("E1", "E2", "E3", "E4")}
r1ref = None
for cid in ("C3", "C1", "C2"):
    d = fresh(cid, R1 / "developer")
    if cid == "C1": p = d / "logs/r04-oxilean-E2.json"; j = json.loads(p.read_text()); j["totals"]["verified"] = 1; p.write_text(json.dumps(j))
    if cid == "C2": rc(d, "r04-nanoda-E4", 1); (d / "logs/r04-nanoda-E4.out").write_text(""); (d / "logs/r04-nanoda-E4.err").write_text('Error: failed to open configuration file: Os { code: 2, kind: NotFound, message: "No such file or directory" }\n')
    got = frozen_r1(cid, d); t = cand_r1(d); diff = {k: v for k, v in t.items() if v != WANT[k]}
    if cid == "C3": r1ref = got; res["_same_as_sealed_R1"] = got == statuses(R1 / "developer")
    r, ch = compare(cid, got, r1ref)
    note(cid, r, ch, {"outcomes_other_than_expected": diff}, not diff if cid == "C3" else list(diff.values()) == cases[cid]["candidate_codes"])

# --- exit status of replay.sh ---
def link(w): (w / "baseline").symlink_to(base, target_is_directory=True)
def rs(cid, script, env):
    p = subprocess.run([str(script), "evaluate"], capture_output=True, text=True, env={**os.environ, **env}); (logs / f"{cid}-frozen.log").write_text(p.stdout + p.stderr + f"\nexit {p.returncode}\n"); return p.returncode
fresh("V1", A / "developer"); w = work / "V1"; link(w); code = rs("V1", A / "replay.sh", {"WORK": str(w), "OUT": str(w / "results")}); v = json.loads((w / "results/RESULTS.json").read_text())["run_verdict"]
word, _ = V.evaluate_record(w / "results", base / EV / PROVE, reg); g = subprocess.run([*PY, str(R2 / "candidate/rlt_verdict.py"), str(w / "results"), str(base / EV / PROVE), str(R2 / "candidate/registry_001a.json")], capture_output=True, text=True)
note("V1", "ZERO" if code == 0 else "NONZERO", {"exit": code, "verdict": v}, {"exit": g.returncode, "verdict": word}, g.returncode != 0 and v == "FAIL")
fresh("V2", R1 / "developer"); w = work / "V2"; (w / "results/annex.json").unlink(); shutil.copytree(R1 / "reproduction", w / "fixtures/minimal"); (w / "001a").mkdir(); link(w / "001a")
code = rs("V2", R1 / "replay.sh", {"WORK": str(w), "OUT": str(w / "results"), "BASE_WORK": str(w / "001a")}); v = json.loads((w / "results/RESULTS.json").read_text())["r1_verdict"]
note("V2", "ZERO" if code == 0 else "NONZERO", {"exit": code, "verdict": v}, {"exit_for_BLOCKED": V.exit_code("BLOCKED"), "exit_for_PASS": V.exit_code("PASS")}, V.exit_code("BLOCKED") != 0 and V.exit_code("PASS") == 0)

# --- the candidate's step runner ---
(work / "N").mkdir()
for cid, argv, lim, evd in (("N1", ["sh", "-c", "echo checked 3"], 20, r"checked 3"), ("N2", ["sh", "-c", "exit 3"], 20, None), ("N3", ["sleep", "30"], 1, None), ("N4", ["sh", "-c", "kill -9 $$"], 20, None),
                            ("N5", ["sh", "-c", "kill -SEGV $$"], 20, None), ("N6", ["rlt-command-that-is-absent"], 20, None), ("N7", ["true"], 20, r"checked \d+")):
    s = V.run_step(argv, work / "N" / f"{cid}.log", lim, evd); note(cid, "NOT APPLICABLE", {}, s, s["outcome"] == cases[cid]["required"])
# --- unregistered extras, informational ---
ex = {}
for cid, step, val in (("X1", "a02-spec", 124), ("X2", "a02-spec", 137), ("X3", "a02-spec", 139), ("X4", "a03-upstream-check", 124), ("X5", "a03-audit", None)):
    d = work / f"{cid}-on-P4/results"; shutil.copytree(work / "P4/results", d); rc(d, step, val); frozen_001a(f"{cid}-on-P4", d)
    ex[f"{cid} on the passing record"] = {"frozen_overall": json.loads((d / "RESULTS.json").read_text())["run_verdict"], "candidate_overall": V.evaluate_record(d, base / EV / PROVE, reg)[0]}
d = work / "FA/results"; shutil.copytree(work / "P4/results", d); edit_audit(d, lambda l: l + ['Audit.lean:1:0: information: {"an ordinary message']); ex["diagnostic text that contains an opening record"] = {"frozen_overall": "PASS" if set(frozen_001a("FA", d).values()) <= {"PASS", "INCONCLUSIVE"} else "CHANGED", "candidate_overall": V.evaluate_record(d, base / EV / PROVE, reg)[0]}
full = (R2 / "tools/fixture/export-t15.ndjson").read_text(); ls = full.splitlines()
for n, t in (("whole export, theorem required", full), ("export cut at a line boundary, theorem required", "\n".join(ls[:len(ls) // 2])), ("empty export, theorem required", "")):
    ex[n] = {"frozen_overall": "no such check", "candidate_overall": V.verdict(V.export_targets(t, ["t15"]))}
res["_extras"] = ex
(out / "cases.json").write_text(json.dumps(res, indent=1) + "\n")
print(len([k for k in res if k[0] != "_"]), "cases;", "candidate not as required:", [k for k, x in res.items() if k[0] != "_" and not x["candidate_ok"]])
