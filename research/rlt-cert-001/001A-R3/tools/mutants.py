"""Applies each registered weakening to a copy of the candidate and runs all cases on it. Usage: mutants.py WORK OUT.json"""
import json, pathlib, subprocess, sys
R3 = pathlib.Path(__file__).resolve().parents[1]; work, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]); src = (R3 / "candidate/rlt_verdict3.py").read_text()
EDIT = {
 "W01": [('if s in commands and s not in by: bad', 'if False: bad')], "W02": [('if len(es) > 1: bad', 'if False: bad'), ('for e in es:\n', 'for e in es[-1:]:\n')], "W03": [('if e["log"] != f"{s}.log": bad', 'if False: bad')],
 "W04": [('if receipt["run"] != run: bad', 'if False: bad'), ('if e["run"] != run: bad', 'if False: bad')], "W05": [('elif sha(dump(receipt)) != anchor: bad', 'elif False: bad')], "W06": [('if e["exit"] != rc: bad', 'if False: bad')],
 "W07": [('elif got != "NONZERO_EXIT": bad', 'elif got == "NOT_RUN": bad'), ('if rc != want["exit"] or not re.search(want["message"], text, re.M): bad', 'if False: bad')], "W08": [(' or not re.search(want["message"], text, re.M): bad', ': bad')],
 "W09": [('if code not in ("OK", "NONZERO_EXIT"): return', 'if code not in ("OK", "NONZERO_EXIT", "CRASH"): return'), ('if rc != 1 or yes or len(no) != 1', 'if yes or len(no) != 1'), ('if rc != 101 or len(panics)', 'if len(panics)'), ('if rc != 1 or not all(', 'if not all(')],
 "W10": [('return ("REJECTED", name) if m[1] == name else ("WRONG_DECLARATION", m[1])', 'return "REJECTED", name'), ('return ("REJECTED", name) if names == [name] else ("WRONG_DECLARATION", ", ".join(names))', 'return "REJECTED", name')],
 "W11": [('if not twin or twin["outcome"] != "ACCEPTED" or not executable or twin["executable"] != executable: return', 'if not twin: return "REJECTED", name\n        if False: return')],
 "W12": [('if m[2].startswith(text): return c, m[2]', 'if m[2].startswith(text): return "REJECTED", name')], "W13": [('if input_sha != export["sha256"]: return', 'if False: return'), ('if got != export["sha256"]: return', 'if False: return')],
 "W14": [('if have[0][1] != target["statement"]: return', 'if False: return')], "W15": [('"NOT_RUN": "BLOCKED", "NOT_ASSESSED": "BLOCKED"', '"NOT_RUN": "BLOCKED", "NOT_ASSESSED": "PASS"')]}
res = {}
for m in json.loads((R3 / "mutants.json").read_text()):
    s = src
    for a, b in EDIT[m["id"]]: assert s.count(a) == 1, (m["id"], a, s.count(a)); s = s.replace(a, b)
    d = work / m["id"]; d.mkdir(parents=True); (d / "candidate.py").write_text(s)
    p = subprocess.run([sys.executable, "-B", "-I", str(R3 / "tools/run_cases.py"), str(d / "candidate.py"), str(d / "w"), str(d / "out.json")], capture_output=True, text=True); assert p.returncode == 0, p.stderr
    c = json.loads((d / "out.json").read_text()); hit = {i: v["candidate"] for i, v in c.items() if not v["ok"]}; res[m["id"]] = {"weakening": m["weakening"], "failed_cases": hit, "stopped": [i for i, w in hit.items() if w == "STOPPED"]}
out.write_text(json.dumps(res, indent=1) + "\n"); print({k: list(v["failed_cases"]) for k, v in res.items()}); print("not caught:", [k for k, v in res.items() if not v["failed_cases"]])
