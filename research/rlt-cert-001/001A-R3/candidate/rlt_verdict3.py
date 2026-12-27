#!/usr/bin/env python3
"""Fail-closed evaluation of a verification record, second candidate (RLT-CERT-001A-R3).
Standard library only; no network, no model. Not integrated into RLT-RV or the SDK.

Problems are (code, detail). Each code belongs to one of four dimensions, which are judged apart:
  evidence_integrity            are these the sealed bytes?
  execution_provenance          did each registered step run, end as registered, and write this log?
  proof_validity                do the kernels and the axiom policy support the claims?
  specification_correspondence  are these the registered statements, properties and statuses?
"""
import hashlib, json, os, pathlib, re, signal, subprocess, sys

ORDER = ["FAIL", "BLOCKED", "TIMEOUT", "UNSUPPORTED", "INCONCLUSIVE", "PASS"]
WORD = {"TIMEOUT": "TIMEOUT", "UNSUPPORTED": "UNSUPPORTED", "RESOURCE": "BLOCKED", "NOT_RUN": "BLOCKED", "NOT_ASSESSED": "BLOCKED",
        **dict.fromkeys(("CRASH", "INPUT_NOT_READ", "PARTIAL_CHECK", "NO_POSITIVE_EVIDENCE", "AMBIGUOUS", "CONTROL_NOT_ESTABLISHED",
                         "BINDING_MISSING", "NO_RECEIPT", "ANCHOR_MISSING"), "INCONCLUSIVE")}  # every other code reads FAIL
STATUSES = {"Proven", "Refuted", "Open", "Unprovable"}
DIMENSIONS = ("evidence_integrity", "execution_provenance", "proof_validity", "specification_correspondence")


def verdict(problems): return min((WORD.get(c, "FAIL") for c, _ in problems), key=ORDER.index, default="PASS")
def exit_code(word): return 0 if word == "PASS" else 1 + ORDER.index(word) if word in ORDER else 99
def sha(data): return hashlib.sha256(data if isinstance(data, bytes) else pathlib.Path(data).read_bytes()).hexdigest()


# --- strict input ---------------------------------------------------------------------------------
def strict_json(text, where, problems):
    def pairs(items):
        seen = {}
        for k, v in items:
            if k in seen: problems.append(("DUPLICATE_KEY", f"{where}: {k}"))
            seen[k] = v
        return seen
    try: return json.loads(text, object_pairs_hook=pairs)
    except json.JSONDecodeError as e: problems.append(("MALFORMED_RECORD", f"{where}: {e}")); return None


def records(text, where, problems):
    """JSON records of a log. A line that opens a record must be a whole record; other lines are diagnostics."""
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        i = line.find('{"')
        if i < 0: continue
        r = strict_json(line[i:], f"{where}:{n}", problems)
        if isinstance(r, dict): out.append(r)
    return out


# --- execution: exit classes, receipts, steps -------------------------------------------------------
def classify_exit(rc):
    if rc is None: return "NOT_RUN"
    if rc == 0: return "OK"
    if rc == 124: return "TIMEOUT"
    if rc in (137, -signal.SIGKILL): return "RESOURCE"
    if rc in (127, 126): return "UNSUPPORTED"
    if rc < 0 or rc in (132, 134, 135, 136, 139): return "CRASH"
    return "NONZERO_EXIT"


def dump(receipt): return (json.dumps(receipt, indent=1) + "\n").encode()


class Run:
    """One run in a new directory. Each step is run once and bound when it ends. `close` returns the digest
    of the receipt; the caller keeps it outside the directory."""
    def __init__(self, root, run):
        self.root = pathlib.Path(root); self.receipt = {"run": run, "entries": []}
        if (self.root / "receipt.json").exists() or (self.root / "logs").exists(): raise ValueError("REFUSED: the directory holds an earlier run")
        (self.root / "logs").mkdir(parents=True)

    def step(self, name, argv, limit, inputs=()):
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name) or any(e["step"] == name for e in self.receipt["entries"]): raise ValueError(f"REFUSED: step {name}")
        log = self.root / "logs" / f"{name}.log"; before = {str(p): sha(p) for p in inputs}
        with open(log, "xb") as f:
            try:
                p = subprocess.Popen(argv, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
                try: rc = p.wait(limit)
                except subprocess.TimeoutExpired: os.killpg(p.pid, signal.SIGKILL); p.wait(); rc = 124
            except (FileNotFoundError, PermissionError): rc = 127
        same = all(pathlib.Path(p).is_file() and sha(p) == h for p, h in before.items())
        e = {"run": self.receipt["run"], "step": name, "command": " ".join(map(str, argv)), "exit": rc, "log": log.name, "sha256": sha(log), "inputs": before}
        self.receipt["entries"].append(e)
        return {**e, "outcome": classify_exit(rc) if same else "INPUT_CHANGED"}

    def close(self):
        (self.root / "receipt.json").write_bytes(dump(self.receipt)); return sha(self.root / "receipt.json")


def check_steps(commands, required, logs, receipt, run, anchor):
    """`commands`: step -> (exit, command). `required`: step -> {"expect": "OK"} or {"expect": "FAILURE", "exit", "message"}."""
    bad = []; logs = pathlib.Path(logs)
    for s, want in required.items():
        rc = commands.get(s, (None, ""))[0]; got = classify_exit(rc)
        if want["expect"] == "OK":
            if got != "OK": bad.append((got, s))
        elif got == "OK": bad.append(("PROBE_SUCCEEDED", s))
        elif got != "NONZERO_EXIT": bad.append((got, s))
        else:
            p = logs / f"{s}.log"; text = p.read_text(errors="replace") if p.is_file() else ""
            if rc != want["exit"] or not re.search(want["message"], text, re.M): bad.append(("CONTROL_NOT_ESTABLISHED", f"{s}: exit {rc}"))
    if receipt is None: return bad + [("NO_RECEIPT", "no step is bound to its log")]
    if anchor is None: bad.append(("ANCHOR_MISSING", "no digest of the receipt from outside the directory"))
    elif sha(dump(receipt)) != anchor: bad.append(("RECEIPT_CHANGED", sha(dump(receipt))))
    if receipt["run"] != run: bad.append(("BINDING_STALE", f"receipt of run {receipt['run']}"))
    for s in commands:
        if s not in required: bad.append(("UNREGISTERED_STEP", s))
    by = {}
    for e in receipt["entries"]: by.setdefault(e["step"], []).append(e)
    for s in required:
        if s in commands and s not in by: bad.append(("BINDING_MISSING", s))
    for s, es in by.items():
        if s not in required: bad.append(("UNREGISTERED_BINDING", s))
        if len(es) > 1: bad.append(("BINDING_DUPLICATE", s))
        for e in es:
            if e["run"] != run: bad.append(("BINDING_STALE", f"{s}: run {e['run']}"))
            if e["log"] != f"{s}.log": bad.append(("BINDING_SUBSTITUTED", f"{s}: {e['log']}")); continue
            p = logs / e["log"]
            if not p.is_file() or p.is_symlink() or sha(p) != e["sha256"]: bad.append(("LOG_NOT_BOUND", s))
            rc, cmd = commands.get(s, (None, None))
            if e["exit"] != rc: bad.append(("EXIT_NOT_BOUND", f"{s}: {e['exit']}, command record {rc}"))
            if e["command"] != cmd: bad.append(("COMMAND_NOT_BOUND", s))
    return bad


# --- exports: declarations by name, kind, statement and proof ----------------------------------------
def export_index(text):
    """name -> [(kind, statement digest, whole digest)], and problems. Digests follow the content, not the numbering;
    the names of bound variables are left out, their kinds are kept."""
    bad, names, lev, ex, decl = [], {0: ""}, {0: "0"}, {}, {}
    h = lambda *x: hashlib.sha256(json.dumps(x, ensure_ascii=False).encode()).hexdigest()
    def low(v, key=""):  # any remaining field of a declaration, with numbers resolved by the meaning of the field
        if isinstance(v, dict): return {k: low(x, k) for k, x in sorted(v.items())}
        if isinstance(v, list): return [low(x, key) for x in v]
        if key in ("type", "value", "rhs"): return ex[v]
        if key in ("name", "all", "levelParams", "ctors", "induct", "ctor"): return names[v]
        return v
    for n, line in enumerate(text.splitlines(), 1):
        r = strict_json(line, f"export:{n}", bad)
        if not isinstance(r, dict) or "meta" in r: continue
        try:
            if "in" in r:
                k = "str" if "str" in r else "num"; v = r[k]; last = str(v["str"] if k == "str" else v["i"]); pre = names[v["pre"]]
                names[r["in"]] = f"{pre}.{last}" if pre else last
            elif "il" in r:
                k = next(x for x in r if x != "il"); v = r[k]; lev[r["il"]] = h(k, names[v] if k == "param" else [lev[i] for i in v] if isinstance(v, list) else lev[v])
            elif "ie" in r:
                k = next(x for x in r if x != "ie"); v = r[k]
                ex[r["ie"]] = h(k, {"bvar": lambda: v, "sort": lambda: lev[v], "const": lambda: [names[v["name"]], [lev[u] for u in v["us"]]], "app": lambda: [ex[v["fn"]], ex[v["arg"]]],
                    "lam": lambda: [v["binderInfo"], ex[v["type"]], ex[v["body"]]], "forallE": lambda: [v["binderInfo"], ex[v["type"]], ex[v["body"]]],
                    "letE": lambda: [ex[v["type"]], ex[v["value"]], ex[v["body"]], v.get("nondep")], "proj": lambda: [names[v["typeName"]], v["idx"], ex[v["struct"]]],
                    "natVal": lambda: v, "strVal": lambda: v, "mdata": lambda: ex[v["expr"]]}[k]())
            else:
                k = next(iter(r)); v = r[k]; group = v if k == "inductive" else {k: [v]}; whole = h(k, low(v))
                for part, ds in group.items():
                    for d in ds: decl.setdefault(names[d["name"]], []).append((k if k != "inductive" else part, h([names[p] for p in d.get("levelParams", [])], ex[d["type"]]), whole))
        except (KeyError, TypeError, StopIteration) as e: bad.append(("MALFORMED_RECORD", f"export:{n}: {type(e).__name__} {e}"))
    return decl, bad


# --- checker outcomes -----------------------------------------------------------------------------
KERNEL_LIMIT = {"deterministic timeout": "TIMEOUT", "deep recursion detected": "RESOURCE", "excessive memory consumption detected": "RESOURCE"}
KERNEL_REJECTS = ("declaration type mismatch", "application type mismatch", "type mismatch at", "let-declaration type mismatch", "function expected", "type expected")
BROKEN = r"INTERNAL PANIC|[Ss]tack overflow|[Ss]egmentation fault|uncaught exception|out of memory|core dumped"  # a process in trouble, whatever its exit
MARKS = r"rejects the solution|expected to have type|\(kernel\)|unpermitted axiom|panicked at|rejected"


def checker_outcome(tool, rc, output, target, export, input_sha, report=None, twin=None, executable=None):
    """(outcome, detail) for one target theorem.
    target: {"name", "statement"}. export: {"sha256", "count", "decl"} with `decl` from export_index.
    input_sha: digest of the file that the step read. twin: {"outcome", "export", "executable"}, used for Nanoda alone.
    A crash, limit or missing tool is decided before any message is read."""
    code = classify_exit(rc); name = target["name"]
    if code not in ("OK", "NONZERO_EXIT"): return code, f"exit {rc}"
    if not export["count"]: return "NO_POSITIVE_EVIDENCE", "empty export"
    if input_sha != export["sha256"]: return "INPUT_NOT_BOUND", "the step read another file"
    have = export["decl"].get(name, [])
    if re.search(BROKEN, output): return "AMBIGUOUS", "the output reports a failure of the process itself"
    marked = re.search(MARKS, output)
    if tool == "nanoda" and rc == 1:
        m = re.search(r'^Error: export file declares unpermitted axiom "([^"]+)"\s*$', output, re.M)
        if m: return "POLICY_REJECTED", m[1]
    if not have: return "TARGET_ABSENT", name
    if len(have) > 1: return "DUPLICATE_DECLARATION", name
    if have[0][0] != "thm": return "WRONG_KIND", f"{name}: {have[0][0]}"
    if have[0][1] != target["statement"]: return "STATEMENT_CHANGED", name

    if tool == "leanchecker":
        yes = len(re.findall(r"^Lean default kernel accepts the solution$", output, re.M)); no = re.findall(r"^Lean default kernel rejects the solution: (.*)$", output, re.M)
        if rc == 0: return ("AMBIGUOUS", "exit 0 with a rejection") if marked else ("ACCEPTED", name) if yes == 1 else ("NO_POSITIVE_EVIDENCE", "no acceptance line")
        if not marked: return "INPUT_NOT_READ", f"exit {rc}"
        m = re.search(r"^Lean default kernel rejects the solution: while replaying declaration '([^'\n]+)':\n\(kernel\) (.+)", output, re.M)
        if rc != 1 or yes or len(no) != 1 or not m: return "AMBIGUOUS", f"exit {rc}, no single rejection in the known form"
        for text, c in KERNEL_LIMIT.items():
            if m[2].startswith(text): return c, m[2]
        if not m[2].startswith(KERNEL_REJECTS): return "AMBIGUOUS", m[2]
        return ("REJECTED", name) if m[1] == name else ("WRONG_DECLARATION", m[1])

    if tool == "oxilean":
        try: t = report["totals"]; rej = report["rejected"]; got = report["input"]["sha256"]; names = [r["name"] for r in rej]; why = [r["reason"] for r in rej]; total = t["verified"] + t["unsupported"] + t["rejected"]
        except (KeyError, TypeError): return "INPUT_NOT_READ", "no readable report"
        if got != export["sha256"]: return "INPUT_NOT_BOUND", "the report names another file"
        if t["rejected"] != len(rej) or (rc == 0) != (not rej and not t["unsupported"]): return "AMBIGUOUS", "totals, list and exit disagree"
        if rej:
            if rc != 1 or not all(w.startswith("TypeMismatch ") for w in why): return "AMBIGUOUS", why[0][:60]
            return ("REJECTED", name) if names == [name] else ("WRONG_DECLARATION", ", ".join(names))
        if t["unsupported"]: return "UNSUPPORTED", f"{t['unsupported']} declarations"
        return ("ACCEPTED", name) if t["verified"] == total == export["count"] else ("PARTIAL_CHECK", f"{t['verified']} of {export['count']}")

    if tool == "nanoda":
        m = re.findall(r"^Checked (\d+) declarations with no typechecker errors", output, re.M)
        if rc == 0: return ("AMBIGUOUS", "exit 0 with an error message") if marked else ("ACCEPTED", name) if len(m) == 1 and int(m[0]) >= export["count"] else ("PARTIAL_CHECK", str(m))
        if not marked: return "INPUT_NOT_READ", f"exit {rc}"
        panics = re.findall(r"panicked at (\S+):\d+:\d+:\n(.*)", output)
        if rc != 101 or len(panics) != 1 or m: return "AMBIGUOUS", f"exit {rc}"
        if panics[0] != ("src/tc.rs", "assertion failed: self.def_eq(u, v)"): return "CRASH", " ".join(panics[0])
        if not twin or twin["outcome"] != "ACCEPTED" or not executable or twin["executable"] != executable: return "AMBIGUOUS", "the message names no declaration, and no accepted twin supports it"
        a, b = twin["export"]["decl"], export["decl"]; diff = sorted(n for n in set(a) | set(b) if a.get(n) != b.get(n))
        if diff != [name] or len(a[name]) != 1 or a[name][0][:2] != b[name][0][:2]: return "AMBIGUOUS", f"the twin differs in {diff[:3]}"
        return "REJECTED", name
    return "UNSUPPORTED", f"no registered message form for {tool}"


# --- obligations ----------------------------------------------------------------------------------
def statement_digest(row): return sha(json.dumps([row["name"], row["type_hash"], row["statement"]], ensure_ascii=False).encode())


def check_obligations(rows, submitted, reg):
    """(problems of the proofs, problems of the correspondence with the registered statements)"""
    prf, spec, seen, names = [], [], {}, []; allowed = set(reg["allowed_axioms"])
    for r in rows:
        if r.get("kind") != "theorem": continue
        missing = {"name", "id", "own_axioms", "lean_axioms", "missing", "statement", "type_hash"} - set(r)
        if missing: spec.append(("MALFORMED_RECORD", f"{r.get('name')}: lacks {sorted(missing)}")); continue
        names.append(r["name"])
        if set(r["own_axioms"]) != set(r["lean_axioms"]): prf.append(("COLLECTORS_DISAGREE", r["name"]))
        if r["missing"]: prf.append(("UNRESOLVED_NAME", r["name"]))
        if r["id"] is not None:
            if r["name"] in seen: spec.append(("DUPLICATE_OBLIGATION", r["name"]))
            seen[r["name"]] = r
    for n in sorted(set(seen) - set(reg["obligations"])): spec.append(("UNREGISTERED_OBLIGATION", n))
    if sorted(names) != reg["inventory"]:
        a, b = set(names), set(reg["inventory"])
        spec.append(("INVENTORY_CHANGED", f"{len(names)} theorems, {len(b)} registered; absent {sorted(b - a)[:3]}, extra {sorted(a - b)[:3]}"))
    for n in sorted(set(submitted) - set(reg["obligations"])): spec.append(("UNREGISTERED_STATUS", n))
    for n, o in reg["obligations"].items():
        st = submitted.get(n)
        if st is None: spec.append(("MISSING_STATUS", n))
        elif st not in STATUSES: spec.append(("UNKNOWN_STATUS", f"{n}: {st}"))
        elif st != o["status"]: spec.append(("STATUS_NOT_AS_REGISTERED", f"{n}: {st}, registered {o['status']}"))
        r = seen.get(n)
        if r is None: spec.append(("MISSING_OBLIGATION", n)); continue
        if r["id"] != o["property"]: spec.append(("WRONG_PROPERTY", f"{n}: {r['id']}"))
        if statement_digest(r) != o["statement"]: spec.append(("STATEMENT_CHANGED", n))
        ax = set(r["own_axioms"]) | set(r["lean_axioms"])
        if o["status"] == "Proven":
            if "sorryAx" in ax: prf.append(("SORRY_IN_PROVEN", n))
            for x in sorted(ax - allowed - {"sorryAx"}): prf.append(("UNAPPROVED_AXIOM", f"{n}: {x}"))
        elif o["status"] == "Refuted" and "sorryAx" not in ax: prf.append(("REFUTED_BUT_PROVED", n))
    return prf, spec


def submitted_statuses(text, problems):
    d = strict_json(text, "prove.json", problems) or {}
    return {k: v if isinstance(v, str) else next(iter(v)) if isinstance(v, dict) and len(v) == 1 else repr(v) for k, v in d.get("theorems", {}).items()}


# --- manifests ------------------------------------------------------------------------------------
def seal(root, study, baseline):
    root = pathlib.Path(root)
    files = {str(p.relative_to(root)): sha(p) for p in sorted(root.rglob("*")) if p.is_file() and p.name != "MANIFEST.json"}
    (root / "MANIFEST.json").write_text(json.dumps({"study": study, "baseline": baseline, "files": files}, indent=1) + "\n")
    return sha(root / "MANIFEST.json")


def verify_manifest(root, study, baseline, anchor=None):
    """`anchor`: the SHA-256 of MANIFEST.json, obtained from outside the directory."""
    root = pathlib.Path(root); mf = root / "MANIFEST.json"; bad = []
    if not mf.is_file(): return [("NO_MANIFEST", str(root))]
    if anchor and sha(mf) != anchor: bad.append(("ANCHOR_MISMATCH", sha(mf)))
    m = strict_json(mf.read_text(), "MANIFEST.json", bad) or {}
    if m.get("study") != study: bad.append(("WRONG_STUDY", str(m.get("study"))))
    if m.get("baseline") != baseline: bad.append(("STALE_BASELINE", str(m.get("baseline"))))
    files = m.get("files") or {}
    if not files: bad.append(("EMPTY_MANIFEST", "no files listed"))
    have = set()
    for p in root.rglob("*"):
        rel = str(p.relative_to(root))
        if p.is_symlink(): bad.append(("LINK", rel)); have.add(rel)
        elif p.is_file() and rel != "MANIFEST.json": have.add(rel)
    for f, h in files.items():
        if pathlib.PurePosixPath(f).is_absolute() or ".." in pathlib.PurePosixPath(f).parts: bad.append(("PATH_OUTSIDE", f))
        elif f not in have: bad.append(("MISSING_EVIDENCE", f))
        elif sha(root / f) != h: bad.append(("HASH_MISMATCH", f))
    return bad + [("UNSEALED_FILE", f) for f in sorted(have - set(files))]


# --- a whole record -------------------------------------------------------------------------------
def evaluate_record(out, prove, reg, run, receipt=None, receipt_anchor=None, study=None, baseline=None, manifest_anchor=None):
    """Four lists of problems, by dimension. What was not supplied is NOT_ASSESSED, which prevents PASS."""
    out = pathlib.Path(out); D = {d: [] for d in DIMENSIONS}; prov, spec = D["execution_provenance"], D["specification_correspondence"]
    if manifest_anchor is None: D["evidence_integrity"].append(("NOT_ASSESSED", "no manifest digest from outside the directory"))
    else: D["evidence_integrity"] += verify_manifest(out, study, baseline, manifest_anchor)
    commands = {}; tsv = out / "commands.tsv"
    for n, l in enumerate(tsv.read_text().splitlines() if tsv.is_file() else [], 1):
        f = l.split("\t", 3)
        if len(f) != 4 or not re.fullmatch(r"-?\d+", f[1]): prov.append(("MALFORMED_RECORD", f"commands.tsv:{n}")); continue
        if f[0] in commands: prov.append(("DUPLICATE_KEY", f"commands.tsv: {f[0]}"))
        commands[f[0]] = (int(f[1]), f[3])
    log = out / "logs/a03-audit.log"; rows = records(log.read_text() if log.is_file() else "", "a03-audit.log", spec)
    p, s = check_obligations(rows, submitted_statuses(pathlib.Path(prove).read_text(), spec), reg)
    D["proof_validity"] += p; spec += s
    prov += check_steps(commands, reg["steps"], out / "logs", receipt, run, receipt_anchor)
    return D


def overall(dims): return verdict([p for d in DIMENSIONS for p in dims.get(d, [("NOT_ASSESSED", d)])])


if __name__ == "__main__":
    import argparse
    a = argparse.ArgumentParser(); [a.add_argument(x) for x in ("results", "prove", "registry", "run")]; [a.add_argument(x) for x in ("--receipt-sha256", "--manifest-sha256", "--study", "--baseline")]; a = a.parse_args()
    rf = pathlib.Path(a.results) / "receipt.json"; pre = []; rc = strict_json(rf.read_text(), "receipt.json", pre) if rf.is_file() else None
    dims = evaluate_record(a.results, a.prove, json.loads(pathlib.Path(a.registry).read_text()), a.run, rc, a.receipt_sha256, a.study, a.baseline, a.manifest_sha256); dims["execution_provenance"] += pre
    for d, bad in dims.items(): print(f"{d}: {verdict(bad)}"); [print(f"  {c}: {x}") for c, x in bad]
    word = overall(dims); print(f"verdict: {word}"); sys.exit(exit_code(word))
