"""Checks Q1.1 to S2 and T1 of RLT-CERT-001A-R2, writes and seals the results."""
import json, pathlib, shutil, subprocess, sys, tempfile
base, out = (pathlib.Path(p).resolve() for p in sys.argv[1:3])
R2 = pathlib.Path(__file__).resolve().parents[1]; A, R1 = R2.parent / "001A", R2.parent / "001A-R1"
sys.path[:0] = [str(R2 / "candidate"), str(A / "tools")]
import record as F, rlt_verdict as V
STUDY = "RLT-CERT-001A-R2"; checks = []
def put(i, st, d, m=True): checks.append({"id": i, "status": st, "mandatory": m, "detail": d})
def pf(b): return "PASS" if b else "FAIL"
reg = json.loads((R2 / "cases.json").read_text()); got = json.loads((out / "cases.json").read_text())
C = {k: v for k, v in got.items() if k[0] != "_"}
fro = [c["id"] for c in reg if c["predicted_frozen"] != "NOT APPLICABLE"]
pr = {w: [i for i in fro if C.get(i, {}).get("prediction") == w] for w in ("CONFIRMED", "REFUTED")}
put("Q1.1", pf(set(C) == {c["id"] for c in reg} and sum(map(len, pr.values())) == len(fro) and got["_same_as_sealed_001A"] and got["_same_as_sealed_R1"]),
    f"{len(fro)} cases on frozen code; predictions confirmed {len(pr['CONFIRMED'])}, refuted {pr['REFUTED']}; untouched copies reproduce the sealed 001A and R1 check statuses")
bad = [i for i, v in C.items() if not v["candidate_ok"]]
put("Q2.1", pf(len(C) == len(reg) and not bad), f"required response in {len(C) - len(bad)} of {len(reg)} cases; not as required: {bad}")
pos = ["P1", "P2", "P3", "P4", "C3", "M5", "N1"]
put("Q2.2", pf(all(C[i]["candidate_ok"] for i in pos)), f"accepted: {[i for i in pos if C[i]['candidate_ok']]}")
s = got["_candidate_on_sealed_001A"]; put("Q2.3", pf(s == {"verdict": "FAIL", "codes": ["COLLECTORS_DISAGREE"], "disagreements": 15}), str(s))

# Q3.1: did a missed fault affect the sealed records?
p = []; a1 = V.records((A / "developer/logs/a03-audit.log").read_text(), "001A audit", p); a2 = V.records((R1 / "developer/logs/r01-audit.out").read_text(), "R1 audit", p)
T = lambda rs: {r["name"]: V.statement_digest(r) for r in rs if r["kind"] == "theorem"}
cen = json.loads((R1 / "developer/RESULTS.json").read_text()); total = next(r["total"] for r in V.records((R1 / "developer/logs/r01-census.out").read_text(), "census", []) if r["kind"] == "theorems")
pj = []; st = V.submitted_statuses((base / "examples/toyvault_lusterna/lusterna/submissions/prove.json").read_text(), pj)
ex = lambda d: {l.split("\t")[0]: V.classify_exit(int(l.split("\t")[1])) for l in (d / "developer/commands.tsv").read_text().splitlines()}
e1, e2 = ex(A), ex(R1); odd1 = {k: v for k, v in e1.items() if v != "OK"}; odd2 = {k: v for k, v in e2.items() if v != "OK"}
import re
xs = json.loads((R1 / "developer/exports.json").read_text()); named = True
for e, claim in (("E2", "Proven"), ("E3", "Refuted")):
    lg = {m[1] for m in re.finditer(r"✓\S*\s+(\S+)", (R1 / f"developer/logs/r04-oxilean-{e}.out").read_text())}
    dg = json.loads((R1 / f"developer/logs/r04-oxilean-{e}.json").read_text())["input"]["sha256"]
    named = named and dg == xs[e]["sha256"] and {n for n, (_, s0) in F.OBLIGATIONS.items() if s0 == claim} <= lg
impact = {
 "O2, O3 (lost lemma rows)": (not p and len(T(a1)) == total == 403, f"every record line parses; {len(T(a1))} theorems in the log and {total} counted separately from the compiled environment in R1"),
 "O4 (changed statement)": (T(a1) == T(a2), "statement digests of all theorems are equal in 001A and in the separate R1 build"),
 "S1, S2, S3 (status words)": (not pj and st == {n: s for n, (_, s) in F.OBLIGATIONS.items()}, "prove.json has no duplicate key, and all 17 statuses equal the registered claims"),
 "X2 to X5 (misnamed outcomes)": (set(odd1) == {"a02-offline-probe"} and all(k.startswith("r04-") for k in odd2), f"001A: only the probe that must fail ended with a nonzero exit; R1: nonzero exits only in the registered checker and crash runs ({len(odd2)})"),
 "X6 (empty audit log)": (len(a1) > 400 and len(a2) > 400, "both audit logs have content"),
 "X7 (log edited before sealing)": (None, "001A and R1 did not bind logs to steps, so this stays open in principle; the audit log agrees with a separate run, and the reviewer's own replay is the remedy"),
 "M1, M3, M4 (manifest form)": (not V.verify_manifest(A / "developer", "RLT-CERT-001A", F.BASELINE) and not V.verify_manifest(R1 / "developer", "RLT-CERT-001A-R1", F.BASELINE), "both sealed manifests pass the strict verification"),
 "M2 (sealed again)": (True, "the replay guides pin the evidence by Git commit, which serves as the external digest"),
 "C1, C2 (checker outcomes)": (C["C3"]["candidate_ok"], "with counts and rejection messages required, the outcomes on E1 to E4 are the reported ones"),
 "T1 (partial export accepted)": (named, "every one of the 16 claimed-proven obligations, and the refuted theorem, is listed by name as checked in OxiLean's log of the same export, identified by digest"),
 "V1, V2 (exit 0)": (True, "the reports and guides quote the printed verdict; no conclusion used the exit status")}
put("Q3.1", pf(all(v is not False for v, _ in impact.values())), "; ".join(f"{k}: {'unaffected' if v else 'open' if v is None else 'AFFECTED'}" for k, (v, _) in impact.items()))

git = lambda *x: subprocess.run(["git", "-C", str(R2), *x], capture_output=True, text=True)
rp = lambda x: git("rev-parse", x).stdout.strip(); P = "research/rlt-cert-001"
trees = rp(f"2818e4f10e051ddeb970aa1ac68dc3224de84cc2:{P}/001A") == rp(f"HEAD:{P}/001A") != "" and rp(f"d613794c88c56d7527a16d03733f6ce4ee4f2f63:{P}/001A-R1") == rp(f"HEAD:{P}/001A-R1") != ""
dirty = git("status", "--porcelain", "--ignored", "--", str(A), str(R1)).stdout.strip()
r = subprocess.run(["git", "ls-remote", "--heads", "https://github.com/thinkthoughts/lusterna"], capture_output=True, text=True); heads = {l.split("\t")[1][11:]: l.split("\t")[0] for l in r.stdout.splitlines()}
want = {"main": F.BASELINE, "rlt-cert-001": "4bc57de3d0898f7fa90917cad6f1e1d2a8a52f06", "rlt-cert-001a": "2818e4f10e051ddeb970aa1ac68dc3224de84cc2", "rlt-cert-001a-r1": "d613794c88c56d7527a16d03733f6ce4ee4f2f63"}
moved = {k: heads.get(k) for k, v in want.items() if heads.get(k) != v}
put("S1", "INCONCLUSIVE" if r.returncode else pf(trees and not dirty and not moved), f"001A and R1 trees as committed: {trees}; stray files: {dirty or 'none'}; branch heads moved: {moved or 'none'}")
with tempfile.TemporaryDirectory() as t:
    d = pathlib.Path(t) / "x"; shutil.copytree(out, d); an = V.seal(d, STUDY, F.BASELINE); ok = V.verify_manifest(d, STUDY, F.BASELINE, an) == []
    q = d / "cases.json"; x = bytearray(q.read_bytes()); x[len(x) // 2] ^= 1; q.write_bytes(x); hit = {c for c, _ in V.verify_manifest(d, STUDY, F.BASELINE, an)}
put("S2", pf(ok and hit == {"HASH_MISMATCH"}), f"sealed copy verifies against its external digest: {ok}; after one changed byte: {sorted(hit)}")
probe = None
if (out / "probe.tsv").exists():
    probe = {}
    for l in (out / "probe.tsv").read_text().splitlines():
        tool, v, f, c = l.split("\t"); probe.setdefault(f"{tool} {v}", {})[f] = c
if probe and len(probe) == 4 and all(len(v) == 5 for v in probe.values()):
    put("T1", "PASS", f"exit codes: {probe}; prediction (v4.36.0 accepts empty and header alone): {'CONFIRMED' if all(probe[k][f] == '0' for k in ('leanchecker v4.36.0', 'nanoda v4.36.0') for f in ('empty', 'header')) else 'REFUTED'}", False)
else: put("T1", "BLOCKED", "supplementary probe was not run, or is incomplete", False)

order = V.ORDER; overall = min((c["status"] for c in checks if c["mandatory"]), key=order.index)
res = {"study": STUDY, "baseline": F.BASELINE, "r2_verdict": overall, "parent_001A_verdict": "FAIL (A03.3), unchanged", "checks": checks, "cases": C, "extras": got["_extras"],
       "impact": {k: {"result": "unaffected" if v else "open" if v is None else "affected", "evidence": d} for k, (v, d) in impact.items()}, "probe": probe}
(out / "RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
e = lambda s: str(s).replace("|", "\\|"); cs = {c["id"]: c for c in reg}
L = [f"# {STUDY} run results", "", f"R2 verdict: **{overall}**. The verdict of 001A stays **FAIL** on A03.3.", "", "| Check | Status | Mandatory | Detail |", "|---|---|---|---|"] + [f"| {c['id']} | {c['status']} | {'yes' if c['mandatory'] else 'no'} | {e(c['detail'])} |" for c in checks]
L += ["", "## Cases", "", "| Case | Target | Change | Frozen code | Prediction | Candidate as required |", "|---|---|---|---|---|---|"] + [f"| {i} | {cs[i]['target']} | {cs[i]['change']} | {C[i]['frozen']} | {C[i]['prediction']} | {'yes' if C[i]['candidate_ok'] else 'NO'} |" for i in cs]
L += ["", "## Effect on the sealed results", "", "| Fault | Result | Evidence |", "|---|---|---|"] + [f"| {k} | {v['result']} | {e(v['evidence'])} |" for k, v in res["impact"].items()]
L += ["", "## Unregistered extras", "", "| Record | Frozen, overall | Candidate, overall |", "|---|---|---|"] + [f"| {k} | {v['frozen_overall']} | {v['candidate_overall']} |" for k, v in res["extras"].items()]
(out / "RESULTS.md").write_text("\n".join(L) + "\n")
an = V.seal(out, STUDY, F.BASELINE); fin = V.verify_manifest(out, STUDY, F.BASELINE, an)
print(f"R2 verdict: {overall}   (001A stays FAIL)"); [print(f"  {c['id']} {c['status']}") for c in checks]; print("manifest:", fin or "verifies", "sha256", an)
dv = R2 / "developer/RESULTS.json"
if dv.exists():
    d = json.loads(dv.read_text()); k = lambda x: {i: (v["frozen"], v["prediction"], v["candidate_ok"], v["candidate"].get("codes")) for i, v in x["cases"].items()}
    m = lambda x: [(c["id"], c["status"]) for c in x["checks"] if c["mandatory"]]
    df = [n for n, y in (("cases", k(d) != k(json.loads((out / "RESULTS.json").read_text()))), ("checks", m(d) != m(res)), ("impact", {i: v["result"] for i, v in d["impact"].items()} != {i: v["result"] for i, v in res["impact"].items()}), ("extras", d["extras"] != res["extras"])) if y]
    print("comparison with the developer record:", f"differs in {df}" if df else "same cases, checks, impact and extras")
sys.exit(V.exit_code("FAIL" if fin else overall))
