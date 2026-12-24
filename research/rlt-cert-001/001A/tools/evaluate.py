"""Evaluates A01 to A06 from the logs, writes RESULTS.json and RESULTS.md, seals and verifies."""
import copy, json, pathlib, re, shutil, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import record as R
base, out, here = map(pathlib.Path, sys.argv[1:4])
ev = base / "examples/toyvault_lusterna/lusterna"; logs = out / "logs"
cmds = {}
for l in (out / "commands.tsv").read_text().splitlines():
    i, rc, s, c = l.split("\t", 3); cmds[i] = (int(rc), int(s), c)
checks = []
def put(cid, st, detail, mandatory=True):
    checks.append({"id": cid, "status": st, "mandatory": mandatory, "detail": detail})
def pf(b): return "PASS" if b else "FAIL"
def log(i):
    p = logs / f"{i}.log"; return p.read_text() if p.exists() else ""
def ran(i, blocked=False):
    if i not in cmds: return "BLOCKED"
    rc = cmds[i][0]
    return "PASS" if rc == 0 else "TIMEOUT" if rc == 124 else "BLOCKED" if blocked else "FAIL"

# A01
b, a = (json.loads((out / f"pins-{p}.json").read_text()) for p in ("before", "after"))
REG = {"mathlib": "fc4f59e577feb1a4956671bc04ac18aaaf8cd842", "plausible": "054b228ce0ac61d767c6e71ba73a24728f191b72",
 "LeanSearchClient": "4fb58e749ef3fc0395fe274f6cab70c2ea85f1c9", "importGraph": "8370c640afcd1cc3fb1cb9bf1560cc66eafee5e0",
 "proofwidgets": "2f0f3520daeac2d9310ff25b7a877a0e5cdaa203", "aesop": "66ff77cf0c4c898799e4b94d14db55f7a02d0c5a",
 "Qq": "ff055a2fcc835935e0ae607339b455a5f5896b4b", "batteries": "b4b25a3886a16daacaf6615c2eea7170a6e8f458",
 "Cli": "50810f72af7618bee62fe9800dc26e806c188703"}
SUB = {"deps/aeneas": "7d2dc3990a5947c7769da8ef5e16c028fc49b592", "deps/solanalib": "8f3f5c6dcf4de6e175fecaefe6d589bdeb0b047e"}
put("A01.1", pf(b["head"] == R.BASELINE and b["tree"] == "5b94990fc403ca756d314d1b00141206802b114f" and not log("a01-status-before").strip()), f"HEAD {b['head']}, tree {b['tree']}")
put("A01.2", pf(b["gitlinks"] == SUB == b["submodule_heads"]), "both submodules at the registered commits")
tc = {k: v for k, v in b["toolchains"].items() if "solanalib" not in k}
put("A01.3", pf(len(tc) == 4 and set(tc.values()) == {"leanprover/lean4:v4.36.0"} and "version 4.36.0," in log("a01-toolchain")), log("a01-toolchain").strip())
if ran("dep-mathlib-cache", True) != "PASS": put("A01.4", "BLOCKED", "dependencies did not resolve")
else: put("A01.4", pf(a["manifest"] == REG == a["package_heads"]), f"{sum(a['package_heads'][k] == v for k, v in REG.items())}/9 packages at the registered revisions")
put("A01.5", pf(len(b["evidence_sha256"]) > 0 and (out / "environment.txt").exists()), f"{len(b['evidence_sha256'])} evidence files hashed; environment.txt, commands.tsv")
same = not a["status"] and not any(a["submodule_status"].values()) and a["evidence_sha256"] == b["evidence_sha256"] and a["head"] == b["head"]
dirty = {k: v for k, v in a["package_status"].items() if v}
A016 = ("A01.6", pf(same), "baseline and submodule files unchanged after all builds" + (f"; package working trees changed: {dirty}" if dirty else ""))

# A02
put("A02.0", ran("dep-libraries", True), "Aeneas, solanalib, lusterna-lib and lusterna-spec built from source (prerequisite)")
put("A02.1", ran("a02-extraction"), f"exit {cmds.get('a02-extraction', ['-'])[0]}")
put("A02.2", ran("a02-spec"), f"exit {cmds.get('a02-spec', ['-'])[0]}")
def sorries(*ids): return sorted({(m[0], int(m[1])) for i in ids for m in re.findall(r"(\S+\.lean):(\d+):\d+: declaration uses .sorry.", log(i))})
src = (ev / "lean/Spec/NoAssetsWithoutShares.lean").read_text().splitlines()
want = [("Spec/NoAssetsWithoutShares.lean", next(n for n, l in enumerate(src, 1) if l.startswith("theorem add_rewards_preserves")))]
got = sorries("a02-extraction", "a02-spec")
put("A02.3", pf(got == want), f"sorry diagnostics: {got}")
if (logs / "a02-offline-unsupported.log").exists(): put("A02.4", "UNSUPPORTED", "unshare refused by the host")
else:
    cut = cmds.get("a02-offline-probe", (0,))[0] != 0
    st = [ran("a02-offline-extraction"), ran("a02-offline-spec")]
    bad = next((s for s in st if s != "PASS"), None)
    put("A02.4", "INCONCLUSIVE" if not cut else bad or pf(sorries("a02-offline-extraction", "a02-offline-spec") == want), f"network probe failed as intended: {cut}; offline Extraction and Spec: {st}")

# A03
audit = R.rows(logs / "a03-audit.log"); th = [r for r in audit if r["kind"] == "theorem"]
ob = {t["name"]: t for t in th if t["id"] is not None}; lem = [t for t in th if t["id"] is None]
prove = json.loads((ev / "submissions/prove.json").read_text()); form = json.loads((ev / "submissions/formalize.json").read_text())
trans = json.loads((ev / "submissions/translate.json").read_text()); report = (ev / "report.md").read_text()
disk = {str(p.relative_to(ev / "lean").with_suffix("")).replace("/", ".") for d in ("Extraction", "Spec") for p in (ev / "lean" / d).rglob("*.lean") if not p.stem.endswith("_Template")}
mods = {r["name"] for r in audit if r["kind"] == "module"}
ok_audit = ran("a03-audit") == "PASS"
grouping = {n: t["id"] for n, t in ob.items()} == {n: p for n, (p, _) in R.OBLIGATIONS.items()}
put("A03.1", pf(ok_audit and mods == disk and grouping), f"{len(ob)} labelled obligations in {len(mods)}/{len(disk)} modules")
written = set(re.findall(r"^theorem (\S+)", "\n".join(p.read_text() for p in (ev / "lean/Spec").rglob("*.lean")), flags=re.M))
named = [t for t in lem if t["module"].startswith("Spec.") and any(t["name"].endswith("." + w) for w in written)]
put("A03.2", pf(ok_audit and len(lem) > 0), f"{len(lem)} further theorems listed, {len(named)} of them written in Spec sources")
dis = [t["name"] for t in th if set(t["own_axioms"]) != set(t["lean_axioms"]) or t["missing"]]
put("A03.3", pf(ok_audit and not dis), f"two collectors compared on {len(th)} theorems; disagreements: {dis}")
problems = R.check_record(th, prove)
claimed = [n for n, (_, s) in R.OBLIGATIONS.items() if s == "Proven"]
clean = [n for n in claimed if n in ob and set(ob[n]["own_axioms"]) <= R.ORDINARY | R.DISCLOSED]
strict = [n for n in claimed if n in ob and set(ob[n]["own_axioms"]) <= R.ORDINARY]
tab = report.split("#### Axioms", 1)[1].split("####", 1)[0]
published = all(f"`{x}`" in tab for x in R.DISCLOSED) and {k["name"] for k in trans["kept_axioms"]} >= R.DISCLOSED
put("A03.3x", "PASS" if ran("a03-collector-diagnosis") == "PASS" else "INCONCLUSIVE", "diagnosis of A03.3, not registered, informational: " + " ".join(log("a03-collector-diagnosis").split("\n")[-2:]).strip() + f"; obligations among the disagreements: {[n for n in dis if n in ob]}; every disagreement is Lean reporting a subset: {all(set(t['lean_axioms']) < set(t['own_axioms']) and not t['missing'] for t in th if t['name'] in dis)}; axioms Lean omits there: {sorted({x for t in th if t['name'] in dis for x in set(t['own_axioms']) - set(t['lean_axioms'])})}", False)
put("A03.4", pf(len(clean) == 16 and published), f"{len(clean)}/16 within ORDINARY + DISCLOSED; {len(strict)}/16 within ORDINARY only; disclosed axioms published upstream: {published}")
REF = "Spec.NoAssetsWithoutShares.add_rewards_preserves"
put("A03.5", pf(REF in ob and "sorryAx" in ob[REF]["own_axioms"] and not any("sorryAx" in ob[n]["own_axioms"] for n in claimed if n in ob)), "sorryAx reaches the refuted obligation and no claimed-proven obligation")
rl = log("a04-lean")
def axioms_of(n):
    m = re.search(rf"'{re.escape(n)}' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)", rl)
    return None if not m else {x.strip() for x in (m[1] or "").split(",") if x.strip()}
inh = {n: axioms_of(f"RltCert.{n}") for n in ("str_fmt_inhabited", "to_string_inhabited", "error_fmt_inhabited")}
put("A03.6", pf(ran("a04-lean") == "PASS" and all(v is not None and v <= R.ORDINARY for v in inh.values())), "; ".join(f"{k}: {sorted(v) if v is not None else 'missing'}" for k, v in inh.items()))
up = {r["name"]: r for r in R.rows(logs / "a03-upstream-check.log")}
hidden = {n: sorted(set(ob[n]["own_axioms"]) - set(up[n]["axioms"])) for n in ob if n in up}
issues = {n: up[n]["issues"] for n in ob if n in up and up[n]["issues"]}
put("A03.7", pf(ran("a03-upstream-check") == "PASS" and set(ob) <= set(up)), f"upstream reports an axiom for {sorted(n for n in ob if n in up and up[n]['axioms'])}; its filter omits {sorted({x for v in hidden.values() for x in v})}; upstream statement issues: {issues}")
if "a03-leanchecker" in cmds: put("A03.8", ran("a03-leanchecker"), "kernel replay of Extraction and Spec modules: " + f"{log('a03-leanchecker').count('replayed ')} modules replayed", False)
else: put("A03.8", "UNSUPPORTED", "leanchecker is not in the toolchain", False)

# A04
def okax(n):
    x = axioms_of(n); return x is not None and x <= R.ORDINARY | R.DISCLOSED
lean_ok = ran("a04-lean") == "PASS"
p41 = lean_ok and okax("RltCert.refuted_closed"); p42 = lean_ok and okax("RltCert.reachable")
f = lambda n: sorted(axioms_of(n) or []) if lean_ok else ran("a04-lean")
a41 = {"status": pf(p41), "detail": f"negation of the compiled type; axioms {f('RltCert.refuted_closed')}"}
a42 = {"status": pf(p42), "detail": f"Vault.new then add_rewards(1); axioms {f('RltCert.reachable')}"}
rust = {i: (cmds.get(i, (None,))[0] == 0 and "REFUTED" in log(i)) for i in ("a04-rust-toyvault", "a04-rust-toyvault_lusterna", "a04-rust-toyvault_lusterna-feature")}
blocked = any(cmds.get(f"a04-fetch-{c}", (1,))[0] for c in ("toyvault", "toyvault_lusterna"))
p43 = all(rust.values()); s43 = "PASS" if p43 else "BLOCKED" if blocked else "FAIL"
put("A04", "PASS" if (p41 and p42) or p43 else "FAIL", f"Lean evidence: {p41 and p42}; Rust evidence: {p43}")
put("A04.1", a41["status"], a41["detail"], False); put("A04.2", a42["status"], a42["detail"], False)
put("A04.3", s43, f"witness executed: {rust}", False)
put("A04.x", ran("a04-equivalence-tests"), "upstream count_blocked equivalence tests, not registered, informational: " + " ".join(re.findall(r"test result: .*", log("a04-equivalence-tests"))[:1]), False)

# A05
bad5 = []
props = json.loads((ev / "properties.json").read_text())
key = lambda ps: {p["id"]: (p["title"], json.dumps(p["kind"], sort_keys=True), p["natspec"]) for p in ps}
P = key(props)
if len(P) != len(props): bad5.append("duplicate property id")
if key(json.loads((ev / "lusterna.json").read_text())["properties"]) != P: bad5.append("lusterna/lusterna.json differs")
user = key(json.loads((ev.parent / "lusterna.json").read_text())["properties"])
if any(P.get(k) != v for k, v in user.items()) or set(user) != {1, 2, 3}: bad5.append("crate-root lusterna.json differs")
if key(json.loads((ev / "submissions/infer.json").read_text())["properties"]) != P: bad5.append("infer.json differs")
F = {int(k): v["Formalized"]["theorems"] for k, v in form["property_status"].items()}
flat = [(t, k) for k, v in F.items() for t in v]
if len(flat) != 17 or dict(flat) != {n: p for n, (p, _) in R.OBLIGATIONS.items()}: bad5.append("formalize.json grouping differs")
if sorted(form["new_theorems"]) != sorted(R.OBLIGATIONS): bad5.append("formalize.json new_theorems differs")
for n, t in ob.items():
    if P.get(t["id"], (None,))[0] != t["title"]: bad5.append(f"compiled title differs: {n}")
PS = {n: R.status(v) for n, v in prove["theorems"].items()}
rr, secs = [], re.split(r"^#### P(\d+): (.*)$", report, flags=re.M)
for i in range(1, len(secs), 3):
    pid, title, body = int(secs[i]), secs[i + 1].strip(), secs[i + 2].split('<a id="induction">')[0]
    if P.get(pid, (None,))[0] != title: bad5.append(f"report title differs: P{pid}")
    if "> " + P[pid][2] not in body: bad5.append(f"report natspec differs: P{pid}")
    rr += [(m[0], pid, m[1]) for m in re.findall(r"^\| `(Spec\.[^`]+)` \| (\w+) \|$", body, flags=re.M)]
if len(rr) != 17 or {(n, p, PS[n]) for n, (p, _) in R.OBLIGATIONS.items()} != set(rr): bad5.append("report theorem rows differ")
put("A05.1", pf(not bad5), f"{len(rr)} report rows, {len(PS)} status rows, {len(flat)} formalization rows, {len(ob)} compiled; differences: {bad5}")
over = {int(m[0]): (m[1], int(m[2]), int(m[3])) for m in re.findall(r"^\| (\d) \| \[.*?\]\(#property-\d\) \| .*? \| (\w+)\S* \| (\d)/(\d) \|$", report, flags=re.M)}
calc = {p: ("Refuted" if any(s == "Refuted" for _, q, s in rr if q == p) else "Proven", sum(s == "Proven" for _, q, s in rr if q == p), sum(q == p for _, q, _ in rr)) for p in P}
cnt = re.search(r"\| Proven \| Open \| Unprovable \| Refuted \|\n\|[-| ]+\|\n\| (\d) \| (\d) \| (\d) \| (\d) \|", report)
summ = tuple(map(int, cnt.groups())) if cnt else None
wantc = (sum(v[0] == "Proven" for v in calc.values()), 0, 0, sum(v[0] == "Refuted" for v in calc.values()))
put("A05.2", pf(over == calc and summ == wantc), f"overview {over}; summary {summ}, recomputed {wantc}")
put("A05.3", pf(ok_audit and not problems), f"status against axiom audit: {problems or 'consistent'}")
prov = {}
import subprocess
row = re.search(r"\| toyvault \| `(\w+)` \| `(\w+)` \| `(\w+)` \|", report)
for lab, c, d in (("crate", row[1], base), ("lusterna", row[2], base), ("aeneas", row[3], base / "deps/aeneas")):
    r = subprocess.run(["git", "rev-parse", "--verify", "-q", c + "^{commit}"], cwd=d, capture_output=True, text=True)
    prov[lab] = r.stdout.strip() or f"{c} unresolved"
put("A05.4", "INCONCLUSIVE" if any("unresolved" in v for v in prov.values()) else "PASS", f"report commits: {prov}", False)

# A06
ctl = {}
def expect(cid, probs, code, only=True):
    codes = sorted({c for c, _ in probs}); ctl[cid] = {"expected": code, "observed": codes, "detail": [f"{c}: {d}" for c, d in probs][:4],
        "status": pf(codes == ([code] if code else []))}
expect("PC-record", problems, None)
m = copy.deepcopy(prove); del m["theorems"]["Spec.NoDilution.deposit_no_dilution"]; expect("NC1", R.check_record(th, m), "MISSING_STATUS")
for cid, code in (("PC1", None), ("NC2", "MISSING_OBLIGATION"), ("NC3", "SORRY_IN_PROVEN"), ("NC4", "UNAPPROVED_AXIOM")):
    built = all(cmds.get(f"a06-{cid}-{x}", (1,))[0] == 0 for x in ("build", "audit"))
    if built: expect(cid, R.check_record([r for r in R.rows(logs / f"a06-{cid}-audit.log") if r["kind"] == "theorem"], prove), code)
    else: ctl[cid] = {"expected": code, "observed": [], "detail": ["did not build"], "status": "BLOCKED"}
m = copy.deepcopy(prove); m["theorems"][REF] = "Proven"; expect("NC5", R.check_record(th, m), "SORRY_IN_PROVEN")
with tempfile.TemporaryDirectory() as tmp:
    def fresh(n):
        d = pathlib.Path(tmp) / n; shutil.copytree(out, d, ignore=shutil.ignore_patterns("MANIFEST.json", "RESULTS.*")); R.seal(d); return d
    d = fresh("pc"); expect("PC-seal", R.verify(d), None)
    d = fresh("nc6"); p = d / "logs/a03-audit.log"; x = bytearray(p.read_bytes()); x[len(x) // 2] ^= 1; p.write_bytes(x); expect("NC6", R.verify(d), "HASH_MISMATCH")
    d = fresh("nc7"); p = d / "MANIFEST.json"; p.write_text(p.read_text().replace(R.BASELINE, "b17131fd0d874a0ba72b123e0ec33ec8ba8dd09a")); expect("NC7", R.verify(d), "STALE_BASELINE")
    d = fresh("nc8"); (d / "logs/a02-spec.log").unlink(); expect("NC8", R.verify(d), "MISSING_EVIDENCE")
put("A06.1", ctl["PC-seal"]["status"], "sealed copy verifies; the published manifest is verified again after this file is written")
put("A06.2", pf(all(ctl[c]["status"] == "PASS" for c in ("PC-record", "PC1"))), "untouched record and rebuilt unmodified copy are accepted")
neg = [c for c in ctl if c.startswith("NC")]
bl = [c for c in neg if ctl[c]["status"] == "BLOCKED"]
put("A06.3", "BLOCKED" if bl else pf(len(neg) == 8 and all(ctl[c]["status"] == "PASS" for c in neg)), "; ".join(f"{c} {ctl[c]['observed']}" for c in sorted(neg)))
put("A06.4", A016[1], "baseline unchanged after the controls")
put("A06.5", pf((here / "replay.sh").exists()), "replay.sh is the entry point used for this run")
checks.insert(5, {"id": A016[0], "status": A016[1], "mandatory": True, "detail": A016[2]})

order = ["FAIL", "BLOCKED", "TIMEOUT", "UNSUPPORTED", "INCONCLUSIVE", "PASS"]
groups = {g: min((c["status"] for c in checks if c["id"].startswith(g) and c["mandatory"]), key=order.index) for g in ("A01", "A02", "A03", "A04", "A05", "A06")}
overall = min(groups.values(), key=order.index)
res = {"study": "RLT-CERT-001A", "baseline": R.BASELINE, "run_verdict": overall, "groups": groups, "checks": checks, "controls": ctl,
       "obligations": [{"name": n, "property": p, "claimed": s, "axioms": ob.get(n, {}).get("own_axioms"), "constants_visited": ob.get(n, {}).get("visited"),
                        "finding": "axiom audit clean" if n in clean else "contains sorryAx; negation proved" if n == REF and p41 else "NOT ESTABLISHED"} for n, (p, s) in R.OBLIGATIONS.items()],
       "lemmas": [{"name": t["name"], "axioms": t["own_axioms"]} for t in lem], "upstream_filter_omits": hidden}
(out / "RESULTS.json").write_text(json.dumps(res, indent=1) + "\n")
esc = lambda s: str(s).replace("|", "\\|").replace("\n", " ")
L = ["# RLT-CERT-001A run results", "", f"Baseline `{R.BASELINE}`. Run verdict: **{overall}**. " + ", ".join(f"{g} {s}" for g, s in groups.items()) + ".", "",
     "| Check | Status | Mandatory | Detail |", "|---|---|---|---|"] + [f"| {c['id']} | {c['status']} | {'yes' if c['mandatory'] else 'no'} | {esc(c['detail'])} |" for c in checks]
short = lambda ax: ", ".join(ax) if ax else "none"
L += ["", "## Obligations", "", "| Obligation | Property | Upstream claim | Finding | Axioms |", "|---|---|---|---|---|"] + [f"| `{o['name']}` | {o['property']} | {o['claimed']} | {o['finding']} | {short(o['axioms'])} |" for o in res["obligations"]]
L += ["", "## Dependency lemmas written in Spec sources", "", "| Lemma | Axioms |", "|---|---|"] + [f"| `{t['name']}` | {short(t['own_axioms'])} |" for t in named]
L += ["", f"The other {len(lem) - len(named)} theorems are generated by Lean or by `#step_skip`; RESULTS.json lists them."]
L += ["", "## Controls", "", "| Control | Expected | Observed | Status |", "|---|---|---|---|"] + [f"| {k} | {v['expected'] or 'accepted'} | {', '.join(v['observed']) or 'accepted'} | {v['status']} |" for k, v in sorted(ctl.items())]
(out / "RESULTS.md").write_text("\n".join(L) + "\n")
R.seal(out); final = R.verify(out)
print(f"run verdict: {overall}"); [print(f"  {g}: {s}") for g, s in groups.items()]
[print(f"  {c['id']} {c['status']}: {c['detail']}") for c in checks if c["status"] != "PASS"]
print("manifest:", final or "verifies")
dev = here / "developer/RESULTS.json"
if dev.exists() and dev.resolve() != (out / "RESULTS.json").resolve():
    D = json.loads(dev.read_text()); diffs = []
    for k in ("run_verdict", "groups", "lemmas"):
        if D[k] != res[k]: diffs.append(k)
    s = lambda x: [(o["name"], o["claimed"], o["axioms"], o["finding"]) for o in x["obligations"]]
    if s(D) != s(res): diffs.append("obligations")
    if [(c["id"], c["status"]) for c in D["checks"]] != [(c["id"], c["status"]) for c in checks]: diffs.append("check statuses")
    print("comparison with the developer record:", f"differs in {diffs}" if diffs else "same verdicts, obligations and axiom sets")
sys.exit(overall != "PASS" or bool(final))
