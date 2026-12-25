"""Evaluates R01 to R06, writes RESULTS.json and RESULTS.md, seals and verifies the public results."""
import collections, json, pathlib, re, shutil, subprocess, sys, tempfile
out, here = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
A = here.parent / "001A"; sys.path.insert(0, str(A / "tools"))
import record as R
ANNEX_SHA = "5deca7728af0633495a93a0629832d332a7b9d95884cac9a4c18a7836aba4802"
SRC_SHA = "b39bd22253a76816"
logs = out / "logs"; checks, preds = [], []
def put(i, st, d, mand=True): checks.append({"id": i, "status": st, "mandatory": mand, "detail": d})
def pred(i, ok, d): preds.append({"id": i, "result": ok if isinstance(ok, str) else "CONFIRMED" if ok else "REFUTED", "detail": d})
def pf(b): return "PASS" if b else "FAIL"
def text(n):
    p = logs / n; return p.read_text() if p.exists() else ""
def js(n): return R.rows(logs / n)
def load(n):
    p = out / n; return json.loads(p.read_text()) if p.exists() else None
rc = {}
for l in (out / "commands.tsv").read_text().splitlines():
    i, c, s, cmd = l.split("\t", 3); rc[i] = int(c)
def ok(*ids): return all(rc.get(i) == 0 for i in ids)
def printed(n):
    return {m[0]: frozenset(filter(None, re.split(r"[\s,]+", m[1] or ""))) for m in
            re.findall(r"'([^']+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)", text(n))}

# R01
pins, after = load("pins.json"), load("pins-after.json")
tc = text("r01-toolchain.out")
clean = lambda p: not p["status"] and not any(p["submodule_status"].values())
put("R01.1", pf("commit 611c117bfaf7b7ae1cfcf246ce6fba31e8f509e9" in tc and SRC_SHA in tc and pins["head"] == R.BASELINE and pins["tree"] == "5b94990fc403ca756d314d1b00141206802b114f" and clean(pins)), tc.replace("\n", " ").strip())
key = lambda rs: {r["name"]: (tuple(r["own_axioms"]), tuple(r["lean_axioms"])) for r in rs if r["kind"] == "theorem"}
now, old = key(js("r01-audit.out")), key(R.rows(A / "developer/logs/a03-audit.log"))
dis = sorted(n for n, (a, b) in now.items() if set(a) != set(b))
put("R01.2", pf(ok("r01-audit") and now == old and len(now) == 403 and len(dis) == 15), f"{len(now)} theorems, {len(dis)} disagreements; identical to the sealed 001A audit: {now == old}")
cen = js("r01-census.out"); one = lambda k: next((r for r in cen if r["kind"] == k), {})
D = [r for r in cen if r["kind"] == "disagreement"]
put("R01.3", pf(sorted(r["name"] for r in D) == dis and all(r["class"] in ("STORED_INCOMPLETE", "WALK_DIFFERENCE") for r in D) and all(p["path"] for r in D for p in r["paths"])),
    f"classes {dict(collections.Counter(r['class'] for r in D))}; {sum(len(r['paths']) for r in D)} missing axioms, gaps at {dict(collections.Counter(p.get('gap_at', '?') + ' -> ' + p.get('next', '?') for r in D for p in r['paths']))}")
pred("R01.3", bool(D) and all(r["class"] == "STORED_INCOMPLETE" and all(p["gap_kind"] == "inductive" for p in r["paths"]) for r in D), "all 15 come from incomplete stored data, each through an inductive type")
I = one("inductives")
put("R01.4", pf(I.get("fewer_than_a_constructor") == 87 == sum(I["classes"].values())), f"{I.get('fewer_than_a_constructor')} of {I.get('total')}; classes {I.get('classes')}")

# R02
loc, use = printed("r02-local.out"), printed("r02-plain-use.out")
miss = sorted(k for k in use if "Classical.choice" not in use[k]); lm = [k for k in loc if "Classical.choice" not in loc[k]]
put("R02.1", pf(ok("r02-local", "r02-plain-def", "r02-plain-use") and len(loc) == len(use) == 384), f"384 constants queried; incomplete in the defining file: {len(lm)}; after import: {miss}")
S = [k for k in miss if re.fullmatch(r"S\d+", k)]
pred("R02.1", not lm and bool(S) and set(miss) == set(S) | {"t" + k[1:] for k in S}, "complete locally; after import only types and their type-only theorems lose the axiom")
P = js("r02-predict.out"); stored = {r["name"]: r for r in js("r02-stored.out") if r["kind"] == "stored"}
pr = {r["name"]: r["axioms"] for r in P if r["kind"] == "predicted"}; order = [r for r in P if r["kind"] == "order"]
same = sum(pr.get(n) == r["axioms"] for n, r in stored.items())
inc = sorted(n for n, r in stored.items() if r["axioms"] != r["d"])
put("R02.2", pf(ok("r02-predict", "r02-stored") and len(order) == 64 and len(stored) > 0), f"the transcription predicts {same} of {len(stored)} stored sets; incomplete: {inc}")
C = ["Classical.choice"]
pred("R02.2", same == len(stored) and all(r["type_first"] == C and r["fresh"] == C and r["constructor_first"] == [] and r["constructor_itself"] == C for r in order), "type first complete, constructor first incomplete, fresh cache complete, for all 64 structures; stored data as predicted")
g, c, th = one("graph"), one("census"), one("theorems")
mod = printed("r02-module-use.out"); mm = [k for k in mod if "Classical.choice" not in mod[k]]
E1ok = rc.get("r04-lean-E1") == 0 and rc.get("r04-nanoda-E1") == 0
comp = {
 "C1": ("REFUTED" if D and all(r["class"] == "STORED_INCOMPLETE" for r in D) and c.get("relations_differ") == 0 else "SUPPORTED", f"the two relations give the same set for all but {c.get('relations_differ')} of {g.get('constants')} constants"),
 "C2": ("REFUTED" if miss and mm else "SUPPORTED" if mm else "INCONCLUSIVE", f"the gap appears in an ordinary file ({len(miss)}) and in a module ({len(mm)})"),
 "C3": ("REFUTED" if printed("r02-again-use.out") == use and text("r02-olean1.sha") == text("r02-olean2.sha") != "" else "SUPPORTED", "two builds in empty directories give the same .olean and the same gap"),
 "C4": ("REFUTED" if inc and all(r["lean"] == r["axioms"] for r in stored.values()) else "SUPPORTED", f"{len(inc)} sets in the .olean are incomplete, and queries return the stored sets"),
 "C5": ("REFUTED" if E1ok and miss else "INCONCLUSIVE", "leanchecker and Nanoda accept the affected declarations (see R04)")}
put("R02.3", pf(len(comp) == 5 and all(ok(f"r02-{x}-use") for x in ("again", "module"))), "; ".join(f"{k} {v[0]}: {v[1]}" for k, v in comp.items()))
rel = {v: (sum("Classical.choice" not in x for x in printed(f"r02-release-{v}-use.out").values()), len(printed(f"r02-release-{v}-use.out"))) for v in ("v4.29.1", "v4.36.0", "v4.37.1", "v4.38.0-rc2")}
put("R02.4", pf(all(n == 384 for _, n in rel.values())), f"constants that lose the axiom, of 384: { {k: v[0] for k, v in rel.items()} }")
pred("R02.4", rel["v4.29.1"][0] == 0 == rel["v4.38.0-rc2"][0] and rel["v4.36.0"][0] > 0 and rel["v4.37.1"][0] > 0, "complete, incomplete, incomplete, complete")

# R03
put("R03.1", pf("relations_differ" in c), f"extra edges of the traversal: {g.get('edges_study', 0) - g.get('edges_D', 0)} of {g.get('edges_study')}; constants whose set changes: {c.get('relations_differ')}")
put("R03.2", pf(th.get("total") == 403 and not th["walk_differs_from_reachability"] and not g["unresolved_D"] and not g["unresolved_study"]),
    f"{g.get('constants')} constants; traversal against reverse reachability on {th.get('total')} theorems: {len(th.get('walk_differs_from_reachability', []))} differ, overcount {len(th.get('overcount', []))}, undercount {len(th.get('undercount', []))}, unresolved names {len(g.get('unresolved_D', []))}; stored sets: {c.get('incomplete')} of {c.get('with_stored_data')} incomplete, {c.get('excess')} with an excess, missing {c.get('missing_axioms')}, missing although named directly: {len(c.get('missing_although_named_directly', []))}")
Q, X, N = ["Classical.choice"], ["propext"], []
want = {"c_type": Q, "c_proof": Q, "c_opaque": Q, "C": Q, "C.rec": Q, "MA": Q, "MB": Q, "N": Q, "c_propext": X, "c_free": N, "c_text": N, "c_quot": ["Quot.sound"], "U1": N, "U2": Q}
bad, over = [], []
for f in ("r03-local.out", "r03-imported.out"):
    got = {r["name"]: r for r in js(f) if r["kind"] == "case"}
    for n, w in want.items():
        r = got.get(n)
        if not r or r["d_walk"] != w or r["d_reach"] != w: bad.append((f, n)); continue
        if r["study_walk"] != r["study_reach"]: bad.append((f, n, "study"))
        if not set(w) <= set(r["study_walk"]): bad.append((f, n, "undercount"))
        elif r["study_walk"] != w: over.append((f[4:-4], n))
put("R03.3", pf(ok("r03-local", "r03-imported") and not bad), f"14 constants in two settings; deviations {bad}; overcount of the traversal: {over}")
pred("R03.3", {n for _, n in over} == {"U1"}, "the traversal overcounts only the first of two mutual types that the second refers to")
an = load("annex.json")
if not an: put("R03.4", "BLOCKED", "the private annex was not supplied")
else:
    cells = {(k, w, t): v for k, r in an["runs"].items() for w, x in r.items() for t, v in x.items()}
    put("R03.4", pf(an["sha256"] == ANNEX_SHA and all(v["reported"] == 64 for v in cells.values())), f"annex hash matches: {an['sha256'] == ANNEX_SHA}; 1024 reports read; constants that use the axiom directly and lack it: {sum(v['axiom_absent'] for (k, w, t), v in cells.items() if t in 'mp')}")
    pred("R03.4", all(v["axiom_absent"] == 0 for (k, w, t), v in cells.items() if w == "local" or t in "mp") and all(cells[(k, "use", "S")]["axiom_absent"] > 0 for k in ("axiom", "sorry")), "a declared axiom and sorryAx can also be left out for a type and for a theorem that only names it, as upstream issue #17128 already reports; direct uses are always reported")

# R04
ex = load("exports.json") or {}
put("R04.1", pf(all(ex.get(e, {}).get("bytes", 0) > 0 and ex[e]["records"].get("thm", 0) > 0 for e in ("E1", "E2", "E3", "E4"))), "; ".join(f"{e}: {ex[e]['bytes']} bytes, {ex[e]['records'].get('thm', 0)} theorems" for e in ("E1", "E2", "E3", "E4") if e in ex) + f"; E4: {ex.get('E4_change')}")
def outcome(k, e):
    i = f"r04-{k}-{e}"
    if i not in rc: return "NOT RUN"
    if rc[i] == 124: return "TIMEOUT"
    if rc[i] in (137, 139): return f"RESOURCE OR CRASH ({rc[i]})"
    if k == "oxilean":
        p = logs / f"r04-oxilean-{e}.json"
        if not p.exists(): return "UNREADABLE INPUT"
        t = json.loads(p.read_text())["totals"]
        return "REJECTED" if t["rejected"] else "UNSUPPORTED" if t["unsupported"] else "ACCEPTED" if t["verified"] else "EMPTY"
    return "ACCEPTED" if rc[i] == 0 else "REJECTED"
T = {k: {e: outcome(k, e) for e in ("E1", "E2", "E3", "E4", "E0")} for k in ("lean", "nanoda", "oxilean")}
put("R04.2", pf(all(T[k][e] != "NOT RUN" for k in T for e in ("E1", "E2", "E3", "E4")) and all(T[k]["E4"] == "REJECTED" for k in T)), f"{T}; OxiLean totals: " + ", ".join(f"{e} {json.loads((logs / f'r04-oxilean-{e}.json').read_text())['totals']['verified']}" for e in ("E1", "E2", "E3") if (logs / f"r04-oxilean-{e}.json").exists()) + " verified")
pred("R04.2", all(T[k][e] == "ACCEPTED" for k in T for e in ("E1", "E2")) and all(T[k]["E4"] == "REJECTED" for k in T) and T["nanoda"]["E3"] == "REJECTED" and "sorryAx" in text("r04-nanoda-E3.out") + text("r04-nanoda-E3.err"), "E1 and E2 accepted, E4 rejected by all, E3 rejected by Nanoda for sorryAx")
dev = {o["name"]: set(o["axioms"]) for o in json.loads((A / "developer/RESULTS.json").read_text())["obligations"]}; REF = "Spec.NoAssetsWithoutShares.add_rewards_preserves"
exp = {"E1": set().union(*[loc[f"{k}{i}"] for k in "tm" for i in range(64)]), "E2": set().union(*[v for n, v in dev.items() if n != REF]), "E3": dev[REF]}
put("R04.3", pf(all(set(ex[e]["axioms"]) == exp[e] for e in exp)), "axioms found by the exporter's own walk equal the expected sets for E1, E2 and E3: " + str({e: len(exp[e]) for e in exp}))
multi = {n: [rc.get(f"r04-multi-{n}-{i}") for i in range(1, 6)] for n in (1, 2, 13)}
put("R04.4", "PASS" if all(None not in v for v in multi.values()) else "INCONCLUSIVE", f"exit codes by number of modules: {multi}", False)
put("R04.x", "PASS", f"unregistered probes: empty export {({k: T[k]['E0'] for k in T})}; two modules with LEAN_NUM_THREADS=1: exit {rc.get('r04-multi-2-single-thread')}", False)

# R05
mu, ml = printed("r05-minimal-use.out"), printed("r05-minimal-local.out"); names = sorted(mu)
s = next((n for n in names if re.fullmatch(r"S\d+", n)), "S?")
okm = len(mu) == 3 and mu[s] == frozenset() and mu["t" + s[1:]] == frozenset() and mu[s + ".mk"] == {"Classical.choice"} and all(v == {"Classical.choice"} for v in ml.values())
put("R05.1", pf(okm), f"two files, three commands; after import {({n: sorted(mu[n]) for n in names})}; in one file {({n: sorted(ml[n]) for n in sorted(ml)})}")
rep = here / "MAINTAINER_REPORT.md"
put("R05.2", pf(rep.exists() and all(h in rep.read_text() for h in ("## Observation", "## Source-level explanation", "## Scope", "## Uncertainty", "## Existing upstream records"))), "draft for the reviewer; nothing posted")

# R06
def seal(root):
    files = {str(p.relative_to(root)): R.sha(p) for p in sorted(root.rglob("*")) if p.is_file() and p.name != "MANIFEST.json"}
    (root / "MANIFEST.json").write_text(json.dumps({"study": "RLT-CERT-001A-R1", "baseline": R.BASELINE, "files": files}, indent=1) + "\n")
ctl = {}
with tempfile.TemporaryDirectory() as tmp:
    def fresh(n):
        d = pathlib.Path(tmp) / n; shutil.copytree(out, d); seal(d); return d
    codes = lambda d: sorted({c for c, _ in R.verify(d)})
    d = fresh("ok"); ctl["untouched"] = ([], codes(d))
    d = fresh("b"); p = d / "logs/r01-census.out"; x = bytearray(p.read_bytes()); x[len(x) // 2] ^= 1; p.write_bytes(x); ctl["changed byte"] = (["HASH_MISMATCH"], codes(d))
    d = fresh("r"); (d / "logs/r01-audit.out").unlink(); ctl["removed file"] = (["MISSING_EVIDENCE"], codes(d))
    d = fresh("c"); p = d / "MANIFEST.json"; p.write_text(p.read_text().replace(R.BASELINE, "0" * 40)); ctl["other baseline"] = (["STALE_BASELINE"], codes(d))
k = one("controls"); ctl["complete stored data"] = (0, k.get("complete_data_reports")); ctl["planted gap"] = (["Spec.VaultInvariants.Solvent"], k.get("planted"))
put("R06.1", pf(ctl["untouched"][0] == ctl["untouched"][1]), "a sealed copy verifies; the published manifest is verified again after this file is written")
put("R06.2", pf(all(a == b for a, b in ctl.values())), "; ".join(f"{n}: {b}" for n, (a, b) in ctl.items()))
git = lambda *x: subprocess.run(["git", "-C", str(here), *x], capture_output=True, text=True).stdout.strip()
OLD = "2818e4f10e051ddeb970aa1ac68dc3224de84cc2"
t1, t2 = git("rev-parse", f"{OLD}:research/rlt-cert-001/001A"), git("rev-parse", "HEAD:research/rlt-cert-001/001A")
dirty = git("status", "--porcelain", "--", str(A))
v = json.loads((A / "developer/RESULTS.json").read_text())
put("R06.3", pf(t1 == t2 != "" and not dirty and not R.verify(A / "developer") and v["run_verdict"] == "FAIL" and clean(after) and after["evidence_sha256"] == pins["evidence_sha256"]), f"001A tree {t2[:12]} as at {OLD[:7]}; its manifest verifies; its verdict reads {v['run_verdict']}; baseline sources unchanged")
put("R06.4", pf((here / "REPLAY.md").exists()), "REPLAY.md gives the command and the resource estimate")

rank = ["FAIL", "BLOCKED", "TIMEOUT", "UNSUPPORTED", "INCONCLUSIVE", "PASS"]
groups = {g: min((x["status"] for x in checks if x["id"].startswith(g) and x["mandatory"]), key=rank.index) for g in ("R01", "R02", "R03", "R04", "R05", "R06")}
overall = min(groups.values(), key=rank.index)
res = {"study": "RLT-CERT-001A-R1", "baseline": R.BASELINE, "r1_verdict": overall, "parent_001A_verdict": "FAIL (A03.3), unchanged", "groups": groups, "checks": checks,
       "predictions": preds, "competing_explanations": {k: {"result": v[0], "observation": v[1]} for k, v in comp.items()}, "census": c, "graph": g, "disagreements": D, "checkers": T, "releases": {k: v[0] for k, v in rel.items()}}
(out / "RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
e = lambda s: str(s).replace("|", "\\|")
L = ["# RLT-CERT-001A-R1 run results", "", f"R1 verdict: **{overall}** ({', '.join(f'{a} {b}' for a, b in groups.items())}). The verdict of 001A stays **FAIL** on A03.3.", "", "| Check | Status | Mandatory | Detail |", "|---|---|---|---|"]
L += [f"| {x['id']} | {x['status']} | {'yes' if x['mandatory'] else 'no'} | {e(x['detail'])} |" for x in checks]
L += ["", "## Predictions", "", "| Check | Result | Prediction |", "|---|---|---|"] + [f"| {p['id']} | {p['result']} | {e(p['detail'])} |" for p in preds]
L += ["", "## The 15 disagreements", "", "| Theorem | Reported by Lean | Under D | Gap |", "|---|---|---|---|"] + [f"| `{r['name']}` | {', '.join(r['lean']) or 'none'} | {', '.join(r['d'])} | {'; '.join(sorted({'`' + p['gap_at'] + '` → `' + p['next'] + '`' for p in r['paths']}))} |" for r in D]
(out / "RESULTS.md").write_text("\n".join(L) + "\n")
seal(out); final = R.verify(out)
print(f"R1 verdict: {overall}   (001A stays FAIL)"); [print(f"  {a}: {b}") for a, b in groups.items()]
[print(f"  {x['id']} {x['status']}: {x['detail']}") for x in checks if x["status"] != "PASS"]
[print(f"  prediction {p['id']} {p['result']}") for p in preds]
print("manifest:", final or "verifies")
dv = here / "developer/RESULTS.json"
if dv.exists():
    d = json.loads(dv.read_text())
    df = [k for k in ("r1_verdict", "groups", "predictions", "census", "graph", "disagreements", "checkers", "releases") if d[k] != res[k]]
    if [(x["id"], x["status"]) for x in d["checks"]] != [(x["id"], x["status"]) for x in checks]: df.append("check statuses")
    if {k: x["result"] for k, x in d["competing_explanations"].items()} != {k: x[0] for k, x in comp.items()}: df.append("competing explanations")
    print("comparison with the developer record:", f"differs in {df}" if df else "same verdicts, census, disagreements, checker outcomes and predictions")
sys.exit(overall != "PASS" or bool(final))
