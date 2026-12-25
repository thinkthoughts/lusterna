#!/usr/bin/env python3
"""Fail-closed evaluation of a verification record. Standard library only; no network, no model.

Candidate for RLT-CERT-001A-R2. Every function returns problems as (code, detail); an empty list means
that nothing was found. `verdict` maps problems to one word, and `exit_code` gives 0 for PASS alone.
"""
import hashlib, json, os, pathlib, re, signal, subprocess, sys

ORDER = ["FAIL", "BLOCKED", "TIMEOUT", "UNSUPPORTED", "INCONCLUSIVE", "PASS"]
WORD = {"TIMEOUT": "TIMEOUT", "UNSUPPORTED": "UNSUPPORTED", "RESOURCE": "BLOCKED", "NOT_RUN": "BLOCKED",
        "CRASH": "INCONCLUSIVE", "INPUT_NOT_READ": "INCONCLUSIVE", "PARTIAL_CHECK": "INCONCLUSIVE",
        "NO_POSITIVE_EVIDENCE": "INCONCLUSIVE"}  # every other code reads FAIL
STATUSES = {"Proven", "Refuted", "Open", "Unprovable"}


def verdict(problems):
    return min((WORD.get(c, "FAIL") for c, _ in problems), key=ORDER.index, default="PASS")


def exit_code(word):
    return 0 if word == "PASS" else 1 + ORDER.index(word) if word in ORDER else 99


def sha(data):
    return hashlib.sha256(data if isinstance(data, bytes) else pathlib.Path(data).read_bytes()).hexdigest()


# --- strict input ---------------------------------------------------------------------------------
def strict_json(text, where, problems):
    def pairs(items):
        seen = {}
        for k, v in items:
            if k in seen: problems.append(("DUPLICATE_KEY", f"{where}: {k}"))
            seen[k] = v
        return seen
    try:
        return json.loads(text, object_pairs_hook=pairs)
    except json.JSONDecodeError as e:
        problems.append(("MALFORMED_RECORD", f"{where}: {e}")); return None


def records(text, where, problems):
    """JSON records of a log. A line that opens a record must be a whole record; other lines are diagnostics."""
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        i = line.find('{"')
        if i < 0: continue
        r = strict_json(line[i:], f"{where}:{n}", problems)
        if isinstance(r, dict): out.append(r)
    return out


# --- obligations ----------------------------------------------------------------------------------
def statement_digest(row):
    return sha(json.dumps([row["name"], row["type_hash"], row["statement"]], ensure_ascii=False).encode())


def make_registry(rows, claims, steps, policy):
    """`claims`: name -> (property, status). Built once from a reviewed record and then pinned."""
    th = [r for r in rows if r["kind"] == "theorem"]; by = {r["name"]: r for r in th}
    return {"obligations": {n: {"property": p, "status": s, "statement": statement_digest(by[n])} for n, (p, s) in claims.items()},
            "inventory": sorted(r["name"] for r in th), "steps": steps, "allowed_axioms": sorted(policy)}


def check_obligations(rows, submitted, reg):
    bad, seen, names = [], {}, []
    allowed = set(reg["allowed_axioms"])
    for r in rows:
        if r.get("kind") != "theorem": continue
        missing = {"name", "id", "own_axioms", "lean_axioms", "missing", "statement", "type_hash"} - set(r)
        if missing: bad.append(("MALFORMED_RECORD", f"{r.get('name')}: lacks {sorted(missing)}")); continue
        names.append(r["name"])
        if set(r["own_axioms"]) != set(r["lean_axioms"]): bad.append(("COLLECTORS_DISAGREE", r["name"]))
        if r["missing"]: bad.append(("UNRESOLVED_NAME", r["name"]))
        if r["id"] is not None:
            if r["name"] in seen: bad.append(("DUPLICATE_OBLIGATION", r["name"]))
            seen[r["name"]] = r
    for n in sorted(set(seen) - set(reg["obligations"])): bad.append(("UNREGISTERED_OBLIGATION", n))
    if sorted(names) != reg["inventory"]:
        a, b = set(names), set(reg["inventory"])
        bad.append(("INVENTORY_CHANGED", f"{len(names)} theorems, {len(b)} registered; absent {sorted(b - a)[:3]}, extra {sorted(a - b)[:3]}"))
    for n in sorted(set(submitted) - set(reg["obligations"])): bad.append(("UNREGISTERED_STATUS", n))
    for n, o in reg["obligations"].items():
        st = submitted.get(n)
        if st is None: bad.append(("MISSING_STATUS", n))
        elif st not in STATUSES: bad.append(("UNKNOWN_STATUS", f"{n}: {st}"))
        elif st != o["status"]: bad.append(("STATUS_NOT_AS_REGISTERED", f"{n}: {st}, registered {o['status']}"))
        r = seen.get(n)
        if r is None: bad.append(("MISSING_OBLIGATION", n)); continue
        if r["id"] != o["property"]: bad.append(("WRONG_PROPERTY", f"{n}: {r['id']}"))
        if statement_digest(r) != o["statement"]: bad.append(("STATEMENT_CHANGED", n))
        ax = set(r["own_axioms"]) | set(r["lean_axioms"])
        if o["status"] == "Proven":
            if "sorryAx" in ax: bad.append(("SORRY_IN_PROVEN", n))
            for x in sorted(ax - allowed - {"sorryAx"}): bad.append(("UNAPPROVED_AXIOM", f"{n}: {x}"))
        elif o["status"] == "Refuted" and "sorryAx" not in ax: bad.append(("REFUTED_BUT_PROVED", n))
    return bad


def submitted_statuses(text, problems):
    d = strict_json(text, "prove.json", problems) or {}
    return {k: v if isinstance(v, str) else next(iter(v)) if isinstance(v, dict) and len(v) == 1 else repr(v)
            for k, v in d.get("theorems", {}).items()}


# --- steps ----------------------------------------------------------------------------------------
def classify_exit(rc):
    if rc is None: return "NOT_RUN"
    if rc == 0: return "OK"
    if rc == 124: return "TIMEOUT"
    if rc in (137, -signal.SIGKILL): return "RESOURCE"
    if rc in (127, 126): return "UNSUPPORTED"
    if rc < 0 or rc in (132, 134, 135, 136, 139): return "CRASH"
    return "NONZERO_EXIT"


def run_step(argv, log, limit, evidence=None):
    """Runs one command and binds its log by digest. `evidence`: a pattern that success must print."""
    log = pathlib.Path(log)
    with open(log, "wb") as f:
        try:
            p = subprocess.Popen(argv, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
            try: rc = p.wait(limit)
            except subprocess.TimeoutExpired: os.killpg(p.pid, signal.SIGKILL); p.wait(); rc = 124
        except (FileNotFoundError, PermissionError): rc = 127
    code = classify_exit(rc)
    if code == "OK" and evidence and not re.search(evidence, log.read_text(errors="replace")): code = "NO_POSITIVE_EVIDENCE"
    return {"exit": rc, "outcome": code, "log": log.name, "sha256": sha(log)}


def check_steps(exits, required, logs, bindings=None):
    """`required`: step -> expected exit class ("OK", or "ANY_FAILURE" for a probe that must fail)."""
    bad = []
    for s, want in required.items():
        got = classify_exit(exits.get(s))
        if want == "ANY_FAILURE":
            if got in ("OK", "NOT_RUN"): bad.append(("NOT_RUN" if got == "NOT_RUN" else "PROBE_SUCCEEDED", s))
        elif got != want: bad.append((got, s))
    for s, h in (bindings or {}).items():
        p = pathlib.Path(logs) / f"{s}.log"
        if not p.exists() or sha(p) != h: bad.append(("LOG_NOT_BOUND", s))
    return bad


# --- checker outcomes -----------------------------------------------------------------------------
def checker_outcome(tool, rc, output, count, report=None):
    """ACCEPTED and REJECTED need evidence from the tool itself. `count`: declarations in the export."""
    code = classify_exit(rc)
    if code in ("NOT_RUN", "TIMEOUT", "RESOURCE", "UNSUPPORTED"): return code
    if count == 0: return "NO_POSITIVE_EVIDENCE"
    if tool == "oxilean":
        if report is None: return "INPUT_NOT_READ"
        t = report["totals"]
        if t["rejected"]: return "REJECTED"
        if t["unsupported"]: return "UNSUPPORTED"
        return "ACCEPTED" if rc == 0 and t["verified"] == count else "PARTIAL_CHECK"
    if tool == "nanoda":
        m = re.search(r"Checked (\d+) declarations with no typechecker errors", output)
        if rc == 0: return "ACCEPTED" if m and int(m[1]) >= count else "PARTIAL_CHECK"
        return "REJECTED" if re.search(r"unpermitted axiom|panicked at src/tc\.rs", output) else "INPUT_NOT_READ"
    if tool == "leanchecker":  # prints no count; the caller vouches for a non-empty export
        if rc == 0: return "ACCEPTED" if "accepts the solution" in output else "NO_POSITIVE_EVIDENCE"
        return "REJECTED" if re.search(r"expected to have type|\(kernel\)", output) else "INPUT_NOT_READ"
    return "UNSUPPORTED"


def export_targets(text, required):
    """A checker accepts what an export holds. This reports required theorems that it does not hold."""
    bad, names, have = [], {0: ""}, set()
    for n, line in enumerate(text.splitlines(), 1):
        r = strict_json(line, f"export:{n}", bad)
        if not isinstance(r, dict): continue
        if "in" in r:
            v = r.get("str") or r.get("num"); last = str(v["str"] if "str" in r else v["i"]); pre = names.get(v["pre"], "?")
            names[r["in"]] = f"{pre}.{last}" if pre else last
        if "thm" in r: have.add(names.get(r["thm"]["name"], "?"))
    return bad + [("TARGET_ABSENT", t) for t in sorted(set(required) - have)]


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


# --- a whole 001A-style record --------------------------------------------------------------------
def evaluate_record(out, prove, reg, bindings=None):
    out = pathlib.Path(out); bad = []; exits = {}
    for n, l in enumerate((out / "commands.tsv").read_text().splitlines(), 1):
        f = l.split("\t", 3)
        if len(f) != 4 or not re.fullmatch(r"-?\d+", f[1]): bad.append(("MALFORMED_RECORD", f"commands.tsv:{n}")); continue
        if f[0] in exits: bad.append(("DUPLICATE_KEY", f"commands.tsv: {f[0]}"))
        exits[f[0]] = int(f[1])
    log = out / "logs/a03-audit.log"
    rows = records(log.read_text() if log.exists() else "", "a03-audit.log", bad)
    bad += check_obligations(rows, submitted_statuses(pathlib.Path(prove).read_text(), bad), reg)
    bad += check_steps(exits, reg["steps"], out / "logs", bindings)
    return verdict(bad), bad


if __name__ == "__main__":
    if len(sys.argv) != 4: print(f"usage: {sys.argv[0]} RESULTS_DIR PROVE_JSON REGISTRY_JSON", file=sys.stderr); sys.exit(64)
    word, bad = evaluate_record(sys.argv[1], sys.argv[2], json.loads(pathlib.Path(sys.argv[3]).read_text()))
    for c, d in bad: print(f"{c}: {d}")
    print(f"verdict: {word}"); sys.exit(exit_code(word))
