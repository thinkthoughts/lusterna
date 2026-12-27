"""The R2 registry with an explicit expected outcome for every step."""
import json, pathlib
r = json.loads((pathlib.Path(__file__).resolve().parents[2] / "001A-R2/candidate/registry_001a.json").read_text())
want = {"OK": {"expect": "OK"}, "ANY_FAILURE": {"expect": "FAILURE", "exit": 7, "message": r"^curl: \(7\) .*Couldn't connect to server$"}}
r["steps"] = {s: want[w] for s, w in r["steps"].items()}
print(json.dumps(r, indent=1, ensure_ascii=False))
