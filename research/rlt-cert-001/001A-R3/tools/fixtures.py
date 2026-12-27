"""Builds the registered R3 situations. Used by the reproduction on frozen code and by the later run."""
import copy, gzip, hashlib, json, pathlib, shutil, subprocess
R3 = pathlib.Path(__file__).resolve().parents[1]; P = R3.parent; A, R1 = P / "001A", P / "001A-R1"
BASE = "35025ba5f00e580cb42335e55ac896d3a58f6d4d"; VICTIM = "Spec.NoDilution.deposit_no_dilution"; RUN = "r3-run-1"; PROBE = "a02-offline-probe"; SPEC = "a02-spec"; AUD = "a03-audit"
def sha(b): return hashlib.sha256(b if isinstance(b, bytes) else pathlib.Path(b).read_bytes()).hexdigest()
def prove_text(): return subprocess.run(["git", "-C", str(R3), "show", f"{BASE}:examples/toyvault_lusterna/lusterna/submissions/prove.json"], capture_output=True, text=True, check=True).stdout

# --- records: a copy of the sealed 001A record, made passing as in case P4 of R2 ---
def tsv(d): return [l.split("\t", 3) for l in (d / "commands.tsv").read_text().splitlines()]
def put_tsv(d, rows): (d / "commands.tsv").write_text("".join("\t".join(r) + "\n" for r in rows))
def rows_edit(d, fn, only=None):
    p = d / f"logs/{AUD}.log"; o = []
    for l in p.read_text().splitlines():
        r = json.loads(l)
        if only is None or r.get("name") == only: fn(r)
        o.append(json.dumps(r, ensure_ascii=False, separators=(",", ":")))
    p.write_text("\n".join(o) + "\n")
def agree(r):
    if r["kind"] == "theorem": r["lean_axioms"] = r["own_axioms"]
def receipt(d, run=RUN):
    e = [{"run": run, "step": s, "command": c, "exit": int(x), "log": f"{s}.log", "sha256": sha(d / f"logs/{s}.log")} for s, x, _, c in tsv(d) if (d / f"logs/{s}.log").exists()]
    return {"run": run, "entries": e}
def entry(rc, s): return next(e for e in rc["entries"] if e["step"] == s)
def set_exit(d, s, val):
    put_tsv(d, [[r[0], str(val) if r[0] == s else r[1], *r[2:]] for r in tsv(d) if val is not None or r[0] != s])
class Rec:
    """dir, receipt (None: absent), anchor: receipt digest as recorded outside the directory (None: absent)"""
def rdigest(r): return sha((json.dumps(r, indent=1) + "\n").encode())
def record(cid, work):
    x = Rec(); d = x.dir = work / cid / "results"; shutil.copytree(A / "developer", d)
    for f in ("RESULTS.json", "RESULTS.md", "MANIFEST.json"): (d / f).unlink()
    rows_edit(d, agree); lg = lambda s: d / f"logs/{s}.log"; mark = lambda: rows_edit(d, lambda r: r.update(visited=1), VICTIM)
    # faults that a run itself produces, before the receipt is written
    before = {"E02": 139, "E03": 134, "E04": 124, "E05": 137, "E06": 127, "E07": 2, "E09": 0}
    if cid in before: set_exit(d, PROBE, before[cid])
    if cid == "E06": lg(PROBE).write_text("unshare: failed to execute curl: No such file or directory\n")
    if cid == "E07": lg(PROBE).write_text("curl: option --max-tme: is unknown\ncurl: try 'curl --help' or 'curl --manual' for more information\n")
    if cid == "E08": lg(PROBE).write_text("")
    if cid == "E09": lg(PROBE).write_text("<html></html>\n")
    if cid == "E10": set_exit(d, PROBE, None); lg(PROBE).unlink()
    if cid == "E11": set_exit(d, SPEC, 139)
    if cid == "E12": set_exit(d, SPEC, 1)
    if cid == "B02":
        for s in ("a06-NC2-build", "a06-NC3-build"): lg(s).write_text("Build completed successfully.\n")
    if cid == "D04": rows_edit(d, lambda r: r.update(own_axioms=r["own_axioms"] + ["sorryAx"], lean_axioms=r["lean_axioms"] + ["sorryAx"]), VICTIM)
    if cid == "D05": rows_edit(d, lambda r: r.update(statement="True", type_hash="1"), VICTIM)
    rc = receipt(d, "r3-run-0" if cid == "B11" else RUN); anchor = rdigest(rc); E = rc["entries"]
    drop = lambda: rc.update(entries=[e for e in E if e["step"] != AUD])
    # faults after the run. A fault of the receipt itself, other than B17, is taken as the producer's own: the digest follows it
    if cid == "B03": E.reverse()
    if cid in ("B04", "B05", "D03"): drop()
    if cid == "B05": mark()
    if cid == "B06": mark(); rc = None
    if cid == "B07": E.append(copy.deepcopy(entry(rc, AUD)))
    if cid == "B08": E.append(copy.deepcopy(entry(rc, AUD))); mark(); E[-1]["sha256"] = sha(lg(AUD))
    if cid == "B09": a = entry(rc, AUD); entry(rc, SPEC).update(log=a["log"], sha256=a["sha256"])
    if cid == "B10": lg(SPEC).write_bytes(lg(AUD).read_bytes())
    if cid == "B12": entry(rc, SPEC)["run"] = "r3-run-0"
    if cid == "B13": lg(SPEC).unlink()
    if cid == "B14": entry(rc, SPEC)["exit"] = 1
    if cid == "B15": entry(rc, SPEC)["command"] = "true"
    if cid == "B16": lg("extra").write_text("ok\n"); put_tsv(d, tsv(d) + [["extra", "0", "0", "true"]]); E.append({"run": RUN, "step": "extra", "command": "true", "exit": 0, "log": "extra.log", "sha256": sha(lg("extra"))})
    if cid in ("B17", "B18"): mark(); entry(rc, AUD)["sha256"] = sha(lg(AUD))
    x.anchor = None if rc is None or cid == "B18" else anchor if cid == "B17" else rdigest(rc); x.receipt = rc
    return x

# --- checker outcomes ---
E1 = gzip.decompress((R3 / "tools/fixture/E1.ndjson.gz").read_bytes()).decode(); EX = json.loads((R1 / "developer/exports.json").read_text())
assert sha(E1.encode()) == EX["E1"]["sha256"]
def edit(old, new, n=1): assert E1.count(old) == n, (old, E1.count(old)); return E1.replace(old, new)
THM = '{"thm":{"all":[2025],"levelParams":[],"name":2025,"type":8417,"value":8423}}'
E4 = edit(THM, THM.replace("8423", "663")); assert sha(E4.encode()) == EX["E4"]["sha256"]
COUNT = sum(EX["E1"]["records"].values())
def raw(n): return "".join((R1 / f"developer/logs/r04-{n}.{x}").read_text() for x in ("out", "err"))
def rep(e): return json.loads((R1 / f"developer/logs/r04-oxilean-{e}.json").read_text())
def checker(cid):
    """tool, exit, output, report, export text, digest of the file the step read, target, twin"""
    L, N, O = raw("lean-E4"), raw("nanoda-E4"), rep("E4"); ok = "Lean default kernel accepts the solution\n"; n = int(cid[1:])
    kern = lambda m: f"Lean default kernel rejects the solution: while replaying declaration 'm63':\n(kernel) {m}\n"
    twin = {"outcome": "ACCEPTED", "export": E1, "executable": "nanoda-0.4.17"}
    x = dict(tool="leanchecker", rc=1, output=L, report=None, export=E4, target="m63", twin=None, executable="nanoda-0.4.17")
    na = dict(tool="nanoda", rc=101, output=N, twin=twin); ox = dict(tool="oxilean", output=raw("oxilean-E4"), report=O)
    def o(f): f(O); return dict(ox, report=O)
    alone = '{"thm":{"all":[2025]'
    v = {1: {}, 2: ox, 3: na, 4: dict(rc=0, output=raw("lean-E1"), export=E1), 5: dict(tool="oxilean", rc=0, output=raw("oxilean-E1"), report=rep("E1"), export=E1),
         6: dict(tool="nanoda", rc=0, output=raw("nanoda-E1"), export=E1), 7: dict(tool="nanoda", output=raw("nanoda-E3")), 8: dict(rc=139), 9: dict(rc=134), 10: dict(na, rc=139), 11: dict(ox, rc=139),
         12: dict(na, output="\nthread 'main' (1) panicked at src/tc.rs:412:17:\nindex out of bounds: the len is 3 but the index is 7\nnote: run with `RUST_BACKTRACE=1` environment variable to display a backtrace\n"),
         13: dict(na, twin=None), 14: dict(na, twin=dict(twin, export=other_proof())), 15: dict(na, twin=dict(twin, outcome="CRASH")), 16: dict(na, twin=dict(twin, executable="nanoda-other")),
         17: dict(output=kern("deterministic timeout")), 18: dict(output=kern("deep recursion detected, use `set_option maxRecDepth <num>` to increase the limit")), 19: dict(output=kern("excessive memory consumption detected")),
         20: dict(output=L.replace("'m63'", "'t0'")), 21: dict(output=L.replace("'m63'", "'m630'")), 22: dict(output="error: option 'trust' has value 'x' but it is expected to have type Nat\n"),
         23: dict(output=ok + L), 24: dict(rc=0, output=ok + L), 25: lambda: o(lambda r: r["rejected"][0].update(reason="FuelExhausted { limit: 1000 }")), 26: lambda: o(lambda r: r["input"].update(sha256="0" * 64)),
         27: lambda: o(lambda r: r["rejected"][0].update(name="t0")), 28: lambda: o(lambda r: r.update(rejected=[])), 29: dict(rc=124), 30: dict(rc=137), 31: dict(rc=127, output="env: 'leanchecker': No such file or directory\n"),
         32: dict(tool="nanoda", output='Error: failed to open configuration file: Os { code: 2, kind: NotFound, message: "No such file or directory" }\n'),
         33: dict(tool="nanoda", output='Error: failed to parse configuration: unknown field "unpermitted axiom"\n'), 34: dict(rc=2), 35: dict(input_sha="0" * 64),
         36: dict(rc=0, output=ok, export=E1, target="m64"), 37: dict(rc=0, output=ok, export=E1.replace(THM, THM.replace("8417", "570"))), 38: dict(rc=0, output=ok, export=edit(THM, '{"axiom":{"isUnsafe":false,"levelParams":[],"name":2025,"type":8417}}')),
         39: dict(rc=0, output=ok, export=edit(THM, THM + "\n" + THM))}[n]
    x.update(v() if callable(v) else v); x.setdefault("input_sha", sha(x["export"].encode())); return x
def other_proof():
    """E1 with the proof of a second theorem exchanged as well"""
    ls = E1.splitlines(); t = [i for i, l in enumerate(ls) if l.startswith('{"thm"') and '"name":2025,' not in l]; a, b = json.loads(ls[t[-1]]), json.loads(ls[t[0]])
    a["thm"]["value"] = b["thm"]["value"]; ls[t[-1]] = json.dumps(a, separators=(",", ":")); return "\n".join(ls) + "\n"
