"""Builds the pinned registry from the sealed 001A record. Prints JSON."""
import json, pathlib, sys
R2 = pathlib.Path(__file__).resolve().parents[1]; A = R2.parent / "001A"
sys.path[:0] = [str(R2 / "candidate"), str(A / "tools")]
import record, rlt_verdict as V
bad = []; rows = V.records((A / "developer/logs/a03-audit.log").read_text(), "audit", bad); assert not bad, bad
steps = {l.split("\t")[0]: "OK" for l in (A / "developer/commands.tsv").read_text().splitlines()}
steps["a02-offline-probe"] = "ANY_FAILURE"
print(json.dumps(V.make_registry(rows, record.OBLIGATIONS, steps, record.ORDINARY | record.DISCLOSED), indent=1, ensure_ascii=False))
