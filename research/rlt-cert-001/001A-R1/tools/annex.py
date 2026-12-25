"""R03.4: counts only. The annex material itself stays outside the public results."""
import hashlib, json, pathlib, re, sys
annex, work = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
h = hashlib.sha256((annex / "ANNEX.md").read_bytes() + (annex / "gen.py").read_bytes()).hexdigest()
res = {"sha256": h, "runs": {}}
for kind, want in (("axiom", {"S": "extra", "t": "extra", "m": "extra", "p": "extraP"}), ("sorry", dict.fromkeys("Stmp", "sorryAx"))):
    r = {}
    for where in ("local", "use"):
        txt = (work / kind / f"{where}.out").read_text(); r[where] = {}
        for k in "Stmp":
            got = {int(m[0]): set(filter(None, re.split(r"[\s,]+", m[1] or ""))) for m in
                   re.findall(rf"'{k}(\d+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)", txt)}
            r[where][k] = {"reported": len(got), "axiom_absent": sum(want[k] not in s for s in got.values())}
    res["runs"][kind] = r
print(json.dumps(res, indent=1))
